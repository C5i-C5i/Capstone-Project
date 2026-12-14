"""Synthetic test ports and fixtures; never a production embedding fallback."""
import importlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
from behavior_support import MissingBehavior, observed
from contract_support import ROOT

sys.path.insert(0,str(ROOT/'src'))

def capability(test,module,name):
    path=ROOT/'src/naive_rag'/(module+'.py')
    if not path.is_file():
        return lambda *a,**k: observed(test,MissingBehavior('naive_rag.'+module+'.'+name))
    function=getattr(importlib.import_module('naive_rag.'+module),name,None)
    if not callable(function):
        return lambda *a,**k: observed(test,MissingBehavior('naive_rag.'+module+'.'+name))
    return function

class Workspace(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
    def config(self):
        return capability(self,'configuration','from_environment')(self.root,environment={
            'OPENAI_API_KEY':'ARTIFICIAL_PROVIDER_SENTINEL',
            'OPENAI_MODEL':'explicit-test-model',
            'LOCAL_AGENT_API_KEY':'ARTIFICIAL_LOCAL_AGENT_CREDENTIAL_123456789'})
    def seed(self):
        return capability(self,'loading','seed_corpus')(self.root/'data/knowledge_base')
    def chunks(self):
        self.seed()
        documents=capability(self,'loading','load_documents')(self.root/'data/knowledge_base')
        return capability(self,'chunking','chunk_documents')(documents)

class FakeEmbedder:
    def __init__(self): self.calls=[]
    def embed(self,texts):
        self.calls.append(list(texts))
        return [[float(1+len(t)%7),float(1+sum(map(ord,t))%11),1.0] for t in texts]

class FakeCollection:
    def __init__(self,records=None,**kwargs): self.records=records or {};self.queries=[]
    def count(self): return len(self.records)
    def upsert(self,ids,documents,metadatas,embeddings):
        for values in zip(ids,documents,metadatas,embeddings):
            identifier,text,metadata,vector=values
            self.records[identifier]={'id':identifier,'text':text,'metadata':metadata,'vector':vector}
    def get(self,include=None):return {'ids':list(self.records)}
    def query(self,**kwargs):
        self.queries.append(kwargs)
        records=list(self.records.values())[:kwargs['n_results']]
        return {'ids':[[r['id'] for r in records]],'documents':[[r['text'] for r in records]],
                'metadatas':[[r['metadata'] for r in records]],'distances':[[i*.2 for i in range(len(records))]]}

class FakeClient:
    def __init__(self):self.collections={};self.creation=[]
    def get_or_create_collection(self,name,**kwargs):
        self.creation.append(kwargs);return self.collections.setdefault(name,FakeCollection())
    def get_collection(self,name,**kwargs):return self.collections[name]

def tiny_pdf(text):
    safe=text.replace('(','\\(').replace(')','\\)')
    stream=('BT /F1 12 Tf 72 720 Td ('+safe+') Tj ET').encode()
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
        b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream']
    data=b'%PDF-1.4\n';offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(data));data+=str(i).encode()+b' 0 obj\n'+obj+b'\nendobj\n'
    start=len(data);data+=b'xref\n0 6\n0000000000 65535 f \n'
    data+=b''.join(('%010d 00000 n \n'%offset).encode() for offset in offsets[1:])
    return data+b'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+str(start).encode()+b'\n%%EOF'

def metadata(source='policy.md'):
    return {'source':source,'document_sha256':'a'*64,'title':'Synthetic policy','policy_id':'SYN','version':'2',
            'effective_date':'2026-01-01','locator':'document','synthetic':True}
def match(number=1):
    return {'id':str(number)*64,'source_id':'S'+str(number),'text':'SYNTHETIC POLICY — DEMONSTRATION ONLY. Follow the fictional checklist.',
            'metadata':{**metadata(),'start':0,'end':80,'estimated_tokens':16,'chunker_version':'recursive-lexical-v1'},
            'distance':.1,'similarity':.9}
def completed(answer='Use the fictional checklist [S1].',sources=None):
    content=json.dumps({'answer':answer,'source_ids':['S1'] if sources is None else sources})
    return {'status':'completed','model':'explicit-test-model','output':[{'type':'message','content':[{'type':'output_text','text':content}]}]}

