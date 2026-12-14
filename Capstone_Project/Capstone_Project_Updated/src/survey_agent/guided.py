"""Explicit metric controls for rehearsals; no interpretation or model stub is used."""
from . import audit
from .compiler import compute,UnsupportedData
from .core import month_shift,stamp,utc
from .dashboard import selection
from .knowledge import ApprovalError,IntegrityError,resolve
from .qa import envelope
from .validation import named

QUESTIONS={'completion':'What is the completion rate for the selected survey and month?',
           'satisfaction':'Show satisfaction mean by region for the selected period.',
           'comparison':'Compare completion rate with the previous calendar month.',
           'refusal':'What caused the satisfaction score to change?'}


def answer(case,filters,connection,registry):
    if case not in QUESTIONS: raise ValueError('Unknown guided example')
    if set(filters)-{'survey','month','region'}: raise ValueError('Unknown guided filter')
    def finish(**fields):
        response=envelope(**fields); named(response,'ChatOutcome')
        try:
            audit.write_record(registry['audit_dir'],{'request_id':response['request_id'],'outcome':response['outcome'],'category':'guided_example'})
        except (OSError,KeyError):
            return envelope(outcome='operational_error',category='audit_unavailable',message='Audit storage is unavailable.',retryable=True)
        return response
    if case=='refusal':
        return finish(outcome='refusal',reason='causal_claim',message='This dataset can show observed changes, but cannot prove what caused them.')
    scope=selection(connection,filters)['scope']
    parameters={'view':'scalar','scope':scope}; metric='completion_rate'
    if case=='satisfaction':
        metric='satisfaction_mean'; parameters.update(view='grouped',group_by=['region'])
    elif case=='comparison':
        current=utc(scope['period']['start'])
        parameters.update(view='period_change',baseline_period={'start':stamp(month_shift(current,-1)),'end':stamp(current)})
    try:
        bundle=compute(connection,metric,parameters,registry)
        for definition in bundle['definitions']: resolve(registry,definition['metric_id'],definition['version'])
        return finish(outcome='answer',bundle=bundle,refused_parts=[])
    except ApprovalError:
        return finish(outcome='refusal',reason='unapproved_definition',message='This metric needs current data-owner approval.')
    except UnsupportedData:
        return finish(outcome='refusal',reason='unsupported_scope',message='The snapshot does not fully cover this comparison. Select a later month within coverage.')
    except IntegrityError:
        return finish(outcome='operational_error',category='integrity_error',message='The data or definition could not be verified.',retryable=False)
    except TimeoutError:
        return finish(outcome='operational_error',category='query_timeout',message='The calculation exceeded its time limit.',retryable=True)
