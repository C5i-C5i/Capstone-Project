"""Local synthetic policy Q&A, deliberately naive RAG."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
import streamlit as st
from naive_rag.configuration import from_environment,authenticated
from naive_rag import service

st.set_page_config(page_title='Synthetic Policy RAG',layout='wide')
st.markdown('<style>@layer blacktext {html,body,[data-testid="stApp"] * {color:#000000!important} button,input,textarea {background-color:#ffffff!important} ::placeholder {color:#000000!important;opacity:1}}</style>',unsafe_allow_html=True)
st.title('Synthetic policy document assistant')
st.caption('Documents -> chunks -> embeddings -> vector top 4 -> GPT with citations')
st.warning('Synthetic demonstration only. Never enter real patient information. Not for diagnosis, treatment or emergencies. Similarity is not a relevance guarantee.')
try:settings=from_environment(ROOT)
except ValueError:
    st.error('Invalid private model configuration.');st.stop()
if not authenticated(settings,st.session_state.get('rag_auth','')):
    st.text_input('Local agent key',type='password',key='local_agent_password')
    if st.button('Sign in',key='authenticate'):
        supplied=st.session_state.get('local_agent_password','')
        if authenticated(settings,supplied):
            st.session_state['rag_auth']=supplied
            st.rerun()
        else:st.error('Configure a valid local agent key and enter it to continue.')
    st.stop()
st.session_state.setdefault('rag_history',[])
if st.button('Clear history',key='clear_history'):
    st.session_state['rag_history']=[]
st.caption('History is display-only; each raw question is retrieved independently. Ingest the reviewed corpus using naive.py before asking questions.')

def show(result):
    st.text(result['answer'])
    st.caption('Outcome: '+result['outcome']+' | Latency (ms): '+str(result.get('latency_ms',{})))
    for citation in result.get('citations',[]):
        with st.expander('Citation '+citation['source_id']):
            st.text(' | '.join(str(citation.get(k,'')) for k in ('source','title','version','locator','chunk_id')))
            st.text(citation.get('excerpt',''))
    with st.expander('Retrieved context ('+str(len(result.get('contexts',[])))+')'):
        st.caption('Cosine similarity = 1 - distance; can be negative. It is not confidence or probability.')
        for context in result.get('contexts',[]):
            st.text(str({'source_id':context['source_id'],'metadata':context['metadata'],'distance':context['distance'],'similarity':context['similarity']}))
            st.text(context['text'])
for item in st.session_state['rag_history']:
    with st.chat_message('user'):st.text(item['question'])
    with st.chat_message('assistant'):show(item['result'])
question=st.chat_input('Ask about a synthetic policy')
if question:
    with st.chat_message('user'):st.text(question)
    with st.chat_message('assistant'):
        with st.spinner('Retrieving synthetic evidence...'):
            result=service.ask(question,settings,trace_path=ROOT/'data/runtime/naive-trace.jsonl')
        show(result)
    st.session_state['rag_history']=(st.session_state['rag_history']+[{'question':question,'result':result}])[-20:]
