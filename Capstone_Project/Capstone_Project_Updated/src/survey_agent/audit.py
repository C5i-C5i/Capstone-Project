"""Allowlisted operational audit with bounded, manifest-owned local retention."""

from datetime import datetime,timezone
import os
from pathlib import Path
import re
import time
import uuid

from .core import METRICS,canonical,stamp
from .knowledge import _atomic
from .validation import parse_json

FIELDS={"request_id","job_id","attempt_id","release_id","metric_id","version","definition_sha256","snapshot_id",
        "catalog_sha256","outcome","category","approval","validation","total_ms","model_ms","query_ms","row_count"}


def write_record(directory,record):
    root=Path(directory).resolve(); root.mkdir(parents=True,exist_ok=True)
    lock=root/"audit.lock"
    fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL)
    try:
        os.close(fd)
        now=datetime.now(timezone.utc); safe={"timestamp":stamp(now)}
        for key,value in record.items():
            if key not in FIELDS: continue
            if key in ("total_ms","model_ms","query_ms","row_count","version"):
                if type(value) in (int,float) and 0<=value<=1e15: safe[key]=value
            elif isinstance(value,str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,100}",value):
                if key=="metric_id" and value not in (*METRICS,"period_change","segment_change"): continue
                safe[key]=value
        manifest_path=root/"manifest.json"
        files=parse_json(manifest_path.read_text()).get("files",[]) if manifest_path.exists() else []
        active=f'audit-{now.strftime("%Y%m%d")}-{os.getpid()}.jsonl'
        target=root/active
        if target.is_symlink() or target.resolve().parent!=root: raise OSError("Unsafe audit target")
        if target.exists() and active not in files: raise OSError("Unowned audit target")
        if target.exists() and target.stat().st_size>=5*1024*1024:
            rotated=f'audit-{now.strftime("%Y%m%d")}-{uuid.uuid4().hex}.jsonl'
            target.rename(root/rotated); files.remove(active); files.append(rotated)
        with target.open("ab") as output:
            output.write(canonical(safe)+b"\n"); output.flush(); os.fsync(output.fileno())
        if active not in files: files.append(active)
        owned=[]
        for name in files:
            if not re.fullmatch(r"audit-[0-9]{8}-[a-zA-Z0-9]+\.jsonl",name): raise OSError("Invalid audit manifest")
            file=root/name
            if file.is_symlink() or file.resolve().parent!=root: raise OSError("Unsafe retention path")
            if file.exists(): owned.append(file)
        owned.sort(key=lambda p:p.stat().st_mtime,reverse=True)
        keep=[]
        for index,file in enumerate(owned):
            if file.name!=active and (index>=11 or time.time()-file.stat().st_mtime>7*86400):
                file.unlink()
            else: keep.append(file.name)
        _atomic(manifest_path,{"files":keep})
        return {"written":True}
    finally:
        lock.unlink(missing_ok=True)
