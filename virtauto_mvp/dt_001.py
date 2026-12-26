"""Unified offline synthetic trace projection; not an operational audit or evaluation engine."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import ValidationError
from virtauto_mvp.cdd_001 import evaluate as evaluate_quality
from virtauto_mvp.cdd_001_simulation import validate_simulation_record
from virtauto_mvp.energy_001 import evaluate_energy_001
from virtauto_mvp.supply_001 import validate_reference as validate_supply_reference

ROOT = Path(__file__).resolve().parents[1]
BASE = "docs/dt_001"
SCHEMA = f"{BASE}/trace_record.schema.json"
CONTRACT = f"{BASE}/trace_contract_v0.1.md"
SCENARIOS = ("S01","S02","S03")
SIMULATIONS = ("SIM-01","SIM-02","SIM-03","SIM-04")

def _duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result

def _reject_constant(value):
    raise ValueError(f"nonfinite JSON value: {value}")

def _read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"),
                      object_pairs_hook=_duplicates, parse_constant=_reject_constant)

def digest(value):
    """DT-001 canonical JSON SHA-256; distinct from any upstream digest convention."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",",":"),
                                     ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()

def _same(actual, expected, label):
    if digest(actual) != digest(expected):
        raise ValueError(f"{label}: differs from trusted deterministic reconstruction")

def _ref(path, pointer=None):
    return {"path":path,"pointer":pointer,
            "sha256":hashlib.sha256((ROOT / path).read_bytes()).hexdigest()}

def _schema_validator():
    schema = _read(SCHEMA)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())

def _validate_shape(record):
    errors = list(_schema_validator().iter_errors(record))
    if errors:
        raise ValueError(f"invalid DT-001 record: {errors[0].message}")

def _source_set(model,contract,evaluator,source_input,source_result,**extra):
    return {"model":_ref(model),"contract":_ref(contract),"evaluator":_ref(evaluator),
            "input":source_input,"result":source_result,
            "decision_object_implementation":_ref("virtauto_core/decision_object.py"),
            "trace_adapter":_ref("virtauto_mvp/dt_001.py"),"trace_contract":_ref(CONTRACT),
            "trace_schema":_ref(SCHEMA),**extra}

def _record(domain,scenario_id,source_input,obj,native_trace,sources,simulation=None):
    if obj["context"]["synthetic"] is not True:
        raise ValueError("only synthetic evaluations permitted")
    if domain == "QUALITY":
        if (obj["governance"]["authorization"] is not False
                or obj["governance"]["physical_execution"] is not False
                or obj["governance"]["authority"] != "LOCAL"
                or obj["governance"]["operational_status"] != "NOT_EVALUATED"):
            raise ValueError("quality operational governance prohibited")
        if obj["actual_outcome"] != {"status":"NOT_OBSERVED"}:
            raise ValueError("quality actual outcome prohibited")
        classification_scope = "SYNTHETIC_QUALITY_GATE_CLASSIFICATION"
        preferred = None
        rationale = "/native_trace/checks"
        evidence_refs = ["/input_snapshot/evidence","/input_snapshot/states","/input_snapshot/events"]
    elif domain == "ENERGY":
        if (obj["context"]["advisory_only"] is not True
                or obj["governance"]["execution_permitted"] is not False
                or obj["governance"]["human_authorization_required"] is not True
                or obj["actual_outcome"] != {}
                or obj["expected_outcome"]["realised_savings_claim"] is not False):
            raise ValueError("energy operational claim prohibited")
        classification_scope = "SYNTHETIC_PROPOSED_STANDBY_CHANGE_GATE"
        preferred = obj["governance"]["conditional_preferred_state"]
        rationale = "/decision_object/alternatives"
        evidence_refs = ["/input_snapshot/trigger","/input_snapshot/decision_context",
                         "/input_snapshot/alternatives","/input_snapshot/analysis_horizon_min",
                         "/input_snapshot/analysis_horizon_semantics"]
    elif domain == "SUPPLY":
        if (obj["context"]["advisory_only"] is not True
                or obj["context"]["corpus_ingestion_permitted"] is not False
                or obj["governance"]["human_authorization_required"] is not True
                or any(obj["governance"][k] is not False for k in
                       ("execution_permitted","order_permitted","production_release_permitted"))
                or obj["actual_outcome"] != {"status":"NOT_OBSERVED"}
                or obj["expected_outcome"]["realised_savings_claim"] is not False):
            raise ValueError("supply operational claim prohibited")
        classification_scope = "SYNTHETIC_PROPOSED_REPLENISHMENT_CHANGE_GATE"
        preferred = obj["governance"]["conditional_preferred_option"]
        rationale = "/decision_object/alternatives"
        evidence_refs = ["/input_snapshot/context","/input_snapshot/replenishment","/input_snapshot/horizon_min"]
    else:
        raise ValueError("unsupported domain")
    if domain != "QUALITY" and obj["selected_action"] not in ("HOLD","BLOCK"):
        raise ValueError("advisory change gate cannot authorize")
    kind = "CONDITIONAL_SYNTHETIC_SIMULATION" if simulation is not None else "SYNTHETIC_EVALUATION"
    if ("simulation_provenance" in obj["context"]) != (simulation is not None):
        raise ValueError("detached or mislabeled simulation")
    record = {
        "schema_version":"dt_001_trace_record_v0.1",
        "domain":domain,"record_kind":kind,"scenario_id":scenario_id,
        "timestamp":obj["timestamp"],"timestamp_semantics":"SYNTHETIC_DECISION_CONTEXT_TIME",
        "source_identity":{"decision_id":obj["decision_id"],"native_trace_id":obj["trace_id"],
                           "native_snapshot_id":obj["snapshot_id"],"world_snapshot_id":None},
        "classification":{"value":obj["selected_action"],"scope":classification_scope,
                          "conditional_preferred_option":preferred},
        "governance":{"synthetic":True,"operational_evidence_validity":"UNKNOWN",
                      "authority":"LOCAL_UNCHANGED","operational_status":"NOT_EVALUATED",
                      "authorization":False,"physical_execution":False,
                      "corpus_ingestion_permitted":False},
        "actual_outcome_status":"NOT_OBSERVED",
        "sources":sources,
        "input_sha256":digest(source_input),"decision_object_sha256":digest(obj),
        "input_snapshot":source_input,"decision_object":obj,"native_trace":native_trace,
        "rationale_pointer":rationale,"evidence_pointers":evidence_refs,
        "simulation":simulation,
    }
    record["trace_id"] = "dt-" + digest(record)
    _validate_shape(record)
    return record

def build_reference():
    """Only the fixed repository fixtures and published results; no arbitrary input adapter."""
    records = []
    qpath = "docs/cdd_001/scenarios.json"
    quality = _read(qpath)
    if type(quality) is not list or [s["id"] for s in quality] != list(SCENARIOS):
        raise ValueError("quality scenario inventory mismatch")
    for idx, s in enumerate(quality):
        sid = s["id"]
        result_path = f"docs/cdd_001/outputs/{sid.lower()}_evaluation.json"
        result = _read(result_path)
        _same(result,evaluate_quality(s),f"quality {sid}")
        sources = _source_set("docs/cdd_001/model.json","docs/cdd_001/evaluation_contract_v0.2.md",
                              "virtauto_mvp/cdd_001.py",_ref(qpath,f"/{idx}"),_ref(result_path,""),
                              native_trace_schema=_ref("docs/cdd_001/evaluation_trace.schema.json"))
        records.append(_record("QUALITY",sid,s,result["decision_object"],result["evaluation_trace"],sources))
    baseline_trace = records[2]
    for sid in SCENARIOS:
        input_path = f"tests/fixtures/energy_001/{sid.lower()}.json"
        result_path = f"docs/energy_001/outputs/{sid.lower()}_result.json"
        s, result = _read(input_path),_read(result_path)
        # ENERGY-001 itself does not pin equipment_id or input model_version.
        # This is a fixed-fixture provenance/scope check, not a new verdict rule.
        if (s["scenario_id"] != sid or s["equipment_id"] != "AUX-01"
                or s["model_version"] != "energy-001-v0.2"):
            raise ValueError("energy scenario scope mismatch")
        _same(result,evaluate_energy_001(s).to_dict(),f"energy {sid}")
        _same(result,_read(f"demo/decision-center/data/standby/{sid.lower()}_result.json"),f"energy UI {sid}")
        sources = _source_set("docs/cdd_002/model.json","docs/energy_001/data_contract_v0.2.md",
                              "virtauto_mvp/energy_001.py",_ref(input_path,""),_ref(result_path,""),
                              existing_ui_result=_ref(f"demo/decision-center/data/standby/{sid.lower()}_result.json",""))
        records.append(_record("ENERGY",sid,s,result,None,sources))
    spath, rpath = "docs/cdd_003/scenarios.json","docs/cdd_003/reference.json"
    supply = _read(rpath)
    validate_supply_reference(supply)
    inputs = _read(spath)
    for idx, sid in enumerate(SCENARIOS):
        s, source = inputs[idx],supply["records"][idx]
        _same(source["scenario"],s,f"supply input {sid}")
        if s["scenario_id"] != sid:
            raise ValueError("supply scenario inventory mismatch")
        sources = _source_set("docs/cdd_003/model.json","docs/cdd_003/decision_contract_v0.1.md",
                              "virtauto_mvp/supply_001.py",_ref(spath,f"/{idx}"),
                              _ref(rpath,f"/records/{idx}"))
        records.append(_record("SUPPLY",sid,s,source["result"],None,sources))
    # Import already-existing complete simulation records, not new simulations.
    cases = _read("docs/cdd_001/simulation_cases.json")
    if type(cases) is not list or [c["id"] for c in cases] != list(SIMULATIONS):
        raise ValueError("simulation case inventory mismatch")
    for idx, case_id in enumerate(SIMULATIONS):
        path = f"docs/cdd_001/simulations/{case_id.lower()}_simulation.json"
        try:
            sim = validate_simulation_record(_read(path))
        except ValidationError as exc:
            raise ValueError(f"invalid source simulation {case_id}") from exc
        _same(sim["case"],cases[idx],"simulation case")
        if sim["case"]["id"] != case_id:
            raise ValueError("simulation inventory mismatch")
        _same(sim["baseline_evaluation"]["decision_object"],baseline_trace["decision_object"],"simulation baseline")
        conditional = sim["conditional_evaluation"]
        obj = conditional["decision_object"]
        simulation = {
            "source_simulation_id":sim["simulation_id"],"case":sim["case"],
            "baseline_trace_id":baseline_trace["trace_id"],
            "baseline_snapshot_id":sim["baseline_snapshot_id"],"future_snapshot_id":sim["future_snapshot_id"],
            "hypothetical_evidence_ids":sim["hypothetical_evidence_ids"],"assumptions":sim["assumptions"],
        }
        sources = _source_set("docs/cdd_001/model.json","docs/cdd_001/evaluation_contract_v0.2.md",
                              "virtauto_mvp/cdd_001.py",
                              _ref(path,"/conditional_evaluation/decision_object/context/snapshot"),
                              _ref(path,""),native_trace_schema=_ref("docs/cdd_001/evaluation_trace.schema.json"),
                              baseline_input=_ref(qpath,"/2"),
                              simulation_case=_ref("docs/cdd_001/simulation_cases.json",f"/{idx}"),
                              simulation_contract=_ref("docs/cdd_001/simulation_contract_v0.3.md"),
                              simulator=_ref("virtauto_mvp/cdd_001_simulation.py"),
                              simulation_schema=_ref("docs/cdd_001/simulation_record.schema.json"))
        records.append(_record("QUALITY",obj["context"]["snapshot"]["id"],obj["context"]["snapshot"],
                               obj,conditional["evaluation_trace"],sources,simulation))
    if len({r["trace_id"] for r in records}) != len(records):
        raise ValueError("duplicate unified trace identity")
    return {"schema_version":"dt_001_reference_v0.1","id":"DT-001","synthetic":True,
            "operational_audit":False,"corpus_ingestion_permitted":False,"records":records}

def validate_trace(record):
    """Validate schema and complete record against the trusted repository reconstruction."""
    _validate_shape(record)
    expected = next((r for r in build_reference()["records"] if r["trace_id"] == record["trace_id"]),None)
    if expected is None:
        raise ValueError("unknown DT-001 trace identity")
    _same(record,expected,"DT-001 trace")
    return True

def validate_reference(reference):
    """Validate the entire collection, including order, completeness and exact types."""
    _same(reference,build_reference(),"DT-001 reference")
    return True

if __name__ == "__main__":
    print(json.dumps(build_reference(),ensure_ascii=False,indent=2,allow_nan=False))
