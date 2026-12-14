"""Additional test-first checks for the live adapter boundary and safe auditing."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from behavior_support import invoke, observed


class AdapterTests(unittest.TestCase):
    def test_json_mode_has_explicit_json_instruction_in_input(self):
        def transport(url,body,headers,timeout):
            context=json.loads(body['input'])
            self.assertEqual(context.get('output_instruction'),'Return JSON matching the ModelProposal schema.')
            return {'status':'completed','output':[{'type':'message','content':[{'type':'output_text','text':'{"action":"clarify","missing_fields":["period"]}'}]}]}
        with patch.dict(os.environ,{'OPENAI_API_KEY':'SYNTHETIC_TEST_ONLY','OPENAI_MODEL':'gpt-6-luna'},clear=True):
            observed(self,invoke('model','propose_from_environment',question='Synthetic question',catalog=[],transport=transport))

    def test_adapter_requires_environment_configuration(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(ValueError):
            observed(self,invoke("model","propose_from_environment",question="Synthetic question",catalog=[],transport=lambda *a: {}))

    def test_adapter_sends_one_bounded_request_without_result_numbers(self):
        calls=[]
        proposal={"action":"clarify","missing_fields":["period"]}
        def transport(url,body,headers,timeout):
            calls.append((url,body,headers,timeout))
            return {"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":json.dumps(proposal)}]}]}
        with patch.dict(os.environ,{"OPENAI_API_KEY":"ARTIFICIAL_SENTINEL_NOT_A_REAL_KEY","OPENAI_MODEL":"explicit-test-model"},clear=True):
            result=observed(self,invoke("model","propose_from_environment",question="Synthetic Survey 1 completion rate?",catalog=[],transport=transport))
        self.assertEqual(result,proposal); self.assertEqual(len(calls),1)
        url,body,headers,timeout=calls[0]
        self.assertEqual(url,"https://api.openai.com/v1/responses")
        self.assertEqual(body["model"],"explicit-test-model")
        self.assertFalse(body["store"])
        self.assertNotIn("ARTIFICIAL_SENTINEL",json.dumps(body))
        self.assertTrue(headers["Authorization"].startswith("Bearer "))
        self.assertLessEqual(timeout,30)

    def test_adapter_rejects_model_result_numbers(self):
        def transport(*args):
            return {"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":'{"action":"refuse","reason":"causal_claim","value":999}'}]}]}
        with patch.dict(os.environ,{"OPENAI_API_KEY":"ARTIFICIAL_SENTINEL_NOT_A_REAL_KEY","OPENAI_MODEL":"explicit-test-model"},clear=True), self.assertRaises(ValueError):
            observed(self,invoke("model","propose_from_environment",question="Synthetic question",catalog=[],transport=transport))

    def test_adapter_failure_is_sanitized_and_not_retried(self):
        calls=[]
        def transport(*args):
            calls.append(1); raise OSError("ARTIFICIAL_SENTINEL_NOT_A_REAL_KEY")
        with patch.dict(os.environ,{"OPENAI_API_KEY":"ARTIFICIAL_SENTINEL_NOT_A_REAL_KEY","OPENAI_MODEL":"explicit-test-model"},clear=True):
            try:
                result=invoke("model","propose_from_environment",question="Synthetic question",catalog=[],transport=transport)
                observed(self,result)
                self.fail("Expected a sanitized adapter failure")
            except ValueError as error:
                self.assertNotIn("ARTIFICIAL_SENTINEL",str(error))
        self.assertEqual(len(calls),1)


class AuditTests(unittest.TestCase):
    def test_audit_records_only_allowed_operational_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            observed(self,invoke("audit","write_record",directory=Path(directory),record={"request_id":"synthetic-audit","outcome":"refusal","category":"unsupported_scope","sql":"ARTIFICIAL_SENTINEL","question":"ARTIFICIAL_SENTINEL","api_key":"ARTIFICIAL_SENTINEL"}))
            text="".join(p.read_text(encoding="utf-8") for p in Path(directory).glob("*.jsonl"))
            self.assertIn("synthetic-audit",text)
            self.assertNotIn("ARTIFICIAL_SENTINEL",text)
            self.assertNotIn('"sql"',text)

    def test_audit_write_failure_is_not_reported_successful(self):
        with tempfile.TemporaryDirectory() as directory:
            blocked=Path(directory)/"blocked"; blocked.write_text("Synthetic test",encoding="utf-8")
            with self.assertRaises(OSError):
                observed(self,invoke("audit","write_record",directory=blocked,record={"request_id":"synthetic-audit","outcome":"answer"}))


class LocalAgentCredentialTests(unittest.TestCase):
    key = 'ARTIFICIAL_LOCAL_AGENT_CREDENTIAL_123456789'

    def test_credential_contract(self):
        from contract_support import ROOT,SchemaChecks
        from survey_agent.api import chat_admission
        for key,status in (('',503),(self.key,401)):
            with patch.dict(os.environ,{'LOCAL_AGENT_API_KEY':key}):
                response=chat_admission('POST','/v1/chat',{})
            SchemaChecks().named(response['body'],'OperationalError')
            self.assertEqual(response['headers'].get('X-Request-ID'),response['body']['request_id'])
        contract=json.loads((ROOT/'contracts/openapi.json').read_text())
        operation=contract['paths']['/v1/chat']['post']
        self.assertEqual(operation.get('security'),[{'localAgent':[]}])
        self.assertIn('401',operation['responses'])
        self.assertEqual(contract['components'].get('securitySchemes',{}).get('localAgent'),{'type':'http','scheme':'basic'})

    def test_credential_widget_messages(self):
        from survey_agent.chat_widget import SCRIPT
        self.assertIn('response.status===401',SCRIPT)
        self.assertIn('agent_configuration_missing',SCRIPT)
        self.assertIn('Local agent authentication is required',SCRIPT)

    def test_existing_loader_accepts_local_key_without_echo(self):
        import contextlib
        import io
        from survey_agent.local_environment import load
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, '.env').write_text('LOCAL_AGENT_API_KEY='+self.key+'\n', encoding='utf-8')
            environment={}; output=io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                loaded=load(directory, environment)
            self.assertEqual(environment.get('LOCAL_AGENT_API_KEY'), self.key)
            self.assertIn('LOCAL_AGENT_API_KEY', loaded)
            self.assertNotIn(self.key, output.getvalue())
            environment['LOCAL_AGENT_API_KEY']='ARTIFICIAL_PROCESS_VALUE_1234567890'
            load(directory, environment)
            self.assertEqual(environment['LOCAL_AGENT_API_KEY'],'ARTIFICIAL_PROCESS_VALUE_1234567890')

    def exchange(self, configured, authorization=None, path='/v1/chat'):
        import base64
        import threading
        import urllib.request
        import urllib.error
        from survey_agent import api
        # Patch only startup verification. Dispatch must authenticate before any dependency access.
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {'LOCAL_AGENT_API_KEY': configured}), patch('survey_agent.release.verify'):
            server=api.make_server(Path(directory)/'absent.sqlite', directory, directory, port=0)
            thread=threading.Thread(target=server.serve_forever, daemon=True); thread.start()
            headers={'Content-Type':'application/json'}
            if authorization is not None:
                headers['Authorization']=authorization if authorization.startswith(('Basic ', 'Bearer ')) else 'Basic '+base64.b64encode(('agent:'+authorization).encode()).decode()
            request=urllib.request.Request('http://127.0.0.1:'+str(server.server_address[1])+path,data=b'{}',headers=headers)
            try:
                with patch.object(api,'load_catalog', side_effect=OSError('dependency unavailable')) as dependency, patch.object(api.Handler if hasattr(api,'Handler') else api.BaseHTTPRequestHandler,'log_message') as logger:
                    try: response=urllib.request.urlopen(request, timeout=5)
                    except urllib.error.HTTPError as error: response=error
                    with response:
                        status=response.status; payload=response.read().decode(); challenge=response.headers.get('WWW-Authenticate')
                    self.assertNotIn(self.key,payload)
                    self.assertNotIn(authorization or self.key,payload)
                    self.assertNotIn(self.key,repr(logger.call_args_list))
                    return status,json.loads(payload),challenge,dependency.call_count
            finally:
                server.shutdown(); thread.join(2); server.server_close()

    def test_http_chat_missing_configuration_fails_closed(self):
        for value in ('', 'short', 'replace_with_your_local_agent_key', 'a'*129, 'é'*40):
            for path in ('/ask','/v1/chat'):
                status,body,_,calls=self.exchange(value,path=path)
                self.assertEqual(status,503)
                self.assertEqual(body.get('category'),'agent_configuration_missing')
                self.assertEqual(calls,0)

    def test_http_chat_requires_valid_credential_before_dependencies(self):
        for path in ('/ask','/v1/chat'):
            for value in (None,'ARTIFICIAL_WRONG_CREDENTIAL_123456789','Basic malformed','Bearer '+self.key):
                status,body,challenge,calls=self.exchange(self.key,value,path)
                self.assertEqual(status,401)
                self.assertEqual(body.get('category'),'agent_authentication_required')
                self.assertTrue(challenge.startswith('Basic '))
                self.assertEqual(calls,0)
            status,body,_,calls=self.exchange(self.key,self.key,path)
            self.assertEqual(calls,1)
            self.assertEqual(body.get('category'),'snapshot_unavailable')

    def test_http_chat_rotation_rejects_old_key(self):
        replacement='ARTIFICIAL_REPLACEMENT_CREDENTIAL_987654321'
        status,_,_,calls=self.exchange(replacement,self.key)
        self.assertEqual((status,calls),(401,0))
        _,body,_,calls=self.exchange(replacement,replacement)
        self.assertEqual(calls,1)
        self.assertEqual(body.get('category'),'snapshot_unavailable')
