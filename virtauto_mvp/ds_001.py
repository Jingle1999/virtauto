"""Bounded hypothetical energy and supply evaluations using original evaluators."""
from copy import deepcopy
from datetime import datetime,timedelta
from virtauto_mvp import dt_001
from virtauto_mvp.energy_001 import evaluate_energy_001
from virtauto_mvp.supply_001 import evaluate_supply_001
from virtauto_mvp.industrial_reference import DENIAL,read,file_ref,same,record_id,emit,exact

BASE="docs/ds_001"
CASES=tuple(f"{d}-SIM-{i:02}" for d in ("E","S") for i in range(1,5))

def _future(base,case):
    p=deepcopy(base)
    a=case["assumptions"]
    domain=case["domain"]
    p["scenario_id"]="S03-"+case["id"]
    time_key="decision_timestamp" if domain=="ENERGY" else "as_of"
    p[time_key]=(datetime.fromisoformat(p[time_key].replace("Z","+00:00"))+timedelta(minutes=1)).isoformat()
    def energy_ev(v):return {"value":v,"evidence":"UNKNOWN" if v is None else "ASSUMED"}
    def supply_ev(v):return {"value":v,"status":"UNKNOWN" if v is None else "ASSUMED","observed_at":None,"valid_until":None}
    changed=[]
    if domain=="ENERGY":
        exact(a,() if case["id"]=="E-SIM-01" else ("notice","eco_thermal","deep_thermal"),"energy assumptions")
        if a:
            ctx=p["decision_context"]
            for key,field in [("notice","guaranteed_restart_notice_min")]:
                ctx[field]=energy_ev(a[key]);changed.append("/decision_context/"+field)
            for key,state in [("eco_thermal","ECO"),("deep_thermal","DEEP_ECO")]:
                ctx["thermal_permission"][state]=energy_ev(a[key]);changed.append("/decision_context/thermal_permission/"+state)
        result=evaluate_energy_001(p).to_dict()
    elif domain=="SUPPLY":
        exact(a,() if case["id"]=="S-SIM-01" else ("stock","expedite_available"),"supply assumptions")
        if a:
            p["context"]["buffer_complete_sets"]=supply_ev(a["stock"])
            p["replenishment"]["EXPEDITE_REPLENISH"]["source_available"]=supply_ev(a["expedite_available"])
            changed=["/context/buffer_complete_sets","/replenishment/EXPEDITE_REPLENISH/source_available"]
        result=evaluate_supply_001(p).to_dict()
    else: raise ValueError("unsupported domain")
    return p,result,changed

def build_reference():
    traces=read("docs/dt_001/reference.json")
    dt_001.validate_reference(traces)
    cases=read(BASE+"/cases.json")
    if type(cases) is not list or [c["id"] for c in cases]!=list(CASES):raise ValueError("case inventory")
    records=[]
    for case in cases:
        exact(case,("id","domain","baseline","assumptions"),"simulation case")
        domain="ENERGY" if case["id"].startswith("E-") else "SUPPLY"
        if case["domain"]!=domain or case["baseline"]!="S03":raise ValueError("simulation scope mismatch")
        b=next(r for r in traces["records"] if r["domain"]==domain and r["scenario_id"]=="S03" and r["record_kind"]=="SYNTHETIC_EVALUATION")
        future,result,changed=_future(b["input_snapshot"],case)
        if result["governance"]["execution_permitted"] is not False:raise ValueError("operational output")
        native_digest=dt_001.digest(result)
        result["context"]["simulation_provenance"]={"mode":"CONDITIONAL_SYNTHETIC_SIMULATION",
            "case_id":case["id"],"baseline_trace_id":b["trace_id"],"hypothetical_evidence_pointers":changed,
            "corpus_ingestion":False,"requires_simulation_record":True}
        body={"schema_version":"ds_001_record_v0.1","kind":"CONDITIONAL_SYNTHETIC_SIMULATION","domain":domain,
              "case":case,"baseline_trace_id":b["trace_id"],"baseline_input_sha256":b["input_sha256"],
              "hypothetical_input":future,"hypothetical_input_sha256":dt_001.digest(future),
              "hypothetical_evidence_pointers":changed,"time_offset_seconds":60,
              "decision_object":result,"decision_object_sha256":dt_001.digest(result),"native_decision_object_sha256":native_digest,
              "governance":dict(DENIAL),"sources":[file_ref(x) for x in
               (BASE+"/cases.json",BASE+"/contract.md","virtauto_mvp/ds_001.py","virtauto_mvp/industrial_reference.py",
                "docs/dt_001/reference.json","virtauto_mvp/energy_001.py" if domain=="ENERGY" else "virtauto_mvp/supply_001.py")]}
        records.append({"simulation_id":record_id("ds",body),**body})
    return {"id":"DS-001","version":"0.1","governance":dict(DENIAL),"records":records}

def validate_reference(reference):return same(reference,build_reference(),"DS-001")
if __name__=="__main__":emit(build_reference())
