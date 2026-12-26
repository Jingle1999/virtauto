"""Unified synthetic traces: exact source reconstruction, not operational authorization."""
import copy
import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from virtauto_mvp import dt_001 as dt

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = "docs/dt_001/reference.json"

def pointer(value, ref):
    if ref == "": return value
    for part in ref.split("/")[1:]:
        part = part.replace("~1","/").replace("~0","~")
        value = value[int(part)] if isinstance(value,list) else value[part]
    return value

def rehash(record):
    record["trace_id"]="dt-"+dt.digest({k:v for k,v in record.items() if k!="trace_id"})

class UnifiedTraceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference=dt._read(REFERENCE)
        cls.records=cls.reference["records"]

    def test_reference_exact_reconstruction(self):
        self.assertTrue(dt.validate_reference(self.reference))
        self.assertEqual(self.reference,dt.build_reference())
        self.assertEqual(len(self.records),13)
        self.assertEqual(len({r["trace_id"] for r in self.records}),13)
        self.assertEqual([(r["domain"],r["scenario_id"]) for r in self.records[:9]],
                         [(d,s) for d in ("QUALITY","ENERGY","SUPPLY") for s in dt.SCENARIOS])

    def test_every_trace_validates(self):
        for r in self.records:
            with self.subTest(id=r["trace_id"]):
                self.assertTrue(dt.validate_trace(r))

    def test_pointers_hashes_and_original_payloads(self):
        for r in self.records:
            with self.subTest(scenario=r["scenario_id"],domain=r["domain"]):
                for source in r["sources"].values():
                    self.assertEqual(hashlib.sha256((ROOT/source["path"]).read_bytes()).hexdigest(),source["sha256"])
                    if source["pointer"] is not None:
                        pointer(dt._read(source["path"]),source["pointer"])
                src=r["sources"]["input"]
                self.assertEqual(pointer(dt._read(src["path"]),src["pointer"]),r["input_snapshot"])
                result=r["sources"]["result"]
                published=pointer(dt._read(result["path"]),result["pointer"])
                if r["record_kind"]=="CONDITIONAL_SYNTHETIC_SIMULATION":
                    published=published["conditional_evaluation"]
                if r["domain"]=="QUALITY":
                    self.assertEqual(published["decision_object"],r["decision_object"])
                    self.assertEqual(published["evaluation_trace"],r["native_trace"])
                else:
                    if r["domain"]=="SUPPLY":published=published["result"]
                    self.assertEqual(published,r["decision_object"])
                    self.assertIsNone(r["native_trace"])
                self.assertEqual(r["input_sha256"],dt.digest(r["input_snapshot"]))
                self.assertEqual(r["decision_object_sha256"],dt.digest(r["decision_object"]))
                self.assertEqual(r["trace_id"],"dt-"+dt.digest({k:v for k,v in r.items() if k!="trace_id"}))
                self.assertTrue(pointer(r,r["rationale_pointer"]))
                for ref in r["evidence_pointers"]:pointer(r,ref)

    def test_classification_and_preference_preserved(self):
        expected=[
            ("ALLOW",None),("BLOCK",None),("HOLD",None),
            ("HOLD","DEEP_ECO"),("BLOCK","READY"),("HOLD","READY"),
            ("HOLD","WAIT"),("HOLD","EXPEDITE_REPLENISH"),("HOLD",None),
            ("HOLD",None),("HOLD",None),("ALLOW",None),("BLOCK",None),
        ]
        for r,(verdict,preferred) in zip(self.records,expected):
            self.assertEqual(r["classification"]["value"],verdict)
            self.assertEqual(r["classification"]["conditional_preferred_option"],preferred)
            self.assertEqual(verdict,r["decision_object"]["selected_action"])
            if r["domain"]=="QUALITY":
                self.assertEqual(r["classification"]["scope"],"SYNTHETIC_QUALITY_GATE_CLASSIFICATION")
            else:
                self.assertIn(verdict,("HOLD","BLOCK"))

    def test_no_operational_status_and_no_shared_world_identity(self):
        for r in self.records:
            self.assertIs(r["governance"]["authorization"],False)
            self.assertIs(r["governance"]["physical_execution"],False)
            self.assertIs(r["governance"]["corpus_ingestion_permitted"],False)
            self.assertIs(r["governance"]["synthetic"],True)
            self.assertEqual(r["governance"]["operational_evidence_validity"],"UNKNOWN")
            self.assertEqual(r["actual_outcome_status"],"NOT_OBSERVED")
            self.assertIsNone(r["source_identity"]["world_snapshot_id"])
            o=r["decision_object"]
            self.assertEqual(r["source_identity"]["decision_id"],o["decision_id"])
            self.assertEqual(r["source_identity"]["native_trace_id"],o["trace_id"])
            self.assertEqual(r["source_identity"]["native_snapshot_id"],o["snapshot_id"])
            if r["domain"]!="QUALITY":
                self.assertIsNone(o["trace_id"])
                self.assertIsNone(o["snapshot_id"])
            if r["domain"]=="ENERGY":self.assertEqual(o["actual_outcome"],{})

    def test_simulations_are_distinct_and_parent_linked(self):
        parent=self.records[2]
        for r,case in zip(self.records[9:],dt.SIMULATIONS):
            self.assertEqual(r["record_kind"],"CONDITIONAL_SYNTHETIC_SIMULATION")
            sim=r["simulation"]
            self.assertEqual(sim["case"]["id"],case)
            self.assertEqual(sim["baseline_trace_id"],parent["trace_id"])
            self.assertEqual(sim["baseline_snapshot_id"],parent["source_identity"]["native_snapshot_id"])
            self.assertEqual(sim["future_snapshot_id"],r["source_identity"]["native_snapshot_id"])
            native=r["decision_object"]["context"]["simulation_provenance"]
            self.assertEqual(sim["hypothetical_evidence_ids"],native["hypothetical_evidence_ids"])
            self.assertIs(native["corpus_ingestion"],False)
        self.assertEqual(self.records[9]["simulation"]["hypothetical_evidence_ids"],[])
        self.assertTrue(all(r["simulation"] is None for r in self.records[:9]))

    def test_reforged_classification_rejected_even_with_rehash(self):
        r=copy.deepcopy(self.records[0])
        r["classification"]["value"]="BLOCK"
        r["decision_object"]["selected_action"]="BLOCK"
        r["decision_object_sha256"]=dt.digest(r["decision_object"])
        rehash(r)
        with self.assertRaises(ValueError):dt.validate_trace(r)

    def test_reforged_input_and_source_pins_rejected(self):
        r=copy.deepcopy(self.records[3])
        r["input_snapshot"]["decision_context"]["guaranteed_restart_notice_min"]["value"]=999
        r["input_sha256"]=dt.digest(r["input_snapshot"])
        r["sources"]["input"]["sha256"]="0"*64
        rehash(r)
        with self.assertRaises(ValueError):dt.validate_trace(r)

    def test_operational_authority_injection_rejected(self):
        for field in ("authorization","physical_execution","corpus_ingestion_permitted"):
            r=copy.deepcopy(self.records[0]);r["governance"][field]=True;rehash(r)
            with self.subTest(field=field),self.assertRaises(ValueError):dt.validate_trace(r)

    def test_detached_simulation_reclassification_rejected(self):
        r=copy.deepcopy(self.records[9]);r["record_kind"]="SYNTHETIC_EVALUATION";r["simulation"]=None
        r["decision_object"]["context"].pop("simulation_provenance")
        r["decision_object_sha256"]=dt.digest(r["decision_object"]);rehash(r)
        with self.assertRaises(ValueError):dt.validate_trace(r)

    def test_wrong_parent_and_hypothetical_evidence_rejected(self):
        for key,v in [("baseline_trace_id",self.records[0]["trace_id"]),("hypothetical_evidence_ids",["invented"])]:
            r=copy.deepcopy(self.records[10]);r["simulation"][key]=v;rehash(r)
            with self.subTest(key=key),self.assertRaises(ValueError):dt.validate_trace(r)

    def test_reference_missing_reordered_duplicate_and_type_mutations(self):
        mutations=[
            lambda x:x["records"].pop(),
            lambda x:x["records"].reverse(),
            lambda x:x["records"].append(x["records"][0]),
            lambda x:x.update(operational_audit=0),
            lambda x:x["records"][3]["input_snapshot"].update(analysis_horizon_min=90.0),
        ]
        for i,mutate in enumerate(mutations):
            x=copy.deepcopy(self.reference);mutate(x)
            with self.subTest(i=i),self.assertRaises(ValueError):dt.validate_reference(x)

    def test_existing_evaluator_output_drift_fails_closed(self):
        real_read=dt._read
        def corrupt(path):
            result=real_read(path)
            if path=="docs/energy_001/outputs/s01_result.json":
                result["governance"]["conditional_preferred_state"]="READY"
            return result
        with patch.object(dt,"_read",side_effect=corrupt),self.assertRaises(ValueError):dt.build_reference()

    def test_existing_energy_scope_mismatch_fails_closed(self):
        real_read=dt._read
        def corrupt(path):
            result=real_read(path)
            if path=="tests/fixtures/energy_001/s01.json":result["equipment_id"]="OTHER"
            return result
        with patch.object(dt,"_read",side_effect=corrupt),self.assertRaises(ValueError):dt.build_reference()

    def test_ui_result_drift_fails_closed(self):
        real_read=dt._read
        def corrupt(path):
            result=real_read(path)
            if path=="demo/decision-center/data/standby/s01_result.json":
                result["selected_action"]="BLOCK"
            return result
        with patch.object(dt,"_read",side_effect=corrupt),self.assertRaises(ValueError):dt.build_reference()

    def test_supply_source_corruption_fails_closed(self):
        real_read=dt._read
        def corrupt(path):
            result=real_read(path)
            if path=="docs/cdd_003/reference.json":
                result["records"][0]["result"]["governance"]["conditional_preferred_option"]="EXPEDITE_REPLENISH"
            return result
        with patch.object(dt,"_read",side_effect=corrupt),self.assertRaises(ValueError):dt.build_reference()

    def test_source_reference_path_is_not_trusted(self):
        r=copy.deepcopy(self.records[0]);r["sources"]["result"]["path"]="../../other.json";rehash(r)
        with self.assertRaises(ValueError):dt.validate_trace(r)

    def test_quality_simulation_source_corruption_fails_closed(self):
        real_read=dt._read
        def corrupt(path):
            result=real_read(path)
            if path=="docs/cdd_001/simulations/sim-01_simulation.json":
                result["assumptions"]["physical_state_unchanged"]=False
            return result
        with patch.object(dt,"_read",side_effect=corrupt),self.assertRaises(ValueError):dt.build_reference()

    def test_json_duplicate_keys_and_nonfinite_rejected(self):
        with patch.object(Path,"read_text",return_value='{"x":1,"x":2}'),self.assertRaises(ValueError):
            dt._read("unused")
        with patch.object(Path,"read_text",return_value='{"x":NaN}'),self.assertRaises(ValueError):
            dt._read("unused")

if __name__=="__main__":
    unittest.main()
