import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import core

class Fake:
    def __init__(self): self.values={"HideFileExt":1,"TaskbarAl":None,"ShowStatusBar":3}
    def read(self,key): return self.values[key]
    def write(self,key,val): self.values[key]=val
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.folder=Path(self.temp.name)
        self.reg=Fake()
    def tearDown(self): self.temp.cleanup()
    def apply(self): return core.apply(self.reg,self.folder,core.preview(self.reg,core.PROFILES["work"]))
    def test_roundtrip(self):
        old=self.reg.values.copy()
        p,r=self.apply(); self.assertTrue(p.exists()); self.assertTrue(all(v=="applied" for k,v in r))
        core.rollback(self.reg,self.folder,p); self.assertEqual(self.reg.values,old)
    def test_missing_value(self):
        p,_=self.apply(); self.assertEqual(self.reg.values["TaskbarAl"],0)
        core.rollback(self.reg,self.folder,p); self.assertIsNone(self.reg.values["TaskbarAl"])
    def test_conflict_preview(self):
        c=core.preview(self.reg,core.PROFILES["work"]); self.reg.values["HideFileExt"]=0
        with self.assertRaises(ValueError): core.apply(self.reg,self.folder,c)
        self.assertEqual(list(self.folder.iterdir()),[])
    def test_conflict_restore(self):
        p,_=self.apply(); self.reg.values["ShowStatusBar"]=4
        self.assertIn(("ShowStatusBar","conflict"),core.rollback(self.reg,self.folder,p))
        self.assertEqual(self.reg.values["ShowStatusBar"],4)
    def test_noop(self):
        self.assertEqual(core.apply(self.reg,self.folder,core.preview(self.reg,{"HideFileExt":1})),(None,[]))
    def test_unknown(self):
        for d in ({"evil":1},{"HideFileExt":True},{"HideFileExt":9}):
            with self.assertRaises(ValueError): core.preview(self.reg,d)
    def test_malformed_history(self):
        p=self.folder/"fake.json"; p.write_text(json.dumps({"schema":1,"kind":"apply","changes":[{"key":"evil","before":1,"after":0}]}))
        with self.assertRaises(ValueError): core.rollback(self.reg,self.folder,p)
    def test_failed_backup(self):
        before=self.reg.values.copy()
        with patch("core.save_new",side_effect=OSError):
            with self.assertRaises(OSError): self.apply()
        self.assertEqual(before,self.reg.values)
    def test_partial(self):
        old=self.reg.write
        def fail(k,v):
            if k=="TaskbarAl": raise OSError()
            old(k,v)
        with patch.object(self.reg,"write",side_effect=fail):
            p,r=self.apply()
        self.assertIn(("TaskbarAl","failed"),r)
        self.assertTrue(p.exists()); core.rollback(self.reg,self.folder,p)
        self.assertEqual(self.reg.values["HideFileExt"],1)
    def test_gpu_grouping(self):
        rows=[{"Name":f"pid_{pid}_luid_0x1_0x2_phys_0_eng_0_engtype_3D","UtilizationPercentage":i} for pid,i in [(1,30),(2,40)]]
        self.assertEqual(core.gpu_summary(rows),70)
        self.assertIsNone(core.gpu_summary([]))
    def test_disk_rate(self):
        from types import SimpleNamespace
        a=SimpleNamespace(read_bytes=0,write_bytes=0)
        b=SimpleNamespace(read_bytes=2097152,write_bytes=1048576)
        self.assertEqual(core.disk_rate(a,b,1),{"read":2.0,"write":1.0})
        self.assertIsNone(core.disk_rate(b,a,1))
        self.assertIsNone(core.disk_rate(None,b,1))
    def test_compare_missing(self):
        self.assertEqual(core.compare({"cpu":4,"ram":8,"gpu":None},{"cpu":10,"ram":7,"gpu":55}),{"cpu":6,"ram":-1,"gpu":None})
    def test_top(self):
        s={"processes":[{"pid":1,"name":"X","cpu":1},{"pid":2,"name":"Y","cpu":9}]}
        self.assertEqual(core.top(s,"cpu",1)[0]["pid"],2)

if __name__=="__main__": unittest.main()
