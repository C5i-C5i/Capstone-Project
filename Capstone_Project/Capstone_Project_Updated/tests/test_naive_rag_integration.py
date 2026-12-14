"""Actual Chroma, Streamlit and application-boundary checks for SP-12."""
import json
import os
from pathlib import Path
import runpy
from unittest.mock import patch
from naive_support import Workspace,capability,FakeEmbedder,FakeCollection,metadata,match,ROOT
from behavior_support import observed,MissingBehavior

class NaiveIntegrationTests(Workspace):
    def test_real_chroma_top_four_known_vectors(self):
        retrieve=capability(self,'retrieval','retrieve')
        with self.assertRaises(ValueError):retrieve('Synthetic',FakeCollection(),FakeEmbedder())
        import chromadb
        from chromadb.config import Settings
        client=chromadb.PersistentClient(path=str(self.root/'vectors'),settings=Settings(anonymized_telemetry=False))
        self.addCleanup(client.close)
        collection=client.create_collection('known-vectors',embedding_function=None,configuration={'hnsw':{'space':'cosine'}})
        identifiers=['first','second','third','fourth','fifth']
        collection.upsert(ids=identifiers,documents=['Synthetic '+name for name in identifiers],
            embeddings=[[1.,0.,0.],[.8,.2,0.],[.5,.5,0.],[0.,1.,0.],[-1.,0.,0.]],
            metadatas=[metadata(name+'.md') for name in identifiers])
        embedder=FakeEmbedder()
        def vector(texts):embedder.calls.append(texts);return [[1.,0.,0.]]
        embedder.embed=vector
        results=retrieve('Exact raw synthetic question',collection,embedder)
        self.assertEqual([r['id'] for r in results],identifiers[:4])
        self.assertEqual(embedder.calls,[['Exact raw synthetic question']])
        self.assertAlmostEqual(results[2]['similarity'],2**-.5,places=5)

    def test_real_chroma_persistence(self):
        ingest=capability(self,'indexing','ingest');self.seed();settings=self.config();embedder=FakeEmbedder()
        one=ingest(settings,embedder=embedder)
        collection,manifest=capability(self,'indexing','open_index')(settings)
        self.addCleanup(collection.close)
        self.assertEqual(collection.count(),9);self.assertEqual(manifest['snapshot'],one['snapshot'])
        ids=collection.get(include=['documents','metadatas'])
        self.assertEqual(len(ids['ids']),9);self.assertTrue(all(m['synthetic'] for m in ids['metadatas']))
        two=ingest(settings,embedder=embedder);self.assertTrue(two['reused']);self.assertEqual(len(embedder.calls),1)

    def test_naive_mode_isolated_from_metric_path(self):
        ask=capability(self,'service','ask')
        with patch('survey_agent.compiler.compute',side_effect=AssertionError('No metric access')):
            response=ask('Someone is not breathing',None)
        self.assertEqual(response['outcome'],'emergency')
        for path in (ROOT/'src/naive_rag').glob('*.py'):
            text=path.read_text()
            self.assertNotIn('sqlite3',text);self.assertNotIn('survey_agent.compiler',text)

    def test_start_preserves_survey_default(self):
        source=(ROOT/'start.py').read_text()
        self.assertIn("'--rag'",source)
        self.assertIn("make_server",source)
        self.assertTrue((ROOT/'naive.py').is_file(),'Missing verified root CLI wrapper')

    def test_black_text_theme_and_control_states(self):
        from survey_agent.dashboard_view import shell
        html=shell('<section id="assistant"><textarea></textarea></section>')
        self.assertIn('--ui-text:#000000',html)
        self.assertIn('--ui-muted:#000000',html)
        self.assertIn('BLACK_TEXT_STYLE', (ROOT/'src/survey_agent/dashboard_view.py').read_text())
        self.assertIn('outline:3px solid var(--ui-primary)',html)

    def test_streamlit_chat_and_clear_history(self):
        path=ROOT/'streamlit_app.py'
        if not path.is_file():observed(self,MissingBehavior('Streamlit chat, citations, evidence and clear-history behavior'))
        from streamlit.testing.v1 import AppTest
        key='ARTIFICIAL_LOCAL_AGENT_CREDENTIAL_123456789'
        environment={'LOCAL_AGENT_API_KEY':key,'OPENAI_API_KEY':'ARTIFICIAL_PROVIDER_SENTINEL','OPENAI_MODEL':'explicit-test-model'}
        fake={'outcome':'answer','answer':'Use the fictional checklist [S1].','citations':[{'source_id':'S1','source':'policy.md','title':'Synthetic policy','version':'1','locator':'document','chunk_id':'a'*64,'excerpt':'Synthetic checklist'}],
              'contexts':[match()],'latency_ms':{'total':1.0},'request_id':'synthetic-ui','synthetic':True}
        with patch.dict(os.environ,environment),patch('naive_rag.service.ask',return_value=fake):
            app=AppTest.from_file(str(path),default_timeout=15).run()
            app.text_input(key='local_agent_password').set_value(key)
            app.button(key='authenticate').click().run()
            self.assertEqual(len(app.exception),0)
            self.assertGreater(len(app.chat_input),0)
            app.chat_input[0].set_value('Synthetic admission checklist?').run()
            self.assertEqual(len(app.exception),0)
            self.assertEqual(len(app.session_state['rag_history']),1)
            self.assertTrue(any('Retrieved context' in e.label for e in app.expander))
            app.button(key='clear_history').click().run()
            self.assertEqual(app.session_state['rag_history'],[])

    def test_streamlit_authentication_boundary(self):
        path=ROOT/'streamlit_app.py'
        if not path.is_file():observed(self,MissingBehavior('Streamlit authentication before provider access'))
        from streamlit.testing.v1 import AppTest
        with patch.dict(os.environ,{'LOCAL_AGENT_API_KEY':'ARTIFICIAL_LOCAL_AGENT_CREDENTIAL_123456789'}),patch('naive_rag.service.ask') as ask:
            app=AppTest.from_file(str(path),default_timeout=15).run()
            self.assertEqual(len(app.chat_input),0)
            app.text_input(key='local_agent_password').set_value('incorrect')
            app.button(key='authenticate').click().run()
            self.assertEqual(len(app.chat_input),0);ask.assert_not_called()

    def test_naive_documentation_links_and_limits(self):
        for name in ('architecture-naive.md','limitations-naive.md'):
            self.assertTrue((ROOT/'docs'/name).is_file(),'Missing naive RAG documentation '+name)
        text=(ROOT/'docs/limitations-naive.md').read_text().lower()
        for term in ('exact-term','no decomposition','no quality gate','no correction','independent chunks','retrieval errors','similarity'):
            self.assertIn(term,text)

