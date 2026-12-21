import copy,json,unittest
from virtauto_mvp.wm_001 import ROOT,load_reference,validate_snapshot,validate_model
class WorldModelTests(unittest.TestCase):
    def setUp(self):
        self.r=load_reference(); self.m=self.r['model']; self.s=self.r['snapshots'][0]['snapshot']
    def test_artifact(self):
        self.assertEqual(self.r,json.loads((ROOT/'reference.json').read_text()))
    def test_invalid_snapshots(self):
        for k,v in [('authorization',True),('synthetic',False),('buffer_complete_sets',{'value':21,'evidence':'ASSUMED'}),('restart_notice_min',{'value':True,'evidence':'ASSUMED'}),('door_state_version',True),('inspection_summary',{'value':'PASS','evidence':'VERIFIED'}),('as_of','2026-01-01T10:00:00'),('extra',1)]:
            with self.subTest(k=k):
                s=copy.deepcopy(self.s);s[k]=v
                with self.assertRaises(ValueError):validate_snapshot(s,self.m)
    def test_unknown(self):
        s=self.r['snapshots'][2]['snapshot'];self.assertIsNone(s['buffer_complete_sets']['value']);validate_snapshot(s,self.m)
    def test_bad_reference(self):
        m=copy.deepcopy(self.m);m['resources'][0]['station']='MISSING'
        with self.assertRaises(ValueError):validate_model(m)
    def test_hash_changes(self):
        s=copy.deepcopy(self.s);s['buffer_complete_sets']['value']=11
        self.assertNotEqual(validate_snapshot(s,self.m),validate_snapshot(self.s,self.m))
