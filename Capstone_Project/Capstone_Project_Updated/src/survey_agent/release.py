"""Pinned deployment compatibility; revocation authority remains current."""
import hashlib
import json
import os
from pathlib import Path
from .knowledge import load_catalog,resolve


def source_hash():
    root=Path(__file__).resolve().parent
    return hashlib.sha256(b''.join(p.name.encode()+p.read_bytes() for p in sorted(root.glob('*.py')))).hexdigest()


def verify(database,catalog_dir):
    path=os.environ.get('SURVEY_RELEASE_MANIFEST')
    if not path: return  # Local development still uses normal catalog/snapshot validation.
    manifest=json.loads(Path(path).read_text())
    catalog=load_catalog(catalog_dir)
    if manifest['application_sha256']!=source_hash(): raise ValueError('Application pin mismatch')
    if manifest['database_sha256']!=hashlib.sha256(Path(database).read_bytes()).hexdigest(): raise ValueError('Snapshot pin mismatch')
    if manifest['catalog_sha256']!=catalog['manifest_sha256']: raise ValueError('Catalog pin mismatch')
    if manifest['release_id']!=os.environ.get('CAPSTONE_RELEASE_ID'): raise ValueError('Release identity mismatch')
    for definition in catalog['definitions']: resolve(catalog,definition['metric_id'],definition['version'])
    if manifest['approvals']!={d['definition_key']:d['approval'] for d in catalog['definitions']}: raise ValueError('Approval pin mismatch')
