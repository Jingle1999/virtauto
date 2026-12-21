"""Synthetic reference-world validation; no decision or execution authority."""
import json
from pathlib import Path
from datetime import datetime
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[1] / 'docs/wm_001'

def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def validate_model(m):
    require(m['id']=='WM-001' and m['version']=='0.1.0' and m['synthetic'] is True and m['authorization'] is False, 'Synthetic model only')
    ids=[x['id'] for x in m['stations']]
    require(len(ids)==len(set(ids)) and len(ids)>0, 'Unique stations required')
    require(m['flows']==[{'from':a,'to':b} for a,b in zip(ids,ids[1:])], 'Expected ordered reference flow')
    require(all(x['station'] in ids for x in m['resources']), 'Unknown resource station')
    entities=ids+[x['id'] for x in m['resources']+m['components']]+[m['product']['id'],m['line_id']]
    require(len(entities)==len(set(entities)), 'Duplicate entity')
    require({x['id'] for x in m['bindings']}=={'ENERGY-001','CDD-001','SUPPLY-001'} and len(m['bindings'])==3, 'Expected bindings')
    require(all(x['status']=='PLANNED' and set(x['entities'])<=set(entities) for x in m['bindings']), 'Invalid planned binding')
    return digest(m)

def validate_snapshot(s,m):
    validate_model(m)
    require(set(s)=={'id','model_version','as_of','synthetic','line_state','buffer_complete_sets','buffer_capacity_sets','door_id','door_state_version','inspection_summary','restart_notice_min','aux_state','actual_outcome','authorization'}, 'Unexpected snapshot fields')
    require(s['synthetic'] is True and s['authorization'] is False and s['actual_outcome']=='NOT_OBSERVED' and s['model_version']==m['version'], 'Synthetic snapshot only')
    require(all(type(s[k]) is str and s[k].strip() for k in ('id','door_id','as_of')), 'Invalid identity')
    require(datetime.fromisoformat(s['as_of'].replace('Z','+00:00')).utcoffset() is not None, 'Timezone required')
    require(type(s['door_state_version']) is int and s['door_state_version']>0, 'Invalid door version')
    cap=s['buffer_capacity_sets']; require(type(cap) is int and cap>0,'Invalid capacity')
    for key in ('line_state','buffer_complete_sets','inspection_summary','restart_notice_min','aux_state'):
        e=s[key]; require(type(e) is dict and set(e)=={'value','evidence'}, 'Invalid evidence shape')
        v=e['value']; require(e['evidence']==('UNKNOWN' if v is None else 'ASSUMED'), 'Synthetic evidence only')
        if v is None: continue
        if key=='buffer_complete_sets': require(type(v) is int and 0<=v<=cap,'Invalid stock')
        elif key=='restart_notice_min': require(type(v) in (int,float) and 0<=v<float('inf'),'Invalid notice')
        else: require(v in {'line_state':('RUNNING','STOPPED'),'inspection_summary':('PASS','FAIL'),'aux_state':('READY','ECO','DEEP_ECO')}[key], 'Invalid state')
    return digest({'model':m,'snapshot':s})

def load_reference():
    m=json.loads((ROOT/'model.json').read_text()); ss=json.loads((ROOT/'snapshots.json').read_text())
    validate_model(m)
    require(len({s['id'] for s in ss})==len(ss),'Duplicate snapshot')
    return {'model':m,'snapshots':[{'snapshot':s,'snapshot_sha256':validate_snapshot(s,m)} for s in ss]}

if __name__=='__main__':
    print(json.dumps(load_reference(),indent=2))
