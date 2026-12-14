"""Check final documentation links, frozen identities and actual delivery evidence."""
import hashlib
import json
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'eval'))
from evidence import validate


def main():
    required=['README.md','docs/architecture.md','docs/limitations.md','docs/demo-script.md','docs/evidence/README.md']
    for name in required:
        path=ROOT/name
        assert path.is_file(),name
        for link in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
            if '://' in link or link.startswith('#'): continue
            target=link.split('#')[0]
            assert (path.parent/target).resolve().exists(),f'{name}: broken link {link}'
    manifest=json.loads((ROOT/'tests/fixtures/reference_manifest.json').read_text())
    for name,digest in manifest['files'].items():
        assert hashlib.sha256((ROOT/'tests/fixtures'/name).read_bytes()).hexdigest()==digest,name
    rollback=json.loads((ROOT/'docs/evidence/rollback.json').read_text()); validate(rollback,'rollback')
    print('Documentation links: OK; six frozen fixture hashes: OK; actual rollback evidence: OK')


if __name__=='__main__': main()
