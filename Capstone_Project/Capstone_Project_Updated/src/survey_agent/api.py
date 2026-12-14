"""Closed local HTTP API; no SQL, approval or file-write route is exposed."""

from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import hashlib
import base64
import binascii
import hmac
import json
import os
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs,urlsplit

from . import __version__,audit,qa
from .compiler import inspect_snapshot
from .core import canonical
from .knowledge import load_catalog,resolve,ApprovalError,IntegrityError
from .validation import named,parse_json

POLICY="default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
ID=re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}")


def chat_admission(method,path,headers):
    """Authenticate external chat before catalog, database or provider access."""
    if method!='POST' or urlsplit(path).path not in ('/ask','/v1/chat'):
        return None
    key=os.environ.get('LOCAL_AGENT_API_KEY','')
    configured=bool(re.fullmatch(r'[A-Za-z0-9_-]{32,128}',key)) and not key.lower().startswith(('replace_', 'placeholder'))
    accepted=False
    if configured:
        authorization=headers.get('Authorization','')
        try:
            scheme,encoded=authorization.split(' ',1)
            decoded=base64.b64decode(encoded,validate=True)
            accepted=scheme.lower()=='basic' and hmac.compare_digest(decoded,('agent:'+key).encode('ascii'))
        except (ValueError,binascii.Error,UnicodeError):
            pass
    if accepted: return None
    category='agent_authentication_required' if configured else 'agent_configuration_missing'
    message='Authenticate as agent with the configured local agent key.' if configured else 'Local agent chat is not configured. Set LOCAL_AGENT_API_KEY and restart.'
    response_headers={'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Security-Policy':POLICY}
    if configured: response_headers['WWW-Authenticate']='Basic realm="Local agent", charset="UTF-8"'
    payload={**qa.envelope(),'outcome':'operational_error','category':category,'message':message,'retryable':False}
    response_headers['X-Request-ID']=payload['request_id']
    return {'status':401 if configured else 503,'body':payload,'headers':response_headers}


def handle(method,path,body=b"",headers=None,connection=None,registry=None,model=None):
    headers={k.lower():v for k,v in (headers or {}).items()}
    base=qa.envelope()
    def reply(status,payload,content_type="application/json",allow=None):
        response_headers={"Content-Type":content_type+"; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff",
                          "X-Request-ID":payload.get("request_id",base["request_id"]) if isinstance(payload,dict) else base["request_id"],
                          "Content-Security-Policy":POLICY}
        if allow: response_headers["Allow"]=allow
        try:
            audit.write_record(registry["audit_dir"],{"request_id":response_headers["X-Request-ID"],"outcome":payload.get("outcome",payload.get("status","completed")) if isinstance(payload,dict) else "completed","category":"http_request"})
        except (OSError,KeyError,TypeError):
            status=500; payload={**base,"outcome":"operational_error","category":"audit_unavailable","message":"Audit storage is unavailable.","retryable":True}
            response_headers["Content-Type"]="application/json; charset=utf-8"; response_headers["X-Request-ID"]=base["request_id"]
        return {"status":status,"body":payload,"headers":response_headers}
    def client(status,category,allow=None):
        return reply(status,{**base,"outcome":"validation_error","category":category,"message":"The request is not valid for this endpoint."},allow=allow)
    def failure(category="integrity_error",status=500):
        return reply(status,{**base,"outcome":"operational_error","category":category,"message":"The request could not be completed safely.","retryable":False})
    try:
        parts=urlsplit(path)
        if parts.scheme or parts.netloc or parts.fragment or "%" in parts.path: return client(404,"not_found")
        route=parts.path
        artifact=re.fullmatch(r"/v1/reports/([a-zA-Z0-9][a-zA-Z0-9_-]{0,79})(?:/(html|provenance))?",route)
        known=route in ("/v1/chat","/v1/metrics","/v1/reports","/v1/health") or artifact is not None
        if not known: return client(404,"not_found")
        expected="POST" if route=="/v1/chat" else "GET"
        if method!=expected: return client(405,"method_not_allowed",expected)
        origin=headers.get("origin")
        origins=registry.get("origins",("http://127.0.0.1:8000","http://localhost:8000"))
        if origin and origin not in origins: return client(403,"origin_not_allowed")
        if len(body)>16384: return client(413,"payload_too_large")
        query=parse_qs(parts.query,keep_blank_values=True)
        if (route!="/v1/reports" and query) or set(query)-{"cursor"} or any(len(v)!=1 for v in query.values()): return client(400,"invalid_request")
        if method=="GET" and body: return client(400,"invalid_request")
        if route=="/v1/chat":
            if headers.get("content-type","").split(";",1)[0].lower()!="application/json": return client(415,"unsupported_media_type")
            try: request=parse_json(body.decode("utf-8"))
            except (ValueError,UnicodeError): return client(400,"invalid_json")
            try: named(request,"ChatRequest")
            except ValueError: return client(400,"invalid_request")
            response=qa.answer(request["question"],model,connection,registry,request.get("context"))
            status=200
            if response["outcome"]=="operational_error":
                category=response["category"]
                status=504 if category in ("query_timeout","request_timeout") else 503 if category in ("model_unavailable","model_configuration_missing","snapshot_unavailable") else 500
            return reply(status,response)
        if route=="/v1/metrics":
            definitions=[]
            for definition in registry["definitions"]:
                try: definitions.append(resolve(registry,definition["metric_id"],definition["version"]))
                except ApprovalError: pass
            return reply(200,{**base,"catalog_sha256":registry["manifest_sha256"],"definitions":definitions})
        if route=="/v1/health":
            checks={key:"ok" for key in ("service","snapshot","catalog","read_only","outputs","audit")}
            try: inspect_snapshot(connection)
            except Exception: checks["snapshot"]="failed"
            if not any(d["state"]=="approved" for d in registry["definitions"]): checks["catalog"]="failed"
            else:
                try:
                    for definition in registry["definitions"]:
                        if definition["state"]=="approved": resolve(registry,definition["metric_id"],definition["version"])
                except ValueError: checks["catalog"]="failed"
            if not Path(registry.get("report_dir",registry["audit_dir"])).is_dir(): checks["outputs"]="failed"
            checks["chat_configuration"]="configured" if model is not None or (os.environ.get("OPENAI_API_KEY") and os.environ.get("OPENAI_MODEL")) else "missing"
            checks["model_availability"]="not_probed"
            ready=all(v=="ok" for k,v in checks.items() if k not in ("chat_configuration","model_availability")) and checks["chat_configuration"]=="configured"
            status="ready" if ready else "not_ready"
            return reply(200 if ready else 503,{**base,"status":status,"release_id":os.environ.get('CAPSTONE_RELEASE_ID',"release-"+__version__.replace(".","-")),"checks":checks})
        root=Path(registry["report_dir"]).resolve()
        def manifest_for(identifier):
            path=root/(identifier+".manifest.json")
            if path.is_symlink() or path.resolve().parent!=root or not path.is_file(): raise FileNotFoundError()
            manifest=parse_json(path.read_text(encoding="utf-8")); named(manifest,"ReportManifest")
            if manifest["report_id"]!=identifier: raise IntegrityError("Report identity mismatch")
            return manifest
        if route=="/v1/reports":
            reports=[manifest_for(p.name.removesuffix(".manifest.json")) for p in root.glob("*.manifest.json")]
            reports.sort(key=lambda r:(r["generated_at"],r["report_id"]),reverse=True)
            if "cursor" in query:
                cursor=query["cursor"][0]
                if not ID.fullmatch(cursor): return client(400,"invalid_request")
                ids=[r["report_id"] for r in reports]
                if cursor not in ids: return client(404,"not_found")
                reports=reports[ids.index(cursor)+1:]
            page=reports[:100]
            return reply(200,{**base,"reports":page,"next_cursor":page[-1]["report_id"] if len(reports)>100 else None})
        identifier,kind=artifact.groups(); manifest=manifest_for(identifier)
        if kind is None: return reply(200,{**base,"report":manifest})
        file=root/(identifier+(".html" if kind=="html" else ".json"))
        if file.is_symlink() or file.resolve().parent!=root or not file.is_file(): raise IntegrityError("Incomplete report publication")
        data=file.read_bytes()
        if hashlib.sha256(data).hexdigest()!=manifest["artifacts"][kind]["sha256"]: raise IntegrityError("Changed report artifact")
        if kind=="html": return reply(200,data.decode("utf-8"),"text/html")
        provenance=parse_json(data.decode("utf-8")); named(provenance,"ReportSidecar")
        return reply(200,{**base,"provenance":provenance})
    except FileNotFoundError: return client(404,"not_found")
    except (IntegrityError,ValueError,KeyError,sqlite3.Error,OSError): return failure()


def make_server(database,catalog_dir,output_dir,host="127.0.0.1",port=8000):
    database=Path(database).resolve(); catalog_dir=Path(catalog_dir).resolve(); root=Path(output_dir).resolve()
    public_origins=tuple(value.strip() for value in os.environ.get('SURVEY_PUBLIC_ORIGINS','').split(',') if value.strip())
    for origin in public_origins:
        parsed=urlsplit(origin)
        if (parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost') or parsed.path or
            parsed.query or parsed.fragment or parsed.username or parsed.password or
            parsed.port is None or origin!=f'http://{parsed.hostname}:{parsed.port}'):
            raise ValueError('Public origin must be an explicit local HTTP address and port')
    from .release import verify
    verify(database,catalog_dir)
    (root/"reports").mkdir(parents=True,exist_ok=True); (root/"logs").mkdir(parents=True,exist_ok=True)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args): pass  # No raw URI/question/header logging.
        def dispatch(self):
            self.connection.settimeout(30)
            length=self.headers.get("Content-Length","0")
            if not length.isdigit(): length="0"
            length=int(length)
            body=b" "*16385 if length>16384 else self.rfile.read(length)
            connection=None
            try:
                admission=chat_admission(self.command,self.path,self.headers)
                if admission is not None:
                    raw=canonical(admission['body'])
                    self.send_response(admission['status'])
                    for key,value in admission['headers'].items(): self.send_header(key,value)
                    self.send_header('Content-Length',str(len(raw))); self.send_header('Connection','close'); self.end_headers()
                    self.wfile.write(raw); self.close_connection=True
                    return
                registry=load_catalog(catalog_dir)
                registry.update(audit_dir=str(root/"logs"),report_dir=str(root/"reports"),
                                origins=(f"http://127.0.0.1:{self.server.server_address[1]}",f"http://localhost:{self.server.server_address[1]}",*public_origins))
                connection=sqlite3.connect(database.as_uri()+"?mode=ro",uri=True)
                if urlsplit(self.path).path in ('/','/main','/guided') or self.path.startswith("/ask"):
                    # Web-form adapter is separate from the closed JSON API surface.
                    from .ui import page
                    result=page(self.command,self.path,body,dict(self.headers),connection,registry)
                else:
                    result=handle(self.command,self.path,body,dict(self.headers),connection,registry)
            except Exception:
                result={"status":503,"body":{**qa.envelope(),"outcome":"operational_error","category":"snapshot_unavailable","message":"Local application dependencies are unavailable.","retryable":True},
                        "headers":{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}}
            finally:
                if connection is not None: connection.close()
            raw=canonical(result["body"]) if isinstance(result["body"],dict) else result["body"].encode("utf-8")
            self.send_response(result["status"])
            for key,value in result["headers"].items(): self.send_header(key,value)
            self.send_header("Content-Length",str(len(raw))); self.send_header("Connection","close"); self.end_headers()
            if self.command!="HEAD": self.wfile.write(raw)
            self.close_connection=True
        do_GET=dispatch; do_POST=dispatch; do_PUT=dispatch; do_DELETE=dispatch; do_PATCH=dispatch; do_OPTIONS=dispatch; do_HEAD=dispatch
    return ThreadingHTTPServer((host,port),Handler)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description="Serve the synthetic survey chat/report panel locally")
    parser.add_argument("--database",required=True); parser.add_argument("--catalog",required=True)
    parser.add_argument("--output",required=True); parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8000)
    args=parser.parse_args(); server=make_server(args.database,args.catalog,args.output,args.host,args.port)
    print(f"Synthetic Survey Metric Assistant: http://{args.host}:{server.server_address[1]}")
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
