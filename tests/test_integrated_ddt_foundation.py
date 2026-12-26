import copy
import unittest
from collections import Counter
from virtauto_mvp import ds_001,dc_001,iddt_001,george_iddt_001,dt_001,cdd_001,wm_001
from virtauto_mvp.industrial_reference import read, DENIAL, file_ref

class IntegratedFoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ds=read("docs/ds_001/reference.json")
        cls.dc=read("docs/dc_001/reference.json")
        cls.ddt=read("docs/iddt_001/reference.json")
        cls.george=read("docs/george_iddt_001/reference.json")
        cls.cases={r["case"]["id"]:r for r in cls.ddt["records"]}
    def test_ds_reconstruction(self): self.assertTrue(ds_001.validate_reference(self.ds))
    def test_dc_reconstruction(self): self.assertTrue(dc_001.validate_reference(self.dc))
    def test_ddt_reconstruction(self): self.assertTrue(iddt_001.validate_reference(self.ddt))
    def test_george_reconstruction(self): self.assertTrue(george_iddt_001.validate_reference(self.george))
    def test_simulation_results(self):
        gs=[r["decision_object"]["governance"] for r in self.ds["records"]]
        self.assertEqual([(g["realtime_change_gate"],g.get("conditional_preferred_state",g.get("conditional_preferred_option"))) for g in gs],
                         [("HOLD","READY"),("HOLD","DEEP_ECO"),("BLOCK","READY"),("HOLD","ECO"),("HOLD",None),("HOLD","WAIT"),("HOLD","EXPEDITE_REPLENISH"),("BLOCK",None)])
    def test_simulation_source_and_provenance(self):
        base={r["trace_id"]:r for r in read("docs/dt_001/reference.json")["records"]}
        for r in self.ds["records"]:
            self.assertEqual(base[r["baseline_trace_id"]]["input_sha256"],r["baseline_input_sha256"])
            native=copy.deepcopy(r["decision_object"]); native["context"].pop("simulation_provenance")
            self.assertEqual(dt_001.digest(native),r["native_decision_object_sha256"])
            self.assertEqual(r["hypothetical_input_sha256"],dt_001.digest(r["hypothetical_input"]))
    def test_corpus_inventory(self):
        self.assertEqual(Counter(e["category"] for e in self.dc["entries"]),{"SYNTHETIC_EVALUATION":9,"CONDITIONAL_SYNTHETIC_SIMULATION":12})
        self.assertEqual(self.dc["operational_records"],0)
        for e in self.dc["entries"]:
            self.assertEqual(e["source"],file_ref(e["source"]["path"]))
            src=read(e["source"]["path"])["records"][int(e["pointer"].split("/")[-1])]
            self.assertEqual(e["source_record_sha256"],dt_001.digest(src))
            self.assertFalse(e["corpus_ingestion_permitted"])
    def test_shared_world_and_native_provenance(self):
        for r in self.ddt["records"]:
            self.assertEqual(r["world_snapshot_sha256"],wm_001.validate_snapshot(r["world"],read("docs/wm_001/model.json")))
            for d in r["decisions"].values():
                self.assertEqual(d["world_snapshot_sha256"],r["world_snapshot_sha256"])
                self.assertEqual(d["decision_object_sha256"],dt_001.digest(d["decision_object"]))
                self.assertEqual(d["input_sha256"],dt_001.digest(d["input"]))
                self.assertEqual(d["governance"],DENIAL)
            q=r["decisions"]["QUALITY"];self.assertEqual(cdd_001.evaluate(q["input"])["evaluation_trace"],q["native_trace"])
    def test_world_bindings(self):
        for r in self.ddt["records"]:
            w=r["world"];d=r["decisions"]
            self.assertEqual(d["ENERGY"]["input"]["decision_context"]["guaranteed_restart_notice_min"],w["restart_notice_min"])
            self.assertEqual(d["SUPPLY"]["input"]["context"]["buffer_complete_sets"]["value"],w["buffer_complete_sets"]["value"])
            self.assertEqual(d["QUALITY"]["input"]["as_of"],w["as_of"])
    def test_unknown_stays_unknown(self):
        d=self.cases["IDDT-C"]["decisions"]
        self.assertEqual(d["QUALITY"]["decision_object"]["selected_action"],"HOLD")
        self.assertIsNone(d["SUPPLY"]["decision_object"]["governance"]["conditional_preferred_option"])
        self.assertEqual(d["ENERGY"]["decision_object"]["governance"]["realtime_recommended_state"],"READY")
    def test_material_branch_no_quality_or_restart_inference(self):
        a,b=[self.cases[i] for i in ("IDDT-B","IDDT-B-FUTURE")]
        self.assertEqual(b["parent_record_id"],a["record_id"])
        self.assertEqual(a["world"]["restart_notice_min"],b["world"]["restart_notice_min"])
        self.assertEqual(a["decisions"]["QUALITY"]["input"]["evidence"],b["decisions"]["QUALITY"]["input"]["evidence"])
        self.assertEqual(b["decisions"]["QUALITY"]["decision_object"]["selected_action"],"BLOCK")
        self.assertEqual(b["decisions"]["SUPPLY"]["decision_object"]["governance"]["conditional_preferred_option"],"WAIT")
    def test_conflict_flag(self):
        r=next(r for r in self.george["records"] if r["case_id"]=="IDDT-B-CONFLICT")
        self.assertIn("RESTART_AND_SUPPLY_COORDINATION_REQUIRED",r["review_flags"])
        self.assertIn("QUALITY_LOCAL_GATE_BLOCK",r["review_flags"])
        self.assertEqual(r["local_decisions"]["QUALITY"],"BLOCK")
    def test_no_authority(self):
        for r in self.george["records"]:
            self.assertEqual(r["governance"],DENIAL);self.assertEqual(r["actions"],[])
            self.assertFalse(r["global_release"])
            self.assertIn("HUMAN_REVIEW_REQUIRED",r["review_flags"])
    def test_tampered_simulation(self):
        r=copy.deepcopy(self.ds);r["records"][0]["governance"]["authorization"]=True
        with self.assertRaises(ValueError):ds_001.validate_reference(r)
    def test_tampered_catalog(self):
        r=copy.deepcopy(self.dc);r["entries"][0]["pointer"]="/records/999"
        with self.assertRaises(ValueError):dc_001.validate_reference(r)
    def test_tampered_world(self):
        r=copy.deepcopy(self.ddt);r["records"][0]["world"]["buffer_complete_sets"]["value"]=0
        with self.assertRaises(ValueError):iddt_001.validate_reference(r)
    def test_tampered_coordination(self):
        r=copy.deepcopy(self.george);r["records"][0]["actions"]=["START"]
        with self.assertRaises(ValueError):george_iddt_001.validate_reference(r)

if __name__=="__main__":unittest.main()
