import json
from pathlib import Path

import pytest
from self_healing import heal
from self_healing.detectors import detect_artifact_regression as r3
from self_healing.detectors import detect_capability_regression as r1
from self_healing.detectors.result import DetectorResult


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(heal, 'REPO_ROOT', tmp_path)
    monkeypatch.setattr(heal, 'OPS_REPORTS_DIR', tmp_path / 'ops/reports')
    monkeypatch.setattr(r3, 'REPO_ROOT', tmp_path)
    monkeypatch.setattr(r3, 'MANIFEST_PATH', tmp_path / 'manifest.json')
    monkeypatch.setattr(r1, 'REPO_ROOT', tmp_path)
    graph = tmp_path / 'governance/resilience/capability_graph.json'
    monkeypatch.setattr(r1, 'CAPABILITY_GRAPH_PATH', graph)
    for name in r3.load_manifest():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('{}')
    (heal.OPS_REPORTS_DIR / 'system_status.json').write_text(json.dumps({'generated_at':'t','environment':'test'}))
    graph.parent.mkdir(parents=True)
    graph.write_text('{"nodes":[{"primary":true}]}')
    modules = {'detect_artifact_regression': r3, 'detect_capability_regression': r1}
    monkeypatch.setattr(heal, '_import_detector', lambda m,n: getattr(modules[m], n) if m in modules else None)
    monkeypatch.chdir(tmp_path.parent)
    return tmp_path, graph


def test_actual_dynamic_import():
    fn = heal._import_detector('detect_capability_regression','detect_r1_capability_graph_invalid')
    assert isinstance(fn(), DetectorResult)
    assert isinstance(heal._import_detector('detect_artifact_regression','detect_r3_missing_artifacts')(), DetectorResult)


def test_healthy_no_action(sandbox, monkeypatch):
    monkeypatch.delenv('GITHUB_OUTPUT', raising=False)
    assert heal.pick_regression() == heal.pick_regression()
    assert not heal.pick_regression().regression
    assert heal.main() == 0


def test_priority_and_relative_paths(sandbox):
    root, graph = sandbox
    graph.write_text('{}')
    status = heal.OPS_REPORTS_DIR / 'system_status.json'
    status.write_text('[]')
    missing = root / 'ops/reports/latest.json'
    missing.unlink()
    missing.mkdir()
    result = heal.pick_regression()
    assert result.regression_id == 'R3'
    assert result.details['missing'] == ['ops/reports/latest.json']
    missing.rmdir(); missing.write_text('{}')
    assert heal.pick_regression().regression_id == 'R2'
    status.write_text('{"generated_at":"t","environment":"test"}')
    assert heal.pick_regression().regression_id == 'R1'


@pytest.mark.parametrize('failure', ['import','call','type','metadata'])
def test_detector_failure_never_repairs(sandbox, monkeypatch, failure):
    def broken(*args):
        if failure == 'import': raise ImportError('broken')
        def run():
            if failure == 'call': raise RuntimeError('broken')
            if failure == 'type': return {}
            return DetectorResult(True,'R1','CAPABILITY_GRAPH_INVALID','blocking',{})
        return run
    monkeypatch.setattr(heal, '_import_detector', broken)
    output = sandbox[0] / 'outputs'
    monkeypatch.setenv('GITHUB_OUTPUT', str(output))
    for name in ('playbook_r1_restore_capability_graph','playbook_r2_restore_status_template','playbook_r3_restore_missing_artifacts','write_self_healing_trace','cleanup_non_governed_noise'):
        monkeypatch.setattr(heal, name, lambda *a: pytest.fail('unexpected repair side effect'))
    assert heal.pick_regression().regression_id == 'RX'
    assert heal.main() == 2
    assert 'pr_branch<<EOF_SELF_HEALING_OUTPUT\n\nEOF' in output.read_text()


def test_actual_schema_refuses_legacy_repair(sandbox):
    _, graph = sandbox
    graph.write_text('{"capabilities":[{"primary_agent":"a"}]}')
    assert heal.pick_regression().regression_id == 'RX'


def test_invalid_manifest_blocks(sandbox):
    r3.MANIFEST_PATH.write_text('{"mandatory_artifacts":[]}')
    assert heal.pick_regression().regression_id == 'RX'


def test_missing_entrypoint_is_not_silent_fallback():
    with pytest.raises(AttributeError):
        heal._import_detector('detect_artifact_regression','not_present')
