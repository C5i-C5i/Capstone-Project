"""Finite approved SQL shapes, prepare-time authorization and read-only execution."""

import hashlib
import sqlite3
import time

from .core import METRICS, REGIONS, canonical, digest, utc
from .knowledge import resolve, ApprovalError, IntegrityError

COUNT = "SELECT COUNT(i.invitation_id) AS eligible_count FROM invitations i WHERE i.eligible = 1 AND i.invited_at >= :start AND i.invited_at < :end"
AGGREGATES = (
 "COUNT(i.invitation_id) AS eligible_count, "
 "COALESCE(SUM(CASE WHEN r.status='completed' AND r.completed_at < :end THEN 1 ELSE 0 END),0) AS completed_count, "
 "COALESCE(SUM(CASE WHEN r.status='completed' AND r.completed_at < :end AND a.score IS NOT NULL THEN 1 ELSE 0 END),0) AS valid_score_count, "
 "COALESCE(SUM(CASE WHEN r.status='completed' AND r.completed_at < :end AND a.score IS NOT NULL THEN a.score ELSE 0 END),0) AS score_sum"
)
FROM = (
 " FROM invitations i LEFT JOIN responses r ON r.invitation_id=i.invitation_id "
 "LEFT JOIN questions q ON q.survey_id=i.survey_id AND q.item_key='satisfaction' "
 "LEFT JOIN answers a ON a.response_id=r.response_id AND a.question_id=q.question_id "
 "WHERE i.eligible=1 AND i.invited_at >= :start AND i.invited_at < :end"
)
GROUP_FIELDS = {"region":"i.region_code", "survey_id":"i.survey_id"}
READS = {"invitations":{"invitation_id","survey_id","region_code","invited_at","eligible"},
         "responses":{"invitation_id","response_id","status","completed_at"},
         "questions":{"survey_id","question_id","item_key"},
         "answers":{"response_id","question_id","score"}}


def check_scope(scope):
    if not isinstance(scope,dict) or set(scope)-{"survey","period","region"} or not {"survey","period"}<=scope.keys():
        raise ValueError("Invalid scope")
    survey=scope["survey"]
    if survey!="all" and (type(survey) is not int or not 1<=survey<=9007199254740991): raise ValueError("Invalid survey")
    if "region" in scope and scope["region"] not in REGIONS: raise ValueError("Invalid region")
    period=scope["period"]
    if not isinstance(period,dict) or set(period)!={"start","end"} or utc(period["start"])>=utc(period["end"]):
        raise ValueError("Invalid UTC period")


def compile_query(plan, registry):
    if plan.get("metric_id") not in METRICS: raise ValueError("Unsupported metric")
    definition=resolve(registry,plan["metric_id"],plan.get("version",1))
    if plan.get("definition_digest",definition["definition_sha256"])!=definition["definition_sha256"]:
        raise IntegrityError("Plan approval digest mismatch")
    scope=plan["scope"]; check_scope(scope)
    groups=plan.get("group_by",[])
    if not isinstance(groups,list) or len(groups)>2 or len(set(groups))!=len(groups) or any(g not in GROUP_FIELDS for g in groups):
        raise ValueError("Invalid grouping")
    parameters={**scope["period"]}
    if plan["metric_id"]=="eligible_invitations":
        sql=COUNT
        if groups:
            sql=sql.replace("SELECT ","SELECT "+", ".join(GROUP_FIELDS[g]+" AS "+g for g in groups)+", ",1)
    else:
        prefix=", ".join(GROUP_FIELDS[g]+" AS "+g for g in groups)
        sql="SELECT "+(prefix+", " if prefix else "")+AGGREGATES+FROM
    if scope["survey"]!="all":
        sql+=" AND i.survey_id = :survey_id"; parameters["survey_id"]=scope["survey"]
    if "region" in scope:
        sql+=" AND i.region_code = :region"; parameters["region"]=scope["region"]
    if groups:
        # A fixed domain anchor preserves known segments with zero scoped observations.
        # The subquery is code-owned and exactly reconstructed, never arbitrary SQL.
        fields=["region_code" if g=="region" else "survey_id" for g in groups]
        projection=", ".join("g."+column+" AS "+group for group,column in zip(groups,fields))
        joins=" AND ".join("i."+column+"=g."+column for column in fields)
        joins+=" AND i.eligible=1 AND i.invited_at >= :start AND i.invited_at < :end"
        if scope["survey"]!="all": joins+=" AND i.survey_id = :survey_id"
        if "region" in scope: joins+=" AND i.region_code = :region"
        source=" FROM (SELECT DISTINCT "+", ".join(fields)+" FROM invitations) g LEFT JOIN invitations i ON "+joins
        if plan["metric_id"]=="eligible_invitations":
            aggregate="COUNT(i.invitation_id) AS eligible_count"
        else:
            aggregate=AGGREGATES
            source+=FROM.split(" FROM invitations i",1)[1].split(" WHERE ",1)[0]
        sql="SELECT "+projection+", "+aggregate+source
        filters=[]
        if "survey_id" in groups and scope["survey"]!="all": filters.append("g.survey_id = :survey_id")
        if "region" in groups and "region" in scope: filters.append("g.region_code = :region")
        if filters: sql+=" WHERE "+" AND ".join(filters)
        sql+=" GROUP BY "+", ".join("g."+column for column in fields)
    return sql,parameters


def authorizer(action,arg1,arg2,database,source):
    if action==sqlite3.SQLITE_SELECT: return sqlite3.SQLITE_OK
    if action==sqlite3.SQLITE_READ and database=="main" and arg1 in READS and (arg2 in READS[arg1] or arg2==""):
        return sqlite3.SQLITE_OK
    if action==sqlite3.SQLITE_FUNCTION and (arg2 or arg1 or "").lower() in {"count","sum","coalesce"}:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def restrict(connection):
    # Trusted connection initialization only; never substitute a request statement here.
    connection.set_authorizer(None)
    try:
        connection.execute("PRAGMA query_only=ON")
        try: connection.enable_load_extension(False)
        except (AttributeError,sqlite3.NotSupportedError): pass
    finally:
        connection.set_authorizer(authorizer)


def validate(connection,sql,parameters,plan,registry):
    try:
        expected,bound=compile_query(plan,registry)
        if type(sql) is not str or sql!=expected: return {"allowed":False,"reason":"unapproved_query"}
        if type(parameters) is not dict or canonical(parameters)!=canonical(bound):
            return {"allowed":False,"reason":"invalid_bindings"}
        if any(isinstance(v,bool) for v in parameters.values()): return {"allowed":False,"reason":"invalid_bindings"}
        restrict(connection)
        connection.execute("EXPLAIN "+sql,parameters).fetchall()
        return {"allowed":True,"reason":"approved","query_sha256":hashlib.sha256(sql.encode()).hexdigest(),
                "parameters_sha256":digest(parameters),"plan_sha256":digest(plan)}
    except ApprovalError: return {"allowed":False,"reason":"unapproved_definition"}
    except (ValueError,KeyError,TypeError,sqlite3.Error): return {"allowed":False,"reason":"invalid_plan_or_query"}


def execute(connection,sql,parameters,plan,registry,limits=None):
    limits=limits or {}; seconds=min(5,limits.get("deadline_seconds",5))
    if seconds<=0: return {"outcome":"operational_error","category":"query_timeout","rows":[]}
    receipt=validate(connection,sql,parameters,plan,registry)
    if not receipt["allowed"]: return {"outcome":"refusal","reason":receipt["reason"],"rows":[]}
    deadline=time.monotonic()+seconds; maximum=min(1000,limits.get("max_rows",1000))
    connection.set_progress_handler(lambda: int(time.monotonic()>=deadline),1000)
    try:
        # Bind approval to execution, not just to the earlier EXPLAIN result.
        resolve(registry,plan["metric_id"],plan.get("version",1))
        cursor=connection.execute(sql,parameters)
        rows=cursor.fetchmany(maximum+1)
        if len(rows)>maximum or time.monotonic()>=deadline:
            return {"outcome":"operational_error","category":"query_timeout","rows":[]}
        columns=[d[0] for d in cursor.description]
        return {"outcome":"answer","rows":[dict(zip(columns,row)) for row in rows],"validation":receipt}
    except ApprovalError: return {"outcome":"refusal","reason":"unapproved_definition","rows":[]}
    except sqlite3.OperationalError as error:
        return {"outcome":"operational_error","category":"query_timeout" if "interrupt" in str(error).lower() else "integrity_error","rows":[]}
    finally:
        connection.set_progress_handler(None,0)
