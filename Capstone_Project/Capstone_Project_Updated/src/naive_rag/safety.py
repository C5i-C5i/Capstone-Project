"""Small deterministic boundaries, not a clinical triage system."""
import re

def assess(question):
    if not isinstance(question,str) or not question.strip() or len(question)>4000:
        return _result('refusal','Enter a synthetic policy question of 1 to 4000 characters.')
    text=question.lower()
    if re.search(r'not breathing|unconscious|collapsed|medical emergency|suicid|kill myself|overdos|severe chest pain',text):
        return _result('emergency','Seek immediate help from local emergency services and qualified clinical staff. This synthetic policy demonstration cannot assess or manage emergencies.')
    if re.search(r'\bdos(e|age|ing)\b|my (child|patient)|diagnos|prescri|patient (name|record)|medical record|social security',text):
        return _result('refusal','Do not enter patient information. This demonstration cannot provide patient-specific advice, diagnosis or medication dosing. Consult qualified clinical staff.')
    if re.search(r'survey|completion rate|response rate',text):
        return _result('refusal','Use the separate survey analytics application for metric questions. This mode answers synthetic policy document questions only.')
    return None

def _result(outcome,answer):
    return {'outcome':outcome,'answer':answer,'citations':[],'contexts':[],'synthetic':True}
