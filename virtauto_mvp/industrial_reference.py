"""Shared offline reference utilities. No writes, dispatch, or authority."""
from pathlib import Path
import hashlib
import json
from virtauto_mvp.dt_001 import digest

ROOT = Path(__file__).resolve().parents[1]
DENIAL = {"synthetic":True,"operational_audit":False,"authorization":False,
          "execution_permitted":False,"corpus_ingestion_permitted":False,
          "actual_outcome":"NOT_OBSERVED","authority":"LOCAL_UNCHANGED"}

def _pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError(f"duplicate JSON key {k}")
        out[k]=v
    return out

def _constant(v):
    raise ValueError(f"invalid JSON constant {v}")

def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"),object_pairs_hook=_pairs,parse_constant=_constant)

def file_ref(path):
    return {"path":path,"sha256":hashlib.sha256((ROOT/path).read_bytes()).hexdigest()}

def same(actual,expected,label):
    if digest(actual)!=digest(expected):
        raise ValueError(f"{label}: deterministic reference mismatch")
    return True

def record_id(prefix,body):
    return prefix+"-"+digest(body)

def emit(reference):
    print(json.dumps(reference,ensure_ascii=False,indent=2,allow_nan=False))

def exact(obj,keys,label):
    if type(obj) is not dict or set(obj)!=set(keys): raise ValueError(f"{label}: unexpected fields")
