"""Offline shared-world reference; existing evaluators remain authoritative locally."""
from copy import deepcopy
from datetime import datetime,timedelta
from virtauto_mvp import wm_001,cdd_001,dt_001,dc_001
from virtauto_mvp.energy_001 import evaluate_energy_001
from virtauto_mvp.supply_001 import evaluate_supply_001
from virtauto_mvp.industrial_reference import DENIAL,read,file_ref,same,record_id,emit,exact

BASE="docs/iddt_001"
IDS=("IDDT-A","IDDT-B","IDDT-C","IDDT-B-FUTURE","IDDT-B-CONFLICT")
def offset(t,minutes):
    return (datetime.fromisoformat(t.replace("Z","+00:00"))+timedelta(minutes=minutes)).isoformat()

def _quality(case,w,parent):
    if parent:
        q=deepcopy(parent["decisions"]["QUALITY"]["input"])
        q.update(id=case["id"],as_of=w["as_of"])
        if case["inspection"]!=parent["case"]["inspection"]:raise ValueError("unapproved inspection change")
    else:
        vals=case["inspection"]
        if vals not in ([],["PASS","PASS","PASS"],["PASS","PASS","FAIL"]):raise ValueError("invalid inspection profile")
        if w["door_state_version"]!=1:raise ValueError("no supplied history")
        q={"id":case["id"],"synthetic":True,"door_id":"SYN-TVL-"+w["door_id"],"as_of":w["as_of"],
           "states":[{"version":1,"at":offset(w["as_of"],-2),"condition":"Synthetic state"}],
           "current_state_version":1,
           "evidence":[{"id":case["id"]+"-"+scope,"scope":scope,"result":v,"state_version":1,"inspection_version":1,
                        "inspected_at":offset(w["as_of"],-1),"applicability":"ASSUMED_VALID","reason":"Explicit synthetic inspection assumption"}
                       for scope,v in zip(cdd_001.SCOPES,vals)],
           "events":[],"lever_options":["hold","inspect","rework","request"],
           "governance":{"status":"NOT_EVALUATED","decision":None,"decision_object_ref":None,"trace_ref":None,"illustrative_expectation":None,"expectation_source":None},
           "handover":{"status":"NOT_OBSERVED","at":None},"observed_outcomes":dict.fromkeys(("quality","escape","flow","trace","rework_outcome")),
           "redecision_triggers":["new applicable evidence","state change"]}
    vals=[e["result"] for e in q["evidence"]]
    summary="FAIL" if "FAIL" in vals else "PASS" if vals==["PASS"]*3 else None
    if summary!=w["inspection_summary"]["value"]:raise ValueError("inconsistent inspection summary")
    return q

def _wrap(domain,wid,p,r,native,sources):
    g=r["governance"]
    if domain=="QUALITY":
        if g["authorization"] is not False or g["physical_execution"] is not False:raise ValueError("authorization")
    elif g["execution_permitted"] is not False:raise ValueError("execution")
    body={"domain":domain,"world_snapshot_sha256":wid,"input":p,"input_sha256":dt_001.digest(p),
          "decision_object":r,"decision_object_sha256":dt_001.digest(r),"native_trace":native,
          "governance":dict(DENIAL),"sources":[file_ref(s) for s in sources]}
    return {"trace_id":record_id("iddt-trace",body),**body}

def build_reference():
    m=read("docs/wm_001/model.json"); worlds={w["id"]:w for w in read("docs/wm_001/snapshots.json")}
    dc=read("docs/dc_001/reference.json");dc_001.validate_reference(dc)
    cases=read(BASE+"/cases.json")
    if [c["id"] for c in cases]!=list(IDS):raise ValueError("case inventory")
    records=[]; parents={}
    for c in cases:
        exact(c,("id","world","parent","changes","energy_profile","supply_profile","inspection"),"integrated case")
        parent=parents.get(c["parent"])
        if c["parent"] is not None and parent is None:raise ValueError("missing parent")
        w=deepcopy(worlds[c["world"]] if parent is None else parent["world"])
        if parent:
            if c["world"]!=parent["case"]["world"] or any(c[k]!=parent["case"][k] for k in ("energy_profile","supply_profile","inspection")):raise ValueError("branch profile drift")
            expected={"IDDT-B-FUTURE":{"buffer_complete_sets":12},"IDDT-B-CONFLICT":{"restart_notice_min":15}}.get(c["id"])
            if c["changes"]!=expected:raise ValueError("branch scope")
            w["id"]=c["id"]+"-WORLD";w["as_of"]=offset(w["as_of"],1)
            for k,v in c["changes"].items():w[k]={"value":v,"evidence":"UNKNOWN" if v is None else "ASSUMED"}
        elif c["changes"]:raise ValueError("base edits prohibited")
        wid=wm_001.validate_snapshot(w,m)
        if c["energy_profile"] not in ("S01","S02","S03") or c["supply_profile"] not in ("S01","S02","S03"):raise ValueError("invalid profile")
        ep="tests/fixtures/energy_001/"+c["energy_profile"].lower()+".json"
        e=read(ep);e.update(scenario_id=c["id"],decision_timestamp=w["as_of"])
        e["trigger"]["stop_confirmed"]={"value":None if w["line_state"]["value"] is None else w["line_state"]["value"]=="STOPPED","evidence":w["line_state"]["evidence"]}
        if w["aux_state"]["value"]!="READY":raise ValueError("READY reference only")
        e["trigger"]["current_state"]=w["aux_state"]["value"]
        e["decision_context"]["guaranteed_restart_notice_min"]=deepcopy(w["restart_notice_min"])
        s=deepcopy(next(x for x in read("docs/cdd_003/scenarios.json") if x["scenario_id"]==c["supply_profile"]))
        s.update(scenario_id=c["id"],as_of=w["as_of"])
        for k,v in (("buffer_complete_sets",w["buffer_complete_sets"]["value"]),("buffer_capacity_sets",w["buffer_capacity_sets"])):
            s["context"][k]={"value":v,"status":"UNKNOWN" if v is None else "ASSUMED","observed_at":None,"valid_until":None}
        q=_quality(c,w,parent); qr=cdd_001.evaluate(q)
        decisions={
          "ENERGY":_wrap("ENERGY",wid,e,evaluate_energy_001(e).to_dict(),None,[ep,"virtauto_mvp/energy_001.py"]),
          "SUPPLY":_wrap("SUPPLY",wid,s,evaluate_supply_001(s).to_dict(),None,["docs/cdd_003/scenarios.json","virtauto_mvp/supply_001.py"]),
          "QUALITY":_wrap("QUALITY",wid,q,qr["decision_object"],qr["evaluation_trace"],["virtauto_mvp/cdd_001.py",cdd_001.CONTRACT])}
        body={"case":c,"kind":"CONDITIONAL_SYNTHETIC_SHARED_WORLD" if parent else "SYNTHETIC_SHARED_WORLD",
              "parent_record_id":parent["record_id"] if parent else None,"world":w,"world_snapshot_sha256":wid,
              "decisions":decisions,"governance":dict(DENIAL)}
        r={"record_id":record_id("iddt",body),**body};records.append(r);parents[c["id"]]=r
    return {"id":"IDDT-001","version":"0.1","governance":dict(DENIAL),"sources":[file_ref(x) for x in
       (BASE+"/cases.json",BASE+"/contract.md","docs/wm_001/model.json","docs/wm_001/snapshots.json","virtauto_mvp/wm_001.py","docs/dc_001/reference.json","virtauto_mvp/iddt_001.py","virtauto_mvp/industrial_reference.py")],"records":records}

def validate_reference(reference):return same(reference,build_reference(),"IDDT-001")
if __name__=="__main__":emit(build_reference())
