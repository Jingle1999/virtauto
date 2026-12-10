import json
from pathlib import Path
from copy import deepcopy
import pytest
from virtauto_mvp.cdd_001 import evaluate, digest
S = json.loads((Path(__file__).resolve().parents[1]/'docs/cdd_001/scenarios.json').read_text())

@pytest.mark.parametrize('i,verdict', [(0,'ALLOW'),(1,'BLOCK'),(2,'HOLD')])
def test_scenarios(i, verdict):
    s=deepcopy(S[i]); result=evaluate(s); obj=result['decision_object']; trace=result['evaluation_trace']
    assert obj['selected_action']==trace['verdict']==verdict
    assert obj['trace_id']==trace['trace_id'] and trace['decision_object_sha256']==digest(obj)
    assert obj['snapshot_id']==digest(s) and not obj['governance']['authorization']
    assert result==evaluate(s) and s==S[i]

@pytest.mark.parametrize('mutation', ['missing','unknown','duplicate_scope','stale'])
def test_hold(mutation):
    s=deepcopy(S[0] if mutation!='stale' else S[2])
    if mutation=='missing': s['evidence'].pop()
    elif mutation=='unknown': s['evidence'][0]['applicability']='UNKNOWN'
    elif mutation=='duplicate_scope': s['evidence'].append(dict(s['evidence'][0],id='extra'))
    else:
        for e in s['evidence']: e['applicability']='ASSUMED_VALID'
    assert evaluate(s)['decision_object']['selected_action']=='HOLD'

@pytest.mark.parametrize('mutation',['future','naive','duplicate_id','real','wrong_state','before_state','missing_event'])
def test_reject(mutation):
    s=deepcopy(S[2] if mutation=='missing_event' else S[0])
    if mutation=='future': s['evidence'][0]['inspected_at']='2026-12-09T00:00:00Z'
    elif mutation=='naive': s['as_of']='2026-12-08T10:03:00'
    elif mutation=='duplicate_id': s['evidence'].append(s['evidence'][0])
    elif mutation=='real': s['synthetic']=False
    elif mutation=='wrong_state': s['current_state_version']=2
    elif mutation=='before_state': s['evidence'][0]['inspected_at']='2026-12-08T09:00:00Z'
    else: s['events']=[]
    with pytest.raises(ValueError): evaluate(s)

def test_block_priority():
    s=deepcopy(S[1]); s['evidence'].pop(0)
    assert evaluate(s)['decision_object']['selected_action']=='BLOCK'

def test_fresh_inspection():
    s=deepcopy(S[2]); s['evidence'] += [dict(e,id=e['id']+'-fresh',state_version=2,inspection_version=2,inspected_at=s['as_of'],applicability='ASSUMED_VALID') for e in s['evidence']]
    assert evaluate(s)['decision_object']['selected_action']=='ALLOW'

def test_expectation_not_used():
    s=deepcopy(S[0]); s['governance']['illustrative_expectation']='BLOCK'
    assert evaluate(s)['decision_object']['selected_action']=='ALLOW'

@pytest.mark.parametrize('path,value', [
    (('states',0,'version'),True), (('current_state_version',),True),
    (('evidence',0,'state_version'),True), (('evidence',0,'id'),''),
    (('evidence',0,'id'),None), (('domain',),'other'),
    (('governance','authorization'),True), (('governance','decision'),'ALLOW'),
    (('handover','status'),'EXECUTED'), (('observed_outcomes','quality'),'PASS'),
    (('events',),'invalid'), (('states',0,'version'),1.0),
])
def test_hardening_reject(path,value):
    s=deepcopy(S[0]); target=s
    for k in path[:-1]: target=target[k]
    target[path[-1]]=value
    with pytest.raises(ValueError): evaluate(s)


def test_semantic_boundary():
    s=deepcopy(S[0]); s['states'][0]['condition']='dent outside tolerance'
    result=evaluate(s)['decision_object']
    assert result['selected_action']=='ALLOW'
    assert 'descriptive text is not evaluated' in result['context']['semantic_boundary']
    assert result['governance']['authorization'] is False


@pytest.mark.parametrize('i',range(3))
def test_artifact_integrity(i):
    import hashlib
    import jsonschema
    from virtauto_mvp import cdd_001
    root=Path(__file__).resolve().parents[1]
    result=evaluate(S[i]); obj=result['decision_object']; trace=result['evaluation_trace']
    assert result==json.loads((root/f'docs/cdd_001/outputs/s0{i+1}_evaluation.json').read_text())
    for value,path in [(obj,'decision_corpus/specification/decision_object.schema.json'),(trace,'docs/cdd_001/evaluation_trace.schema.json')]:
        jsonschema.validate(value,json.loads((root/path).read_text()),format_checker=jsonschema.FormatChecker())
    assert trace['contract']['evaluator_sha256']==hashlib.sha256(Path(cdd_001.__file__).read_bytes()).hexdigest()
    assert trace['decision_object_sha256']==digest(obj)
    bad=deepcopy(trace); bad['governance']['authorization']=True
    with pytest.raises(jsonschema.ValidationError): jsonschema.validate(bad,json.loads((root/'docs/cdd_001/evaluation_trace.schema.json').read_text()))
