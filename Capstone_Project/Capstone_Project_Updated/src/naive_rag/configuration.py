"""Shared local environment loading, explicit models and local admission."""
from dataclasses import dataclass,field
import hmac
import os
from pathlib import Path
import re
from survey_agent.local_environment import load

@dataclass(frozen=True)
class Settings:
    root: Path
    corpus_dir: Path
    index_dir: Path
    model: str
    embedding_model: str
    api_key: str=field(repr=False)
    local_key: str=field(repr=False)

    def require_provider(self):
        if not self.api_key or not self.model:
            raise ValueError('Configure OPENAI_API_KEY and NAIVE_RAG_MODEL or OPENAI_MODEL privately.')

def from_environment(root,environment=None,require_provider=False):
    root=Path(root).resolve()
    environment=os.environ if environment is None else environment
    load(root,environment)
    model=environment.get('NAIVE_RAG_MODEL') or environment.get('OPENAI_MODEL','')
    embedding=environment.get('NAIVE_EMBEDDING_MODEL','text-embedding-3-small')
    for value in (model,embedding):
        if value and not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._:-]{0,100}',value):
            raise ValueError('Invalid RAG model configuration.')
    index=Path(environment.get('NAIVE_RAG_INDEX_DIR',str(root/'data/runtime/naive_chroma')))
    if not index.is_absolute():index=root/index
    settings=Settings(root,root/'data/knowledge_base',index.resolve(),model,embedding,
                      environment.get('OPENAI_API_KEY',''),environment.get('LOCAL_AGENT_API_KEY',''))
    if require_provider:settings.require_provider()
    return settings

def authenticated(settings,supplied):
    key=settings.local_key
    if not re.fullmatch(r'[A-Za-z0-9_-]{32,128}',key) or key.lower().startswith(('replace_','placeholder')):return False
    return isinstance(supplied,str) and hmac.compare_digest(key.encode(),supplied.encode())
