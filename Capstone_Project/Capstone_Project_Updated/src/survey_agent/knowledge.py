"""Version-bound local owner approvals, immutable manifests and revocations."""

from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
import time
import uuid

from .core import METRICS, canonical, digest, stamp

ROUNDING = "ROUND_HALF_UP; two decimals for ratios/means/point differences; exact integers for counts"
FIELDS = {"metric_id","version","display_name","meaning","population","grain","formula","allowed_filters",
          "allowed_dimensions","joins","time_semantics","exclusions","unit","missing_data_rule","rounding",
          "compiler_primitive","compiler_version","dependencies","synthetic"}
OWNER = "capstone-data-owner"
SUPPORTED = (*METRICS,"period_change","segment_change")


class ApprovalError(ValueError):
    pass


class IntegrityError(ValueError):
    pass


def semantic(definition):
    if not FIELDS <= definition.keys():
        raise ValueError("Incomplete metric definition")
    return {key:definition[key] for key in FIELDS}


def _check(definition):
    data = semantic(definition)
    allowed = FIELDS | {"state","definition_key","definition_sha256","approval"}
    if definition.keys()-allowed or data["metric_id"] not in SUPPORTED:
        raise ValueError("Unsupported metric definition")
    if type(data["version"]) is not int or data["version"]<1 or data["synthetic"] is not True:
        raise ValueError("Invalid version or synthetic scope")
    if data["compiler_primitive"] != data["metric_id"] or data["compiler_version"]!=1:
        raise ValueError("Unsupported compiler primitive")
    for field in ("display_name","meaning","population","grain","formula","time_semantics","missing_data_rule"):
        if not isinstance(data[field],str) or not data[field].strip(): raise ValueError("Empty semantic field")
    if data["rounding"] != ROUNDING or not set(data["allowed_filters"]) <= {"survey","region","period"}:
        raise ValueError("Unsupported metric policy")
    if not set(data["allowed_dimensions"]) <= {"survey_id","region"}: raise ValueError("Unsupported dimension")
    return data


def _index(catalog):
    catalog["metric_versions"] = {}
    for definition in catalog["definitions"]:
        current=catalog["metric_versions"].get(definition["metric_id"])
        if current is None or current["version"]<definition["version"]:
            catalog["metric_versions"][definition["metric_id"]]=definition
    return catalog


def _atomic(path, value):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix=".catalog-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as output:
            output.write(canonical(value)); output.flush(); os.fsync(output.fileno())
        for attempt in range(4):
            try:
                os.replace(name,path)
                break
            except PermissionError:
                if attempt==3: raise
                time.sleep(0.02*(attempt+1))
    finally:
        Path(name).unlink(missing_ok=True)


def _payload(catalog):
    return {"catalog_version":1,"definitions":catalog["definitions"],"events":catalog["events"]}


def _publish(catalog):
    root=Path(catalog["storage_dir"])
    content=_payload(catalog); identity=digest(content)
    immutable=root/f"catalog-{identity}.json"
    if immutable.exists():
        if immutable.read_bytes()!=canonical(content): raise IntegrityError("Manifest collision or mutation")
    else:
        with immutable.open("xb") as output: output.write(canonical(content))
    _atomic(root/"current.json",{"manifest_sha256":identity})
    catalog["manifest_sha256"]=identity
    return _index(catalog)


def load_catalog(directory):
    root=Path(directory).resolve()
    try:
        identity=json.loads((root/"current.json").read_text())["manifest_sha256"]
        if len(identity)!=64 or any(c not in "0123456789abcdef" for c in identity): raise ValueError()
        content=json.loads((root/f"catalog-{identity}.json").read_text())
        if digest(content)!=identity: raise ValueError()
        return _index({**content,"storage_dir":str(root),"manifest_sha256":identity})
    except (OSError,ValueError,KeyError,TypeError) as error:
        raise IntegrityError("Catalog unavailable or changed") from error


def build(definitions, output_dir):
    root=Path(output_dir).resolve(); root.mkdir(parents=True,exist_ok=True)
    catalog=load_catalog(root) if (root/"current.json").exists() else {"catalog_version":1,"definitions":[],"events":[],"storage_dir":str(root)}
    existing={d["definition_key"]:d for d in catalog["definitions"]}
    for supplied in definitions:
        data=_check(supplied); key=f'{data["metric_id"]}:{data["version"]}'; identity=digest(data)
        if key in existing and existing[key]["definition_sha256"]!=identity:
            raise IntegrityError("An existing version is immutable; create a new version")
        if key not in existing:
            existing[key]={**deepcopy(data),"definition_key":key,"definition_sha256":identity,"state":"draft"}
    for definition in existing.values():
        if any(key not in existing for key in definition["dependencies"]): raise ValueError("Missing metric dependency")
    catalog["definitions"]=list(existing.values())
    return _publish(catalog)


def _event(catalog,definition,action,owner):
    if owner!=OWNER: raise ApprovalError("Unknown local data-owner identity")
    event={"event_id":"event-"+uuid.uuid4().hex,"owner":owner,"at":stamp(datetime.now(timezone.utc)),
           "action":action,"definition_key":definition["definition_key"],"definition_sha256":definition["definition_sha256"]}
    root=Path(catalog["storage_dir"]); lock=root/"approval.lock"
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    try:
        os.close(fd)
        # Append authority first. A publication crash fails closed against this journal.
        with (root/"events.jsonl").open("ab") as journal:
            journal.write(canonical(event)+b"\n"); journal.flush(); os.fsync(journal.fileno())
    finally:
        lock.unlink(missing_ok=True)
    catalog["events"].append(event)
    return event


def _find(catalog,metric_id,version):
    matches=[d for d in catalog["definitions"] if d["metric_id"]==metric_id and d["version"]==version]
    if len(matches)!=1: raise ApprovalError("Unknown definition version")
    return matches[0]


def resolve(catalog,metric_id,version=1):
    definition=_find(catalog,metric_id,version)
    if digest(_check(definition))!=definition["definition_sha256"]: raise IntegrityError("Changed definition bytes")
    if definition["state"]!="approved": raise ApprovalError("Definition is not approved")
    approval=definition.get("approval",{})
    try:
        journal=Path(os.environ.get('SURVEY_APPROVAL_JOURNAL',str(Path(catalog["storage_dir"])/"events.jsonl")))
        records=[json.loads(line) for line in journal.read_text().splitlines()]
        relevant=[e for e in records if e["definition_key"]==definition["definition_key"]]
        current=relevant[-1]
        if (current["action"]!="approve" or current["event_id"]!=approval["event_id"] or
            current["owner"]!=OWNER or current["definition_sha256"]!=definition["definition_sha256"]):
            raise ApprovalError("Approval is revoked, stale or mismatched")
    except (OSError,KeyError,IndexError,ValueError) as error:
        if isinstance(error,ApprovalError): raise
        raise IntegrityError("Approval authority unavailable") from error
    for dependency in definition["dependencies"]:
        child,number=dependency.rsplit(":",1)
        if dependency==definition["definition_key"]: raise IntegrityError("Cyclic metric dependency")
        resolve(catalog,child,int(number))
    return deepcopy(definition)


def approve(catalog,metric_id,version,owner,expected_digest,confirmed=False):
    if confirmed is not True: raise ApprovalError("Explicit confirmation required")
    result=deepcopy(catalog); definition=_find(result,metric_id,version)
    if definition["state"]=="revoked": raise ApprovalError("Revoked version requires a new version")
    if digest(_check(definition))!=expected_digest or definition["definition_sha256"]!=expected_digest:
        raise IntegrityError("Approval digest mismatch")
    for dependency in definition["dependencies"]:
        child,number=dependency.rsplit(":",1); resolve(result,child,int(number))
    event=_event(result,definition,"approve",owner)
    definition["state"]="approved"
    definition["approval"]={"event_id":event["event_id"],"owner":owner,"approved_at":event["at"],"definition_sha256":expected_digest}
    return _publish(result)


def revoke(catalog,metric_id,version,owner,reason):
    if not isinstance(reason,str) or not reason.strip(): raise ValueError("Revocation reason required")
    result=deepcopy(catalog); definition=_find(result,metric_id,version)
    _event(result,definition,"revoke",owner); definition["state"]="revoked"
    return _publish(result)


def default_definitions():
    descriptions={
      "eligible_invitations":("invitations","Count eligible invitations in the UTC invitation cohort."),
      "completed_responses":("responses","Count eligible invitations with completed response before exclusive period end."),
      "completion_rate":("percent","100 * completed_responses / eligible_invitations; empty denominator is no_data."),
      "satisfaction_valid_responses":("responses","Count completed eligible responses with a valid nonmissing satisfaction score."),
      "satisfaction_mean":("points","Sum valid satisfaction scores / valid-score count; empty denominator is no_data."),
      "period_change":("base_metric_unit","Current period minus explicit baseline using unrounded base operands; descriptive only."),
      "segment_change":("base_metric_unit","Current segment minus explicit baseline segment using unrounded operands; descriptive only.")}
    return [{"metric_id":name,"version":1,"display_name":name.replace("_"," "),"meaning":meaning,
             "population":"Eligible invitations sent in the selected UTC period and survey/region scope",
             "grain":"One invitation; at most one response and one satisfaction answer",
             "formula":meaning,"allowed_filters":["survey","period","region"],"allowed_dimensions":["survey_id","region"],
             "joins":["invitations to unique response","response to one survey satisfaction item"],
             "time_semantics":"UTC [start,end) invitation cohort; completed_at < end",
             "exclusions":["ineligible invitations","partial responses","completions at/after end","missing scores for satisfaction"],
             "unit":unit,"missing_data_rule":"Count zero is valid; missing ratio/mean/difference is null with no_data",
             "rounding":ROUNDING,"compiler_primitive":name,"compiler_version":1,
             "dependencies":[m+":1" for m in METRICS] if name in ("period_change","segment_change") else [],
             "synthetic":True,"state":"draft"} for name,(unit,meaning) in descriptions.items()]


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description="Local data-owner catalog control (no HTTP approval route)")
    parser.add_argument("command",choices=("build","show","approve","revoke")); parser.add_argument("directory")
    parser.add_argument("--metric"); parser.add_argument("--version",type=int,default=1)
    parser.add_argument("--owner",default=OWNER); parser.add_argument("--digest"); parser.add_argument("--reason")
    args=parser.parse_args()
    cat=build(default_definitions(),args.directory) if args.command=="build" else load_catalog(args.directory)
    if args.command in ("approve","revoke"):
        selected=_find(cat,args.metric,args.version)
        print(json.dumps(selected,indent=2))
        if args.command=="approve":
            confirm=input("Type APPROVE to approve exactly this version and digest: ")=="APPROVE"
            cat=approve(cat,args.metric,args.version,args.owner,args.digest,confirm)
        else:
            cat=revoke(cat,args.metric,args.version,args.owner,args.reason)
    print(json.dumps(_payload(cat),indent=2))
