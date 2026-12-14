"""Model selects intent; approved code calculates and audits every numerical answer."""

import time
import uuid

from . import audit
from .compiler import compute,UnsupportedData
from .core import LABEL,canonical
from .knowledge import ApprovalError,IntegrityError
from .model import GPTModel,ModelFailure
from .validation import named


def envelope(**fields):
    return {"request_id":"request-"+uuid.uuid4().hex,"synthetic":True,"synthetic_label":LABEL,**fields}


def answer(question,model,connection,registry,context=None):
    started=time.monotonic(); deadline=started+30
    result=envelope(); record={"request_id":result["request_id"]}
    def finish(**fields):
        response={**result,**fields}
        try:
            named(response,"ChatOutcome")
            if len(canonical(response))>1048576: raise ValueError("Payload limit")
            audit.write_record(registry["audit_dir"],{**record,"outcome":response["outcome"],"category":response.get("category",response.get("reason","completed")),"total_ms":(time.monotonic()-started)*1000})
        except (OSError,KeyError):
            return {**result,"outcome":"operational_error","category":"audit_unavailable","message":"Audit storage is unavailable.","retryable":True}
        return response
    def error(category):
        return finish(outcome="operational_error",category=category,message="The request could not be completed safely.",retryable=category not in ("model_output_invalid","integrity_error"))
    try:
        if not isinstance(question,str) or not question.strip() or len(question)>2000: raise ValueError("Invalid question")
        catalog=[{k:d[k] for k in ("metric_id","display_name","meaning","allowed_filters","allowed_dimensions","time_semantics")}
                 for d in registry["definitions"] if d["state"]=="approved"]
        input_question=question+("\nExplicit request context: "+canonical(context).decode() if context else "")
        selected=(model or GPTModel(deadline)).propose(input_question,catalog)
    except ModelFailure as failure: return error(failure.category)
    except TimeoutError: return error("model_unavailable")
    except Exception: return error("model_unavailable")
    try:
        named(selected,"ModelProposal")
    except ValueError: return error("model_output_invalid")
    if time.monotonic()>=deadline: return error("request_timeout")
    if selected["action"]=="refuse":
        return finish(outcome="refusal",reason=selected["reason"],message="This request is outside the available approved data and metric scope.")
    if selected["action"]=="clarify":
        return finish(outcome="clarification",missing_fields=selected["missing_fields"],message="Please specify: "+", ".join(selected["missing_fields"])+".")
    try:
        record["metric_id"]=selected["metric_id"]
        bundle=compute(connection,selected["metric_id"],selected["parameters"],registry,deadline=deadline)
        record.update(snapshot_id=bundle["snapshot"]["snapshot_id"],catalog_sha256=bundle["catalog_sha256"],row_count=len(bundle["figures"]))
        return finish(outcome="answer",bundle=bundle,refused_parts=[])
    except ApprovalError:
        return finish(outcome="refusal",reason="unapproved_definition",message="The requested metric version has not been approved by the data owner.")
    except UnsupportedData as failure:
        reason=failure.reason if failure.reason in ("unsupported_metric","unsupported_data","unsupported_dimension","unsupported_scope") else "unsupported_scope"
        return finish(outcome="refusal",reason=reason,message="The approved data cannot answer this scope.")
    except IntegrityError: return error("integrity_error")
    except TimeoutError: return error("request_timeout")
    except Exception: return error("internal_error")
