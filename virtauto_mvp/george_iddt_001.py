"""Read-only GEORGE coordination demonstration, not an operational agent."""
from virtauto_mvp import iddt_001
from virtauto_mvp.industrial_reference import DENIAL,read,file_ref,same,record_id,emit
BASE="docs/george_iddt_001"
CONTRACT="ops/contracts/george_contract_v1.json"

def build_reference():
    contract=read(CONTRACT)
    limits=contract["modes"]["HUMAN_GUARDED"]
    if contract["default_mode"]!="HUMAN_GUARDED" or limits["can_apply"] is not False or limits["requires_human_approval"] is not True:
        raise ValueError("unexpected existing governance")
    ref=read("docs/iddt_001/reference.json");iddt_001.validate_reference(ref)
    records=[]
    for r in ref["records"]:
        d=r["decisions"]; e=d["ENERGY"]["decision_object"]["governance"];s=d["SUPPLY"]["decision_object"]["governance"]
        q=d["QUALITY"]["decision_object"]["selected_action"]
        flags=["HUMAN_REVIEW_REQUIRED"]
        if q=="BLOCK":flags.append("QUALITY_LOCAL_GATE_BLOCK")
        if q=="HOLD":flags.append("QUALITY_EVIDENCE_INCOMPLETE")
        if s["conditional_preferred_option"] is None:flags.append("MATERIAL_EVIDENCE_OR_FEASIBILITY_REVIEW")
        if s["conditional_preferred_option"]=="EXPEDITE_REPLENISH":flags.append("PRIORITY_SUPPLY_REVIEW")
        if e["conditional_preferred_state"]!="READY" and s["conditional_preferred_option"] in ("STANDARD_REPLENISH","EXPEDITE_REPLENISH"):
            flags.append("RESTART_AND_SUPPLY_COORDINATION_REQUIRED")
        body={"case_id":r["case"]["id"],"iddt_record_id":r["record_id"],"world_snapshot_sha256":r["world_snapshot_sha256"],
              "local_decisions":{"QUALITY":q,"ENERGY":e,"SUPPLY":s},"trace_refs":{k:v["trace_id"] for k,v in d.items()},
              "review_flags":flags,"status":"HUMAN_REVIEW_ONLY","actions":[],"global_release":False,"governance":dict(DENIAL)}
        records.append({"coordination_id":record_id("george-iddt",body),**body})
    return {"id":"GEORGE-IDDT-001","version":"0.1","mode":"OFFLINE_HUMAN_GUARDED_REFERENCE","governance":dict(DENIAL),
            "sources":[file_ref(x) for x in (BASE+"/contract.md",CONTRACT,"ops/contracts/george_contract_v1.md",
                "docs/iddt_001/reference.json","virtauto_mvp/george_iddt_001.py","virtauto_mvp/industrial_reference.py")],"records":records}

def validate_reference(reference):return same(reference,build_reference(),"GEORGE-IDDT-001")
if __name__=="__main__":emit(build_reference())
