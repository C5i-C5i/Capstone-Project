"""Bounded text loading and exact-content synthetic provenance admission."""
import hashlib
import json
import os
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET

LABEL='SYNTHETIC POLICY — DEMONSTRATION ONLY'
SUPPORTED={'.md','.txt','.docx','.pdf'}
MANIFEST='synthetic-provenance.json'
TOPICS=(
 ('admission-v2.md','ADM','Admission','2','2026-01-01','current','A fictional admission coordinator checks the synthetic booking checklist. The DEMO-ADM-42 booking code identifies the practice workflow. Record no patient information. Questions about exceptions go to the demonstration admission desk.'),
 ('admission-v1.md','ADM','Admission','1','2024-01-01','superseded','An older fictional admission policy used the paper practice checklist. This version is superseded by admission version 2. It remains only to demonstrate conflicting retrieval evidence.'),
 ('discharge-v1.md','DIS','Discharge','1','2026-01-01','current','The fictional discharge desk confirms that the practice completion checklist has been acknowledged by the designated staff member. This document contains no medical discharge instructions. Clinical questions must go to qualified staff.'),
 ('medication-v2.md','MED','Medication handling','2','2026-01-01','current','The fictional medication-handling workflow sends all medication questions to the designated pharmacist. DEMO-MED-17 is a practice routing code, not a product or prescription. This synthetic policy gives no dose, administration instruction or treatment advice.'),
 ('medication-v1.md','MED','Medication handling','1','2024-01-01','superseded','The older fictional medication workflow used a practice paper referral form. This version is superseded by medication handling version 2 and must not be represented as a current hospital policy.'),
 ('storage-v1.md','STO','Storage','1','2026-01-01','current','Demonstration office supplies are kept in the labelled practice stock area. A fictional stock coordinator records a checklist review. This policy specifies no storage temperatures or requirements for real medicines or clinical materials.'),
 ('billing-insurance-v1.md','BIL','Billing and insurance','1','2026-01-01','current','The fictional billing desk reviews the synthetic invoice checklist and routes coverage questions to the demonstration insurance liaison. It makes no promise of coverage or payment. DEMO-BILL-09 is a practice reference, not an account number.'),
 ('infection-control-v1.md','INF','Infection control','1','2026-01-01','current','The fictional infection-control policy directs staff to their approved local procedures and designated infection-control lead. This educational text supplies no clinical prevention protocol and cannot replace real institutional guidance.'),
 ('clinical-escalation-v1.md','ESC','Clinical escalation','1','2026-01-01','current','This demonstration cannot assess or manage a clinical situation. Contact qualified on-site clinical staff for actual clinical concerns. If someone is in immediate danger, contact local emergency services. No emergency contact number or treatment instruction is supplied.'),
)

def _hash(data):return hashlib.sha256(data).hexdigest()

def _files(root):
    root=Path(root).absolute()
    if root.is_symlink() or root.is_junction():raise ValueError('Policy root must not be a link.')
    if not root.is_dir():raise ValueError('Create and review a synthetic corpus before ingestion.')
    result=[]
    for path in sorted(root.rglob('*')):
        if path.is_symlink() or path.is_junction():raise ValueError('Policy paths must not be links.')
        if not path.is_file():continue
        if path.name==MANIFEST and path.parent==root:continue
        if path.suffix.lower() not in SUPPORTED:raise ValueError('Unsupported policy file format; use MD, TXT, DOCX or text PDF.')
        if path.stat().st_size>10*1024*1024:raise ValueError('Policy file exceeds the 10 MiB input limit.')
        if not path.resolve().is_relative_to(root.resolve()):raise ValueError('Policy path escapes its root.')
        result.append(path)
    return result

def _extract(path):
    try:
        suffix=path.suffix.lower()
        if suffix in ('.md','.txt'):
            return [('document',path.read_text(encoding='utf-8-sig'))]
        if suffix=='.docx':
            with zipfile.ZipFile(path) as archive:
                if sum(x.file_size for x in archive.infolist())>20*1024*1024:raise ValueError()
                xml=archive.read('word/document.xml')
                if b'<!DOCTYPE' in xml.upper() or b'<!ENTITY' in xml.upper():raise ValueError()
                tree=ET.fromstring(xml);ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
                paragraphs=[''.join(p.itertext()) for p in tree.iter(ns+'p')]
                return [('paragraph '+str(i),text) for i,text in enumerate(paragraphs,1) if text.strip()]
        if suffix=='.pdf':
            from pypdf import PdfReader
            reader=PdfReader(path,strict=True)
            if reader.is_encrypted or len(reader.pages)>100:raise ValueError()
            units=[]
            for index,page in enumerate(reader.pages,1):
                content=page.get_contents()
                if content is not None and len(content.get_data())>20*1024*1024:raise ValueError()
                text=page.extract_text()
                if not text or not text.strip():raise ValueError()
                units.append(('page '+str(index),text))
            return units
    except ImportError:
        raise ValueError('Install the approved pypdf dependency for PDF ingestion.') from None
    except Exception:
        raise ValueError('Policy extraction failed: unsupported, empty, corrupt, encrypted or oversized document.') from None
    raise ValueError('Unsupported policy format.')

def _atomic_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+'.pending')
    if path.is_symlink() or temporary.is_symlink():raise ValueError('Manifest paths must not be links.')
    temporary.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    os.replace(temporary,path)

def review_corpus(root,reviewer,confirmed=False):
    if not confirmed or not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>100:
        raise ValueError('Explicit exact-content synthetic review is required.')
    root=Path(root);files=_files(root)
    if not files:raise ValueError('No synthetic policy documents to review.')
    records={}
    for path in files:
        units=_extract(path)
        combined='\n'.join(text for _,text in units)
        if not units or not combined.strip() or 'SYNTHETIC POLICY' not in combined:
            raise ValueError('Every reviewed document must be labelled synthetic; review is still an operator responsibility.')
        records[path.relative_to(root).as_posix()]=_hash(path.read_bytes())
    _atomic_json(root/MANIFEST,{'version':1,'synthetic_only':True,'reviewer':reviewer,'files':records})
    return records

def seed_corpus(root):
    root=Path(root)
    if root.is_symlink() or root.is_junction():raise ValueError('Corpus root must not be a link.')
    root.mkdir(parents=True,exist_ok=True)
    if any(p.is_file() and p.suffix.lower() in SUPPORTED for p in root.rglob('*')):return []
    if any(root.iterdir()):raise ValueError('Corpus directory is not empty; review existing inputs.')
    paths=[]
    for filename,identifier,title,version,date,status,body in TOPICS:
        path=root/filename
        path.write_text(LABEL+'\n\nTitle: '+title+'\nPolicy-ID: '+identifier+'\nVersion: '+version+
                        '\nEffective-Date: '+date+'\nStatus: '+status+'\n\n'+body+
                        '\n\n## Demonstration boundary\nThis fictional policy is for software evaluation only. It contains no patient records and authorizes no clinical action.\n',encoding='utf-8')
        paths.append(path)
    review_corpus(root,'generated-synthetic-corpus-v1',confirmed=True)
    return paths

def load_documents(root):
    root=Path(root);files=_files(root)
    try:
        path=root/MANIFEST
        if path.is_symlink():raise ValueError()
        manifest=json.loads(path.read_text(encoding='utf-8'))
        expected=manifest['files']
        if manifest.get('synthetic_only') is not True or manifest.get('version')!=1:raise ValueError()
        actual={p.relative_to(root).as_posix():_hash(p.read_bytes()) for p in files}
        if not actual or expected!=actual:raise ValueError()
    except (OSError,KeyError,TypeError,ValueError):
        raise ValueError('Synthetic review is missing or source content changed; no document was embedded.') from None
    documents=[]
    for path in files:
        units=_extract(path);combined='\n'.join(t for _,t in units)
        if 'SYNTHETIC POLICY' not in combined:raise ValueError('Synthetic policy label is missing.')
        def field(name,default):
            found=re.search(r'^'+re.escape(name)+r':\s*(.+)$',combined,re.M)
            return found[1].strip() if found else default
        base={'source':path.relative_to(root).as_posix(),'document_sha256':actual[path.relative_to(root).as_posix()],
              'title':field('Title',path.stem),'policy_id':field('Policy-ID',path.stem.upper()),
              'version':field('Version','unspecified'),'effective_date':field('Effective-Date','unspecified'),'synthetic':True}
        for locator,text in units:
            if not text.strip():raise ValueError('Empty policy text.')
            documents.append({'text':text,'metadata':{**base,'locator':locator}})
    return documents

