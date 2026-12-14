"""Progressive, memory-only chat popup and opt-in browser dictation.

The server remains the sole source of analytical values and rendered evidence.
"""


def markup():
    return '''<button type="button" class="agent-launcher" id="agent-launcher" hidden aria-haspopup="dialog" aria-controls="agent-dialog" aria-expanded="false" aria-label="Open data assistant">
<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><rect x="5" y="8" width="22" height="18" rx="7" stroke="currentColor" stroke-width="2"/><path d="M16 4v4M12 21h8M2 15v5M30 15v5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="15" r="2" fill="currentColor"/><circle cx="20" cy="15" r="2" fill="currentColor"/></svg><span>Ask your data</span></button>
<dialog id="agent-dialog" class="agent-dialog" aria-labelledby="agent-title" aria-describedby="agent-description">
<header class="agent-header"><div><span class="agent-eyebrow">AI-POWERED DATA AGENT</span><h2 id="agent-title">Your analytics assistant</h2><p id="agent-description">Prototype · synthetic data · approved metrics only</p></div><button type="button" id="agent-close" aria-label="Close assistant" title="Close assistant">&#10005;</button></header>
<div class="agent-scroll" id="agent-scroll"><div class="agent-welcome"><span class="agent-spark" aria-hidden="true">✧</span><div><strong>What would you like to explore?</strong><p>Ask about completion, satisfaction or observed changes. Every answer includes its definition and calculation details.</p></div></div>
<p class="agent-memory-note">Each question uses the selected filters independently. This session stays in this page only.</p>
<div id="agent-transcript" aria-label="Conversation"></div><p id="agent-update" class="agent-update" role="status" aria-live="polite"></p><div id="agent-composer"></div></div></dialog>'''


STYLE='''
.agent-launcher[hidden]{display:none}.agent-launcher{position:fixed;right:28px;bottom:26px;z-index:30;display:flex;align-items:center;gap:11px;border:1px solid #818cf8;border-radius:28px;padding:13px 20px;background:#4338ca;color:white;box-shadow:0 10px 32px #312e8150;font-size:14px;font-weight:600}.agent-launcher svg{width:30px;height:30px;background:transparent;border:0}.agent-launcher:hover{background:#3730a3;transform:translateY(-2px)}
.agent-dialog{position:fixed;inset:auto 22px 22px auto;margin:0;padding:0;width:min(740px,calc(100vw - 44px));max-width:none;height:min(850px,calc(100dvh - 44px));max-height:calc(100dvh - 44px);border:1px solid #cbd1ee;border-radius:24px;background:#f7f8ff;color:#172340;box-shadow:0 24px 90px #121c3655;overflow:hidden}.agent-dialog[open]{display:flex;flex-direction:column;animation:agent-enter .2s ease-out}.agent-dialog::backdrop{background:#15213b45}.agent-header{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;padding:21px 24px;background:#182344;color:white;border-bottom:1px solid #3a4668;flex-shrink:0}.agent-eyebrow{font-size:10px;letter-spacing:1.8px;color:#bdc9ff;font-weight:600}.agent-header h2{font-size:21px;letter-spacing:-.4px;margin:6px 0}.agent-header p{color:#d0daf1;margin:0;font-size:11px}.agent-header button{padding:8px 12px;background:#2e3b61;color:white;border:1px solid #5b698f;border-radius:10px;font-size:17px}.agent-header button:hover{background:#455780}.agent-scroll{min-height:0;overflow:auto;overscroll-behavior:contain;padding:22px;scrollbar-gutter:stable}.agent-welcome{display:flex;align-items:flex-start;gap:13px;padding:17px;background:white;border:1px solid #dbe3f1;border-radius:17px}.agent-spark{display:grid;place-items:center;flex-shrink:0;background:#e9eaff;color:#4338ca;width:42px;height:42px;border-radius:13px;font-size:27px}.agent-welcome strong{font-size:16px}.agent-welcome p{font-size:13px;color:#52617b;line-height:1.6;margin:6px 0 0}.agent-memory-note{font-size:11px;color:#52617b;line-height:1.6;margin:13px 4px}.agent-update{font-size:12px;color:#3730a3;margin:12px 3px}.agent-update:empty{display:none}
.agent-dialog .question-panel{margin:0;background:white;border:1px solid #cbd1ee;border-radius:17px;box-shadow:0 8px 24px #23346408;animation:none}.agent-dialog .question-panel .panel-head{padding:18px 18px 6px}.agent-dialog .question-panel .panel-head h2{font-size:17px;letter-spacing:-.3px}.agent-dialog .question-panel .panel-head small,.agent-dialog .question-intro{display:none}.agent-dialog .question-panel .agent-body{padding:0 18px 18px}.agent-dialog .question-panel textarea{min-height:88px;font-size:14px;padding:13px}.agent-dialog .agent-actions{flex-wrap:wrap;gap:12px}.agent-dialog .agent-actions small{font-size:11px}.agent-dialog .example-links a{font-size:11px;padding:7px 9px}.agent-dialog .example-links strong{font-size:12px}.agent-dialog .enterprise-capabilities small{flex-basis:100%;line-height:1.5}.agent-dialog .guided-links{font-size:11px}.agent-dialog .guided-links strong{flex-basis:100%}.agent-dialog .agent-state{font-size:11px}
.agent-turn{margin:18px 0}.agent-question{background:#4338ca;color:white;border-radius:17px 17px 4px 17px;padding:13px 16px;margin:0 0 13px 35px;font-size:14px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere}.agent-question::before{content:"You";display:block;color:#e0e7ff;font-size:10px;font-weight:600;margin-bottom:4px;text-transform:uppercase;letter-spacing:1px}.agent-dialog .answer-area{padding:18px;margin:0;border-radius:17px;animation:none;overflow-wrap:anywhere}.agent-dialog .answer-intro{align-items:flex-start;flex-direction:column;gap:10px}.agent-dialog .answer-intro h1{font-size:22px}.agent-dialog .answer-kind{font-size:11px}.agent-dialog .answer-overview{grid-template-columns:1fr;gap:10px}.agent-dialog .answer-value{font-size:37px}.agent-dialog .answer-metric{padding:17px}.agent-dialog .meaning p{font-size:13px}.agent-dialog .answer-series{display:block;overflow:auto;font-size:12px}.agent-dialog .answer-advanced{padding:12px}.agent-dialog .answer-visual{padding:10px}.agent-dialog .answer-area .synthetic{font-size:10px;margin-bottom:15px}.voice-button[aria-pressed="true"]{background:#b42342;color:white;border-color:#b42342}.voice-status{display:block;font-size:12px;line-height:1.5;color:#4338ca;flex-basis:100%}.voice-status:empty{display:none}
@keyframes agent-enter{from{opacity:.4;transform:translateY(12px)}to{opacity:1;transform:none}}
@media(max-width:580px){.agent-dialog{inset:auto 8px 8px;width:calc(100vw - 16px);height:calc(100dvh - 16px);max-height:calc(100dvh - 16px);border-radius:20px}.agent-header{padding:18px}.agent-header h2{font-size:19px}.agent-scroll{padding:13px}.agent-launcher{right:17px;bottom:17px;padding:12px 16px}.agent-launcher span{display:none}.agent-question{margin-left:20px}.agent-dialog .question-panel .agent-body{padding:0 14px 15px}}
@media(prefers-reduced-motion:reduce){.agent-dialog[open]{animation:none}.agent-launcher{transition:none}.agent-launcher:hover{transform:none}}
@media print{.agent-launcher{display:none!important}body.agent-printing .bi-header,body.agent-printing .bi-layout,body.agent-printing .agent-header{display:none!important}body.agent-printing .agent-dialog{position:static;display:block;width:100%;height:auto;max-height:none;border:0;box-shadow:none;overflow:visible}body.agent-printing .agent-scroll{padding:0;overflow:visible}body.agent-printing .agent-scroll>*:not(#agent-transcript){display:none!important}body.agent-printing .agent-turn:not(.agent-print-target){display:none!important}.agent-print-target .answer-actions{display:none!important}}
'''


SCRIPT='''
(function() {
  'use strict';
  var launcher=document.getElementById('agent-launcher');
  var dialog=document.getElementById('agent-dialog');
  var assistant=document.getElementById('assistant');
  var textarea=document.querySelector('textarea[name="question"]');
  var form=textarea ? textarea.closest('form') : null;
  var voice=document.querySelector('[data-voice]');
  var voiceStatus=document.getElementById('voice-status');
  var recognition=null, acceptingVoice=false, listening=false, busy=false;
  var transcript=document.getElementById('agent-transcript');
  var update=document.getElementById('agent-update');
  var scroll=document.getElementById('agent-scroll');
  var sequence=0;
  function sayVoice(message) { if (voiceStatus) voiceStatus.textContent=message; }
  function resetVoice() {
    listening=false;
    if (textarea) textarea.readOnly=false;
    if (voice) { voice.setAttribute('aria-pressed','false'); voice.textContent='🎙 Voice'; }
  }
  function stopVoice() {
    acceptingVoice=false;
    if (recognition) { try { recognition.abort(); } catch (_) {} }
    resetVoice();
  }
  var Recognition=window.SpeechRecognition || window.webkitSpeechRecognition;
  if (voice && textarea && Recognition && window.isSecureContext) {
    voice.disabled=false;
    voice.title='Dictate a question; review it before sending';
    sayVoice('Voice available. Click Voice to dictate, then review before sending.');
    voice.addEventListener('click',function() {
      if (busy) return;
      if (listening && recognition) { recognition.stop(); sayVoice('Finishing dictation…'); return; }
      if (!window.confirm('Voice dictation may send audio to your browser’s speech service. This app does not store audio. Use synthetic demo questions only. Continue?')) return;
      var base=textarea.value, finalParts={};
      try {
        recognition=new Recognition();
        recognition.lang='en-US'; recognition.continuous=false; recognition.interimResults=false;
        acceptingVoice=true; listening=true; textarea.readOnly=true;
        voice.setAttribute('aria-pressed','true'); voice.textContent='■ Stop';
        sayVoice('Starting microphone… Allow microphone access if your browser asks.');
        recognition.onstart=function() { if (acceptingVoice) sayVoice('Listening… Speak your question, then click Stop.'); };
        recognition.onresult=function(event) {
          if (!acceptingVoice) return;
          for (var i=event.resultIndex;i<event.results.length;i++) {
            if (event.results[i].isFinal) finalParts[i]=event.results[i][0].transcript;
          }
          var dictated=Object.keys(finalParts).sort(function(a,b){return Number(a)-Number(b);}).map(function(key){return finalParts[key];}).join(' ');
          var value=(base+(base && dictated ? ' ' : '')+dictated);
          var limit=textarea.maxLength>0 ? textarea.maxLength : 2000;
          textarea.value=value.slice(0,limit);
          sayVoice(value.length>limit ? 'Transcript reached the question limit. Review the transcript before sending.' : 'Review the transcript and click Ask assistant when ready.');
          textarea.dispatchEvent(new Event('input',{bubbles:true}));
        };
        recognition.onerror=function(event) {
          var messages={'not-allowed':'Microphone access was denied. Allow microphone access in browser settings, or type your question.',
            'service-not-allowed':'Speech recognition is blocked by your browser. Type your question.',
            'audio-capture':'No microphone is available. Check your microphone, or type your question.',
            'no-speech':'No speech was detected. Try Voice again, or type your question.',
            'network':'The browser speech service could not connect. Type your question or try again.',
            'aborted':'Dictation stopped. Your draft is preserved.'};
          if (acceptingVoice) sayVoice(messages[event.error] || 'Dictation is unavailable. You can still type your question.');
          acceptingVoice=false; resetVoice();
        };
        recognition.onend=function() { acceptingVoice=false; resetVoice(); if (voiceStatus && /Starting|Listening|Finishing/.test(voiceStatus.textContent)) sayVoice('Dictation ended. Review your draft before sending.'); };
        recognition.start();
      } catch (_) { acceptingVoice=false; resetVoice(); sayVoice('Microphone could not start. Check browser permissions, or type your question.'); }
    });
  } else if (voice) {
    voice.disabled=true; voice.title='Voice is unavailable in this browser or connection';
    sayVoice('Voice is unavailable here. Use a browser with speech recognition on localhost or HTTPS, or type your question.');
  }
  window.addEventListener('pagehide',stopVoice);
  if (form) form.addEventListener('submit',stopVoice);
  if (!launcher || !dialog || !assistant || typeof dialog.showModal!=='function') return;
  document.getElementById('agent-composer').append(assistant);
  document.body.append(dialog);
  launcher.hidden=false;
  function openBot() { if (!dialog.open) dialog.showModal(); launcher.setAttribute('aria-expanded','true'); textarea.focus(); }
  launcher.addEventListener('click',openBot);
  document.getElementById('agent-close').addEventListener('click',function(){dialog.close();});
  dialog.addEventListener('close',function(){stopVoice(); sayVoice('Dictation stopped. Your draft is preserved.'); launcher.setAttribute('aria-expanded','false'); launcher.focus();});
  // Native dialog Escape closes the modal and invokes the same cleanup.
  if (textarea.value || window.location.hash==='#question') openBot();
  function setBusy(value) {
    busy=value;
    form.setAttribute('aria-busy',String(value));
    form.querySelectorAll('button[type="submit"]').forEach(function(button){button.disabled=value;});
    if (voice) voice.disabled=value || !Recognition || !window.isSecureContext;
    var status=document.getElementById('request-status');
    if (status) { status.hidden=!value; status.textContent='Request submitted. Waiting for a verified response…'; }
  }
  async function requestAnswer(url, data, question) {
    if (busy) return;
    stopVoice(); setBusy(true); update.textContent='';
    var controller=new AbortController();
    var timer=window.setTimeout(function(){controller.abort();},45000);
    try {
      var target=new URL(url,window.location.href);
      if (target.origin!==window.location.origin || !['/ask','/guided'].includes(target.pathname)) throw new Error('Unsupported destination');
      var options={credentials:'same-origin',redirect:'error',signal:controller.signal,headers:{'Accept':'text/html'}};
      if (data) { options.method='POST'; options.headers['Content-Type']='application/x-www-form-urlencoded'; options.body=data; }
      var response=await fetch(target.href,options);
      if (response.status===401) {
        update.textContent='Local agent authentication is required. Use username agent and the local agent key in the browser authentication prompt, then retry. Your draft is preserved.';
        return;
      }
      if ((response.headers.get('Content-Type') || '').includes('application/json')) {
        var admission=await response.json();
        if (admission.category==='agent_configuration_missing') {
          update.textContent='Local agent chat is not configured. Set LOCAL_AGENT_API_KEY privately in the server environment and restart. Your draft is preserved.';
          return;
        }
        throw new Error('Request unavailable');
      }
      if (!(response.headers.get('Content-Type') || '').includes('text/html')) throw new Error('Unexpected response');
      var html=await response.text();
      if (html.length>4000000) throw new Error('Response too large');
      var parsed=new DOMParser().parseFromString(html,'text/html');
      var answer=parsed.querySelector('.answer-area:not(.reuse-form)');
      if (!answer) throw new Error('Answer unavailable');
      // Import only the server's escaped answer area; never execute returned scripts.
      answer.querySelectorAll('script,iframe,object,embed,form,link,style').forEach(function(node){node.remove();});
      var prefix='turn-'+(++sequence)+'-';
      var idMap={};
      answer.querySelectorAll('[id]').forEach(function(node){idMap[node.id]=prefix+node.id; node.id=prefix+node.id;});
      answer.querySelectorAll('a[href^="#"]').forEach(function(link){var id=link.getAttribute('href').slice(1); if (idMap[id]) link.setAttribute('href','#'+idMap[id]);});
      var turn=document.createElement('article'); turn.className='agent-turn';
      var bubble=document.createElement('p'); bubble.className='agent-question'; bubble.textContent=question;
      turn.append(bubble,document.importNode(answer,true)); transcript.append(turn);
      var removed=false;
      while (transcript.children.length>10) { transcript.firstElementChild.remove(); removed=true; }
      update.textContent=(removed ? 'Only the latest ten questions are shown. ' : '')+(response.ok ? 'Response ready. Definitions and calculation details are available in the answer.' : 'The server could not complete the request. Review the message; your draft is preserved.');
      if (response.ok && data) textarea.value='';
      turn.scrollIntoView({block:'start',behavior:'auto'});
    } catch (_) {
      update.textContent='Connection interrupted or timed out. The request may have reached the server. Your draft is preserved; you can retry manually.';
    } finally { window.clearTimeout(timer); setBusy(false); if (dialog.open) textarea.focus({preventScroll:true}); }
  }
  form.addEventListener('submit',function(event) {
    event.preventDefault();
    if (busy) return;
    if (!form.reportValidity()) return;
    requestAnswer('/ask',new URLSearchParams(new FormData(form)),textarea.value);
  });
  assistant.addEventListener('click',function(event){
    var link=event.target.closest('a');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    var url=new URL(link.href,window.location.href);
    if (url.origin!==window.location.origin) return;
    if (url.pathname==='/guided') { event.preventDefault(); requestAnswer(url.href,null,link.textContent+' · Guided example, no model call'); }
    else if (url.pathname==='/' && url.searchParams.has('example')) {
      var examples=['What is the completion rate for the selected survey and month?', 'Show satisfaction mean by region for the selected period.', 'Describe the observed completion rate change against the previous month.', 'What caused the satisfaction score to change?'];
      var index=url.searchParams.get('example');
      if (/^[0-3]$/.test(index)) {event.preventDefault(); textarea.value=examples[Number(index)]; textarea.focus();}
    }
  });
  transcript.addEventListener('click',function(event){
    var print=event.target.closest('[data-action="print"]');
    if (print) {
      document.querySelectorAll('.agent-print-target').forEach(function(node){node.classList.remove('agent-print-target');});
      print.closest('.agent-turn').classList.add('agent-print-target');
      document.body.classList.add('agent-printing'); window.print();
    }
  });
  window.addEventListener('afterprint',function(){document.body.classList.remove('agent-printing');});
})();
'''
