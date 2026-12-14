"""SP-12 closed generation/chunk consumer contracts, before application code."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from contract_support import SchemaChecks,ContractError,ROOT

class NaiveContractTests(unittest.TestCase):
    def setUp(self):
        self.checks=SchemaChecks()
        self.schema=json.loads((ROOT/'contracts/naive-rag.schema.json').read_text())
        self.checks.documents['naive-rag.schema.json']=self.schema

    def validate(self,value,name):
        self.checks.validate(value,self.schema['$defs'][name],'naive-rag.schema.json')

    def test_schema_vocabulary_and_references(self):
        self.checks.lint(self.schema,'naive-rag.schema.json')

    def test_generation_positive_and_negative(self):
        self.validate({'answer':'Fictional admission requires a checklist [S1].','source_ids':['S1']},'Generation')
        for value in ({'answer':'Bad [S9]','source_ids':['S9']},{'answer':'','source_ids':[]},{'answer':'Text','source_ids':[],'sql':'DROP TABLE x'},{'answer':'Text','source_ids':['S1','S1']}):
            with self.assertRaises(ContractError): self.validate(value,'Generation')

    def test_chunk_metadata_is_closed_and_synthetic(self):
        metadata={'source':'admission.md','document_sha256':'a'*64,'title':'Synthetic admission','policy_id':'ADM','version':'2','effective_date':'2026-01-01','locator':'document','synthetic':True,'start':0,'end':20,'estimated_tokens':4,'chunker_version':'recursive-lexical-v1'}
        value={'id':'b'*64,'text':'Synthetic policy text','metadata':metadata}
        self.validate(value,'Chunk')
        for key,changed in [('synthetic',False),('estimated_tokens',801),('api_key','ARTIFICIAL_SENTINEL')]:
            bad=deepcopy(value);bad['metadata'][key]=changed
            with self.assertRaises(ContractError): self.validate(bad,'Chunk')
