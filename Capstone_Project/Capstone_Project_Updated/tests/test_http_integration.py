"""Real loopback transport check, added before the server implementation."""

import json
from pathlib import Path
import threading
import urllib.error
import urllib.request
from unittest.mock import patch

from behavior_support import invoke,observed
from test_behavior_questions import FixtureBehaviorTest


class HTTPIntegrationTests(FixtureBehaviorTest):
    def setUp(self):
        import base64
        super().setUp()
        key='ARTIFICIAL_HTTP_AGENT_CREDENTIAL_123456789'
        configured=patch.dict('os.environ',{'LOCAL_AGENT_API_KEY':key})
        configured.start(); self.addCleanup(configured.stop)
        self.authorization='Basic '+base64.b64encode(('agent:'+key).encode()).decode()

    def test_published_docker_origin_is_allowed_but_foreign_origin_is_denied(self):
        with patch.dict('os.environ',{'SURVEY_PUBLIC_ORIGINS':'http://127.0.0.1:8765,http://localhost:8765','OPENAI_API_KEY':'','OPENAI_MODEL':''}):
            server=observed(self,invoke('api','make_server',database=self.path,catalog_dir=self.registry['storage_dir'],output_dir=Path(self.directory.name)/'origin-web',host='127.0.0.1',port=0))
            thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
            try:
                for origin,expected in (('http://127.0.0.1:8765',503),('http://localhost:8765',503),('https://synthetic-attacker.invalid',403)):
                    request=urllib.request.Request(f'http://127.0.0.1:{server.server_address[1]}/ask',data=b'question=Completion+rate%3F&survey=all&month=2026-09&region=all',headers={'Content-Type':'application/x-www-form-urlencoded','Origin':origin,'Authorization':self.authorization})
                    try: urllib.request.urlopen(request,timeout=5)
                    except urllib.error.HTTPError as error:
                        with error:
                            self.assertEqual(error.code,expected)
                            html=error.read().decode()
                            if expected==503:
                                self.assertIn('Chat is not configured',html)
                                self.assertNotIn('Invalid request.',html)
                    else: self.fail('Unconfigured model must not fabricate an answer')
            finally: server.shutdown(); thread.join(2); server.server_close()

    def test_real_http_health_and_invalid_request_without_live_model(self):
        server=observed(self,invoke("api","make_server",database=self.path,catalog_dir=self.registry["storage_dir"],
                                   output_dir=Path(self.directory.name)/"web",host="127.0.0.1",port=0))
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        base=f'http://127.0.0.1:{server.server_address[1]}'
        try:
            # Preserve Windows system variables needed by urllib/OpenSSL initialization.
            with patch.dict("os.environ",{"OPENAI_API_KEY":"","OPENAI_MODEL":""}):
                with urllib.request.urlopen(base+"/",timeout=5) as response:
                    html=response.read().decode()
                    self.assertIn("SYNTHETIC DATA",html)
                    self.assertIn('action="/ask"',html)
                    self.assertIn("Monthly reports",html)
                with urllib.request.urlopen(base+"/?survey=1&month=2026-08&region=north",timeout=5) as response:
                    html=response.read().decode()
                    self.assertEqual(response.status,200)
                    self.assertIn('August 2026',html)
                    self.assertIn('North region',html)
                form=urllib.request.Request(base+"/ask",data=b'question=Synthetic%3F',headers={"Content-Type":"application/x-www-form-urlencoded",'Authorization':self.authorization})
                try: urllib.request.urlopen(form,timeout=5)
                except urllib.error.HTTPError as error:
                    with error:
                        self.assertEqual(error.code,503)
                        self.assertIn("SYNTHETIC DATA",error.read().decode())
                else: self.fail("Unconfigured chat must not invent an answer")
                try: urllib.request.urlopen(base+"/v1/health",timeout=5)
                except urllib.error.HTTPError as error:
                    with error:
                        self.assertEqual(error.code,503)
                        body=json.loads(error.read())
                        self.assertEqual(body["status"],"not_ready")
                        self.assertEqual(body["checks"]["model_availability"],"not_probed")
                else: self.fail("Health must not claim configured chat without model/key")
                request=urllib.request.Request(base+"/v1/chat",data=b'{"question":"Synthetic?","sql":"SELECT 1"}',headers={"Content-Type":"application/json",'Authorization':self.authorization})
                try: urllib.request.urlopen(request,timeout=5)
                except urllib.error.HTTPError as error:
                    with error:
                        self.assertEqual(error.code,400)
                        self.assertEqual(error.headers["Cache-Control"],"no-store")
                        self.assertEqual(json.loads(error.read())["category"],"invalid_request")
                else: self.fail("Unknown SQL field must be rejected over actual HTTP")
        finally:
            server.shutdown(); thread.join(2); server.server_close()
