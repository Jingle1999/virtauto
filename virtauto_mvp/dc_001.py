"""Read-only, separate synthetic corpus catalog. No production corpus ingestion."""
from virtauto_mvp import dt_001,ds_001
from virtauto_mvp.industrial_reference import DENIAL,read,file_ref,same,record_id,emit

BASE="docs/dc_001"

def build_reference():
    dt=read("docs/dt_001/reference.json");dt_001.validate_reference(dt)
    ds=read("docs/ds_001/reference.json");ds_001.validate_reference(ds)
    entries=[]
    for path,ref,identity,kind in [("docs/dt_001/reference.json",dt,"trace_id",None),
                                   ("docs/ds_001/reference.json",ds,"simulation_id","CONDITIONAL_SYNTHETIC_SIMULATION")]:
        for idx,r in enumerate(ref["records"]):
            parent=(r.get("simulation") or {}).get("baseline_trace_id") if identity=="trace_id" else r["baseline_trace_id"]
            category=kind or r["record_kind"]
            body={"category":category,"domain":r["domain"],"source_record_id":r[identity],
                  "source_record_sha256":dt_001.digest(r),"source":file_ref(path),
                  "pointer":f"/records/{idx}","parent_trace_id":parent,
                  "operational":False,"actual_outcome":"NOT_OBSERVED","corpus_ingestion_permitted":False}
            entries.append({"catalog_id":record_id("dc",body),**body})
    ids=[e["source_record_id"] for e in entries]
    if len(set(ids))!=len(ids) or any(e["parent_trace_id"] not in ids for e in entries if e["parent_trace_id"] is not None):
        raise ValueError("duplicate or dangling corpus source")
    return {"id":"DC-001","version":"0.1","mode":"READ_ONLY_SYNTHETIC_CATALOG",
            "governance":dict(DENIAL),"sources":[file_ref(x) for x in
             (BASE+"/contract.md","virtauto_mvp/dc_001.py","virtauto_mvp/industrial_reference.py")],
            "operational_records":0,"entries":entries}

def validate_reference(reference):return same(reference,build_reference(),"DC-001")
if __name__=="__main__":emit(build_reference())
