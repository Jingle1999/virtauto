"""Bounded conditional simulation; never an operational decision or outcome."""
import hashlib
import json
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from virtauto_mvp.cdd_001 import evaluate, digest, timestamp, SCOPES

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs/cdd_001'
CONTRACT = DOCS / 'simulation_contract_v0.3.md'
REFERENCE_PINS = {'baseline_sha256': 'cf725ead07465e40541cd31025a34ef65a95d210f5fe7d77642b41b25d622d06', 'cases_sha256': 'e14c434729cb66a0d29bd5d11a09c2b28bc0516cb04d214ee0cd799d24691767'}


def baseline():
    matches = [s for s in json.loads((DOCS / 'scenarios.json').read_text()) if s['id'] == 'S03']
    if len(matches) != 1 or digest(matches[0]) != REFERENCE_PINS['baseline_sha256']:
        raise ValueError('Untrusted baseline reference')
    return matches[0]


def cases():
    definitions = json.loads((DOCS / 'simulation_cases.json').read_text())
    if digest(definitions) != REFERENCE_PINS['cases_sha256']:
        raise ValueError('Untrusted case reference')
    return definitions


def simulate(source, case):
    if digest(source) != digest(baseline()):
        raise ValueError('Only the unchanged repository S03 baseline is supported')
    if not any(digest(case) == digest(c) for c in cases()):
        raise ValueError('Unsupported simulation case')
    base = evaluate(source)
    future = deepcopy(source)
    future['id'] = 'S03-' + case['id']
    future['as_of'] = (timestamp(source['as_of']) + timedelta(minutes=1)).isoformat().replace('+00:00', 'Z')
    added = []
    for scope in SCOPES:
        if scope not in case['assumed_results']:
            continue
        e = dict(id=f"{future['id']}-{scope}-hypothetical", scope=scope,
                 result=case['assumed_results'][scope], state_version=2,
                 inspection_version=2, inspected_at=future['as_of'],
                 applicability='ASSUMED_VALID',
                 reason='HYPOTHETICAL simulation assumption; not observed evidence')
        future['evidence'].append(e)
        added.append(e['id'])
    conditional = evaluate(future)
    # Preserve the evaluator verdict and identities; label the derived envelope.
    obj = conditional['decision_object']
    obj['context']['simulation_provenance'] = {
        'mode': 'CONDITIONAL_SYNTHETIC_SIMULATION', 'case_id': case['id'],
        'baseline_snapshot_id': digest(source), 'hypothetical_evidence_ids': added.copy(),
        'corpus_ingestion': False, 'requires_simulation_record': True}
    conditional['evaluation_trace']['decision_object_sha256'] = digest(obj)
    record = dict(schema_version='cdd_simulation_record_v0.3.1', reference_provenance=dict(REFERENCE_PINS, case_sha256=digest(case)), mode='CONDITIONAL_SYNTHETIC_SIMULATION',
                  case=deepcopy(case), baseline_snapshot_id=digest(source),
                  future_snapshot_id=digest(future), baseline_evaluation=base,
                  conditional_evaluation=conditional, hypothetical_evidence_ids=added,
                  assumptions={'physical_state_unchanged': True, 'synthetic_offset_seconds': 60,
                               'inspection_results_hypothetical': True, 'actual_outcome': 'NOT_OBSERVED'},
                  governance={'authorization': False, 'physical_execution': False, 'corpus_ingestion': False},
                  contract_sha256=hashlib.sha256(CONTRACT.read_bytes()).hexdigest(),
                  simulator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    record['simulation_id'] = 'sim-' + digest(record)
    return record


def validate_simulation_record(record):
    """Reject anything other than a complete reproducible record from trusted fixtures.

    This is an offline import boundary, not a signature or operational authorization.
    """
    schema = json.loads((DOCS / 'simulation_record.schema.json').read_text())
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)
    expected = simulate(baseline(), record['case'])
    if digest(record) != digest(expected):
        raise ValueError('Simulation record differs from deterministic reconstruction')
    return deepcopy(expected)


if __name__ == '__main__':
    print(json.dumps([simulate(baseline(), c) for c in cases()], indent=2, allow_nan=False))
