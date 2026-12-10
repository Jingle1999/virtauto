"""Offline synthetic door-release evaluation; never an authorization."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from virtauto_core.decision_object import DecisionObject

CONTRACT = 'docs/cdd_001/evaluation_contract_v0.2.md'
SCOPES = ('geometry', 'gap_flush', 'surface')

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()

def timestamp(value):
    t = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if t.utcoffset() is None:
        raise ValueError('Timezone required')
    return t

def fields(obj, required, optional=()):
    if type(obj) is not dict or not set(required) <= obj.keys() or obj.keys() - set(required) - set(optional):
        raise ValueError('Unexpected or missing input fields')


def string(value):
    if type(value) is not str or not value.strip():
        raise ValueError('Nonempty string required')


def version(value):
    if type(value) is not int or value < 1:
        raise ValueError('Positive integer version required')


def array(value):
    if type(value) is not list:
        raise ValueError('Array required')


def validate(s):
    fields(s, ('id','synthetic','door_id','as_of','states','current_state_version','evidence','events','lever_options','governance','handover','observed_outcomes','redecision_triggers'))
    for k in ('id','door_id','as_of'): string(s[k])
    version(s['current_state_version'])
    for k in ('states','evidence','events','lever_options','redecision_triggers'): array(s[k])
    for k in ('lever_options','redecision_triggers'):
        for item in s[k]: string(item)
    for state in s['states']:
        fields(state, ('version','at','condition'))
        version(state['version']); string(state['at']); string(state['condition'])
    for e in s['evidence']:
        fields(e, ('id','scope','result','state_version','inspection_version','inspected_at','applicability','reason'), ('observation',))
        for k in e.keys()-{'state_version','inspection_version'}: string(e[k])
        version(e['state_version']); version(e['inspection_version'])
    for event in s['events']:
        fields(event, ('type','at','from_version','to_version','affected_scope','other_scope_impact'))
        for k in ('type','at','other_scope_impact'): string(event[k])
        version(event['from_version']); version(event['to_version']); array(event['affected_scope'])
        if not event['affected_scope'] or any(type(x) is not str or x not in SCOPES for x in event['affected_scope']):
            raise ValueError('Invalid affected scope')
    g=s['governance']
    fields(g, ('status','decision','decision_object_ref','trace_ref','illustrative_expectation','expectation_source'))
    if g['status'] != 'NOT_EVALUATED' or any(g[k] is not None for k in ('decision','decision_object_ref','trace_ref')):
        raise ValueError('Operational governance input prohibited')
    if g['illustrative_expectation'] not in (None,'ALLOW','HOLD','BLOCK'): raise ValueError('Invalid illustrative expectation')
    if g['expectation_source'] is not None: string(g['expectation_source'])
    fields(s['handover'], ('status','at'))
    if s['handover'] != {'status':'NOT_OBSERVED','at':None}: raise ValueError('Execution input prohibited')
    fields(s['observed_outcomes'], ('quality','escape','flow','trace','rework_outcome'))
    if any(v is not None for v in s['observed_outcomes'].values()): raise ValueError('Observed outcomes prohibited')


def evaluate(scenario):
    validate(scenario)
    s = json.loads(json.dumps(scenario, allow_nan=False))
    if s.get('synthetic') is not True or not s.get('door_id', '').startswith('SYN-TVL-'):
        raise ValueError('Synthetic TVL inputs only')
    as_of = timestamp(s['as_of'])
    states = s['states']
    versions = [x['version'] for x in states]
    times = [timestamp(x['at']) for x in states]
    current = s['current_state_version']
    if not states or versions != list(range(1, len(states)+1)) or current != versions[-1] or times != sorted(set(times)) or times[-1] > as_of:
        raise ValueError('Invalid state timeline')
    events = s['events']
    if len(events) != len(states)-1:
        raise ValueError('Incomplete state transition history')
    for i, event in enumerate(events):
        if (event['type'] != 'rework_completed' or event['from_version'] != versions[i] or event['to_version'] != versions[i+1] or timestamp(event['at']) != times[i+1]):
            raise ValueError('Invalid transition')
    evidence = s['evidence']
    ids = set()
    for e in evidence:
        v = e['state_version']; t = timestamp(e['inspected_at'])
        if e['id'] in ids or e['scope'] not in SCOPES or v not in versions or type(e['inspection_version']) is not int or e['inspection_version'] < 1:
            raise ValueError('Invalid evidence identity')
        ids.add(e['id'])
        if not times[v-1] <= t <= as_of or (v < current and t >= times[v]):
            raise ValueError('Evidence outside state lifetime')
        if e['result'] not in ('PASS','FAIL','UNKNOWN') or e['applicability'] not in ('ASSUMED_VALID','UNKNOWN'):
            raise ValueError('Invalid evidence status')
    checks = []
    for scope in SCOPES:
        rows = [e for e in evidence if e['scope'] == scope and e['state_version'] == current]
        valid = [e for e in rows if e['applicability'] == 'ASSUMED_VALID']
        results = {e['result'] for e in valid}
        if 'FAIL' in results:
            status, reason = 'BLOCK', 'Applicable failure; no supersession rule'
        elif len(rows) == 1 and len(valid) == 1 and results == {'PASS'}:
            status, reason = 'ALLOW', 'Single current-state assumed-valid pass'
        else:
            status, reason = 'HOLD', 'Missing, ambiguous or inapplicable current-state evidence'
        checks.append(dict(scope=scope, verdict=status, reason=reason, evidence_ids=[e['id'] for e in evidence if e['scope']==scope]))
    verdict = next(v for v in ('BLOCK','HOLD','ALLOW') if any(c['verdict']==v for c in checks))
    snapshot = digest(s)
    contract_hash = hashlib.sha256((Path(__file__).resolve().parents[1]/CONTRACT).read_bytes()).hexdigest()
    fingerprint = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    key = digest([snapshot, contract_hash, 'cdd_001_v0.2.1', fingerprint])
    governance = dict(mode='SYNTHETIC_EVALUATION', authorization=False, physical_execution=False, authority='LOCAL', operational_status='NOT_EVALUATED')
    contract = dict(id='pp-door-release-v1', evaluation_version='0.2.1', evaluator_sha256=fingerprint, reference=CONTRACT, sha256=contract_hash)
    obj = DecisionObject(decision_id='cdd-'+key, decision_type='pp-door-release-v1', timestamp=s['as_of'], selected_action=verdict, context={'synthetic':True,'snapshot':s,'semantic_boundary':'Structured inspection evidence only; descriptive text is not evaluated.'}, governance=governance, evidence=evidence, alternatives=['ALLOW','HOLD','BLOCK'], actual_outcome={'status':'NOT_OBSERVED'}, trace_id='trace-'+key, snapshot_id=snapshot, contract=contract).to_dict()
    trace = dict(schema_version='cdd_synthetic_evaluation_trace_v0.2.1', trace_id=obj['trace_id'], decision_id=obj['decision_id'], snapshot_id=snapshot, timestamp=s['as_of'], contract=contract, verdict=verdict, checks=checks, governance=governance, decision_object_sha256=digest(obj))
    return {'decision_object':obj,'evaluation_trace':trace}

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenarios', type=Path)
    args = p.parse_args()
    print(json.dumps([evaluate(s) for s in json.loads(args.scenarios.read_text())], indent=2, allow_nan=False))
