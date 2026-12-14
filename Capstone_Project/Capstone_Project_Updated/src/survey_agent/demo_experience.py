"""Judge-facing presentation and progressive enhancement, without metric arithmetic."""
from datetime import datetime
from html import escape
from .charts import render_bundle,_svg
from .chat_widget import STYLE as WIDGET_STYLE, SCRIPT as WIDGET_SCRIPT

STYLE='''
body{background:#f4f6f9;color:#263447;font-size:14px}.bi-header{background:#182434}.bi-brand{font-size:16px}.bi-heading p,.panel-note,.kpi-label,.kpi-foot,.chart-legend,.table-foot,.filter-info,.filter-info strong,.bi-footer,.agent-state,.model-config p,.model-config summary,.panel-head small,.regional-table th{color:#536174}.bi-main{padding-top:24px}.bi-heading h1{font-size:26px}.prototype{display:inline-block;border:1px solid #a9bfd6;color:#284c70;background:#edf4fb;border-radius:4px;padding:4px 9px;font-size:11px;margin-right:8px}.bi-panel,.kpi,.filter-pane{border-color:#dce3ec;border-radius:7px;box-shadow:0 2px 5px #14243805}.panel-head{padding:16px 18px 10px}.panel-head h2{font-size:15px}.panel-note{font-size:12px}.kpi-label{font-size:12px}.kpi-foot{font-size:11px}.chart-legend{font-size:11px}.chart-content text{fill:#536174}.question-panel{margin-bottom:18px;border-top:3px solid #167b83}.question-panel .panel-head{padding-bottom:3px}.question-panel .panel-head h2{font-size:19px;letter-spacing:-.3px}.question-intro{margin:0;padding:0 18px 10px;color:#536174;font-size:12px}.question-panel .agent-body{padding:0 18px 15px}.question-panel textarea{min-height:65px;font-size:14px;background:#fbfcfe}.question-panel .agent-actions{margin-top:9px}.question-panel .agent-actions button{font-size:13px;padding:9px 17px}.question-panel .example-links{margin:11px 0 5px;align-items:center;gap:7px}.question-panel .example-links a{font-size:11px;padding:6px 9px;background:white;color:#245b83;border-color:#b9ccdf}.guided-links{display:flex;flex-wrap:wrap;gap:10px;font-size:12px;border-top:1px solid #e5ebf1;margin-top:12px;padding-top:12px}.guided-links strong{font-weight:500;color:#536174}.agent-state{font-size:11px}.request-status{font-size:12px;color:#245b83;padding-top:10px}.request-status[hidden]{display:none}.request-status::before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;background:#167b83;margin-right:7px;animation:pending 1s ease-in-out infinite}.skip-link{position:fixed;top:-80px;left:15px;background:white;color:#18334f;padding:12px;z-index:20}.skip-link:focus{top:8px}.answer-intro{display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:14px}.answer-intro h1{margin:0;font-size:25px}.answer-kind{font-size:12px;padding:6px 10px;background:#e7f4ef;color:#1f6550;border:1px solid #a8cfbe;border-radius:4px}.answer-overview{display:grid;grid-template-columns:minmax(180px,.8fr) minmax(0,1.5fr);gap:22px;margin:18px 0}.answer-metric{border:1px solid #c6d9df;background:#f1f8f8;border-radius:6px;padding:20px}.answer-metric h2{font-size:14px;margin-bottom:12px;color:#35556b}.answer-value{font-size:37px;letter-spacing:-1px;font-weight:650;line-height:1.2;overflow-wrap:anywhere}.answer-unit{font-size:13px;letter-spacing:0;font-weight:400;display:block;margin-top:7px;color:#35556b}.meaning{padding:12px 0}.meaning h2{font-size:15px;margin-bottom:9px}.meaning p{color:#40526a;font-size:14px;line-height:1.6}.scope-list{display:grid;grid-template-columns:90px 1fr;gap:9px 15px;font-size:12px;margin:15px 0}.scope-list dt{color:#536174}.scope-list dd{margin:0;color:#263447}.answer-actions{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin:18px 0}.answer-actions button{font-size:12px;background:white;color:#245b83;border-color:#b9ccdf}.answer-advanced{border:1px solid #dce3ec;border-radius:5px;padding:14px;background:white}.answer-advanced>summary{font-size:13px;color:#245b83;font-weight:600}.answer-advanced h1{font-size:18px}.answer-advanced h2{font-size:14px}.answer-state h2{font-size:16px;margin:0 0 9px}.state-help{color:#40526a;font-size:13px;margin:12px 0}.mode-note{padding:10px 13px;background:#edf4fb;color:#284c70;border-left:3px solid #7aa4cb;font-size:12px}.reuse-form{margin-top:22px;padding-top:18px;border-top:1px solid #dce3ec}.reuse-form label{font-size:13px}.reuse-form textarea{font:14px/1.5 "Segoe UI",Arial,sans-serif;min-height:70px}.answer-chart h1{display:none}.answer-chart .synthetic{display:none}.answer-chart{overflow-x:auto}.filter-body select{font-size:12px}.filter-body label{font-size:12px}.bi-rail a:focus-visible,a:focus-visible,summary:focus-visible,button:focus-visible,textarea:focus-visible,select:focus-visible{outline:3px solid #1876bd;outline-offset:3px}button:disabled{cursor:wait;opacity:.65}
.empty-note,.kpi-unit,.kpi-source,.reset-link,.bi-tabs a,.metric-entry p,.report-row small{color:#536174}
@keyframes pending{50%{opacity:.35}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.request-status::before{animation:none}}@media(max-width:650px){.answer-overview{grid-template-columns:1fr;gap:10px}.answer-intro{align-items:flex-start;flex-direction:column}.answer-value{font-size:32px}.scope-list{grid-template-columns:80px 1fr}.question-panel .panel-head h2{font-size:17px}.question-panel .agent-actions{align-items:flex-start}.synthetic-tag{white-space:normal}}@media print{.bi-header,.bi-rail,.bi-ribbon,.back-link,.answer-actions,.reuse-form,.filter-pane,.request-status,.skip-link{display:none!important}.bi-layout,.answer-overview{display:block}.bi-main{padding:0}.answer-area{border:0}.answer-advanced{border:0}body{background:white;color:black}.answer-chart svg{max-height:260px}pre{font-size:10px}details{break-inside:avoid}}
'''

STYLE+='''
:root{--font-ui:"Segoe UI";--accent:#4f46e5;--ink:#172340;--muted:#52617b;--surface:#fff;--line:#dbe3f1;--radius:18px}
html,body,body *,svg text,input,textarea,button,select,pre,code{font-family:var(--font-ui)!important}
body{background:#f3f5fc;color:var(--ink);font-size:14px;-webkit-font-smoothing:antialiased}
a{color:#4338ca;text-decoration:none}a:hover{text-decoration:underline}
.bi-header{height:68px;padding:0 30px;background:#121c36;border-bottom:1px solid #33405f}.bi-brand{font-size:19px;letter-spacing:-.4px}.bi-mark i{background:#a5b4fc}.user-dot{background:#303a61;border-color:#657298;padding:9px}.header-meta{font-size:12px}
.bi-layout{grid-template-columns:76px minmax(0,1fr);min-height:calc(100vh - 68px)}.bi-rail{background:#fff;border-color:var(--line);padding-top:22px;gap:18px}.bi-rail a{width:50px;height:48px;border:0;border-radius:14px;transition:background .18s}.bi-rail a.selected{background:#e9eaff;color:#4338ca}.bi-rail a:hover{background:#eef1fa}.bi-ribbon{padding:0 32px;min-height:58px;background:#ffffffed;border-color:var(--line)}.bi-tabs a{font-size:13px;padding:18px 0}.bi-tabs a.active{color:#4338ca;border-color:var(--accent)}
.bi-main{padding:32px;max-width:1720px}.bi-heading{margin-bottom:24px}.bi-heading h1{font-size:30px;font-weight:700;letter-spacing:-1px}.bi-heading p{font-size:13px;margin-top:8px}.prototype,.synthetic-tag{border-radius:20px;padding:7px 11px}.bi-body{grid-template-columns:minmax(0,1fr) 240px;gap:24px}
.bi-panel,.kpi,.filter-pane,.answer-area,.bi-details,.source-details{border:1px solid var(--line);border-radius:var(--radius);box-shadow:0 6px 24px #23346407;overflow:hidden}.panel-head{padding:21px 22px 12px}.panel-head h2{font-size:16px}.question-panel{border:1px solid #bdc7f2;background:linear-gradient(115deg,#fff 40%,#eff0ff);box-shadow:0 12px 40px #4f46e50c;margin-bottom:24px}.question-panel .panel-head{padding:24px 24px 8px}.question-panel .panel-head h2{font-size:27px;font-weight:700;letter-spacing:-.8px}.question-intro{padding:0 24px 16px;font-size:14px;line-height:1.6}.question-panel .agent-body{padding:0 24px 22px}.question-panel textarea,.reuse-form textarea{background:white;border:1px solid #bbc7de;border-radius:13px;padding:16px;font-size:15px;min-height:100px;box-shadow:0 3px 12px #17234004}.question-panel textarea:focus,.reuse-form textarea:focus{border-color:var(--accent)}
button{background:var(--accent);border:1px solid var(--accent);color:white;border-radius:10px;padding:11px 18px;transition:background .16s,box-shadow .16s}button:hover{background:#3730a3;box-shadow:0 4px 14px #4f46e524}button:disabled{cursor:not-allowed;background:#edf0f6;color:#63718b;border-color:#d7deeb;opacity:1;box-shadow:none}.question-panel .agent-actions button{font-size:14px;padding:11px 23px}.question-panel .example-links{gap:8px;margin-top:16px}.question-panel .example-links a{border-radius:20px;background:#fff;padding:8px 12px;color:#4338ca;border-color:#cbd1ee;font-size:12px}.guided-links{font-size:12px;padding-top:15px;margin-top:15px;gap:13px}
.kpi-grid{gap:14px;margin-bottom:22px}.kpi{padding:19px 17px;min-height:147px;border-top:1px solid var(--line)}.kpi:nth-child(3),.kpi:nth-child(5){border-top-color:var(--line)}.kpi-label{font-size:12px;line-height:1.5}.kpi-value{color:var(--ink);font-size:34px;font-weight:700;margin-top:6px}.kpi-foot{margin-top:12px}.chart-grid,.lower-grid,.support-grid{gap:22px;margin-bottom:22px}.chart-content{padding:8px 15px 12px}.chart-content svg{height:250px}.regional-table th{background:#f7f8fd}.regional-table th,.regional-table td{padding:14px 17px;font-size:12px}.regional-table tbody tr:hover{background:#f1f3ff}.filter-title{padding:20px;font-size:14px}.filter-body,.filter-info,.model-config{padding:17px 20px}.filter-body select{border-radius:9px;padding:10px;background:#f9faff}.filter-info{font-size:11px}.filter-info .snapshot{font-size:10px}.filter-body button{padding:11px}
.answer-area{padding:30px;margin-bottom:24px}.answer-intro h1{font-size:30px}.answer-kind{background:#e8f7f0;color:#186044;border-radius:20px;padding:8px 12px}.answer-metric{background:#f0f2ff;border-color:#cbd1ee;border-radius:15px;padding:25px}.answer-value{font-size:48px;color:#3730a3}.answer-state{background:#fff8e8;border-radius:12px}.answer-advanced{border-radius:13px;padding:18px}.answer-visual{background:white;border:1px solid var(--line);border-radius:15px;padding:18px;margin:18px 0;overflow:auto}.answer-visual svg{max-width:100%}.answer-series{width:100%;border-collapse:collapse;font-size:13px}.answer-series th,.answer-series td{padding:13px;text-align:left;border-bottom:1px solid var(--line)}.answer-series caption{text-align:left;padding:14px 0;font-weight:600}pre{background:#eef1f8;color:#253452;border-radius:10px;padding:16px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}
.enterprise-capabilities{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0 0}.enterprise-capabilities button{font-size:12px;padding:7px 11px}.enterprise-capabilities small{color:var(--muted);font-size:11px}.request-status{background:#e9edff;border-radius:10px;padding:12px;color:#3730a3}.request-status::before{background:var(--accent)}.bi-footer{font-size:11px;padding:12px 0}.bi-panel,.answer-area{animation:surface-in .24s ease-out}@keyframes surface-in{from{opacity:.4;transform:translateY(5px)}to{opacity:1;transform:none}}
@media(max-width:1150px){.bi-body{grid-template-columns:minmax(0,1fr) 200px}.bi-main{padding:22px}.kpi-value{font-size:27px}.kpi{padding:15px 12px}}
@media(max-width:850px){.bi-body{display:flex}.bi-main{padding:18px}.filter-body{padding:12px}.bi-layout{grid-template-columns:58px minmax(0,1fr)}.bi-rail a{width:44px}.bi-ribbon{padding:0 18px}.bi-header{padding:0 18px}.question-panel .panel-head h2{font-size:23px}}
@media(max-width:580px){.bi-layout{grid-template-columns:1fr}.bi-rail{display:none}.bi-main{padding:15px}.bi-heading h1{font-size:25px}.bi-brand{font-size:15px}.question-panel .panel-head{padding:20px 18px 8px}.question-intro{padding:0 18px 14px}.question-panel .agent-body{padding:0 18px 18px}.answer-area{padding:20px}.enterprise-capabilities small{flex-basis:100%}.answer-value{font-size:38px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
@media print{.enterprise-capabilities{display:none}body{background:white}.bi-panel,.answer-area,.kpi{box-shadow:none;animation:none}}
'''

SCRIPT='''
document.querySelectorAll('form[data-pending]').forEach(function(form) {
  form.addEventListener('submit', function() {
    form.setAttribute('aria-busy', 'true');
    form.querySelectorAll('button[type="submit"]').forEach(function(button) { button.disabled = true; });
    var status = document.getElementById('request-status');
    if (status) { status.hidden = false; }
  });
});
window.addEventListener('pageshow', function() {
  document.querySelectorAll('form[aria-busy="true"]').forEach(function(form) {
    form.removeAttribute('aria-busy');
    form.querySelectorAll('button[type="submit"]').forEach(function(button) { button.disabled = false; });
  });
  var status = document.getElementById('request-status');
  if (status) { status.hidden = true; }
});
document.querySelectorAll('[data-action="print"]').forEach(function(button) {
  button.addEventListener('click', function() { window.print(); });
});
var printDetails = [];
window.addEventListener('beforeprint', function() {
  printDetails = Array.from(document.querySelectorAll('details:not([open])'));
  printDetails.forEach(function(detail) { detail.open = true; });
});
window.addEventListener('afterprint', function() {
  printDetails.forEach(function(detail) { detail.open = false; });
});
'''


STYLE+=WIDGET_STYLE
SCRIPT+=WIDGET_SCRIPT


def period_label(period):
    start=datetime.strptime(period['start'],'%Y-%m-%dT%H:%M:%SZ')
    return start.strftime('%B %Y')+' · '+period['start'][:10]+' to '+period['end'][:10]+' UTC (end exclusive)'


def answer_content(bundle):
    definitions={d['definition_key']:d for d in bundle['definitions']}
    figures=bundle['figures']
    figure_by_id={f['figure_id']:f for f in figures}
    leaders=[f for f in figures if f['derivation']!='none'] or figures
    cards=[]
    for figure in leaders:
        result=figure['result']; definition=definitions[figure['definition_key']]
        rendered='No data' if result['value'] is None else str(result['value'])
        unit={'percent':'percent','percentage_points':'percentage points','points':'points on a 1–5 scale'}.get(result['unit'],result['unit'])
        if figure['derivation']!='none' and result['unit']=='points': unit='points (observed change)'
        scope=figure['scope']; survey='All surveys' if scope['survey']=='all' else 'Survey '+str(scope['survey'])
        selected={**({'region':scope['region']} if 'region' in scope else {}),**figure['dimensions']}
        filters=', '.join(f'{k.replace("_"," ")}: {v}' for k,v in selected.items()) or 'All regions'
        missing='<p class="state-help">No eligible observations or valid denominator are available for this metric. Missing data is not zero.</p>' if result['value'] is None else ''
        label=figure['label'].replace('_',' ')
        operands=''
        if figure['derivation']!='none' and len(figure['operand_figure_ids'])==2:
            for name,identifier in zip(('Baseline','Current'),figure['operand_figure_ids']):
                operand=figure_by_id[identifier]; raw=operand['result']['value']
                shown='No data' if raw is None else str(raw)+' '+operand['result']['unit']
                operands+=f'<p data-figure-id="{escape(identifier,quote=True)}"><strong>{name}:</strong> {escape(shown)}<br><small>{escape(period_label(operand["scope"]["period"]))}</small></p>'
            operands='<div class="change-operands">'+operands+'</div>'
        cards.append(f'<div class="answer-overview"><section class="answer-metric" data-figure-id="{escape(figure["figure_id"],quote=True)}"><h2>{escape(label)}</h2><div class="answer-value">{escape(rendered)}<span class="answer-unit">{escape(unit)}</span></div>{missing}{operands}</section>'
            f'<section class="meaning"><h2>What this means</h2><p>{escape(definition["meaning"])}</p><dl class="scope-list"><dt>Date range</dt><dd>{escape(period_label(scope["period"]))}</dd><dt>Survey</dt><dd>{escape(survey)}</dd><dt>Filters</dt><dd>{escape(filters)}</dd><dt>Definition</dt><dd>{escape(definition["definition_key"])} · data-owner approved</dd></dl><a href="#provenance">Explore how this figure was calculated</a></section></div>')
    if len(leaders)>1:
        rows=[]
        for figure in leaders:
            result=figure['result']; raw='No data' if result['value'] is None else str(result['value'])
            scope=figure['scope']; dimensions={**({'region':scope['region']} if 'region' in scope else {}),**figure['dimensions']}
            label=', '.join(f'{k.replace("_"," ")}: {v}' for k,v in dimensions.items()) or 'Selected survey'
            rows.append(f'<tr data-figure-id="{escape(figure["figure_id"],quote=True)}"><td>{escape(label)}</td><td>{escape(period_label(scope["period"]))}</td><td>{escape(raw)}</td><td>{escape(result["unit"])}</td></tr>')
        definition=definitions[leaders[0]['definition_key']]
        cards=[f'<section class="meaning"><h2>What this means</h2><p>{escape(definition["meaning"])}</p><p>Date range and filters are shown per result below. Definition: {escape(definition["definition_key"])} · data-owner approved.</p></section><table class="answer-series"><caption>Exact query results</caption><thead><tr><th>Filters</th><th>Date range · UTC</th><th>Result</th><th>Unit</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table>']
    by_id={f['figure_id']:f for f in figures}
    charts=''.join(f'<section class="answer-visual"><h2>{escape(view["title"])}</h2>'+_svg(view,by_id)+'</section>' for view in bundle['views'] if view['kind']!='scalar')
    # A single shared renderer supplies charts, exact tables, SQL and printable evidence.
    rendered=render_bundle(bundle,'Answer chart and source data')
    return ('<div class="answer-intro"><h1>Your answer</h1><span class="answer-kind">Calculated from approved data</span></div>'+''.join(cards)
        +charts+'<div class="answer-actions"><button type="button" data-action="print">Print / save answer</button><a href="#provenance">View calculation details</a></div>'
        +'<details class="answer-advanced" id="provenance"><summary>Calculation details · chart, exact values and definitions</summary><div class="answer-chart">'+rendered+'</div></details>')
