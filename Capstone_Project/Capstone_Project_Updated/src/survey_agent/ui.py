"""Dashboard and chat controller; no analytical SQL or arithmetic lives here."""
from html import escape
import json
import os
import secrets
from urllib.parse import parse_qs,urlsplit,urlencode
from .charts import render_bundle
from .core import LABEL
from .dashboard import build,selection
from .dashboard_view import shell,render_dashboard
from .knowledge import ApprovalError,IntegrityError
from .demo_experience import answer_content

EXAMPLES=('What is the completion rate for the selected survey and month?',
          'Show satisfaction mean by region for the selected period.',
          'Describe the observed completion rate change against the previous month.',
          'What caused the satisfaction score to change?')


def render(response,nonce=None,mode='chat',question=None,context=None):
    back='/'
    if context:
        filters={'survey':str(context['survey']),'month':context['period']['start'][:7],'region':context.get('region','all')}
        back='/main?'+urlencode(filters)
    note='<p class="mode-note"><strong>Guided example</strong> · No model call. This example executes an explicit approved plan against the synthetic database.</p>' if mode=='guided' else ''
    if response.get('outcome')=='answer':
        content='<section class="answer-area"><p class="synthetic">Prototype · '+LABEL+'</p>'+note+answer_content(response['bundle'])+'</section>'
    else:
        message=response.get('message','Request unavailable.')
        if response.get('category')=='model_configuration_missing':
            message='Chat is not configured. Set OPENAI_API_KEY and OPENAI_MODEL in the server environment, then restart the server. Dashboard analytics remain available.'
        title={'clarification':'Clarify your question','refusal':'Outside the approved scope',
               'operational_error':'Request unavailable','validation_error':'Check your filters'}.get(response.get('outcome'),'Request status')
        help_text=''
        if response.get('outcome')=='clarification': help_text='Add the requested survey, dates or comparison details, then ask again.'
        elif response.get('reason')=='causal_claim': help_text='You can ask which periods or regions changed; this dataset cannot establish causation.'
        elif response.get('outcome')=='refusal': help_text='Try completion rate, completed responses or mean satisfaction within the covered dates.'
        content=f'<section class="answer-area"><h1>{title}</h1><p class="synthetic">Prototype · {LABEL}</p>{note}<div class="answer-state" role="status">{escape(message)}</div><p class="state-help">{escape(help_text)}</p></section>'
    if question is not None:
        hidden=''.join(f'<input type="hidden" name="{key}" value="{escape(val,quote=True)}">' for key,val in (filters.items() if context else []))
        content+=f'<section class="answer-area reuse-form"><form method="post" action="/ask" data-pending>{hidden}<label for="question">Refine your question</label><textarea id="question" name="question" maxlength="2000" required rows="3">{escape(question[:2000])}</textarea><button type="submit">Ask again</button><p id="request-status" class="request-status" role="status" aria-live="polite" hidden>Checking your question and approved data. Please wait.</p></form></section>'
    return shell(f'<a class="back-link" href="{escape(back,quote=True)}">&larr; Back to analysis</a>'+content,nonce=nonce)


def page(method,path,body,headers,connection,registry):
    from .api import handle,POLICY
    nonce=secrets.token_urlsafe(24)
    normalized={k.lower():v for k,v in headers.items()}
    response_headers={'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store',
                      'X-Content-Type-Options':'nosniff','Content-Security-Policy':POLICY+f"; connect-src 'self'; script-src 'nonce-{nonce}'"}
    def reply(status,html): return {'status':status,'body':html,'headers':response_headers}
    def invalid(status,message='Invalid request.'):
        return reply(status,render({'outcome':'validation_error','message':message},nonce=nonce))
    def fields(raw):
        parsed=parse_qs(raw,keep_blank_values=True,strict_parsing=True,max_num_fields=5)
        if any(len(v)!=1 for v in parsed.values()): raise ValueError('Duplicate form field')
        return {k:v[0] for k,v in parsed.items()}
    if normalized.get('origin') and normalized['origin'] not in registry.get('origins',()):
        return invalid(403,'This page address does not match the configured application address. Return to the application home page.')
    if len(body)>16384: return invalid(413)
    parts=urlsplit(path)
    if parts.scheme or parts.netloc or parts.fragment: return invalid(400)
    if method=='GET' and parts.path=='/guided' and not body:
        from .guided import answer as guided_answer
        try:
            filters=fields(parts.query); case=filters.pop('case','completion')
            response=guided_answer(case,filters,connection,registry)
            context=selection(connection,filters)['scope'] if case!='refusal' else None
            return reply(200 if response['outcome']!='operational_error' else 503,render(response,nonce=nonce,mode='guided',context=context))
        except (ValueError,KeyError): return invalid(400,'Select a supported guided example and filters.')
    if method=='POST' and path=='/ask':
        if normalized.get('content-type','').split(';',1)[0]!='application/x-www-form-urlencoded': return invalid(415)
        try:
            form=fields(body.decode('utf-8'))
            if 'question' not in form or set(form)-{'question','survey','month','region'}: return invalid(400)
            request={'question':form.pop('question')}
            if form: request['context']=selection(connection,form)['scope']
        except (UnicodeError,ValueError): return invalid(400)
        result=handle('POST','/v1/chat',json.dumps(request).encode(),
                      {'Content-Type':'application/json',**({'Origin':normalized['origin']} if 'origin' in normalized else {})},connection,registry)
        response_headers['X-Request-ID']=result['headers']['X-Request-ID']
        return reply(result['status'],render(result['body'],nonce=nonce,question=request['question'],context=request.get('context')))
    if method!='GET' or body: return invalid(405 if method!='GET' else 400)
    if parts.path=='/': return reply(200,__import__('survey_agent.cinema',fromlist=['welcome_page']).welcome_page())
    if parts.path!='/main': return invalid(404)
    try:
        filters=fields(parts.query) if parts.query else {}
        example=filters.pop('example',None)
        if example is not None and example not in ('0','1','2','3'): return invalid(400)
        data=build(connection,registry,filters)
    except ApprovalError:
        return reply(503,render({'outcome':'operational_error','message':'Dashboard metrics require current data-owner approval. No figures were published.'}))
    except IntegrityError:
        return reply(503,render({'outcome':'operational_error','message':'The data or approved definitions could not be verified. No figures were published.'}))
    except (ValueError,KeyError):
        return invalid(400,'Select a supported survey, fully covered month and region.')
    except (OSError,TimeoutError):
        return reply(503,render({'outcome':'operational_error','message':'Dashboard calculation is unavailable. No partial figures were published.'}))
    reports=handle('GET','/v1/reports',connection=connection,registry=registry)
    metrics=handle('GET','/v1/metrics',connection=connection,registry=registry)
    # Audit failure suppresses numerical output, just as on the chat/API path.
    if any(result['status']>=500 for result in (reports,metrics)):
        return reply(503,render({'outcome':'operational_error','message':'Dashboard dependencies are unavailable. No figures were published.'}))
    definitions=metrics['body'].get('definitions',[])
    report_list=reports['body'].get('reports',[]) if reports['status']==200 else []
    configured=bool(os.environ.get('OPENAI_API_KEY') and os.environ.get('OPENAI_MODEL'))
    return reply(200,render_dashboard(data,report_list,definitions,configured,EXAMPLES[int(example)] if example is not None else '',nonce=nonce))
