"""Approved metric plans -> guarded SQL -> exact, fully attributed result bundles."""

from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
import hashlib
from pathlib import Path
import sqlite3
import time

from .core import METRICS, REGIONS, canonical, digest, month_shift, stamp, utc
from .generator import logical_digest
from .knowledge import resolve, IntegrityError
from . import sql_guard

UNITS=dict(zip(METRICS,("invitations","responses","percent","responses","points")))


class UnsupportedData(ValueError):
    def __init__(self,reason="unsupported_scope"):
        super().__init__(reason); self.reason=reason


def inspect_snapshot(connection):
    """Fixed startup operations only; analytical authorization is restored on exit."""
    connection.set_authorizer(None)
    try:
        cursor=connection.execute("SELECT * FROM dataset_metadata")
        rows=cursor.fetchall()
        if len(rows)!=1: raise IntegrityError("Snapshot metadata missing")
        metadata=dict(zip((d[0] for d in cursor.description),rows[0]))
        if metadata["synthetic"]!=1 or metadata["schema_version"]!=1: raise IntegrityError("Non-synthetic or unsupported snapshot")
        actual=logical_digest(connection)
        if actual!=metadata["logical_content_sha256"]: raise IntegrityError("Snapshot content changed")
        location=connection.execute("PRAGMA database_list").fetchone()[2]
        file_hash=hashlib.sha256(Path(location).read_bytes()).hexdigest()
        surveys=[r[0] for r in connection.execute("SELECT survey_id FROM surveys ORDER BY survey_id")]
        regions=[r[0] for r in connection.execute("SELECT region_code FROM regions ORDER BY region_code")]
        snapshot={"snapshot_id":"snap-"+actual[:24],"logical_sha256":actual,"file_sha256":file_hash,
                  "schema_version":1,"coverage":{"start":metadata["coverage_start"],"end":metadata["coverage_end"]},
                  "as_of":metadata["snapshot_as_of"],"synthetic":True}
        return snapshot,surveys,regions
    except (sqlite3.Error,KeyError,OSError) as error:
        raise IntegrityError("Snapshot unavailable or invalid") from error
    finally:
        sql_guard.restrict(connection)


def raw_value(metric,operands):
    if metric=="eligible_invitations": return operands["eligible_count"]
    if metric=="completed_responses": return operands["completed_count"]
    if metric=="satisfaction_valid_responses": return operands["valid_score_count"]
    if metric=="completion_rate":
        return Fraction(100*operands["completed_count"],operands["eligible_count"]) if operands["eligible_count"] else None
    if metric=="satisfaction_mean":
        return Fraction(operands["score_sum"],operands["valid_score_count"]) if operands["valid_score_count"] else None
    raise ValueError("Unknown metric")


def numerical(raw,unit):
    if raw is None: return {"status":"no_data","value":None,"unit":unit,"reason":"no_data"}
    if isinstance(raw,Fraction):
        with localcontext() as context:
            context.prec=80
            result=(Decimal(raw.numerator)/Decimal(raw.denominator)).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
            if result==0: result=abs(result)
            rendered=format(result,".2f")
    else: rendered=int(raw)
    return {"status":"ok","value":rendered,"unit":unit}


def compute(connection,metric_id,parameters,registry,deadline=None):
    started=time.monotonic(); deadline=deadline if deadline is not None else started+30
    chosen=registry.get("metric_versions",{}).get(metric_id)
    if chosen is None: raise UnsupportedData("unsupported_metric")
    base=resolve(registry,metric_id,chosen["version"])
    scope=parameters["scope"]; sql_guard.check_scope(scope)
    view=parameters.get("view","scalar")
    if view not in ("scalar","grouped","monthly_trend","period_change","segment_change"): raise UnsupportedData("unsupported_scope")
    groups=parameters.get("group_by",[])
    if len(groups)>2 or len(set(groups))!=len(groups) or any(g not in ("region","survey_id") for g in groups): raise UnsupportedData("unsupported_dimension")
    if view=="grouped" and not groups: raise UnsupportedData("unsupported_dimension")
    definitions={base["definition_key"]:base}
    def include(name,version=None):
        current=registry["metric_versions"].get(name)
        if current is None: raise UnsupportedData("unapproved_definition")
        definition=resolve(registry,name,version or current["version"])
        definitions[definition["definition_key"]]=definition
        for dependency in definition["dependencies"]:
            child,number=dependency.rsplit(":",1); include(child,int(number))
        return definition
    derivation=include(view) if view in ("period_change","segment_change") else None
    snapshot,surveys,regions=inspect_snapshot(connection)
    def scope_check(selected):
        sql_guard.check_scope(selected)
        if selected["survey"]!="all" and selected["survey"] not in surveys: raise UnsupportedData("unsupported_data")
        if "region" in selected and selected["region"] not in regions: raise UnsupportedData("unsupported_data")
        if not snapshot["coverage"]["start"]<=selected["period"]["start"]<selected["period"]["end"]<=snapshot["coverage"]["end"]:
            raise UnsupportedData("unsupported_scope")
    scope_check(scope)
    figures=[]; queries=[]; raw={}
    def query_scope(selected):
        scope_check(selected)
        plan={"metric_id":metric_id,"version":base["version"],"definition_digest":base["definition_sha256"],"scope":deepcopy(selected),"group_by":groups}
        sql,bound=sql_guard.compile_query(plan,registry)
        remaining=deadline-time.monotonic()
        result=sql_guard.execute(connection,sql,bound,plan,registry,limits={"deadline_seconds":min(5,remaining),"max_rows":1000})
        if result["outcome"]!="answer":
            if result["outcome"]=="refusal": raise UnsupportedData(result["reason"])
            raise TimeoutError(result.get("category","query_timeout"))
        qid="query-"+digest({"sql":sql,"parameters":bound,"snapshot":snapshot["snapshot_id"]})[:24]
        operand_rows=[]; selected_figures=[]
        for index,row in enumerate(result["rows"]):
            dimensions={g:row[g] for g in groups}
            operands={k:v for k,v in row.items() if k not in groups}
            operand_rows.append({"row_index":index,"dimensions":dimensions,"operands":operands})
            identity="figure-"+digest({"definition":base["definition_key"],"scope":selected,"dimensions":dimensions})[:24]
            figure={"figure_id":identity,"definition_key":base["definition_key"],"label":base["display_name"],"scope":deepcopy(selected),
                    "dimensions":dimensions,"result":numerical(raw_value(metric_id,operands),UNITS[metric_id]),
                    "source_query_ids":[qid],"operand_figure_ids":[],"derivation":"none"}
            raw[identity]=raw_value(metric_id,operands); figures.append(figure); selected_figures.append(figure)
        receipt=result["validation"]
        queries.append({"query_id":qid,"definition_keys":[base["definition_key"]],"sql":sql,"bound_values":bound,
                        "scope":deepcopy(selected),"snapshot_id":snapshot["snapshot_id"],
                        "validation":{"status":"validated",**{k:receipt[k] for k in ("plan_sha256","query_sha256","parameters_sha256")}},"operand_rows":operand_rows})
        return selected_figures
    if view=="monthly_trend":
        start,end=utc(scope["period"]["start"]),utc(scope["period"]["end"])
        if start.day!=1 or end.day!=1 or any((start.hour,start.minute,start.second,end.hour,end.minute,end.second)):
            raise UnsupportedData("unsupported_scope")
        months=(end.year-start.year)*12+end.month-start.month
        if months>24: raise UnsupportedData("unsupported_scope")
        for n in range(months):
            current=deepcopy(scope); current["period"]={"start":stamp(month_shift(start,n)),"end":stamp(month_shift(start,n+1))}
            query_scope(current)
    elif derivation:
        baseline=deepcopy(scope); current=deepcopy(scope)
        if view=="period_change":
            baseline["period"]=parameters["baseline_period"]; scope_check(baseline)
            a,b=baseline["period"],current["period"]
            if not (a["end"]<=b["start"] or b["end"]<=a["start"]): raise UnsupportedData("unsupported_scope")
        else:
            compare=parameters["comparison"]; field="region" if compare["dimension"]=="region" else "survey"
            if compare["baseline"]==compare["current"]: raise UnsupportedData("unsupported_scope")
            baseline[field],current[field]=compare["baseline"],compare["current"]
        left,right=query_scope(baseline),query_scope(current)
        by_dimension={canonical(f["dimensions"]):f for f in left}
        for target in right:
            source=by_dimension[canonical(target["dimensions"])]
            a,b=raw[source["figure_id"]],raw[target["figure_id"]]
            delta=None if a is None or b is None else b-a
            figures.append({"figure_id":"change-"+digest([source["figure_id"],target["figure_id"],view])[:24],
                            "definition_key":derivation["definition_key"],"label":"Observed change: "+base["display_name"],
                            "scope":deepcopy(current),"dimensions":deepcopy(target["dimensions"]),
                            "result":numerical(delta,"percentage_points" if metric_id=="completion_rate" else UNITS[metric_id]),
                            "source_query_ids":list(dict.fromkeys(source["source_query_ids"]+target["source_query_ids"])),
                            "operand_figure_ids":[source["figure_id"],target["figure_id"]],"derivation":"current_minus_baseline"})
    else:
        query_scope(scope)
    if not figures or sum(len(q["operand_rows"]) for q in queries)>1000: raise UnsupportedData("unsupported_scope")
    for definition in definitions.values(): resolve(registry,definition["metric_id"],definition["version"])
    bundle={"snapshot":snapshot,"catalog_sha256":registry["manifest_sha256"],"definitions":list(definitions.values()),"queries":queries,
            "figures":figures,"views":[{"view_id":"view-"+digest([metric_id,parameters])[:24],"kind":view,"title":base["display_name"],
                                       "figure_ids":[f["figure_id"] for f in figures],"timezone":"UTC",
                                       "interpretation":"descriptive_only" if derivation else "not_applicable"}]}
    if len(canonical(bundle))>1048576 or time.monotonic()>deadline: raise TimeoutError("request_timeout")
    return bundle
