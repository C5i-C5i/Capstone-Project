"""Floating assistant contracts; numerical behavior uses the existing oracle suite."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from survey_agent.dashboard_view import shell
from survey_agent.demo_experience import SCRIPT, STYLE
from survey_agent import ui


class FloatingAgentTests(unittest.TestCase):
    def test_launcher_and_native_dialog_are_accessible(self):
        html=shell('<section id="assistant"><form><textarea name="question"></textarea></form></section>',nonce='testnonce')
        self.assertTrue('id="agent-launcher"' in html,'Need floating agent launcher')
        self.assertTrue('aria-controls="agent-dialog"' in html)
        self.assertTrue('<dialog id="agent-dialog"' in html)
        self.assertTrue('aria-labelledby="agent-title"' in html)
        self.assertTrue('id="agent-close"' in html)
        self.assertTrue('id="agent-transcript"' in html)

    def test_voice_is_opt_in_and_has_fallbacks(self):
        for token in ('SpeechRecognition','webkitSpeechRecognition','isSecureContext',
                      'recognition.start()', 'recognition.abort()', 'not-allowed',
                      'audio-capture', 'no-speech', 'speech service', 'window.confirm',
                      'Review the transcript', 'maxLength'):
            self.assertTrue(token in SCRIPT,'Missing voice behavior: '+token)
        self.assertNotIn('MediaRecorder',SCRIPT)

    def test_popup_preserves_backend_boundary(self):
        for token in ('fetch(', 'URLSearchParams', "'/ask'", 'DOMParser',
                      '.answer-area', 'textContent', 'AbortController',
                      'showModal()', 'launcher.focus()', 'turn-', 'event.preventDefault()'):
            self.assertTrue(token in SCRIPT,'Missing popup behavior: '+token)
        self.assertNotIn('localStorage',SCRIPT)
        self.assertNotIn('OPENAI_API_KEY',SCRIPT)
        self.assertTrue('connect-src' in Path(ui.__file__).read_text(encoding='utf-8'))

    def test_styles_keep_mobile_and_print_usable(self):
        for token in ('.agent-launcher', '.agent-dialog::backdrop', '.agent-dialog[open]',
                      '.agent-turn', '.agent-printing', '100dvh', 'prefers-reduced-motion'):
            self.assertTrue(token in STYLE,'Missing widget style: '+token)
