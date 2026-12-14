"""Presentation requirements without changing numerical oracles."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from survey_agent.demo_experience import STYLE
from survey_agent.dashboard_view import shell


class EnterprisePresentationTests(unittest.TestCase):
    def test_global_font_and_theme_tokens(self):
        self.assertIn('--font-ui:"Segoe UI"', STYLE)
        self.assertIn('font-family:var(--font-ui)!important', STYLE)
        self.assertIn('--accent:#4f46e5', STYLE)
        self.assertIn('prefers-reduced-motion', STYLE)

    def test_honest_capability_controls(self):
        html=shell('<form><textarea name="question"></textarea></form>',nonce='testnonce')
        self.assertIn('enterprise-capabilities',html)
        self.assertIn('Voice input is not enabled',html)
        self.assertIn('File ingestion is not enabled',html)
        self.assertGreaterEqual(html.count('disabled aria-describedby="capability-note"'),2)
