"""Inspect the actual demo ZIP without extracting secrets or trusting filenames."""
import hashlib
import json
from pathlib import Path,PurePosixPath
import zipfile
from package_demo import allowed,KEY
ROOT=Path(__file__).resolve().parents[1]


if __name__=='__main__':
    archive_path=ROOT/'dist/capstone-demo.zip'
    with zipfile.ZipFile(archive_path) as archive:
        names=archive.namelist(); assert len(names)==len(set(names))
        manifest=json.loads(archive.read('ARCHIVE-MANIFEST.json'))
        for name in names:
            if name=='ARCHIVE-MANIFEST.json': continue
            path=PurePosixPath(name)
            assert not path.is_absolute() and '..' not in path.parts
            assert allowed(Path(name)),name
            data=archive.read(name)
            assert not KEY.search(data),'Key-shaped content detected; values withheld'
            assert hashlib.sha256(data).hexdigest()==manifest[name],name
        assert set(manifest)==set(names)-{'ARCHIVE-MANIFEST.json'}
        for required in ('.env.example','README.md','start.py','data/synthetic.sqlite','knowledge/catalog/current.json'):
            assert required in names,required
        assert b'OPENAI_API_KEY=replace_with_your_new_key' in archive.read('.env.example')
        record={'archive':str(archive_path.relative_to(ROOT)),'files':len(names),'sha256':hashlib.sha256(archive_path.read_bytes()).hexdigest(),
                'manifest_hashes_match':True,'secret_files_excluded':True,'key_pattern_scan_passed':True,'passed':True}
    target=ROOT/'docs/evidence/archive-verification.json'; target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(record,indent=2))
    print(json.dumps(record,indent=2))
