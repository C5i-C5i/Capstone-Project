"""HTML/SVG presentation of compiler results; never an alternative metric engine."""

from html import escape
import json
from .compiler import compute
from .core import LABEL

STYLE="""
*{box-sizing:border-box}body{font:15px/1.6 'Segoe UI',system-ui,sans-serif;margin:0;color:#233143;background:#f3f5f9}
a{color:#5144ca;text-decoration:none}a:hover{text-decoration:underline}h1,h2,h3,p{margin-top:0}h1{font-size:30px;line-height:1.25;letter-spacing:-.8px}h2{font-size:19px;letter-spacing:-.3px}h3{font-size:15px}small,.muted{color:#758094}small{font-size:12px}
.shell{display:grid;grid-template-columns:228px minmax(0,1fr);min-height:100vh}.sidebar{background:#141b30;color:#c3c9dd;padding:29px 21px;display:flex;flex-direction:column;gap:30px}.brand{display:flex;align-items:center;gap:11px;color:white;font-size:20px;font-weight:650;letter-spacing:-.6px}.brand-mark{background:#8575ff;color:white;display:inline-grid;place-items:center;border-radius:11px;width:37px;height:37px;font-size:23px}.brand small{display:block;font-weight:400;color:#939bb5;font-size:10px;letter-spacing:1.7px}.sidebar nav{display:grid;gap:9px}.sidebar nav a{display:block;color:#b9c2d9;padding:11px 14px;border-radius:8px;font-size:14px}.sidebar nav a.active{background:#302b51;color:#d3c9ff}.sidebar-foot{margin-top:auto;border-top:1px solid #30374b;padding-top:20px;font-size:12px}.sidebar-foot strong{color:#eef0fa;display:block}.workspace{min-width:0}.topbar{height:73px;background:white;border-bottom:1px solid #e6eaf1;display:flex;align-items:center;justify-content:space-between;padding:0 38px;font-size:13px;color:#7d8797}.topbar strong{color:#39455b}.avatar{background:#eeeafb;color:#6b58c9;border-radius:50%;padding:9px;font-size:12px;font-weight:650}.main{max-width:1450px;margin:auto;padding:33px 38px}.heading{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-bottom:23px}.eyebrow{text-transform:uppercase;font-size:10px;letter-spacing:1.8px;font-weight:700;color:#8976c4;margin-bottom:8px}.heading p{color:#7a8497;margin-bottom:0}.badge{display:inline-flex;align-items:center;gap:6px;font-size:11px;font-weight:600;border-radius:20px;padding:5px 11px;background:#f0edf9;color:#7965bc}.badge.green{background:#eaf7f1;color:#258365}.synthetic{background:#fff8e9;border:1px solid #f1e2b8;color:#8c713d;padding:11px 16px;border-radius:9px;font-size:12px;margin-bottom:24px}.grid{display:grid;grid-template-columns:minmax(0,1.8fr) minmax(270px,1fr);gap:23px;align-items:start}.card{background:white;border:1px solid #e5e9f0;border-radius:13px;box-shadow:0 3px 14px #202c4811;margin-bottom:23px;overflow:hidden}.card-head{display:flex;align-items:center;justify-content:space-between;gap:12px;border-bottom:1px solid #edf0f5;padding:20px 23px}.card-head h2{margin:0}.card-body{padding:23px}.intro{display:flex;gap:14px;margin-bottom:24px}.agent-icon{flex-shrink:0;border-radius:12px;background:#f0edff;color:#7462d5;display:grid;place-items:center;width:45px;height:45px;font-size:23px}.intro h3{margin:0 0 5px;font-size:17px}.intro p{color:#7d8799;font-size:13px;margin:0}.example{border:1px solid #e7e8f0;border-radius:8px;background:#fafaff;display:block;padding:12px 14px;color:#60657b;margin:9px 0;font-size:12px}.example:hover{background:#f1efff;text-decoration:none;border-color:#c7bff2}label{font-weight:600;font-size:12px;display:block;margin-bottom:9px}textarea{width:100%;resize:vertical;min-height:112px;border:1px solid #dce0ea;border-radius:9px;padding:15px;font:14px/1.6 inherit;background:#fcfcfe;color:#253147}textarea:focus{outline:3px solid #e9e3ff;border-color:#9b8de3}.composer-footer{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:13px}button,.button{background:#7762d8;color:white;border:0;border-radius:8px;padding:11px 20px;font:600 13px inherit;cursor:pointer;display:inline-block}button:hover,.button:hover{background:#6350bd;text-decoration:none}.empty{text-align:center;padding:24px 15px}.empty .empty-icon{display:block;font-size:27px;color:#a396d9;margin-bottom:9px}.empty h3{margin-bottom:6px}.empty p{font-size:12px;color:#8791a2;margin:0 auto;max-width:285px}.status-row,.metric-row{display:flex;justify-content:space-between;gap:13px;padding:12px 0;border-bottom:1px solid #eff1f6;font-size:12px}.status-row:last-child,.metric-row:last-child{border:0}.metric-row strong{display:block;font-size:12px;color:#43516b}.metric-row small{font-size:10px}.status-dot{color:#2ca27a}.warning{color:#b38a38}.hint{background:#f6f5fc;border-radius:9px;padding:14px;font-size:12px;color:#8a80a6}.report-link{display:block;padding:15px 0;border-bottom:1px solid #edf0f5}.report-link strong{display:block;font-size:13px}.report-link small{font-size:11px}.result-panel{padding:24px}.result-panel h1{font-size:23px}.result-panel>p{font-size:13px}.outcome{padding:21px;border-radius:9px;background:#f5f3fc;border-left:3px solid #917ddb}.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;margin:20px 0;background:white;font-size:12px;display:block;overflow-x:auto}th,td{border-bottom:1px solid #e8ecf3;padding:13px;text-align:left}th{color:#77839a;background:#f8f9fc;font-weight:600}caption{text-align:left;padding:9px;color:#66728c}svg{width:100%;max-height:300px;background:white;border:1px solid #edf0f6;border-radius:9px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f5f6fb;padding:16px;border-radius:9px;font-size:12px}details{margin:15px 0}summary{cursor:pointer;color:#6b61ac;font-size:12px}.footer{padding-top:5px;font-size:11px;color:#98a0af;display:flex;justify-content:space-between;gap:12px}
@media(max-width:1050px){.shell{grid-template-columns:190px minmax(0,1fr)}.main{padding:25px}.topbar{padding:0 25px}.grid{grid-template-columns:1fr}.sidebar{padding:25px 15px}}@media(max-width:650px){.shell{display:block}.sidebar{padding:16px}.sidebar nav{display:flex;gap:5px;overflow:auto}.sidebar nav a{white-space:nowrap;padding:7px 11px}.sidebar-foot{display:none}.sidebar{gap:16px}.topbar{height:57px;padding:0 19px}.main{padding:22px 16px}.heading{display:block}.heading .badge{margin-top:14px}h1{font-size:25px}.card-body,.card-head{padding:18px}.composer-footer{align-items:flex-end}.footer{display:block}}
"""


def _svg(view,by_id):
    figures=[by_id[i] for i in view["figure_ids"]]
    numeric=[float(f["result"]["value"]) for f in figures if f["result"]["value"] is not None]
    if not numeric or view["kind"]=="scalar": return ""
    low=min(0,min(numeric)); high=max(0,max(numeric)); span=high-low or 1
    y=lambda v:240-200*(v-low)/span
    svg=[f'<svg viewBox="0 0 900 290" role="img" aria-label="{escape(view["title"],quote=True)}; exact values in the following table">',
         f'<line x1="40" y1="{y(0):.2f}" x2="880" y2="{y(0):.2f}" stroke="#718092"/>']
    points=[]
    for index,figure in enumerate(figures):
        x=60+(780*index/max(1,len(figures)-1))
        value=figure["result"]["value"]
        if value is None:
            if points:
                svg.append('<polyline fill="none" stroke="#24688c" points="'+" ".join(points)+'"/>'); points=[]
            continue
        ordinate=y(float(value))
        title=escape(f'{figure["scope"]["period"]["start"][:7]} {figure["dimensions"]}: {value} {figure["result"]["unit"]}')
        if view["kind"]=="monthly_trend":
            points.append(f"{x:.2f},{ordinate:.2f}")
            svg.append(f'<circle cx="{x:.2f}" cy="{ordinate:.2f}" r="4" fill="#24688c"><title>{title}</title></circle>')
        else:
            svg.append(f'<rect x="{x-9:.2f}" y="{min(y(0),ordinate):.2f}" width="18" height="{max(1,abs(y(0)-ordinate)):.2f}" fill="#24688c"><title>{title}</title></rect>')
    if points: svg.append('<polyline fill="none" stroke="#24688c" points="'+" ".join(points)+'"/>')
    svg.append('</svg>')
    return "".join(svg)


def render_bundle(bundle,title="Survey metrics"):
    by_id={f["figure_id"]:f for f in bundle["figures"]}
    parts=[f'<h1>{escape(title)}</h1>',f'<p class="synthetic">{LABEL}</p>',
           f'<p>UTC periods. Snapshot: {escape(bundle["snapshot"]["snapshot_id"])}. Figures are descriptive observations.</p>']
    for view in bundle["views"]:
        parts.extend([f'<h2>{escape(view["title"])}</h2>',_svg(view,by_id)])
    parts.append('<table><caption>Exact approved figures; missing values stay missing</caption><thead><tr><th>Metric</th><th>UTC period [start,end)</th><th>Survey / region</th><th>Value</th><th>Unit</th><th>Definition / query</th></tr></thead><tbody>')
    for figure in bundle["figures"]:
        result=figure["result"]; rendered="No data" if result["value"] is None else str(result["value"])
        scope=figure["scope"]; period=scope["period"]
        segment=json.dumps({"survey":scope["survey"],**({"region":scope["region"]} if "region" in scope else {}),**figure["dimensions"]},sort_keys=True)
        parts.append(f'<tr data-figure-id="{escape(figure["figure_id"],quote=True)}"><td>{escape(figure["label"])}</td>'
                     f'<td>{escape(period["start"])} to {escape(period["end"])}</td><td>{escape(segment)}</td>'
                     f'<td>{escape(rendered)}</td><td>{escape(result["unit"])}</td>'
                     f'<td><a href="#definition-{escape(figure["definition_key"],quote=True)}">{escape(figure["definition_key"])}</a> / '
                     +" ".join(f'<a href="#{escape(q,quote=True)}">source query</a>' for q in figure["source_query_ids"])+"</td></tr>")
    parts.append('</tbody></table>')
    for definition in bundle["definitions"]:
        parts.append(f'<details id="definition-{escape(definition["definition_key"],quote=True)}"><summary>{escape(definition["display_name"])} — definition and approval</summary><pre>{escape(json.dumps(definition,indent=2))}</pre></details>')
    for query in bundle["queries"]:
        parts.append(f'<details id="{escape(query["query_id"],quote=True)}"><summary>Source SQL and bound values</summary><pre>{escape(query["sql"])}\n{escape(json.dumps(query["bound_values"],indent=2))}</pre></details>')
    return "".join(parts)


def document(content,title="Synthetic Survey Metric Assistant"):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>{STYLE}</style></head><body>{content}</body></html>'


def build(connection,registry,metric_id,parameters):
    bundle=compute(connection,metric_id,parameters,registry)
    return {"bundle":bundle,"html":document(render_bundle(bundle))}
