"""Dashboard plans reuse the approved compiler; there is no alternate analytical SQL."""
from copy import deepcopy
import re
import time
from .compiler import compute,inspect_snapshot
from .core import METRICS,month_shift,stamp,utc
from .knowledge import resolve
from .reports import merge_bundles


def selection(connection,filters):
    if set(filters)-{'survey','month','region'}: raise ValueError('Unknown dashboard filter')
    snapshot,surveys,regions=inspect_snapshot(connection)
    first=utc(snapshot['coverage']['start'])
    if first.day!=1 or any((first.hour,first.minute,first.second)): first=month_shift(first,1).replace(hour=0,minute=0,second=0)
    last=utc(snapshot['coverage']['end']).replace(day=1,hour=0,minute=0,second=0)
    months=[]; cursor=first
    while cursor<last:
        months.append(stamp(cursor)[:7]); cursor=month_shift(cursor,1)
    if not months: raise ValueError('No fully covered calendar month')
    month=filters.get('month',months[-1]); survey=filters.get('survey','all'); region=filters.get('region','all')
    if month not in months or survey not in ['all']+[str(s) for s in surveys] or region not in ['all']+regions:
        raise ValueError('Unsupported dashboard scope')
    scope={'survey':'all' if survey=='all' else int(survey),
           'period':{'start':month+'-01T00:00:00Z','end':stamp(month_shift(utc(month+'-01T00:00:00Z'),1))}}
    if region!='all': scope['region']=region
    return {'scope':scope,'snapshot':snapshot,'surveys':surveys,'regions':regions,'months':months,
            'filters':{'survey':survey,'month':month,'region':region}}


def build(connection,registry,filters):
    started=time.monotonic(); selected=selection(connection,filters); scope=selected['scope']
    # Resolve the whole requested dashboard before any analytical output is rendered.
    for metric in METRICS:
        chosen=registry['metric_versions'].get(metric)
        if chosen is None: raise ValueError('Dashboard definition unavailable')
        resolve(registry,metric,chosen['version'])
    plans=[]; bundles=[]
    def run(metric,params):
        plan={'metric_id':metric,'parameters':deepcopy(params)}; plans.append(plan)
        bundle=compute(connection,metric,params,registry,deadline=started+30); bundles.append(bundle)
        return bundle['figures']
    kpis={metric:run(metric,{'view':'scalar','scope':scope})[0] for metric in METRICS}
    trend_scope=deepcopy(scope)
    trend_scope['period']['start']=max(selected['months'][0]+'-01T00:00:00Z',stamp(month_shift(utc(scope['period']['start']),-5)))
    trend=run('completion_rate',{'view':'monthly_trend','scope':trend_scope})
    regional={metric:run(metric,{'view':'grouped','scope':scope,'group_by':['region']})
              for metric in ('eligible_invitations','completed_responses','completion_rate','satisfaction_mean','satisfaction_valid_responses')}
    bundle=merge_bundles(bundles)
    # A revocation during calculation suppresses the entire dashboard.
    for definition in bundle['definitions']: resolve(registry,definition['metric_id'],definition['version'])
    return {**selected,'kpis':kpis,'trend':trend,'regional':regional,'bundle':bundle,'plans':plans}
