"""CDD-002 structural and integration checks; no new evaluator."""
import copy
import json
import unittest
from pathlib import Path
from virtauto_mvp.energy_001 import evaluate_energy_001

ROOT = Path(__file__).resolve().parents[1]

def read(ref):
    return json.loads((ROOT / ref).read_text(encoding="utf-8"))

MODEL = read("docs/cdd_002/model.json")
SCENARIOS = read("docs/cdd_002/scenarios.json")

def pointer(doc, ref):
    for part in ref.split("/")[1:]:
        doc = doc[int(part)] if isinstance(doc, list) else doc[part]
    return doc

def scenario(index=0):
    return read(SCENARIOS[index]["input_ref"])

class CDD002Tests(unittest.TestCase):
    def test_graph_inventory_and_dag(self):
        nodes = {n["id"]: n for n in MODEL["nodes"]}
        self.assertEqual(len(nodes), len(MODEL["nodes"]))
        self.assertEqual({n["kind"] for n in nodes.values()}, {"lever", "external", "intermediate", "outcome"})
        self.assertEqual({n["id"] for n in nodes.values() if n["kind"] == "lever"}, {"keep_ready", "request_eco", "request_deep_eco"})
        for n in nodes.values():
            self.assertTrue(n["label"] and n["label_de"])
            if n["kind"] == "outcome":
                self.assertTrue(n["metric"]["definition"] and n["metric"]["definition_de"] and n["metric"]["unit"])
        edges = MODEL["edges"]
        self.assertEqual(len({e["id"] for e in edges}), len(edges))
        self.assertEqual(len({(e["source"], e["target"]) for e in edges}), len(edges))
        incoming = {k: set() for k in nodes}
        for e in edges:
            a, b = e["source"], e["target"]
            self.assertIn(a, nodes)
            self.assertIn(b, nodes)
            self.assertNotEqual(a,b)
            self.assertNotEqual(nodes[a]["kind"], "outcome")
            self.assertNotIn(nodes[b]["kind"], {"lever", "external"})
            self.assertIn(e["status"], {"documented", "assumed", "unresolved"})
            self.assertTrue(e["rationale"] and e["rationale_de"])
            if e["status"] == "documented":
                self.assertEqual(e["reference"], MODEL["evaluator_ref"])
                self.assertIsNone(e["missing_evidence"])
            else:
                self.assertIsNone(e["reference"])
                self.assertTrue(e["missing_evidence"])
            incoming[b].add(a)
        while incoming:
            ready = {k for k, v in incoming.items() if not v}
            self.assertTrue(ready, "cycle in static model")
            incoming = {k: v-ready for k, v in incoming.items() if k not in ready}

    def test_no_horizon_to_governance_or_proposal_to_physical_path(self):
        adjacency = {}
        for e in MODEL["edges"]:
            adjacency.setdefault(e["source"], set()).add(e["target"])
        def reachable(start):
            pending, seen = [start], set()
            while pending:
                node = pending.pop()
                for target in adjacency.get(node, ()):
                    if target not in seen:
                        seen.add(target)
                        pending.append(target)
            return seen
        self.assertTrue({"ranking", "conditional_energy", "conditional_cost"} <= reachable("horizon"))
        self.assertFalse({"admissibility", "advisory_gate", "actual_state"} & reachable("horizon"))
        for lever in ("keep_ready", "request_eco", "request_deep_eco", "advisory_gate", "ranking"):
            self.assertNotIn("actual_state", reachable(lever))
        self.assertNotIn("ranking", reachable("price"))

    def test_reference_binding_and_governance(self):
        self.assertEqual(MODEL["mode"], "explanatory_only")
        self.assertEqual(MODEL["decision_product"], "ENERGY-001")
        for key in ("contract_ref", "evaluator_ref", "world_model_ref"):
            self.assertTrue((ROOT / MODEL[key]).is_file())
        wm = read(MODEL["world_model_ref"])
        binding = next(b for b in wm["bindings"] if b["id"] == "ENERGY-001")
        self.assertEqual(MODEL["world_model_binding"]["status"], binding["status"])
        self.assertEqual(MODEL["world_model_binding"]["entities"], binding["entities"])
        self.assertIsNone(MODEL["world_model_binding"]["snapshot_id"])
        self.assertEqual(MODEL["governance"]["evaluation_authority"], MODEL["evaluator_ref"])
        self.assertIs(MODEL["governance"]["execution_permitted"], False)
        self.assertIs(MODEL["governance"]["conditional_allow_is_authorization"], False)
        self.assertIs(MODEL["governance"]["human_authorization_required"], True)
        t = MODEL["temporal_context"]
        self.assertEqual(t["horizon_semantics"], "CONDITIONAL_EX_POST_ONLY")
        self.assertEqual(t["operational_validity"], "UNKNOWN")
        self.assertIsNone(t["validity_window"])
        self.assertIs(t["automatic_reopening"], False)

    def test_scenario_references_and_existing_outputs(self):
        self.assertEqual([s["id"] for s in SCENARIOS], ["S01","S02","S03"])
        expected_paths = [
            ("DEEP_ECO", "HOLD", ["ALLOW","ALLOW","ALLOW"], 14.2),
            ("READY", "BLOCK", ["ALLOW","BLOCK","BLOCK"], 0),
            ("READY", "HOLD", ["ALLOW","HOLD","HOLD"], 0),
        ]
        for s, (winner, gate, feasibility, saving) in zip(SCENARIOS, expected_paths):
            with self.subTest(scenario=s["id"]):
                payload = read(s["input_ref"])
                published = read(s["result_ref"])
                actual = evaluate_energy_001(copy.deepcopy(payload)).to_dict()
                self.assertEqual(actual, published)
                self.assertEqual(actual, read(f"demo/decision-center/data/standby/{s['id'].lower()}_result.json"))
                self.assertEqual(payload["scenario_id"], s["id"])
                self.assertEqual(payload["equipment_id"], MODEL["scope"]["asset"])
                self.assertEqual(payload["trigger"]["current_state"], MODEL["scope"]["baseline"])
                self.assertEqual([a["state"] for a in actual["alternatives"]], MODEL["alternatives"])
                self.assertEqual(actual["governance"]["conditional_preferred_state"], winner)
                self.assertEqual(actual["selected_action"], gate)
                self.assertEqual([a["scenario_feasibility"] for a in actual["alternatives"]], feasibility)
                self.assertEqual(actual["expected_outcome"]["conditional_energy_saving_kwh"], saving)
                self.assertIs(actual["governance"]["execution_permitted"], False)
                self.assertEqual(actual["actual_outcome"], {})
                self.assertIsNone(actual["expected_outcome"]["net_benefit_eur"])
                self.assertIs(actual["expected_outcome"]["realised_savings_claim"], False)
                self.assertIs(s["execution_permitted"], False)
                self.assertIs(s["synthetic"], True)
                self.assertIsNone(s["world_snapshot_id"])
                self.assertIsNone(s["observed_outcomes"])
                self.assertEqual(s["operational_validity"], "UNKNOWN")
                for n in MODEL["nodes"]:
                    for ref in n["input_refs"]:
                        pointer(payload, ref)
                    for ref in n["output_refs"]:
                        pointer(actual, ref)

    def test_hindsight_cannot_override_restart_constraint(self):
        p = scenario(1)
        p["analysis_horizon_min"] = 10000
        d = evaluate_energy_001(p).to_dict()
        self.assertEqual(d["selected_action"], "BLOCK")
        self.assertEqual(d["governance"]["conditional_preferred_state"], "READY")

    def test_known_prohibition_beats_missing_evidence(self):
        p = scenario(2)
        p["decision_context"]["state_approval"]["ECO"]["value"] = False
        d = evaluate_energy_001(p).to_dict()
        self.assertEqual(d["alternatives"][1]["scenario_feasibility"], "BLOCK")
        self.assertEqual(d["alternatives"][2]["scenario_feasibility"], "HOLD")
        self.assertIs(d["governance"]["execution_permitted"], False)

    def test_welding_blocks_state_changes(self):
        p = scenario()
        p["trigger"]["welding_active"]["value"] = True
        d = evaluate_energy_001(p).to_dict()
        self.assertEqual([a["scenario_feasibility"] for a in d["alternatives"][1:]], ["BLOCK","BLOCK"])

    def test_unknown_baseline_cannot_be_recommended(self):
        p = scenario()
        p["decision_context"]["thermal_permission"]["READY"] = {"value": None, "evidence": "UNKNOWN"}
        d = evaluate_energy_001(p).to_dict()
        self.assertIsNone(d["governance"]["realtime_recommended_state"])
        self.assertIs(d["governance"]["execution_permitted"], False)

    def test_unknown_price_does_not_invent_savings_or_change_ranking(self):
        p = scenario()
        p["decision_context"]["energy_price_eur_per_kwh"] = {"value": None, "evidence": "UNKNOWN"}
        d = evaluate_energy_001(p).to_dict()
        self.assertEqual(d["governance"]["conditional_preferred_state"], "DEEP_ECO")
        self.assertIsNone(d["expected_outcome"]["conditional_avoided_energy_cost_eur"])
        self.assertIsNone(d["expected_outcome"]["net_benefit_eur"])

    def test_invalid_operational_payload_rejected(self):
        for key, value in [("synthetic",False), ("advisory_only",False), ("analysis_horizon_semantics","REALTIME_FORECAST")]:
            with self.subTest(key=key):
                p = scenario()
                p[key] = value
                with self.assertRaises(ValueError):
                    evaluate_energy_001(p)

if __name__ == "__main__":
    unittest.main()
