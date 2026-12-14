"""Exercise the real widget JavaScript in installed Edge, without live GPT/audio.

Browser recognition and transport are controlled test doubles. Server-rendered
answers come from actual approved SQLite computations. No package installation.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from survey_agent.api import make_server

SETUP='''
window.__calls=[]; window.__micStarts=0; window.__micAborts=0; window.__confirmed=0;
window.confirm=function(){window.__confirmed++;return true;};
window.print=function(){window.__printed=document.body.classList.contains('agent-printing');window.dispatchEvent(new Event('afterprint'));};
window.SpeechRecognition=class {
  constructor(){window.__speech=this;}
  start(){window.__micStarts++;if(this.onstart)this.onstart();}
  stop(){if(this.onend)this.onend();}
  abort(){window.__micAborts++;if(this.onend)this.onend();}
};
window.fetch=async function(url,options){
  window.__calls.push({url:url,body:options.body ? options.body.toString() : null});
  if(window.__reject)throw new Error('Simulated offline');
  if(window.__hold)await new Promise(function(resolve){window.__release=resolve;});
  return new Response(window.__answer,{status:200,headers:{'Content-Type':'text/html; charset=utf-8'}});
};
'''

TESTS='''
(async function(){
 var checks=[];
 function check(name,condition){if(!condition)throw new Error(name);checks.push(name);}
 function settle(){return new Promise(function(resolve){setTimeout(resolve,20);});}
 try {
  var launcher=document.getElementById('agent-launcher'),dialog=document.getElementById('agent-dialog');
  var textarea=document.querySelector('textarea[name="question"]'),form=textarea.closest('form');
  var voice=document.querySelector('[data-voice]');
  check('closed by default with visible icon',!dialog.open && !launcher.hidden);
  check('composer moved into popup',dialog.contains(document.getElementById('assistant')));
  check('no automatic microphone access',window.__micStarts===0);
  launcher.click(); check('icon opens modal and focuses question',dialog.open && document.activeElement===textarea);
  textarea.value='Synthetic demo';
  voice.click(); check('voice asks consent then starts',window.__confirmed===1 && window.__micStarts===1 && textarea.readOnly);
  var result=[{transcript:'completion rate'}];result.isFinal=true;
  window.__speech.onresult({resultIndex:0,results:[result]});
  check('dictation appends editable transcript without sending',textarea.value==='Synthetic demo completion rate' && window.__calls.length===0);
  voice.click(); check('stop releases draft editing',!textarea.readOnly && voice.getAttribute('aria-pressed')==='false');
  voice.click();document.getElementById('agent-close').click();await settle();
  check('close stops mic and restores focus',!dialog.open && window.__micAborts>0 && document.activeElement===launcher);
  launcher.click(); check('reopening preserves draft',textarea.value==='Synthetic demo completion rate');
  voice.click();window.__speech.onerror({error:'not-allowed'});
  check('permission denial explained',document.getElementById('voice-status').textContent.includes('denied') && !textarea.readOnly);
  window.__hold=true; form.requestSubmit();form.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));
  check('pending blocks duplicate requests',window.__calls.length===1 && form.getAttribute('aria-busy')==='true');
  check('selected filters sent to existing endpoint',window.__calls[0].url.endsWith('/ask') && window.__calls[0].body.includes('month=2026-09'));
  window.__hold=false;window.__release();await settle();
  check('answer stays in modal',dialog.open && document.querySelectorAll('.agent-turn').length===1 && form.getAttribute('aria-busy')==='false');
  check('real result retains SQL evidence',document.querySelector('.agent-turn .answer-advanced')!==null && document.querySelector('.agent-turn pre')!==null);
  check('SQL anchors are isolated from dashboard',document.querySelector('.agent-turn [id]').id.startsWith('turn-1-'));
  document.querySelector('.agent-turn [data-action="print"]').click();
  check('print isolates selected result',window.__printed && !document.body.classList.contains('agent-printing'));
  var example=document.querySelector('.example-links a');example.click();
  check('example fills question without navigation',textarea.value.includes('completion rate') && dialog.open);
  window.__reject=true;textarea.value='Preserve this synthetic question';form.requestSubmit();await settle();
  check('network failure preserves draft and explains retry',textarea.value==='Preserve this synthetic question' && document.getElementById('agent-update').textContent.includes('retry manually'));
  window.__reject=false;
  document.querySelector('.guided-links a').click();await settle();
  check('guided example appears inside popup',document.querySelectorAll('.agent-turn').length===2 && window.__calls.at(-1).url.includes('/guided'));
  for(var i=0;i<10;i++){textarea.value='Synthetic question '+i;form.requestSubmit();await settle();}
  check('memory bounded with explicit notice',document.querySelectorAll('.agent-turn').length===10 && document.getElementById('agent-update').textContent.includes('latest ten'));
  var ids=Array.from(document.querySelectorAll('[id]')).map(function(n){return n.id;});
  check('no duplicate DOM IDs',new Set(ids).size===ids.length);
  voice.click();result=[{transcript:'x'.repeat(2100)}];result.isFinal=true;window.__speech.onresult({resultIndex:0,results:[result]});
  check('dictation respects question length',textarea.value.length===2000);
  dialog.close();await settle();
  document.getElementById('browser-result').textContent=JSON.stringify({ok:true,checks:checks});
 }catch(error){document.getElementById('browser-result').textContent=JSON.stringify({ok:false,checks:checks,failed:error.message});}
})();
'''

FALLBACK_TESTS='''
(async function(){
 var checks=[];
 function check(name,condition){if(!condition)throw new Error(name);checks.push(name);}
 try {
  var voice=document.querySelector('[data-voice]');
  check('unsupported voice stays disabled',voice.disabled);
  check('typing fallback explained',document.getElementById('voice-status').textContent.includes('unavailable'));
  document.getElementById('agent-launcher').click();
  check('popup still opens without speech support',document.getElementById('agent-dialog').open);
  var textarea=document.querySelector('textarea[name="question"]');
  textarea.value='Typed synthetic question';
  check('typing remains available',!textarea.readOnly);
  document.getElementById('browser-result').textContent=JSON.stringify({ok:true,checks:checks});
 }catch(error){document.getElementById('browser-result').textContent=JSON.stringify({ok:false,checks:checks,failed:error.message});}
})();
'''


def main():
    browser=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
    if not browser.is_file(): raise SystemExit('Installed Edge not found; browser verification not run')
    for name in ('OPENAI_API_KEY','OPENAI_MODEL','SURVEY_RELEASE_MANIFEST'): os.environ.pop(name,None)
    database=ROOT/'data/synthetic.sqlite'
    before=hashlib.sha256(database.read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory(prefix='capstone-widget-') as directory:
        temp=Path(directory)
        server=make_server(database,ROOT/'knowledge/catalog',temp/'runtime',port=0)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        base=f'http://127.0.0.1:{server.server_address[1]}'
        try:
            with urllib.request.urlopen(base+'/main?survey=1&month=2026-09&region=all') as response:
                page=response.read().decode(); policy=response.headers['Content-Security-Policy']
            with urllib.request.urlopen(base+'/guided?case=completion&survey=1&month=2026-09') as response:
                answer=response.read().decode()
            nonce=re.search(r'<script nonce="([\w-]+)"',page)[1]
            fixture='window.__answer='+json.dumps(answer).replace('<','\\u003c')+';'+SETUP
            page=page.replace('<script nonce="'+nonce+'">','<script nonce="'+nonce+'">'+fixture,1)
            page=page.replace('</body>','<pre id="browser-result">PENDING</pre><script nonce="'+nonce+'">'+TESTS+'</script></body>')
            fallback=page.replace(SETUP,SETUP+'window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;').replace(TESTS,FALLBACK_TESTS)
            original=server.RequestHandlerClass
            class Harness(original):
                def dispatch(self):
                    if self.path in ('/browser-tests','/browser-fallback','/browser-noscript'):
                        raw=(fallback if self.path=='/browser-fallback' else page).encode();self.send_response(200)
                        self.send_header('Content-Type','text/html; charset=utf-8')
                        self.send_header('Content-Security-Policy',re.sub(r'script-src [^;]+',"script-src 'none'",policy) if self.path=='/browser-noscript' else policy)
                        self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
                    else: super().dispatch()
                do_GET=dispatch
            server.RequestHandlerClass=Harness
            records=[]
            from html import unescape
            modes=sys.argv[1:] or ('supported','unsupported','no-javascript')
            if any(mode not in ('supported','unsupported','no-javascript') for mode in modes): raise SystemExit('Unknown browser mode')
            for mode in modes:
                command=[str(browser),'--headless','--disable-gpu','--no-first-run',
                    '--no-default-browser-check','--disable-background-networking',
                    '--user-data-dir='+str(temp/('browser-'+mode)),'--dump-dom','--virtual-time-budget=12000']
                # Disable application scripts via CSP: Edge's dump-dom itself
                # produces no output with its engine-wide scriptEnabled=false.
                route={'supported':'/browser-tests','unsupported':'/browser-fallback','no-javascript':'/browser-noscript'}[mode]
                command.append(base+route)
                result=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',
                    errors='replace',timeout=55,creationflags=subprocess.CREATE_NO_WINDOW)
                match=re.search(r'<pre id="browser-result">(.*?)</pre>',result.stdout,re.S)
                if not match:
                    print('Browser diagnostic: '+json.dumps({'stdout_length':len(result.stdout),'prefix':result.stdout[:350],'stderr_tail':result.stderr[-1000:]}))
                    raise SystemExit('Browser did not return '+mode+' results; exit '+str(result.returncode))
                if mode=='no-javascript':
                    from html.parser import HTMLParser
                    class Location(HTMLParser):
                        inside=False
                        inline=False
                        launcher_hidden=False
                        def handle_starttag(self,tag,attrs):
                            values=dict(attrs)
                            if tag=='main': self.inside=True
                            if values.get('id')=='assistant': self.inline=self.inside
                            if values.get('id')=='agent-launcher': self.launcher_hidden='hidden' in values
                        def handle_endtag(self,tag):
                            if tag=='main': self.inside=False
                    location=Location();location.feed(result.stdout)
                    current={'ok':match[1]=='PENDING' and location.inline and location.launcher_hidden,
                        'checks':['application scripts blocked by CSP; inline native form remains visible; floating icon hidden']}
                else: current=json.loads(unescape(match[1]))
                current['mode']=mode;records.append(current)
                print(mode+': '+('OK' if current['ok'] else 'FAILED'),flush=True)
            record={'ok':all(r['ok'] for r in records),'runs':records}
            record.update(browser='Installed Microsoft Edge headless',recognition='mock; no audio captured',
                transport='mock fetch; actual SQLite guided answer HTML',database_unchanged=before==hashlib.sha256(database.read_bytes()).hexdigest())
            output=ROOT/'docs/evidence/floating-bot-browser.json'
            output.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
            print(json.dumps(record,indent=2))
            if not record['ok'] or not record['database_unchanged']: raise SystemExit(1)
        finally: server.shutdown();server.server_close();thread.join(timeout=3)


if __name__=='__main__': main()
