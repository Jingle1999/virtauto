import json
from copy import deepcopy
import pytest
from jsonschema import Draft202012Validator, FormatChecker
from virtauto_mvp.cdd_001_simulation import baseline, cases, simulate, DOCS
from virtauto_mvp.cdd_001 import digest, evaluate, timestamp

@pytest.mark.parametrize('i,verdict,count', [(0,'HOLD',0),(1,'HOLD',1),(2,'ALLOW',3),(3,'BLOCK',3)])
def test_branch(i, verdict, count):
    s=baseline(); original=deepcopy(s); c=cases()[i]; original_case=deepcopy(c)
    r=simulate(s,c); b=r['baseline_evaluation']; f=r['conditional_evaluation']; o=f['decision_object']; t=f['evaluation_trace']; future=o['context']['snapshot']
    assert s==original and c==original_case
    assert b==evaluate(s) and b['evaluation_trace']['verdict']=='HOLD'
    assert o['selected_action']==t['verdict']==verdict
    assert r['baseline_snapshot_id']==digest(s) and r['future_snapshot_id']==digest(future)==o['snapshot_id']==t['snapshot_id']
    assert future['id']!=s['id'] and future['states']==s['states'] and future['events']==s['events']
    assert future['current_state_version']==2 and (timestamp(future['as_of'])-timestamp(s['as_of'])).total_seconds()==60
    assert future['evidence'][:len(s['evidence'])]==s['evidence']
    added=future['evidence'][len(s['evidence']):]
    assert len(added)==count and [e['id'] for e in added]==r['hypothetical_evidence_ids']
    assert {e['scope']:e['result'] for e in added}==c['assumed_results']
    assert all(e['state_version']==2 and e['inspected_at']==future['as_of'] and 'HYPOTHETICAL' in e['reason'] for e in added)
    assert not any(r['governance'].values()) and not o['governance']['authorization'] and not o['governance']['physical_execution']
    assert o['actual_outcome']['status']=='NOT_OBSERVED' and t['decision_object_sha256']==digest(o)
    assert r['simulation_id']=='sim-'+digest({k:v for k,v in r.items() if k!='simulation_id'})
    assert r==simulate(s,c)==json.loads((DOCS/'simulations'/(c['id'].lower()+'_simulation.json')).read_text())
    schema=json.loads((DOCS/'simulation_record.schema.json').read_text()); Draft202012Validator.check_schema(schema); Draft202012Validator(schema,format_checker=FormatChecker()).validate(r)

@pytest.mark.parametrize('mutation',['id','action','result','extra','missing'])
def test_bad_case(mutation):
    c=cases()[1]
    if mutation=='id': c['id']='SIM-99'
    elif mutation=='action': c['action']='EXECUTE'
    elif mutation=='result': c['assumed_results']['surface']='FAIL'
    elif mutation=='extra': c['authorization']=True
    else: del c['assumed_results']
    with pytest.raises(ValueError): simulate(baseline(),c)

@pytest.mark.parametrize('mutation',['real','state','evidence','time','governance'])
def test_bad_baseline(mutation):
    s=baseline()
    if mutation=='real': s['synthetic']=False
    elif mutation=='state': s['current_state_version']=1
    elif mutation=='evidence': s['evidence'].clear()
    elif mutation=='time': s['as_of']='2026-12-08T10:04:00Z'
    else: s['governance']['decision']='ALLOW'
    with pytest.raises(ValueError): simulate(s,cases()[0])

def test_independent_branches():
    s=baseline(); forward=[simulate(s,c) for c in cases()]; backward=[simulate(s,c) for c in reversed(cases())]
    assert forward==list(reversed(backward))
    assert len({r['future_snapshot_id'] for r in forward})==4

from virtauto_mvp.cdd_001_simulation import validate_simulation_record
from jsonschema.exceptions import ValidationError

@pytest.mark.parametrize('i', range(4))
def test_validated_record(i):
    r=simulate(baseline(),cases()[i])
    assert validate_simulation_record(r)==r
    assert r['conditional_evaluation']['decision_object']['context']['simulation_provenance']['requires_simulation_record'] is True

@pytest.mark.parametrize('mutation', ['hash','ids','case','evaluation','outer_auth','inner_auth','trace_auth','baseline_auth','provenance','observed','reference','verdict','detached'])
def test_import_tampering(mutation):
    r=simulate(baseline(),cases()[2]); o=r['conditional_evaluation']['decision_object']
    if mutation=='hash': r['future_snapshot_id']='0'*64
    elif mutation=='ids': r['hypothetical_evidence_ids']=[]
    elif mutation=='case': r['case']=cases()[0]
    elif mutation=='evaluation': r['conditional_evaluation']=simulate(baseline(),cases()[3])['conditional_evaluation']
    elif mutation=='outer_auth': r['governance']['authorization']=True
    elif mutation=='inner_auth': o['governance']['authorization']=True
    elif mutation=='trace_auth': r['conditional_evaluation']['evaluation_trace']['governance']['authorization']=True
    elif mutation=='baseline_auth': r['baseline_evaluation']['decision_object']['governance']['authorization']=True
    elif mutation=='provenance': del o['context']['simulation_provenance']
    elif mutation=='observed': o['actual_outcome']['status']='OBSERVED'
    elif mutation=='reference': r['reference_provenance']['cases_sha256']='0'*64
    elif mutation=='verdict': o['selected_action']='BLOCK'
    else: r=o
    if mutation!='detached':
        r['conditional_evaluation']['evaluation_trace']['decision_object_sha256']=digest(r['conditional_evaluation']['decision_object'])
        r['simulation_id']='sim-'+digest({k:v for k,v in r.items() if k!='simulation_id'})
    with pytest.raises((ValueError,ValidationError)): validate_simulation_record(r)

@pytest.mark.parametrize('name', ['scenarios.json','simulation_cases.json'])
def test_reference_tampering(tmp_path,monkeypatch,name):
    import virtauto_mvp.cdd_001_simulation as sim
    for f in ['scenarios.json','simulation_cases.json']:
        (tmp_path/f).write_bytes((DOCS/f).read_bytes())
    p=tmp_path/name; data=json.loads(p.read_text())
    if name=='scenarios.json': next(x for x in data if x['id']=='S03')['door_id']='SYN-TVL-ALTERED'
    else: data[0]['action']='ALTERED'
    p.write_text(json.dumps(data)); monkeypatch.setattr(sim,'DOCS',tmp_path)
    with pytest.raises(ValueError): sim.baseline() if name=='scenarios.json' else sim.cases()

def test_schema_synchronization():
    schema=json.loads((DOCS/'simulation_record.schema.json').read_text())
    for key in ['baseline_evaluation','conditional_evaluation']:
        embedded=schema['properties'][key]['properties']
        assert embedded['decision_object']==json.loads((DOCS.parents[1]/'decision_corpus/specification/decision_object.schema.json').read_text())
        assert embedded['evaluation_trace']==json.loads((DOCS/'evaluation_trace.schema.json').read_text())
