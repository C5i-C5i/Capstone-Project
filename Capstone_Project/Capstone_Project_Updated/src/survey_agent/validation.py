"""Runtime checks for this application's fixed contract vocabulary, not a schema service."""

from functools import lru_cache
import json
import math
from pathlib import Path
import re
from .core import utc


def parse_json(raw):
    def pairs(items):
        value={}
        for key,item in items:
            if key in value: raise ValueError("Duplicate JSON property")
            value[key]=item
        return value
    def nonfinite(value): raise ValueError("Nonfinite JSON value")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=nonfinite)


@lru_cache(maxsize=1)
def definitions():
    return parse_json((Path(__file__).resolve().parents[2]/"contracts/schema.json").read_text(encoding="utf-8"))["$defs"]


def check(value,schema):
    def fail(): raise ValueError("Contract validation failed")
    if "$ref" in schema:
        reference=schema["$ref"]
        if not reference.startswith("#/$defs/"): fail()
        check(value,definitions()[reference.split("/")[-1]])
    if "oneOf" in schema:
        count=0
        for branch in schema["oneOf"]:
            try: check(value,branch); count+=1
            except ValueError: pass
        if count!=1: fail()
    if "type" in schema:
        numeric=type(value) in (int,float) and math.isfinite(value)
        kinds={"object":isinstance(value,dict),"array":isinstance(value,list),"string":isinstance(value,str),
               "integer":numeric and (type(value) is int or value.is_integer()),"number":numeric,
               "boolean":type(value) is bool,"null":value is None}
        if not kinds.get(schema["type"],False): fail()
    def same(a,b):
        return type(a) is type(b) and a==b if isinstance(a,bool) or isinstance(b,bool) else a==b
    if "const" in schema and not same(value,schema["const"]): fail()
    if "enum" in schema and not any(same(value,v) for v in schema["enum"]): fail()
    if isinstance(value,dict):
        if not set(schema.get("required",[]))<=value.keys(): fail()
        if schema.get("additionalProperties") is False and value.keys()-schema.get("properties",{}).keys(): fail()
        if len(value)<schema.get("minProperties",0): fail()
        for key,child in schema.get("properties",{}).items():
            if key in value: check(value[key],child)
    elif isinstance(value,list):
        if not schema.get("minItems",0)<=len(value)<=schema.get("maxItems",math.inf): fail()
        if schema.get("uniqueItems") and any(item in value[:i] for i,item in enumerate(value)): fail()
        for item in value:
            if "items" in schema: check(item,schema["items"])
    elif isinstance(value,str):
        if not schema.get("minLength",0)<=len(value)<=schema.get("maxLength",math.inf): fail()
        if "pattern" in schema and re.search(schema["pattern"],value) is None: fail()
        if schema.get("format")=="date-time": utc(value)
    elif type(value) in (int,float):
        if not math.isfinite(value) or not schema.get("minimum",-math.inf)<=value<=schema.get("maximum",math.inf): fail()


def named(value,name):
    check(value,definitions()[name])
    return value
