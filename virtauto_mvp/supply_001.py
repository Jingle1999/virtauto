"""Isolated synthetic SUPPLY-001 evaluation. No order, dispatch or production control."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

from virtauto_core.decision_object import DecisionObject

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/cdd_003"
OPTIONS = ("WAIT", "STANDARD_REPLENISH", "EXPEDITE_REPLENISH")
FIELDS = ("delivery_min", "delivery_sets", "source_available", "material_eligible", "route_permitted")
CONTEXT_FIELDS = ("buffer_complete_sets", "buffer_capacity_sets", "demand_events")

def _exact(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"{label}: unexpected or missing fields")

def _integer(value, label, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label}: integer >= {minimum} required")
    return value

def _timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be ISO 8601 with offset")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("invalid timestamp") from exc
    if dt.tzinfo is None:
        raise ValueError("timestamp must have offset")
    return dt

def _evidence(item, label):
    _exact(item, ("value","status","observed_at","valid_until"), label)
    if item["status"] not in ("ASSUMED","UNKNOWN"):
        raise ValueError(f"{label}: only ASSUMED or UNKNOWN synthetic evidence")
    if (item["value"] is None) != (item["status"] == "UNKNOWN"):
        raise ValueError(f"{label}: UNKNOWN iff value is null")
    if item["observed_at"] is not None or item["valid_until"] is not None:
        raise ValueError(f"{label}: no real observation or expiry evidence in v0.1")
    return item["value"]

def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def _digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",",":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def _file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def _provenance(payload):
    return {
        "input_sha256": _digest(payload),
        "model_sha256": _file_sha(BASE / "model.json"),
        "contract_sha256": _file_sha(BASE / "decision_contract_v0.1.md"),
        "evaluator_sha256": _file_sha(Path(__file__)),
        "semantics": "CONTENT_INTEGRITY_NOT_AUTHENTICATION",
    }

def _normalize(payload):
    _exact(payload, ("scenario_id","decision_type","model_version","as_of","synthetic","advisory_only",
                     "line_id","buffer_id","horizon_min","context","replenishment"), "scenario")
    if payload["synthetic"] is not True or payload["advisory_only"] is not True:
        raise ValueError("synthetic advisory-only input required")
    if (payload["decision_type"] != "LINE_SIDE_REPLENISHMENT" or payload["model_version"] != "0.1"
            or payload["line_id"] != "LINE-001" or payload["buffer_id"] != "BUF"):
        raise ValueError("unsupported decision scope or model version")
    sid = payload["scenario_id"]
    if not isinstance(sid,str) or not sid.strip():
        raise ValueError("scenario ID required")
    _timestamp(payload["as_of"])
    horizon = _integer(payload["horizon_min"], "horizon_min", 1)
    ctx = payload["context"]
    _exact(ctx, CONTEXT_FIELDS, "context")
    stock, capacity, demand = (_evidence(ctx[k], k) for k in CONTEXT_FIELDS)
    if stock is not None: _integer(stock,"stock")
    if capacity is not None: _integer(capacity,"capacity",1)
    if stock is not None and capacity is not None and stock > capacity:
        raise ValueError("initial stock exceeds capacity")
    if demand is not None:
        if not isinstance(demand,list):
            raise ValueError("demand_events must be a list")
        prior = -1
        for event in demand:
            _exact(event, ("minute","sets"), "demand event")
            minute = _integer(event["minute"],"demand minute")
            _integer(event["sets"],"demand sets",1)
            if minute <= prior or minute > horizon:
                raise ValueError("demand events must be distinct, ordered, within horizon")
            prior = minute
    supplies = payload["replenishment"]
    _exact(supplies, OPTIONS[1:], "replenishment")
    values = {}
    for option in OPTIONS[1:]:
        _exact(supplies[option], FIELDS, option)
        v = {k:_evidence(supplies[option][k],f"{option}.{k}") for k in FIELDS}
        if v["delivery_min"] is not None: _integer(v["delivery_min"],"delivery_min")
        if v["delivery_sets"] is not None: _integer(v["delivery_sets"],"delivery_sets",1)
        for k in FIELDS[2:]:
            if v[k] is not None and type(v[k]) is not bool:
                raise ValueError(f"{option}.{k}: boolean or null required")
        values[option] = v
    return horizon, stock, capacity, demand, values

def _project(stock, capacity, demand, delivery=None):
    """Fixed demand appointments; simultaneous demand precedes receipt; no backlog."""
    events = [(e["minute"],0,e["sets"]) for e in demand]
    if delivery is not None:
        events.append((delivery[0],1,delivery[1]))
    balance = stock
    unmet = 0
    history = []
    for minute, kind, qty in sorted(events):
        if kind == 0:
            served = min(balance,qty)
            balance -= served
            unmet += qty-served
            history.append({"minute":minute,"event":"DEMAND","sets":qty,
                            "unmet_sets":qty-served,"buffer_sets":balance})
        else:
            if balance + qty > capacity:
                # The infeasible receipt is not applied. No fabricated stock trajectory.
                return None, "CAPACITY_EXCEEDED"
            balance += qty
            history.append({"minute":minute,"event":"HYPOTHETICAL_RECEIPT","sets":qty,
                            "unmet_sets":0,"buffer_sets":balance})
    return {"unmet_demand_sets":unmet,"end_buffer_sets":balance,"events":history}, None

def evaluate_supply_001(payload: dict) -> DecisionObject:
    """Evaluate all fixed hypothetical alternatives; no execution path."""
    horizon, stock, capacity, demand, supplies = _normalize(payload)
    alternatives = []
    for option in OPTIONS:
        blocked, unknown = [], []
        v = supplies.get(option)
        delivery = None
        if v is not None:
            for field in FIELDS[2:]:
                # A known prohibition prevails over missing evidence.
                if v[field] is False: blocked.append(f"{field.upper()}_FALSE")
            if v["delivery_min"] is not None and v["delivery_min"] > horizon:
                blocked.append("DELIVERY_OUTSIDE_HORIZON")
            if capacity is not None and v["delivery_sets"] is not None and v["delivery_sets"] > capacity:
                blocked.append("DELIVERY_QUANTITY_EXCEEDS_CAPACITY")
            unknown.extend(f"{k.upper()}_UNKNOWN" for k in FIELDS if v[k] is None)
            if v["delivery_min"] is not None and v["delivery_sets"] is not None:
                delivery = (v["delivery_min"],v["delivery_sets"])
        for name, value in zip(CONTEXT_FIELDS,(stock,capacity,demand)):
            if value is None: unknown.append(f"{name.upper()}_UNKNOWN")
        projection = None
        # If a complete trajectory cannot be calculated, some violations can
        # still be established independently of missing evidence.
        if not blocked and stock is not None and demand is not None and (capacity is None or (v is not None and delivery is None)):
            if v is None:
                if sum(e["sets"] for e in demand) > stock:
                    blocked.append("UNMET_SCHEDULED_DEMAND")
            else:
                if v["delivery_min"] is not None and sum(e["sets"] for e in demand if e["minute"] <= v["delivery_min"]) > stock:
                    blocked.append("UNMET_DEMAND_BEFORE_RECEIPT")
                elif v["delivery_sets"] is not None and sum(e["sets"] for e in demand) > stock + v["delivery_sets"]:
                    blocked.append("INSUFFICIENT_TOTAL_SETS")
        # Independently known inventory/coverage violations can be detected even
        # when supply permissions are missing, but no trajectory is exposed for
        # a prohibited receipt. Never substitute zero for unknown evidence.
        if not blocked and all(x is not None for x in (stock,capacity,demand)) and (v is None or delivery is not None):
            candidate, violation = _project(stock,capacity,demand,delivery)
            if violation:
                blocked.append(violation)
            elif candidate["unmet_demand_sets"] > 0:
                blocked.append("UNMET_SCHEDULED_DEMAND")
                if not unknown:
                    projection = candidate
            elif not unknown:
                projection = candidate
        status = "BLOCK" if blocked else "HOLD" if unknown else "ALLOW"
        alternatives.append({
            "option":option, "scenario_feasibility":status,
            "scenario_feasibility_scope":"CONDITIONAL_SYNTHETIC_ONLY",
            "reasons":blocked+unknown or ["CONDITIONAL_ASSUMPTIONS_ONLY"],
            "projection":projection,
            "execution_permitted":False,
        })
    # Explicit illustrative preference: avoid a delivery when the fixed demand
    # can already be met, else standard before expedite. No cost optimization.
    winner = next((a for a in alternatives if a["scenario_feasibility"]=="ALLOW"),None)
    gate = "BLOCK" if all(a["scenario_feasibility"]=="BLOCK" for a in alternatives[1:]) else "HOLD"
    provenance = _provenance(payload)
    evidence = [{"field":f"context.{k}",**payload["context"][k]} for k in CONTEXT_FIELDS]
    evidence += [{"field":f"replenishment.{option}.{k}",**payload["replenishment"][option][k]}
                 for option in OPTIONS[1:] for k in FIELDS]
    return DecisionObject(
        decision_id=f"SUPPLY-001-{payload['scenario_id']}", decision_type="LINE_SIDE_REPLENISHMENT",
        timestamp=payload["as_of"], selected_action=gate,
        context={"scenario_id":payload["scenario_id"],"line_id":"LINE-001","buffer_id":"BUF",
                 "synthetic":True,"advisory_only":True,"operational_validity":"UNKNOWN",
                 "horizon_min":horizon,"world_snapshot_id":None,
                 "provenance":provenance,"corpus_ingestion_permitted":False},
        governance={"conditional_preferred_option":winner["option"] if winner else None,
                    "realtime_change_gate":gate,"human_authorization_required":True,
                    "execution_permitted":False,"order_permitted":False,
                    "production_release_permitted":False,"decision_rights":"LOCAL_UNCHANGED",
                    "reason":"Synthetic assumptions cannot authorize a delivery or production release."},
        evidence=evidence, alternatives=alternatives,
        expected_outcome={"conditional_unmet_demand_sets":winner["projection"]["unmet_demand_sets"] if winner else None,
                          "conditional_end_buffer_sets":winner["projection"]["end_buffer_sets"] if winner else None,
                          "net_benefit_eur":None,"realised_savings_claim":False},
        actual_outcome={"status":"NOT_OBSERVED"}, trace_id=None, snapshot_id=None,
        contract={"id":"SUPPLY-001","version":"0.1","execution_mode":"PROPOSE_ONLY"},
    )

def build_reference():
    scenarios = _read(BASE / "scenarios.json")
    if not isinstance(scenarios,list) or [s.get("scenario_id") for s in scenarios] != ["S01","S02","S03"]:
        raise ValueError("expected three canonical scenario IDs in order")
    records = []
    for s in scenarios:
        result = evaluate_supply_001(s).to_dict()
        record = {"scenario":s,"result":result}
        records.append({"record_sha256":_digest(record),**record})
    return {"id":"CDD-003","version":"0.1","synthetic":True,
            "execution_permitted":False,"corpus_ingestion_permitted":False,"records":records}

def validate_reference(reference):
    # Local trusted source reconstruction; not a signature or hostile runtime defense.
    if _digest(reference) != _digest(build_reference()):
        raise ValueError("CDD-003 reference mismatch")
    return True

if __name__ == "__main__":
    print(json.dumps(build_reference(),ensure_ascii=False,indent=2,allow_nan=False))
