"""Static fixture validation only; no release evaluator or execution path."""
import json
from pathlib import Path
from datetime import datetime
import pytest
ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'docs/cdd_001'
MODEL = json.loads((BASE / 'model.json').read_text())
SCENARIOS = json.loads((BASE / 'scenarios.json').read_text())

def dt(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    assert parsed.tzinfo is not None
    return parsed

def test_model_structure():
    nodes = {n['id']: n for n in MODEL['nodes']}
    assert len(nodes) == len(MODEL['nodes'])
    assert {n['kind'] for n in nodes.values()} == {'lever','external','intermediate','outcome'}
    assert {k for k,n in nodes.items() if n['kind']=='lever'} == {'hold','inspect','rework','request'}
    assert {k for k,n in nodes.items() if n['kind']=='outcome'} == {'quality','escape','flow','trace','rework_outcome'}
    for n in nodes.values():
        if n['kind']=='outcome': assert n['metric']['unit'] and n['metric']['definition']
    assert MODEL['mode']=='explanatory_only'
    for key in ('contract_ref','world_model_ref','trace_schema_ref'): assert (ROOT/MODEL[key]).is_file()

def test_edges_and_acyclicity():
    nodes = {n['id']:n for n in MODEL['nodes']}
    incoming = {k:set() for k in nodes}
    assert len({e['id'] for e in MODEL['edges']}) == len(MODEL['edges'])
    for e in MODEL['edges']:
        a,b=e['source'],e['target']
        assert a in nodes and b in nodes and a!=b
        assert nodes[a]['kind']!='outcome' and nodes[b]['kind'] not in {'lever','external'}
        assert e['status'] in {'documented','assumed','unresolved'} and e['rationale']
        if e['status']=='documented': assert (ROOT/e['reference'].split('#')[0]).is_file()
        else: assert e['missing_evidence']
        incoming[b].add(a)
    while incoming:
        ready={k for k,v in incoming.items() if not v}
        assert ready, 'cycle in static causal graph'
        incoming={k:v-ready for k,v in incoming.items() if k not in ready}

def test_scenario_inventory():
    assert [s['id'] for s in SCENARIOS]==['S01','S02','S03']
    assert len({s['door_id'] for s in SCENARIOS})==3

@pytest.mark.parametrize('s',SCENARIOS,ids=lambda s:s['id'])
def test_temporal_and_governance_separation(s):
    assert s['synthetic'] is True
    states={v['version']:dt(v['at']) for v in s['states']}
    assert list(states)==list(range(1,len(states)+1))
    assert list(states.values())==sorted(set(states.values()))
    assert s['current_state_version']==max(states)
    assert states[max(states)]<=dt(s['as_of'])
    assert {e['scope'] for e in s['evidence']}=={'geometry','gap_flush','surface'}
    assert len({e['id'] for e in s['evidence']})==len(s['evidence'])
    for e in s['evidence']:
        assert states[e['state_version']]<=dt(e['inspected_at'])<=dt(s['as_of'])
        if e['state_version']!=s['current_state_version']:
            assert dt(e['inspected_at'])<states[max(states)]
            assert e['applicability']=='UNKNOWN'
    g=s['governance']
    assert g['status']=='NOT_EVALUATED' and g['decision'] is None
    assert g['trace_ref'] is None and g['decision_object_ref'] is None
    assert s['handover']=={'status':'NOT_OBSERVED','at':None}
    assert set(s['observed_outcomes'])=={n['id'] for n in MODEL['nodes'] if n['kind']=='outcome'}
    assert all(v is None for v in s['observed_outcomes'].values())
    assert s['redecision_triggers']

def test_three_distinct_cases():
    a,b,c=SCENARIOS
    assert all(e['result']=='PASS' for e in a['evidence']+c['evidence'])
    assert [e['scope'] for e in b['evidence'] if e['result']=='FAIL']==['surface']
    assert a['current_state_version']==b['current_state_version']==1
    assert c['current_state_version']==2
    event,=c['events']
    assert event['from_version']==1 and event['to_version']==2
    assert event['at']==c['states'][1]['at']
    assert event['affected_scope']==['surface'] and event['other_scope_impact']=='UNKNOWN'
    assert c['governance']['illustrative_expectation'] is None
