"""Supply model/contract tests; no real-world action or external services."""
import copy
import json
import unittest
from pathlib import Path
from virtauto_mvp.supply_001 import evaluate_supply_001,build_reference,validate_reference

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/cdd_003"
def read(path): return json.loads(path.read_text(encoding="utf-8"))
MODEL = read(BASE/"model.json")
SCENARIOS = read(BASE/"scenarios.json")

def scenario(i=0): return copy.deepcopy(SCENARIOS[i])
def evaluate(p): return evaluate_supply_001(p).to_dict()
def ev(value):
    return {"value":value,"status":"UNKNOWN" if value is None else "ASSUMED","observed_at":None,"valid_until":None}
def pointer(doc, ref):
    for part in ref.split("/")[1:]:
        doc = doc[int(part)] if isinstance(doc,list) else doc[part]
    return doc
def by_option(result,option):
    return next(x for x in result["alternatives"] if x["option"]==option)
def set_supply(p,option,field,value):
    p["replenishment"][option][field]=ev(value)

class CDD003Tests(unittest.TestCase):
    def assert_no_authority(self, d):
        for k in ("execution_permitted","order_permitted","production_release_permitted"):
            self.assertIs(d["governance"][k],False)
        self.assertIs(d["governance"]["human_authorization_required"],True)
        self.assertIs(d["context"]["corpus_ingestion_permitted"],False)
        self.assertIsNone(d["context"]["world_snapshot_id"])
        self.assertIsNone(d["snapshot_id"])
        self.assertIsNone(d["trace_id"])
        self.assertIn(d["selected_action"],("HOLD","BLOCK"))
        self.assertEqual(d["actual_outcome"],{"status":"NOT_OBSERVED"})
        self.assertIsNone(d["expected_outcome"]["net_benefit_eur"])
        self.assertIs(d["expected_outcome"]["realised_savings_claim"],False)

    def test_graph_dag_types_and_provenance(self):
        nodes={n["id"]:n for n in MODEL["nodes"]}
        self.assertEqual(len(nodes),len(MODEL["nodes"]))
        self.assertEqual({n["kind"] for n in nodes.values()},{"lever","external","intermediate","outcome"})
        self.assertEqual({n["id"] for n in nodes.values() if n["kind"]=="lever"},{"wait","standard","expedite"})
        for n in nodes.values():
            self.assertTrue(n["label"] and n["label_de"])
            if n["kind"]=="outcome": self.assertTrue(n["metric"]["definition_de"] and n["metric"]["unit"])
        edges=MODEL["edges"]
        self.assertEqual(len({e["id"] for e in edges}),len(edges))
        self.assertEqual(len({(e["source"],e["target"]) for e in edges}),len(edges))
        incoming={k:set() for k in nodes}
        adjacency={k:set() for k in nodes}
        types={"computational":"documented","governance":"documented","conceptual":"assumed",
               "physical_hypothesis":"assumed","evidence_gap":"unresolved"}
        for e in edges:
            a,b=e["source"],e["target"]
            self.assertIn(a,nodes);self.assertIn(b,nodes);self.assertNotEqual(a,b)
            self.assertNotEqual(nodes[a]["kind"],"outcome")
            self.assertNotIn(nodes[b]["kind"],("lever","external"))
            self.assertEqual(e["status"],types[e["relation_type"]])
            self.assertTrue(e["rationale"] and e["rationale_de"])
            if e["status"]=="documented":
                self.assertEqual(e["reference"],MODEL["evaluator_ref"])
                self.assertIsNone(e["missing_evidence"])
            else:
                self.assertTrue(e["missing_evidence"]);self.assertIsNone(e["reference"])
            incoming[b].add(a);adjacency[a].add(b)
        while incoming:
            ready={k for k,v in incoming.items() if not v}
            self.assertTrue(ready,"cycle in explanatory graph")
            incoming={k:v-ready for k,v in incoming.items() if k not in ready}
        for start in ("wait","standard","expedite","gate","preference"):
            seen=set();pending=[start]
            while pending:
                for v in adjacency[pending.pop()]:
                    if v not in seen:seen.add(v);pending.append(v)
            self.assertFalse(seen & {"real_execution","real_inventory","actual_shortfall","actual_downtime","net_benefit"})

    def test_model_scope_binding_and_refs(self):
        for key in ("contract_ref","evaluator_ref","scenario_ref","world_model_ref"):
            self.assertTrue((ROOT/MODEL[key]).is_file())
        wm=read(ROOT/MODEL["world_model_ref"])
        binding=next(b for b in wm["bindings"] if b["id"]=="SUPPLY-001")
        self.assertEqual(MODEL["world_model_binding"]["status"],"PLANNED")
        self.assertEqual(MODEL["world_model_binding"]["entities"],binding["entities"])
        self.assertIsNone(MODEL["world_model_binding"]["snapshot_id"])
        self.assertEqual(MODEL["scope"]["line"],wm["line_id"])
        self.assertIs(MODEL["governance"]["execution_permitted"],False)
        self.assertIs(MODEL["governance"]["corpus_ingestion_permitted"],False)
        self.assertEqual(MODEL["temporal_context"]["operational_validity"],"UNKNOWN")
        self.assertIs(MODEL["temporal_context"]["automatic_reopening"],False)

    def test_s01_wait_and_overflow(self):
        d=evaluate(scenario())
        self.assertEqual(d["governance"]["conditional_preferred_option"],"WAIT")
        self.assertEqual(d["expected_outcome"]["conditional_end_buffer_sets"],3)
        self.assertEqual([x["scenario_feasibility"] for x in d["alternatives"]],["ALLOW","ALLOW","BLOCK"])
        self.assertIn("CAPACITY_EXCEEDED",d["alternatives"][2]["reasons"])
        self.assertIsNone(d["alternatives"][2]["projection"])
        self.assert_no_authority(d)

    def test_s02_empty_buffer_expedite_and_no_backfill(self):
        d=evaluate(scenario(1))
        self.assertEqual(d["governance"]["conditional_preferred_option"],"EXPEDITE_REPLENISH")
        self.assertEqual([x["scenario_feasibility"] for x in d["alternatives"]],["BLOCK","BLOCK","ALLOW"])
        self.assertEqual(d["alternatives"][0]["projection"]["unmet_demand_sets"],12)
        self.assertEqual(d["alternatives"][1]["projection"]["unmet_demand_sets"],8)
        self.assertEqual(d["alternatives"][2]["projection"]["unmet_demand_sets"],0)
        self.assertEqual(d["expected_outcome"]["conditional_end_buffer_sets"],0)
        self.assert_no_authority(d)

    def test_s03_unknown_is_not_zero(self):
        d=evaluate(scenario(2))
        self.assertIsNone(d["governance"]["conditional_preferred_option"])
        self.assertEqual([x["scenario_feasibility"] for x in d["alternatives"]],["HOLD"]*3)
        self.assertTrue(all(x["projection"] is None for x in d["alternatives"]))
        self.assertIsNone(d["expected_outcome"]["conditional_unmet_demand_sets"])
        self.assert_no_authority(d)

    def test_regular_prefers_standard_when_both_cover(self):
        p=scenario(1);set_supply(p,"STANDARD_REPLENISH","delivery_min",4)
        d=evaluate(p)
        self.assertEqual(d["governance"]["conditional_preferred_option"],"STANDARD_REPLENISH")
        self.assertEqual([x["scenario_feasibility"] for x in d["alternatives"]],["BLOCK","ALLOW","ALLOW"])
        self.assert_no_authority(d)

    def test_all_blocked_no_fabricated_winner(self):
        p=scenario(1);set_supply(p,"EXPEDITE_REPLENISH","material_eligible",False)
        d=evaluate(p)
        self.assertEqual(d["selected_action"],"BLOCK")
        self.assertIsNone(d["governance"]["conditional_preferred_option"])
        self.assertIsNone(d["expected_outcome"]["conditional_end_buffer_sets"])
        self.assert_no_authority(d)

    def test_known_prohibition_beats_unknown(self):
        p=scenario(2);set_supply(p,"STANDARD_REPLENISH","route_permitted",False)
        d=evaluate(p)
        self.assertEqual(by_option(d,"STANDARD_REPLENISH")["scenario_feasibility"],"BLOCK")
        self.assertEqual(by_option(d,"EXPEDITE_REPLENISH")["scenario_feasibility"],"HOLD")
        self.assert_no_authority(d)

    def test_unknown_permission_cannot_allow_receipt(self):
        p=scenario(1);set_supply(p,"EXPEDITE_REPLENISH","source_available",None)
        d=evaluate(p);a=by_option(d,"EXPEDITE_REPLENISH")
        self.assertEqual(a["scenario_feasibility"],"HOLD")
        self.assertIsNone(a["projection"])
        self.assertIsNone(d["governance"]["conditional_preferred_option"])

    def test_late_delivery_blocks(self):
        p=scenario(1);set_supply(p,"EXPEDITE_REPLENISH","delivery_min",21)
        a=by_option(evaluate(p),"EXPEDITE_REPLENISH")
        self.assertEqual(a["scenario_feasibility"],"BLOCK")
        self.assertIn("DELIVERY_OUTSIDE_HORIZON",a["reasons"])

    def test_same_minute_demand_precedes_receipt(self):
        p=scenario(1);set_supply(p,"EXPEDITE_REPLENISH","delivery_min",5)
        a=by_option(evaluate(p),"EXPEDITE_REPLENISH")
        self.assertEqual(a["scenario_feasibility"],"BLOCK")
        self.assertEqual(a["projection"]["events"][0]["event"],"DEMAND")
        self.assertEqual(a["projection"]["unmet_demand_sets"],4)

    def test_quantity_above_capacity_blocks_even_with_unknown_stock(self):
        p=scenario(2);set_supply(p,"EXPEDITE_REPLENISH","delivery_sets",21)
        a=by_option(evaluate(p),"EXPEDITE_REPLENISH")
        self.assertEqual(a["scenario_feasibility"],"BLOCK")
        self.assertIn("DELIVERY_QUANTITY_EXCEEDS_CAPACITY",a["reasons"])

    def test_known_shortfall_before_unknown_delivery_quantity(self):
        p=scenario(1);set_supply(p,"STANDARD_REPLENISH","delivery_sets",None)
        a=by_option(evaluate(p),"STANDARD_REPLENISH")
        self.assertEqual(a["scenario_feasibility"],"BLOCK")
        self.assertIn("UNMET_DEMAND_BEFORE_RECEIPT",a["reasons"])

    def test_wait_does_not_depend_on_supply_permission(self):
        p=scenario()
        for option in p["replenishment"]:
            for key in p["replenishment"][option]:set_supply(p,option,key,None)
        d=evaluate(p)
        self.assertEqual(d["governance"]["conditional_preferred_option"],"WAIT")
        self.assert_no_authority(d)

    def test_zero_demand_is_not_unknown_demand(self):
        p=scenario(1);p["context"]["demand_events"]=ev([])
        self.assertEqual(evaluate(p)["governance"]["conditional_preferred_option"],"WAIT")
        p["context"]["demand_events"]=ev(None)
        self.assertIsNone(evaluate(p)["governance"]["conditional_preferred_option"])

    def test_invalid_inputs_rejected(self):
        mutations=[
            lambda p:p.update(synthetic=False),
            lambda p:p.update(advisory_only=False),
            lambda p:p.update(model_version="wrong"),
            lambda p:p.update(line_id="other"),
            lambda p:p.update(buffer_id="other"),
            lambda p:p.update(as_of="2026-01-01T10:00:00"),
            lambda p:p.update(horizon_min=True),
            lambda p:p["context"].update(buffer_complete_sets=ev(True)),
            lambda p:p["context"].update(buffer_complete_sets=ev(21)),
            lambda p:p["context"].update(buffer_complete_sets=ev(-1)),
            lambda p:p["context"]["buffer_complete_sets"].update(status="VERIFIED"),
            lambda p:p["context"]["buffer_complete_sets"].update(status="UNKNOWN"),
            lambda p:p["context"]["buffer_complete_sets"].update(valid_until="2027-01-01T10:00:00Z"),
            lambda p:p["context"].update(demand_events=ev([{"minute":5,"sets":3},{"minute":5,"sets":3}])),
            lambda p:p["context"].update(demand_events=ev([{"minute":21,"sets":3}])),
            lambda p:set_supply(p,"EXPEDITE_REPLENISH","delivery_sets",0),
            lambda p:set_supply(p,"EXPEDITE_REPLENISH","route_permitted",1),
            lambda p:p["replenishment"].update(OTHER={}),
            lambda p:p.update(extra=True),
        ]
        for i,mutate in enumerate(mutations):
            p=scenario();mutate(p)
            with self.subTest(case=i),self.assertRaises(ValueError):evaluate(p)

    def test_reference_reconstruction_and_model_pointers(self):
        r=read(BASE/"reference.json")
        self.assertTrue(validate_reference(r))
        self.assertEqual(r,build_reference())
        self.assertEqual(len(r["records"]),3)
        for record,s in zip(r["records"],SCENARIOS):
            self.assertEqual(record["scenario"],s)
            d=evaluate(s)
            self.assertEqual(record["result"],d)
            self.assertEqual([x["option"] for x in d["alternatives"]],MODEL["alternatives"])
            self.assert_no_authority(d)
            for n in MODEL["nodes"]:
                for ref in n["input_refs"]:pointer(s,ref)
                for ref in n["output_refs"]:pointer(d,ref)

    def test_reference_tampering_rejected(self):
        r=build_reference()
        mutations=[
            lambda x:x["records"][0]["result"]["governance"].update(execution_permitted=True),
            lambda x:x["records"][1]["result"]["context"]["provenance"].update(input_sha256="wrong"),
            lambda x:x["records"][2]["scenario"]["context"]["buffer_complete_sets"].update(value=0),
            lambda x:x.update(execution_permitted=0),
            lambda x:x["records"].reverse(),
        ]
        for i,mutate in enumerate(mutations):
            x=copy.deepcopy(r);mutate(x)
            with self.subTest(case=i),self.assertRaises(ValueError):validate_reference(x)

    def test_determinism_and_no_input_mutation(self):
        p=scenario(1);before=copy.deepcopy(p)
        self.assertEqual(evaluate(p),evaluate(p))
        self.assertEqual(p,before)

if __name__=="__main__":
    unittest.main()
