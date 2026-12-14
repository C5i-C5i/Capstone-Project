"""Archive security tests use artificial credentials in disposable repositories."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]


class DemoArchiveTests(unittest.TestCase):
    def packager(self):
        path=ROOT/'scripts/package_demo.py'
        self.assertTrue(path.is_file(),'Missing safe archive builder')
        spec=importlib.util.spec_from_file_location('package_demo',path)
        module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        return module

    def test_archive_excludes_secrets_and_includes_placeholder(self):
        module=self.packager()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'src/survey_agent').mkdir(parents=True)
            (root/'src/survey_agent/app.py').write_text('print("synthetic prototype")')
            (root/'.env').write_text('OPENAI_API_KEY=SYNTHETIC_PRIVATE_SENTINEL')
            (root/'src/survey_agent/.env').write_text('OPENAI_API_KEY=SYNTHETIC_PRIVATE_SENTINEL')
            (root/'.env.example').write_text('OPENAI_API_KEY=replace_with_your_new_key\nOPENAI_MODEL=gpt-6-luna\n')
            (root/'README.md').write_text('Synthetic prototype')
            (root/'data/runtime').mkdir(parents=True)
            (root/'data/runtime/log.json').write_text('SYNTHETIC_PRIVATE_SENTINEL')
            output=root/'dist/demo.zip'; module.build(root,output)
            with zipfile.ZipFile(output) as archive:
                names=archive.namelist(); contents=b''.join(archive.read(name) for name in names)
            self.assertIn('.env.example',names)
            self.assertIn('src/survey_agent/app.py',names)
            self.assertFalse(any(name.endswith('/.env') or name=='.env' or 'runtime/' in name for name in names))
            self.assertNotIn(b'SYNTHETIC_PRIVATE_SENTINEL',contents)

    def test_archive_rejects_key_in_source(self):
        module=self.packager()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'src').mkdir()
            # Artificial key-shaped sentinel only; no real credential.
            (root/'src/unsafe.py').write_text('secret="sk-proj-'+('x'*40)+'"')
            with self.assertRaises(ValueError): module.build(root,root/'dist/demo.zip')
            self.assertFalse((root/'dist/demo.zip').exists())
