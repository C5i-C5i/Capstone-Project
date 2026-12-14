"""BI-style HTML/SVG presentation. Never computes analytical statistics."""
from datetime import datetime
import math
from html import escape as esc
from urllib.parse import urlencode
from .charts import document,render_bundle
from .core import LABEL
from .demo_experience import STYLE as EXPERIENCE_STYLE,SCRIPT
from .chat_widget import markup as widget_markup
from . import cinema

POLISH_STYLE='''
:root{--ui-primary:#1d4ed8;--ui-secondary:#0f766e;--ui-background:#f8fafc;--ui-surface:#ffffff;--ui-text:#000000;--ui-muted:#000000;--ui-border:#64748b;--ui-success:#166534;--ui-warning:#92400e;--ui-error:#b91c1c;--ui-body:16px;--ui-h1:28px;--ui-h2:20px;--ui-h3:18px;--ui-small:14px;--ui-space-1:4px;--ui-space-2:8px;--ui-space-3:12px;--ui-space-4:16px;--ui-space-6:24px;--ui-space-8:32px;color-scheme:light}
html,body,.bi-main{background:var(--ui-background)!important;color:var(--ui-text)!important;min-width:320px}
:root{--muted:var(--ui-muted);--faint:var(--ui-muted);--ink:var(--ui-text);--bg:var(--ui-background);--violet:var(--ui-primary);--cyan:var(--ui-secondary)}
.agent-body label,.reuse-form label,.example-links strong,.guided-links strong,.insight-list p,.model-config summary,.reset-link{color:var(--ui-muted)!important;font-size:var(--ui-small)!important;line-height:1.5!important}
.example-links a,.guided-links a{font-size:var(--ui-small)!important}
.question-panel textarea::placeholder{color:var(--ui-muted)!important;opacity:1!important}
.synthetic-notice{display:block!important;background:var(--ui-surface)!important;color:var(--ui-warning)!important;border-left:4px solid var(--ui-warning);padding:12px 16px;margin:0 0 16px;font-size:var(--ui-small)!important;line-height:1.5!important}
body{font:var(--ui-body)/1.5 "Segoe UI",Arial,sans-serif!important}body::before,body::after{display:none!important}
.bi-header,.bi-ribbon,.bi-panel,.filter-pane,.kpi,.bi-details,.source-details,.answer-area,.insight-panel,.insight-list article,.question-panel,.answer-metric,.meaning,.agent-dialog,.agent-header,.agent-welcome{background:var(--ui-surface)!important;color:var(--ui-text)!important;border-color:var(--ui-border)!important;box-shadow:0 4px 16px #0f172a0a!important;backdrop-filter:none!important}
.bi-main,.panel-head,.agent-header,.agent-scroll,.filter-body,.answer-area,.kpi{padding:var(--ui-space-6)!important}
.bi-body,.chart-grid,.lower-grid,.support-grid,.kpi-grid{gap:var(--ui-space-4)!important}
.bi-panel,.filter-pane,.answer-area,.bi-details,.source-details,.insight-panel{border-radius:12px!important}
h1,.bi-heading h1,.answer-area h1{font-size:var(--ui-h1)!important;line-height:1.25!important;color:var(--ui-text)!important}
h2,.panel-head h2,.agent-header h2{font-size:var(--ui-h2)!important;line-height:1.25!important;color:var(--ui-text)!important}
h3{font-size:var(--ui-h3)!important;line-height:1.25!important}
p,label,td,th,input,textarea,select,button{line-height:1.5!important}
small,.panel-note,.panel-head small,.chart-legend,.kpi-label,.kpi-foot,.kpi-unit,.filter-info,.table-foot,.bi-footer,.agent-memory-note,.agent-state,.guided-links,.question-intro,.scope-list,.header-meta,.bi-heading p,.filter-context small,.governance-note,.agent-header p,.agent-eyebrow,.agent-welcome p,.agent-dialog .agent-state{font-size:var(--ui-small)!important;line-height:1.5!important;color:var(--ui-muted)!important}
.bi-brand,.bi-tabs a,.bi-details>summary,.source-details>summary,.filter-title,.filter-body label,.filter-context strong,.insight-panel-head h2,.insight-list strong,.agent-welcome strong,.answer-unit{color:var(--ui-text)!important}
a,.header-meta a,.chart-legend a,.answer-actions a,.back-link,.kpi-source,.regional-table td a{color:var(--ui-primary)!important}a:hover,summary:hover{text-decoration:underline!important}
.kpi{border-top-color:var(--ui-primary)!important}.kpi:nth-child(3){border-top-color:var(--ui-secondary)!important}
.kpi-value,.kpi:nth-child(3) .kpi-value,.answer-value{color:var(--ui-text)!important;text-shadow:none!important}
.kpi:nth-child(3) .kpi-label,.kpi:nth-child(3) .kpi-foot,.kpi:nth-child(3) .kpi-unit{color:var(--ui-muted)!important}
.chart-grid .bi-panel,.kpi:nth-child(3){background:var(--ui-surface)!important;color:var(--ui-text)!important}
.ribbon-action,.user-dot{color:var(--ui-primary)!important;border-color:var(--ui-border)!important}
.kpi-value{font-size:32px!important;white-space:normal!important;overflow-wrap:anywhere}
.bi-mark i{background:var(--ui-primary)!important;animation:none!important;box-shadow:none!important}
.bi-tabs a.active{color:var(--ui-primary)!important;border-color:var(--ui-primary)!important;box-shadow:none!important}
button,.filter-body button,.agent-launcher,.agent-header button{background:var(--ui-primary)!important;color:var(--ui-surface)!important;border:1px solid var(--ui-primary)!important;border-radius:8px!important;padding:var(--ui-space-3) var(--ui-space-4)!important;font-size:var(--ui-body)!important}
button:hover:not(:disabled),.filter-body button:hover:not(:disabled),.agent-launcher:hover,.agent-header button:hover{background:#1e40af!important;color:var(--ui-surface)!important;transform:none!important}
:is(a,button,input,select,textarea,summary):focus-visible{outline:3px solid var(--ui-primary)!important;outline-offset:3px!important}
button:disabled,[aria-disabled="true"]{background:var(--ui-surface)!important;color:var(--ui-muted)!important;border-color:var(--ui-border)!important;cursor:not-allowed!important;opacity:1!important}
button[aria-busy="true"],form[aria-busy="true"] button{cursor:wait!important}
.voice-button[aria-pressed="true"]{background:var(--ui-secondary)!important;color:var(--ui-surface)!important}
.answer-state,.request-error,[role="alert"]{color:var(--ui-error)!important;background:var(--ui-surface)!important;border-color:var(--ui-error)!important}
.request-status,.agent-update,.voice-status{color:var(--ui-primary)!important;font-size:var(--ui-small)!important}
input,select,textarea,.filter-body select,.question-panel textarea,.reuse-form textarea,.agent-body textarea{background:var(--ui-surface)!important;color:var(--ui-text)!important;border:1px solid var(--ui-border)!important;border-radius:8px!important;padding:var(--ui-space-3)!important;font-size:var(--ui-body)!important}
.agent-question{background:var(--ui-primary)!important;color:var(--ui-surface)!important}.agent-question::before{color:var(--ui-surface)!important}
.agent-spark{background:var(--ui-background)!important;color:var(--ui-primary)!important}
.synthetic-tag,.synthetic,.answer-kind{background:var(--ui-surface)!important;color:var(--ui-warning)!important;border-color:var(--ui-warning)!important}
.example-links a,.filter-context,.regional-table th,.answer-advanced{background:var(--ui-surface)!important;color:var(--ui-text)!important;border-color:var(--ui-border)!important}
.regional-table td,.regional-table th{color:var(--ui-text)!important;border-color:var(--ui-border)!important;font-size:var(--ui-small)!important}
.chart-content svg,.answer-visual svg{background:var(--ui-surface)!important;border-color:var(--ui-border)!important}
.chart-content svg text,.answer-visual svg text{fill:var(--ui-text)!important}
.chart-content svg [data-figure-id],.chart-content svg polyline{stroke:var(--ui-primary)!important}
.chart-content svg rect[data-figure-id]{fill:var(--ui-secondary)!important}
.chart-content svg linearGradient stop:first-child{stop-color:var(--ui-primary)!important}
.chart-content svg linearGradient stop:last-child{stop-color:var(--ui-secondary)!important}
select,.filter-body select{height:auto!important;min-height:48px!important}
pre,code,.source-details pre,.answer-advanced pre{background:var(--ui-background)!important;color:var(--ui-text)!important;border-color:var(--ui-border)!important}
.agent-dialog{max-width:calc(100vw - 16px)!important}.regional-table,.answer-series{overflow-x:auto!important}
@media(max-width:850px){.bi-body,.chart-grid,.lower-grid,.support-grid{display:grid!important;grid-template-columns:minmax(0,1fr)!important}.filter-pane{width:100%!important}.bi-header{height:auto!important;min-height:66px;flex-wrap:wrap!important;padding:16px!important}}
@media(max-width:580px){.kpi-grid{grid-template-columns:minmax(0,1fr)!important}.kpi:last-child{grid-column:auto!important}.bi-main{padding:16px!important}.bi-ribbon{position:static!important;padding:8px!important;flex-wrap:wrap!important}.bi-tabs{gap:12px!important;flex-wrap:wrap!important}.bi-brand{font-size:16px!important}.agent-dialog{inset:8px!important;width:calc(100vw - 16px)!important}.bi-heading{overflow-wrap:anywhere}.header-meta{flex-wrap:wrap!important}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
'''


STYLE='''
html{scroll-behavior:smooth}body{font:13px/1.45 "Segoe UI",Arial,sans-serif;background:#f1f1f1;color:#323130;margin:0}a{color:#1468a0}button,input,textarea,select{font:inherit}button{background:#f2c811;color:#252423;border:1px solid #d6b315;border-radius:3px;padding:8px 14px;font-weight:600}button:hover{background:#e3ba00}a:focus-visible,button:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #3885c7;outline-offset:3px}
.bi-header{height:46px;display:flex;align-items:center;justify-content:space-between;background:#252423;color:#fff;padding:0 19px;gap:15px}.bi-brand{font-size:15px;font-weight:600;color:white;display:flex;align-items:center;gap:11px}.bi-mark{display:flex;align-items:flex-end;gap:3px;height:23px}.bi-mark i{display:block;width:5px;background:#f2c811;border-radius:1px}.bi-mark i:nth-child(1){height:11px}.bi-mark i:nth-child(2){height:18px}.bi-mark i:nth-child(3){height:23px}.header-meta{display:flex;align-items:center;gap:18px;font-size:11px;color:#d6d5d3}.header-meta a{color:#eee}.user-dot{border:1px solid #777;border-radius:50%;padding:5px;font-size:10px}.bi-layout{display:grid;grid-template-columns:54px minmax(0,1fr);min-height:calc(100vh - 46px)}.bi-rail{background:#fafafa;border-right:1px solid #dedede;padding-top:12px;display:flex;flex-direction:column;gap:9px;align-items:center}.bi-rail a{width:53px;height:44px;display:grid;place-items:center;color:#686665;border-left:3px solid transparent}.bi-rail a.selected{color:#252423;background:#fff4c3;border-color:#d5ae00}.bi-rail svg{width:20px;height:20px;border:0;background:transparent;border-radius:0}.bi-workspace{min-width:0}.bi-ribbon{background:white;border-bottom:1px solid #dadada;display:flex;justify-content:space-between;align-items:center;padding:0 22px;min-height:45px;gap:16px}.bi-tabs{display:flex;gap:24px;align-items:stretch}.bi-tabs a{padding:13px 0 10px;color:#605e5c;font-size:12px;border-bottom:3px solid transparent}.bi-tabs a.active{border-color:#e5bd00;color:#252423;font-weight:600}.ribbon-action{font-size:11px;white-space:nowrap}.bi-main{padding:20px 24px 12px;max-width:1900px;margin:auto}.bi-heading{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:14px}.bi-heading h1{font-size:23px;letter-spacing:-.5px;margin:0 0 4px}.bi-heading p{font-size:11px;color:#777;margin:0}.synthetic-tag{font-size:10px;letter-spacing:.35px;background:#fff6d6;color:#826b17;border:1px solid #eadc9c;padding:5px 8px;border-radius:3px;white-space:nowrap}.bi-body{display:grid;grid-template-columns:minmax(0,1fr) 218px;gap:18px;align-items:start}.canvas{min-width:0}.kpi-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:11px;margin-bottom:15px}.kpi{background:#fff;border:1px solid #ddd;border-top:3px solid #1d639b;min-height:125px;padding:13px 14px 11px;position:relative}.kpi:nth-child(3){border-top-color:#c5a300}.kpi:nth-child(5){border-top-color:#168a89}.kpi-label{font-size:11px;color:#686665;min-height:30px;line-height:1.25}.kpi-value{font-weight:600;font-size:30px;letter-spacing:-.9px;line-height:1.2;color:#252423;white-space:nowrap}.kpi-unit{font-size:12px;font-weight:400;color:#777;letter-spacing:0;margin-left:3px}.kpi-foot{font-size:10px;color:#92908d;margin-top:8px}.kpi-source{position:absolute;right:10px;bottom:9px;font-size:10px;color:#797775}.chart-grid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:15px;margin-bottom:15px}.bi-panel{background:white;border:1px solid #ddd;min-width:0}.panel-head{padding:13px 16px 8px;display:flex;justify-content:space-between;align-items:center;gap:10px}.panel-head h2{font-size:13px;font-weight:600;margin:0;letter-spacing:0}.panel-head small{font-size:10px;white-space:nowrap;color:#8d8a87}.panel-note{padding:0 16px;color:#8a8886;font-size:10px;margin-bottom:7px}.chart-content{padding:0 9px 8px}.chart-content svg{display:block;width:100%;height:216px;max-height:none;border:0;border-radius:0;background:white}.chart-legend{display:flex;justify-content:space-between;align-items:center;padding:0 16px 12px;color:#777;font-size:10px}.legend-key:before{content:"";display:inline-block;width:9px;height:3px;background:#236ba3;vertical-align:middle;margin-right:6px}.lower-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(265px,1fr);gap:15px;margin-bottom:15px}.regional-table{overflow-x:auto}.regional-table table{display:table;width:100%;margin:0;border-collapse:collapse;font-size:11px}.regional-table th{font-weight:600;color:#777;background:#fafafa;white-space:nowrap;font-size:10px}.regional-table th,.regional-table td{padding:11px 13px;border-bottom:1px solid #efefef}.regional-table tbody tr:last-child td{border-bottom:0}.regional-table td:not(:first-child),.regional-table th:not(:first-child){text-align:right;font-variant-numeric:tabular-nums}.regional-table td a{color:#323130}.table-foot{font-size:10px;color:#8b8987;padding:10px 13px;border-top:1px solid #eee}.agent-body{padding:0 15px 13px}.agent-body label{font-size:11px;margin:7px 0}.agent-body textarea{font:12px/1.5 "Segoe UI",Arial,sans-serif;min-height:75px;width:100%;border:1px solid #d6d5d3;border-radius:3px;background:#fcfcfc;padding:9px;resize:vertical;color:#323130}.agent-actions{display:flex;align-items:center;justify-content:space-between;margin-top:8px;gap:9px}.agent-actions small{font-size:10px;line-height:1.3}.agent-actions button{font-size:11px;padding:7px 11px;white-space:nowrap}.example-links{display:flex;gap:5px;flex-wrap:wrap;margin:8px 0}.example-links a{padding:4px 7px;border:1px solid #e1e1e1;background:#fafafa;border-radius:3px;font-size:10px;color:#605e5c}.agent-state{font-size:10px;color:#8b741e;border-top:1px solid #eee;margin-top:9px;padding-top:8px}.filter-pane{background:#fff;border:1px solid #ddd}.filter-title{border-bottom:1px solid #e5e5e5;padding:13px 14px;font-weight:600;font-size:12px;display:flex;justify-content:space-between}.filter-body{padding:13px 14px}.filter-body label{font-size:11px;font-weight:600;margin:0 0 7px}.filter-body select{display:block;width:100%;font-size:11px;color:#444;border:1px solid #d2d0ce;border-radius:2px;background:white;padding:7px;margin-bottom:17px}.filter-body button{width:100%;font-size:11px}.reset-link{display:block;text-align:center;font-size:10px;color:#777;margin-top:9px}.filter-info{padding:13px 14px;border-top:1px solid #e7e7e7;font-size:10px;color:#8a8886;line-height:1.7}.filter-info strong{font-size:10px;color:#605e5c;display:block}.filter-info .snapshot{font-family:monospace;font-size:9px;overflow-wrap:anywhere}.model-config{font-size:10px;border-top:1px solid #e7e7e7;padding:12px 14px}.model-config summary{font-size:10px;color:#777}.model-config p{margin:8px 0 0;color:#8a8886}.support-grid{display:grid;grid-template-columns:1fr 1fr;gap:15px}.bi-details{margin:0 0 13px;background:white;border:1px solid #ddd;padding:12px 15px}.bi-details>summary{font-size:11px;color:#605e5c;font-weight:600}.bi-details>div{margin-top:13px}.report-row{display:block;border-top:1px solid #eee;padding:9px 0;font-size:11px}.report-row small{display:block;font-size:10px;color:#8a8886}.metric-entry{border-top:1px solid #eee;padding:10px 0;font-size:11px}.metric-entry p{font-size:10px;margin:5px 0;color:#777}.source-details{background:#fff;border:1px solid #ddd;padding:12px 15px;margin:0 0 14px}.source-details>summary{font-size:11px;font-weight:600;color:#605e5c}.source-details h1{font-size:17px;margin-top:20px}.source-details h2{font-size:14px}.source-details .synthetic{font-size:10px;padding:6px}.source-details>div{margin-top:15px}.source-details svg{display:none}.bi-footer{display:flex;justify-content:space-between;gap:10px;color:#888;font-size:9px;padding:7px 1px}.answer-area{background:#fff;border:1px solid #ddd;padding:23px;margin-bottom:18px}.answer-area h1{font-size:22px}.answer-area h2{font-size:15px}.answer-area .synthetic{padding:8px;font-size:11px}.answer-state{padding:20px;border-left:3px solid #d5ae00;background:#fffbef}.back-link{display:inline-block;margin-bottom:14px;font-size:12px}.empty-note{color:#888;font-size:11px;padding:12px 0}.break{overflow-wrap:anywhere}
@media(min-width:1600px){.kpi-value{font-size:34px}.chart-content svg{height:250px}.regional-table td,.regional-table th{padding:13px 16px}.bi-main{padding:23px 30px}}@media(max-width:1150px){.bi-body{grid-template-columns:minmax(0,1fr) 185px;gap:12px}.bi-main{padding:16px}.kpi{padding:11px 10px}.kpi-value{font-size:25px}.kpi-grid{gap:7px}.lower-grid{grid-template-columns:1fr}.chart-grid{gap:10px}.header-meta span:first-child{display:none}}@media(max-width:850px){.bi-body{display:flex;flex-direction:column-reverse}.filter-pane{width:100%}.filter-body{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end;padding:10px}.filter-field{flex:1;min-width:120px}.filter-body select{margin:0}.filter-body button{width:auto;align-self:flex-end}.reset-link{margin:0 0 6px}.filter-title,.filter-info,.model-config{display:none}.kpi-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.canvas{width:100%}.chart-grid{grid-template-columns:1fr 1fr}.kpi{min-height:107px}.kpi-label{min-height:24px}.kpi-foot{margin-top:4px}}@media(max-width:580px){.bi-layout{grid-template-columns:39px minmax(0,1fr)}.bi-rail a{width:38px}.bi-header{padding:0 10px}.bi-brand{font-size:12px;gap:7px}.header-meta{gap:8px}.header-meta a{display:none}.bi-ribbon{padding:0 12px}.bi-tabs{gap:12px}.bi-tabs a{font-size:10px}.ribbon-action{display:none}.bi-main{padding:13px 10px}.bi-heading{display:block}.bi-heading h1{font-size:21px}.synthetic-tag{display:inline-block;margin-top:8px}.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.kpi:last-child{grid-column:span 2}.chart-grid,.support-grid{grid-template-columns:1fr}.bi-footer{display:block}.regional-table th,.regional-table td{padding:9px;font-size:10px}.agent-body textarea{min-height:90px}}
'''


def icon(name):
    paths={'overview':'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
           'reports':'M5 3h14v18H5z M8 8h8 M8 12h8 M8 16h5',
           'metrics':'M4 19V9 M10 19V4 M16 19v-7 M22 19V6',
           'source':'m8 5-6 7 6 7 M16 5l6 7-6 7 M14 3l-4 18'}
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="{paths[name]}"/></svg>'


# Analytics only: the standalone welcome page retains its purple theme.
LIGHT_WORKSPACE_STYLE = """
:root{color-scheme:light!important;--ui-primary:#6800c8;--bg:#fff;--glass:#fff;--glass-2:#faf7ff;--line:#e4d9ee;--line-2:#d8c8e8;--muted:#51465e;--faint:#62576d;--ink:#20172b}
html,body,.bi-main,.bi-workspace,.bi-layout{background:#fff!important;color:#20172b!important;color-scheme:light!important}
body::before,body::after{display:none!important}
.bi-header,.bi-ribbon,.filter-pane,.bi-panel,.chart-grid .bi-panel,.kpi,.kpi:nth-child(3),.bi-details,.source-details,.answer-area,.insight-panel,.question-panel,.agent-dialog,.agent-header,.agent-welcome,.agent-scroll{background:#fff!important;color:#20172b!important;border-color:#e4d9ee!important;box-shadow:0 5px 20px #30134d0c!important}
.synthetic-notice,.filter-context,.insight-list article,.answer-metric,.answer-advanced,.meaning,.example-links a,.guided-links a,.regional-table th,.user-dot,.synthetic-tag,.prototype{background:#f8f3ff!important;color:#39254d!important;border-color:#e4d9ee!important}
.bi-brand,.bi-heading h1,.panel-head h2,.answer-area h1,.answer-area h2,.insight-panel-head h2,.insight-list strong,.bi-details>summary,.source-details>summary,.report-row,.metric-entry,.kpi-value,.answer-value,.filter-title,.filter-context strong,.agent-header h2,.agent-welcome strong,.question-panel .panel-head h2{color:#20172b!important;text-shadow:none!important}
.header-meta,.header-meta a,.bi-tabs a,.ribbon-action,.reset-link,.kpi-label,.kpi-unit,.kpi-foot,.panel-note,.panel-head small,.chart-legend,.table-foot,.bi-footer,.filter-body label,.filter-context small,.governance-note,.insight-list p,.insight-panel-head small,.question-intro,.agent-state,.guided-links strong,.example-links strong,.meaning p,.scope-list dd,.scope-list dt,.state-help,.answer-unit,.answer-metric h2,.report-row small,.metric-entry p,.agent-welcome p,.agent-memory-note,.agent-header p{color:#51465e!important}
.bi-tabs a.active,.bi-tabs a:hover,.kpi-source,.chart-legend a,.regional-table td a,.answer-advanced>summary,.answer-actions a,.back-link,.insight-index,.insight-panel-head span{color:#6800c8!important}
.bi-tabs a.active{border-color:#6800c8!important}
input,select,textarea,.filter-body select,.question-panel textarea,.reuse-form textarea,.agent-body textarea,pre,code,.source-details pre,.answer-advanced pre{background:#fff!important;color:#20172b!important;border-color:#d8c8e8!important}
.regional-table td,.regional-table th{color:#20172b!important;border-color:#e4d9ee!important}
.chart-content svg,.answer-visual svg{background:#fff!important;border-color:#e4d9ee!important}.chart-content svg text,.answer-visual svg text{fill:#20172b!important}
button,.filter-body button,.agent-launcher,.agent-header button,.agent-question{background:#6800c8!important;color:#fff!important;border-color:#6800c8!important}
button:hover:not(:disabled),.filter-body button:hover:not(:disabled),.agent-launcher:hover{background:#5200a5!important;color:#fff!important}
button:disabled,[aria-disabled="true"]{background:#f4f1f7!important;color:#62576d!important;border-color:#d8c8e8!important}
.answer-state{background:#fff2f4!important;color:#9b2445!important;border-color:#efb9c8!important}.answer-kind{background:#e8f8f3!important;color:#17654f!important;border-color:#b8e4d5!important}
"""

def shell(content,nonce=None):
    content='<p class="synthetic-notice" role="note">'+LABEL+'</p>'+content
    capabilities=('<div class="enterprise-capabilities"><button type="button" disabled aria-describedby="capability-note" title="File ingestion is not enabled">&#128206; Attach file</button>'
        '<button type="button" class="voice-button" data-voice disabled aria-describedby="capability-note" aria-pressed="false" title="Voice input is not enabled until browser support is checked">&#127908; Voice</button>'
        '<small id="capability-note">Attachments are not enabled. Voice uses your browser speech service; review dictated text before sending.</small><span id="voice-status" class="voice-status" role="status" aria-live="polite"></span></div>')
    content=content.replace('</textarea>','</textarea>'+capabilities,1)
    enhancement=f'<script nonce="{esc(nonce,quote=True)}">{SCRIPT}{cinema.SCRIPT}</script>' if nonce else ''
    intro=cinema.intro() if 'class="hero"' in content else ''
    return document(f'<style>{STYLE}{EXPERIENCE_STYLE}{cinema.STYLE}{cinema.DASHBOARD_STYLE}{cinema.APP_STYLE}{POLISH_STYLE}{LIGHT_WORKSPACE_STYLE}</style>{intro}<a class="skip-link" href="#main-content">Skip to analysis</a><header class="bi-header"><a class="bi-brand" href="/"><span class="bi-mark" aria-hidden="true"><i></i><i></i><i></i></span>AI-Powered Data Agent</a>'
        '<div class="header-meta"><span>Analytics workspace</span><a href="#provenance">Data &amp; definitions</a><span class="user-dot" title="Data owner">DO</span></div></header>'
        '<div class="bi-layout"><nav class="bi-rail" aria-label="Workspace navigation">'
        +''.join(f'<a href="{href}" title="{title}" aria-label="{title}"'+(' class="selected"' if key=='overview' else '')+'>'+icon(key)+'</a>'
                  for key,href,title in (('overview','/main','Overview'),('reports','/main#reports','Monthly reports'),('metrics','/main#metrics','Metric library'),('source','/main#provenance','Definitions and calculation details')))
        +'</nav><div class="bi-workspace"><div class="bi-ribbon"><div class="bi-tabs"><a class="active" href="/main">Overview</a><a href="/main#reports">Monthly reports</a><a href="/main#metrics">Metric library</a></div>'
        '<a class="ribbon-action" href="/main#provenance">View definitions &amp; calculations &nbsp; &#8599;</a></div><main class="bi-main" id="main-content">'+content+'</main></div></div>'+(widget_markup() if 'id="assistant"' in content else '')+enhancement,title='AI-Powered Data Agent | Analytics')


def value(figure):
    result=figure['result']; raw=result['value']
    if raw is None: return 'No data'
    return esc(str(raw))+('' if result['unit']!='percent' else '%')


def line_chart(figures):
    svg=['<svg viewBox="0 0 840 300" role="img" aria-label="Monthly completion rate trend"><desc>A clean area trend with direct monthly labels and no grid lines.</desc><defs><linearGradient id="lineGrad" x1="0" x2="1"><stop offset="0" stop-color="#a78bfa"/><stop offset="1" stop-color="#2dd4bf"/></linearGradient><linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".42"/><stop offset="1" stop-color="#8b5cf6" stop-opacity=".04"/></linearGradient></defs>']
    segment=[]; circles=[]
    def flush():
        if len(segment)>1:
            pts=' '.join(f'{x:.1f},{y:.1f}' for x,y in segment)
            svg.append(f'<polygon points="{segment[0][0]:.1f},238 {pts} {segment[-1][0]:.1f},238" fill="url(#areaFill)"/>')
            svg.append(f'<polyline points="{pts}" fill="none" stroke="url(#lineGrad)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
        segment.clear()
    for i,figure in enumerate(figures):
        x=75+690*i/max(1,len(figures)-1) if len(figures)>1 else 420
        label=datetime.strptime(figure['scope']['period']['start'][:7],'%Y-%m').strftime('%b %y')
        raw=figure['result']['value']
        if raw is None:
            flush(); svg.append(f'<text x="{x:.1f}" y="208" text-anchor="middle" fill="#554468" font-size="13">No data</text>'); continue
        y=238-1.72*float(raw); segment.append((x,y))
        circles.append(f'<circle data-figure-id="{figure["figure_id"]}" cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#20162b" stroke="#2dd4bf" stroke-width="4"><title>{label}: {esc(str(raw))}%</title></circle>')
        svg.append(f'<text x="{x:.1f}" y="{y-20:.1f}" text-anchor="middle" fill="#49355f" font-size="13" font-weight="600">{esc(str(raw))}%</text>')
        svg.append(f'<text x="{x:.1f}" y="274" text-anchor="middle" fill="#5b4c6c" font-size="12">{label}</text>')
    flush(); svg.extend(circles); svg.append('</svg>'); return ''.join(svg)


def region_chart(figures):
    colors=['#754bb5','#9167ca','#aa88d7','#c2a8e2']
    svg=['<svg viewBox="0 0 840 300" role="img" aria-label="Completion rate by region shown as progress rings"><desc>Four regional completion rates, each compared with the same one hundred percent scale.</desc><defs><linearGradient id="ringGrad" x1="0" x2="1"><stop offset="0" stop-color="#7446b7"/><stop offset="1" stop-color="#b290df"/></linearGradient></defs>']
    circumference=2*3.141592653589793*68
    for i,figure in enumerate(figures):
        x=115+203*i; y=133; raw=figure['result']['value']; name=esc(figure['dimensions']['region'].title())
        svg.append(f'<circle cx="{x}" cy="{y}" r="68" fill="none" stroke="#cbb9df" stroke-width="13"/>')
        if raw is None:
            shown='—'; offset=circumference
        else:
            shown=esc(str(raw))+'%'; offset=circumference*(1-float(raw)/100)
        svg.append(f'<circle data-figure-id="{figure["figure_id"]}" cx="{x}" cy="{y}" r="68" fill="none" stroke="{colors[i%len(colors)]}" stroke-width="13" stroke-linecap="round" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{offset:.2f}" transform="rotate(-90 {x} {y})"><title>{name}: {shown}</title></circle>')
        svg.append(f'<text x="{x}" y="{y+7}" text-anchor="middle" fill="#39264e" font-size="24" font-weight="650">{shown}</text><text x="{x}" y="239" text-anchor="middle" fill="#574468" font-size="14" font-weight="600">{name}</text>')
    svg.append('</svg>'); return ''.join(svg)


def satisfaction_chart(figures):
    order={'north':0,'east':1,'south':2,'west':3}
    figures=sorted(figures,key=lambda f:order.get(f['dimensions']['region'],99))
    cx,cy,r=420,147,106; coords=[]; labels=[]
    for i,figure in enumerate(figures):
        angle=-3.141592653589793/2+i*3.141592653589793/2
        raw=figure['result']['value']; scale=0 if raw is None else max(0,min(5,float(raw)))/5
        x=cx+r*scale*math.cos(angle); y=cy+r*scale*math.sin(angle)
        coords.append((x,y)); name=esc(figure['dimensions']['region'].title()); shown='No score' if raw is None else esc(str(raw))+'/5'
        lx=cx+(r+42)*math.cos(angle); ly=cy+(r+42)*math.sin(angle)
        anchor='start' if math.cos(angle)>.2 else ('end' if math.cos(angle)<-.2 else 'middle')
        labels.append(f'<text x="{lx:.1f}" y="{ly+4:.1f}" text-anchor="{anchor}" fill="#49365f" font-size="13" font-weight="600">{name} · {shown}</text>')
    pts=' '.join(f'{x:.1f},{y:.1f}' for x,y in coords)
    svg=['<svg viewBox="0 0 840 300" role="img" aria-label="Satisfaction profile by region"><desc>A four-region radar profile with direct values and no guide or grid lines.</desc>']
    if coords: svg.append(f'<polygon points="{pts}" fill="#a57bd044" stroke="#c4a1ee" stroke-width="4" stroke-linejoin="round"/>')
    for (x,y),figure in zip(coords,figures):
        svg.append(f'<circle data-figure-id="{figure["figure_id"]}" cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#c4a1ee" stroke="#241831" stroke-width="3"/>')
    svg.extend(labels); svg.append('</svg>'); return ''.join(svg)


def region_count_chart(figures, label, gradient_id):
    colors=['#8b5cf6','#9d73df','#b68be8','#d0a9f5']
    values=[max(0,float(f['result']['value'] or 0)) for f in figures]
    total=sum(values); radius=83; circumference=2*3.141592653589793*radius; cursor=0
    svg=[f'<svg viewBox="0 0 840 300" role="img" aria-label="{esc(label,quote=True)} regional composition"><desc>Distinct colored segments show each region\'s share of the selected total; exact counts are listed beside the chart.</desc><circle cx="185" cy="145" r="{radius}" fill="none" stroke="#d3c3e3" stroke-width="30"/>']
    for i,(figure,raw) in enumerate(zip(figures,values)):
        segment=0 if total==0 else circumference*raw/total
        name=esc(figure['dimensions']['region'].title()); shown=value(figure)
        svg.append(f'<circle data-figure-id="{figure["figure_id"]}" cx="185" cy="145" r="{radius}" fill="none" stroke="{colors[i%len(colors)]}" stroke-width="30" stroke-dasharray="{segment:.2f} {circumference-segment:.2f}" stroke-dashoffset="{-cursor:.2f}" transform="rotate(-90 185 145)"><title>{name}: {shown}</title></circle>')
        cursor+=segment
        y=82+i*42
        svg.append(f'<circle cx="345" cy="{y}" r="7" fill="{colors[i%len(colors)]}"/><text x="365" y="{y+5}" fill="#443254" font-size="15" font-weight="600">{name}</text><text x="760" y="{y+5}" text-anchor="end" fill="#443254" font-size="15">{shown}</text>')
    svg.append(f'<text x="185" y="141" text-anchor="middle" fill="#352346" font-size="27" font-weight="700">{total:g}</text><text x="185" y="168" text-anchor="middle" fill="#665276" font-size="12">total invitations</text></svg>')
    return ''.join(svg)


def funnel_chart(figures):
    names=('Eligible invitations','Completed responses','Valid satisfaction responses')
    colors=('#7045a0','#8b61bd','#a77ccf'); vals=[]
    for fig in figures: vals.append(0 if fig['result']['value'] is None else float(fig['result']['value']))
    maximum=max(vals,default=1) or 1; cx=420; svg=['<svg viewBox="0 0 840 300" role="img" aria-label="Response journey from eligible invitations to valid satisfaction responses"><desc>Three approved counts displayed as a narrowing response funnel.</desc>']
    for i,(fig,name,val) in enumerate(zip(figures,names,vals)):
        top=24+i*88; bottom=top+68; width=620*(val/maximum); next_width=620*(vals[i+1]/maximum) if i<2 else max(100,width*.78)
        left1=cx-width/2; right1=cx+width/2; left2=cx-next_width/2; right2=cx+next_width/2
        svg.append(f'<path data-figure-id="{fig["figure_id"]}" d="M{left1:.1f},{top} L{right1:.1f},{top} L{right2:.1f},{bottom} L{left2:.1f},{bottom} Z" fill="{colors[i]}"/>')
        svg.append(f'<text x="{cx}" y="{top+27}" text-anchor="middle" fill="#fffaff" font-size="14" font-weight="600">{name}</text><text x="{cx}" y="{top+51}" text-anchor="middle" fill="#fffaff" font-size="20" font-weight="700">{esc(str(val))}</text>')
    svg.append('</svg>'); return ''.join(svg)


def bubble_chart(completion,satisfaction,completed):
    cm={f['dimensions']['region']:f for f in completion}; sm={f['dimensions']['region']:f for f in satisfaction}; nm={f['dimensions']['region']:f for f in completed}
    order=('north','east','south','west'); colors={'north':'#8b5cf6','east':'#9870db','south':'#b083e5','west':'#d0a6f1'}
    points=[]
    for i,region in enumerate(order):
        if region not in cm or region not in sm or region not in nm: continue
        c=cm[region]; sat=sm[region]; count=nm[region]; v=c['result']['value']; sv=sat['result']['value']; n=count['result']['value']
        radius=42 if n is None else 34+min(18,(float(n)**.5)*2.2)
        points.append((region,c,sat,count,v,sv,n,radius))
    svg=['<svg viewBox="0 0 840 300" role="img" aria-label="Regional response bubbles comparing completion, satisfaction, and response count"><desc>Each labeled bubble shows its region, completion rate, mean satisfaction, and count. Bubble size reflects completed responses.</desc>']
    for i,(region,c,sat,count,v,sv,n,r) in enumerate(points):
        x=110+205*i; y=140; name=region.title(); rate='—' if v is None else esc(str(v))+'%'; score='—' if sv is None else esc(str(sv))+'/5'; amount='—' if n is None else esc(str(n))
        svg.append(f'<circle data-figure-id="{c["figure_id"]}" cx="{x}" cy="{y}" r="{r:.1f}" fill="{colors[region]}" fill-opacity=".92" stroke="#f3e8ff" stroke-width="3"><title>{name}: {rate} completion, {score} satisfaction, {amount} completed</title></circle>')
        svg.append(f'<text x="{x}" y="{y-13}" text-anchor="middle" fill="#fffaff" font-size="14" font-weight="650">{name}</text><text x="{x}" y="{y+10}" text-anchor="middle" fill="#fffaff" font-size="13">{rate}</text><text x="{x}" y="{y+30}" text-anchor="middle" fill="#f1e7fb" font-size="12">{score} · {amount} responses</text>')
    svg.append('</svg>'); return ''.join(svg)

def render_dashboard(data,reports,definitions,configured,selected_question='',nonce=None):
    scope=data['scope']; chosen=data['filters']; period=scope['period']
    month=datetime.strptime(chosen['month'],'%Y-%m').strftime('%B %Y')
    survey='All surveys' if scope['survey']=='all' else 'Survey '+str(scope['survey'])
    region=scope.get('region','all').title()+' region' if 'region' in scope else 'All regions'
    content=''
    labels={'eligible_invitations':('Eligible invitations','Eligible invitation cohort'),
            'completed_responses':('Completed responses','Completed before period end'),
            'completion_rate':('Completion rate','Of eligible invitations'),
            'satisfaction_valid_responses':('Valid satisfaction responses','Nonmissing, valid scores'),
            'satisfaction_mean':('Mean satisfaction','Valid satisfaction responses')}
    kpis=''
    for metric,(label,note) in labels.items():
        figure=data['kpis'][metric]
        unit='<span class="kpi-unit">/ 5</span>' if metric=='satisfaction_mean' and figure['result']['value'] is not None else ''
        kpis+=f'<article class="kpi glass reveal" data-kpi="{metric}" data-figure-id="{figure["figure_id"]}"><div class="kpi-label">{label}</div><div class="kpi-value">{value(figure)}{unit}</div><div class="kpi-foot">{note}</div><a class="kpi-source" href="#provenance" aria-label="{label} definition and calculation details">&#8599;</a></article>'
    high=max((f for f in data['regional']['completion_rate'] if f['result']['value'] is not None),key=lambda f:f['result']['value'],default=None)
    low=min((f for f in data['regional']['completion_rate'] if f['result']['value'] is not None),key=lambda f:f['result']['value'],default=None)
    rate=data['kpis']['completion_rate']['result']['value']; sat=data['kpis']['satisfaction_mean']['result']['value']
    points=[f'<article><span class="insight-index">01</span><div><strong>Response completion</strong><p>{esc(str(rate) if rate is not None else "No result")}{"%" if rate is not None else ""} of eligible invitations were completed in {esc(month)}.</p></div></article>']
    if high and low and high['dimensions']['region']!=low['dimensions']['region']:
        points.append(f'<article><span class="insight-index">02</span><div><strong>Regional variation</strong><p>{esc(high["dimensions"]["region"].title())} leads at {esc(str(high["result"]["value"]))}%; {esc(low["dimensions"]["region"].title())} is lowest at {esc(str(low["result"]["value"]))}%.</p></div></article>')
    points.append(f'<article><span class="insight-index">03</span><div><strong>Reported satisfaction</strong><p>{esc(str(sat) if sat is not None else "No result")}{" / 5" if sat is not None else ""} across valid responses.</p></div></article>')
    insights='<section class="insight-panel"><div class="insight-panel-head"><div><span>ANALYST BRIEF</span><h2>What stands out</h2></div><small>Based on this selection</small></div><div class="insight-list">'+''.join(points)+'</div></section>'
    charts='<div class="chart-grid">'
    panels=(
        ('Completion trend','Monthly completion momentum',line_chart(data['trend']),'UTC monthly cohorts'),
        ('Regional completion','Rate progress by region',region_chart(data['regional']['completion_rate']),'Same approved definition across regions'),
        ('Satisfaction profile','Regional mean score',satisfaction_chart(data['regional']['satisfaction_mean']),'Valid responses · scale 0 to 5'),
        ('Invitation mix','Eligible invitations by region',region_count_chart(data['regional']['eligible_invitations'],'Eligible invitations','eligibleGrad'),'Share of the selected invitation total'),
        ('Response journey','From invitation to valid score',funnel_chart((data['kpis']['eligible_invitations'],data['kpis']['completed_responses'],data['kpis']['satisfaction_valid_responses'])),'Counts at each approved response stage'),
        ('Regional response bubbles','Completion, satisfaction and volume',bubble_chart(data['regional']['completion_rate'],data['regional']['satisfaction_mean'],data['regional']['completed_responses']),'Bubble size reflects completed response count'))
    for title,subtitle,visual,note in panels:
        charts+=f'<section class="bi-panel glass reveal"><div class="panel-head"><h2>{title}</h2><small>{esc(month)}</small></div><div class="panel-note">{subtitle} &middot; {note}</div><div class="chart-content">{visual}</div><div class="chart-legend"><a href="#provenance">View definition and calculation</a></div></section>'
    charts+='</div>'
    by_region={metric:{f['dimensions']['region']:f for f in figures} for metric,figures in data['regional'].items()}
    rows=''
    for code in by_region['completion_rate']:
        rows+='<tr><td>'+esc(code.title())+'</td>'
        for metric in ('eligible_invitations','completed_responses','completion_rate','satisfaction_valid_responses','satisfaction_mean'):
            figure=by_region[metric][code]
            rows+=f'<td data-figure-id="{figure["figure_id"]}"><a href="#provenance">{value(figure)}</a></td>'
        rows+='</tr>'
    table='<section class="bi-panel glass reveal"><div class="panel-head"><h2>Regional performance</h2><small>Selected month</small></div><div class="regional-table"><table><thead><tr><th>Region</th><th>Eligible</th><th>Completed</th><th>Completion</th><th>Valid scores</th><th>Mean / 5</th></tr></thead><tbody>'+rows+'</tbody></table></div><div class="table-foot">Rates and means are not additive. Select source data for definitions and sample lineage.</div></section>'
    example_links=''.join(f'<a href="/main?{esc(urlencode({**chosen,"example":str(i)}),quote=True)}#question">{label}</a>' for i,label in enumerate(('Completion rate','Regional satisfaction','Observed change','Unanswerable question')))
    guided_links=''.join(f'<a href="/guided?{esc(urlencode({**chosen,"case":case}),quote=True)}">{label}</a>' for case,label in (('completion','Completion example'),('satisfaction','Regional example'),('comparison','Period comparison'),('refusal','Refusal example')))
    hidden=''.join(f'<input type="hidden" name="{key}" value="{esc(val,quote=True)}">' for key,val in chosen.items())
    state='Model configured &middot; availability not probed.' if configured else 'Chat needs GPT configuration. Dashboard analytics are available.'
    agent=f'<section class="bi-panel question-panel" id="assistant"><div class="panel-head"><h2>Ask a question. Verify every number.</h2><small>Ask your data</small></div><p class="question-intro">Explore completion and satisfaction. Answers include the approved meaning, filters and calculation details for each result.</p><div class="agent-body"><form method="post" action="/ask" data-pending>{hidden}<label for="question">Your business question</label><textarea id="question" name="question" maxlength="2000" required rows="3" aria-describedby="question-scope" placeholder="What was the completion rate this month?">{esc(selected_question)}</textarea><div class="agent-actions"><small id="question-scope">{esc(survey)} &middot; {esc(month)} &middot; {esc(region)}</small><button type="submit">Ask assistant &nbsp; &rarr;</button></div><p id="request-status" class="request-status" role="status" aria-live="polite" hidden>Interpreting your question and validating the calculation. Please wait.</p></form><div class="example-links" aria-label="Try a question"><strong>Try a question:</strong>{example_links}</div><div class="agent-state">{state}</div><div class="guided-links"><strong>Guided examples · no model call:</strong>{guided_links}</div></div></section>'
    def options(values,current): return ''.join(f'<option value="{esc(key,quote=True)}"'+(' selected' if key==current else '')+'>'+esc(label)+'</option>' for key,label in values)
    filters='<aside class="filter-pane" aria-label="Dashboard filters"><div class="filter-title">Choose your view</div><form method="get" action="/main" class="filter-body">'
    for name,title,values in (
        ('survey','Survey',[('all','All surveys')]+[(str(s),'Survey '+str(s)) for s in data['surveys']]),
        ('month','Reporting month',[(m,datetime.strptime(m,'%Y-%m').strftime('%B %Y')) for m in reversed(data['months'])]),
        ('region','Region',[('all','All regions')]+[(r,r.title()) for r in data['regions']])):
        filters+=f'<div class="filter-field"><label for="filter-{name}">{title}</label><select id="filter-{name}" name="{name}">'+options(values,chosen[name])+'</select></div>'
    filters+='<button type="submit">Apply filters</button><a class="reset-link" href="/main">Reset</a></form>'
    filters+=f'<div class="filter-context"><strong>Current view</strong><span>{esc(survey)} &middot; {esc(month)} &middot; {esc(region)}</span><small>Reporting window: {period["start"][:10]} to {period["end"][:10]} UTC</small><small class="governance-note">Plain-language Q&amp;A &middot; approved definitions &middot; read-only validation &middot; calculation trace &middot; consistent reports &middot; unsupported questions declined</small></div></aside>'
    report_html=''.join(f'<a class="report-row" href="{esc(r["artifacts"]["html"]["href"],quote=True)}">Monthly survey report &nbsp; &#8599;<small>{r["period"]["start"][:10]} to {r["period"]["end"][:10]} UTC &middot; '+esc('All surveys' if r['scope']['survey']=='all' else 'Survey '+str(r['scope']['survey']))+'</small></a>' for r in reports)
    if not report_html: report_html='<p class="empty-note">No published reports.</p>'
    library=''.join(f'<div class="metric-entry"><strong>{esc(d["display_name"].replace("_"," ").title())}</strong> &middot; v{d["version"]}<p>{esc(d["meaning"])}</p><a href="#provenance">Definition and approval details</a></div>' for d in definitions)
    support='<div class="support-grid"><details class="bi-details" id="reports"><summary>Monthly reports</summary><div>'+report_html+'</div></details><details class="bi-details" id="metrics"><summary>Metric library</summary><div>'+library+'</div></details></div>'
    provenance='<details class="source-details" id="provenance"><summary>Definitions and calculation details &nbsp;&middot;&nbsp; every dashboard figure</summary><div>'+render_bundle(data['bundle'],'Dashboard source data')+'</div></details>'
    footer='<footer class="bi-footer"><span>AI-Powered Data Agent &nbsp;&middot;&nbsp; Survey intelligence</span><span>Consistent definitions &nbsp;&middot;&nbsp; UTC</span></footer>'
    return shell(content+'<div class="bi-body">'+filters+'<div class="canvas"><div class="kpi-grid">'+kpis+'</div>'+charts+insights+table+agent+support+provenance+'</div></div>'+footer,nonce=nonce)
