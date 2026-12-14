"""Transparent recursive separator splitter with lexical span accounting."""
import bisect
import hashlib
import json
import re

VERSION='recursive-lexical-v1'

def _spans(text):
    # Split unusually long words into bounded spans; this remains an estimate, not GPT tokens.
    return [(start,min(start+16,match.end())) for match in re.finditer(r'\w+|[^\w\s]',text)
            for start in range(match.start(),match.end(),16)]

def _boundary(text,spans,start,hard):
    if hard==len(spans):return hard
    low=start+max(1,(hard-start)//2)
    left=spans[low][0];right=spans[hard-1][1]
    def choose(patterns):
        if not patterns:return hard
        boundaries=list(re.finditer(patterns[0],text[left:right]))
        if boundaries:
            offset=left+boundaries[-1].end()
            selected=bisect.bisect_right([p[1] for p in spans],offset)
            if selected>start:return min(selected,hard)
        return choose(patterns[1:])
    return choose((r'\n\s*\n',r'\n',r'[.!?]\s+',r'\s+'))


def chunk_documents(documents,size=800,overlap=150):
    if type(size) is not int or not 1<=size<=800 or type(overlap) is not int or not 0<=overlap<size:
        raise ValueError('Require chunk size 1..800 and overlap smaller than size.')
    result=[]
    for document in documents:
        text=document['text'];metadata=document['metadata']
        if not isinstance(text,str) or not text.strip() or metadata.get('synthetic') is not True:
            raise ValueError('Only nonempty synthetic policy text can be chunked.')
        spans=_spans(text);cursor=0
        while cursor<len(spans):
            hard=min(cursor+size,len(spans));end=_boundary(text,spans,cursor,hard)
            if end<=cursor+overlap and hard<len(spans):end=hard
            start_char=spans[cursor][0];end_char=spans[end-1][1];content=text[start_char:end_char]
            context={**metadata,'start':start_char,'end':end_char,'estimated_tokens':end-cursor,'chunker_version':VERSION}
            identity={'metadata':context,'size':size,'overlap':overlap,'text':content}
            identifier=hashlib.sha256(json.dumps(identity,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
            result.append({'id':identifier,'text':content,'metadata':context})
            if end==len(spans):break
            cursor=max(cursor+1,end-overlap)
    return result

