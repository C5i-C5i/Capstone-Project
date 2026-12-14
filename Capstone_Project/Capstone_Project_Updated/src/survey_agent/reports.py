"""Pinned monthly reports with local idempotency, artifact hashes and atomic publication."""

from copy import deepcopy
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import time
import uuid

from . import audit
from .charts import document,render_bundle
from .compiler import compute,inspect_snapshot,UnsupportedData
from .core import LABEL,METRICS,canonical,digest,month_shift,stamp,utc
from .knowledge import _atomic,resolve,ApprovalError


def merge_bundles(bundles):
    result=deepcopy(bundles[0]); definitions={d["definition_key"]:d for d in result["definitions"]}
    queries={q["query_id"]:q for q in result["queries"]}
    figures={f["figure_id"]:f for f in result["figures"]}; views={v["view_id"]:v for v in result["views"]}
    for bundle in bundles[1:]:
        if bundle["snapshot"]!=result["snapshot"] or bundle["catalog_sha256"]!=result["catalog_sha256"]: raise ValueError("Mixed report identities")
        definitions.update({d["definition_key"]:d for d in bundle["definitions"]})
        for query in bundle["queries"]:
            if query["query_id"] in queries:
                selected=queries[query["query_id"]]
                selected["definition_keys"]=list(dict.fromkeys(selected["definition_keys"]+query["definition_keys"]))
            else: queries[query["query_id"]]=deepcopy(query)
        figures.update({f["figure_id"]:f for f in bundle["figures"]})
        views.update({v["view_id"]:v for v in bundle["views"]})
    result.update(definitions=list(definitions.values()),queries=list(queries.values()),figures=list(figures.values()),views=list(views.values()))
    if len(result["figures"])>1000 or len(canonical(result))>1048576: raise ValueError("Report limits exceeded")
    return result


def generate(connection,registry,metric_id,parameters,output_dir,now,report_period=None,requests=None,template_version=1,origin="scheduled"):
    started=time.monotonic(); deadline=started+30
    current=utc(now).replace(day=1,hour=0,minute=0,second=0)
    period=report_period or {"start":stamp(month_shift(current,-1)),"end":stamp(current)}
    if utc(period["start"]).day!=1 or month_shift(utc(period["start"]),1)!=utc(period["end"]): raise ValueError("Report period must be one calendar month")
    snapshot,_,_=inspect_snapshot(connection)
    if not snapshot["coverage"]["start"]<=period["start"]<period["end"]<=snapshot["coverage"]["end"]: raise UnsupportedData("unsupported_coverage")
    plans=requests or [{"metric_id":metric_id,"parameters":deepcopy(parameters)}]
    root=Path(output_dir).resolve(); root.mkdir(parents=True,exist_ok=True)
    identity=digest({"period":period,"plans":plans,"snapshot":snapshot,"catalog":registry["manifest_sha256"],"template_version":template_version})
    report_id="report-"+identity[:24]; job_id="job-"+identity[:24]; attempt_id="attempt-"+uuid.uuid4().hex
    manifest_path=root/(report_id+".manifest.json")
    if manifest_path.exists():
        manifest=json.loads(manifest_path.read_text())
        for key in manifest["definition_keys"]:
            name,version=key.rsplit(":",1); resolve(registry,name,int(version))
        return {"manifest":manifest,"provenance":json.loads((root/(report_id+".json")).read_text()),
                "html":(root/(report_id+".html")).read_text(encoding="utf-8"),"manifest_path":str(manifest_path),"duplicate":True}
    lock=root/(job_id+".lock")
    try: fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL)
    except FileExistsError:
        if lock.is_symlink() or time.time()-lock.stat().st_mtime<=60: raise ValueError("Report job already running")
        # Jobs have a 30s deadline. An expired 60s lease cannot authorize publication.
        lock.unlink(); fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL)
    with os.fdopen(fd,"w") as lease: lease.write(attempt_id)
    created=[]
    try:
        bundles=[compute(connection,p["metric_id"],p["parameters"],registry,deadline=deadline) for p in plans]
        bundle=merge_bundles(bundles)
        for definition in bundle["definitions"]: resolve(registry,definition["metric_id"],definition["version"])
        sidecar={"synthetic":True,"synthetic_label":LABEL,"report_id":report_id,"job_id":job_id,"attempt_id":attempt_id,"bundle":bundle}
        html=document(f'<p>Monthly report: {period["start"]} to {period["end"]} (UTC)</p>'+render_bundle(bundle,"Monthly survey report"))
        html_path=root/(report_id+".html"); json_path=root/(report_id+".json")
        html_bytes=html.encode("utf-8"); side_bytes=canonical(sidecar)
        report_scope=deepcopy(parameters["scope"]); report_scope["period"]=period
        previous=[json.loads(p.read_text()) for p in root.glob('*.manifest.json') if not p.is_symlink()]
        revision=1+max((m['revision'] for m in previous if m['period']==period and m['scope']==report_scope),default=0)
        manifest={"report_id":report_id,"job_id":job_id,"attempt_id":attempt_id,"state":"published","synthetic":True,
                  "synthetic_label":LABEL,"period":period,"scope":report_scope,"generated_at":now,"snapshot":snapshot,
                  "catalog_sha256":bundle["catalog_sha256"],"definition_keys":[d["definition_key"] for d in bundle["definitions"]],
                  "template_version":template_version,"revision":revision,"origin":origin,
                  "artifacts":{"html":{"href":f"/v1/reports/{report_id}/html","sha256":hashlib.sha256(html_bytes).hexdigest()},
                               "provenance":{"href":f"/v1/reports/{report_id}/provenance","sha256":hashlib.sha256(side_bytes).hexdigest()}}}
        for path,data in ((html_path,html_bytes),(json_path,side_bytes)):
            with path.open("xb") as file: file.write(data); file.flush(); os.fsync(file.fileno())
            created.append(path)
        audit.write_record(registry["audit_dir"],{"job_id":job_id,"attempt_id":attempt_id,"snapshot_id":snapshot["snapshot_id"],"catalog_sha256":bundle["catalog_sha256"],"outcome":"published","total_ms":(time.monotonic()-started)*1000})
        if time.monotonic()>deadline or lock.read_text()!=attempt_id: raise TimeoutError("Report deadline/lease expired")
        _atomic(manifest_path,manifest)
        return {"manifest":manifest,"provenance":sidecar,"html":html,"manifest_path":str(manifest_path),"duplicate":False}
    finally:
        if lock.exists() and lock.read_text()==attempt_id:
            if not manifest_path.exists():
                for path in created:
                    if path.resolve().parent==root and not path.is_symlink(): path.unlink(missing_ok=True)
            lock.unlink(missing_ok=True)


def run_due(connection,registry,config,output_dir,now):
    instant=utc(now); current=instant.replace(day=1,hour=0,minute=0,second=0)
    result={"published":[],"duplicates":0,"failures":[]}
    if instant<current.replace(minute=5): return result
    period={"start":stamp(month_shift(current,-1)),"end":stamp(current)}
    try:
        selected=deepcopy(registry); versions=config["metric_versions"]
        for metric,version in versions.items(): selected["metric_versions"][metric]=resolve(registry,metric,version)
        scope={"survey":config["survey"],"period":period}
        if "region" in config: scope["region"]=config["region"]
        plans=[]
        for metric in versions:
            resolve(selected,metric,versions[metric])
            plans.append({"metric_id":metric,"parameters":{"view":"scalar","scope":scope}})
            if config.get("include_region",True): plans.append({"metric_id":metric,"parameters":{"view":"grouped","scope":scope,"group_by":["region"]}})
        if not plans: raise ValueError("Report metrics required")
        first=plans[0]
        report=generate(connection,selected,first["metric_id"],first["parameters"],output_dir,now,period,
                        requests=plans,template_version=config["template_version"])
        if report["duplicate"]: result["duplicates"]=1
        else: result["published"].append(report["manifest"])
    except Exception as error:
        category="unsupported_coverage" if isinstance(error,UnsupportedData) and error.reason=="unsupported_coverage" else "unapproved_definition" if isinstance(error,ApprovalError) else "report_failed"
        failure={"category":category,"period":period,"attempt_id":"attempt-"+uuid.uuid4().hex}
        result["failures"].append(failure)
        root=Path(output_dir).resolve()
        if root.is_dir():
            try: _atomic(root/(failure["attempt_id"]+".failed.json"),failure)
            except OSError: pass
    return result


def prepare_config(registry,survey,metric_versions=None,template_version=1):
    versions=metric_versions or {metric:1 for metric in METRICS}
    approvals={metric:deepcopy(resolve(registry,metric,version)["approval"]) for metric,version in versions.items()}
    return {"survey":survey,"metric_versions":dict(versions),"approval_events":approvals,
            "catalog_sha256":registry["manifest_sha256"],"template_version":template_version,"include_region":True}


def validate_config(registry,config):
    if config.get("catalog_sha256")!=registry["manifest_sha256"]:
        raise ValueError("Report catalog pin changed")
    expected={metric:resolve(registry,metric,version)["approval"] for metric,version in config["metric_versions"].items()}
    if not expected or config.get("approval_events")!=expected:
        raise ValueError("Report approval identities changed")
    return True


def worker(database,catalog_dir,config_path,output_dir,once=False):
    import sqlite3
    from .knowledge import load_catalog
    while True:
        registry=load_catalog(catalog_dir); registry["audit_dir"]=str(Path(output_dir).resolve().parent/"logs")
        config=json.loads(Path(config_path).read_text())
        validate_config(registry,config)
        connection=sqlite3.connect(Path(database).resolve().as_uri()+"?mode=ro",uri=True)
        try: result=run_due(connection,registry,config,output_dir,stamp(datetime.now(timezone.utc)))
        finally: connection.close()
        print(json.dumps({"published":len(result["published"]),"duplicates":result["duplicates"],"failures":result["failures"]}))
        if once: return
        time.sleep(60)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description="Run pinned local monthly HTML reports")
    parser.add_argument("--database",required=True); parser.add_argument("--catalog",required=True)
    parser.add_argument("--config",required=True); parser.add_argument("--output",required=True); parser.add_argument("--once",action="store_true")
    args=parser.parse_args(); worker(args.database,args.catalog,args.config,args.output,args.once)
