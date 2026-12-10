import json, tempfile, unittest
from pathlib import Path
from motion import load_poses, sequence, execute, POSES
class Fake:
    def __init__(self):self.moves=[]
    def move(self,a):self.moves.append(a)
class MotionTests(unittest.TestCase):
    def test_lock(self):
        with self.assertRaises(ValueError):load_poses('calibration/poses.json')
    def test_hold(self):
        r=Fake();self.assertEqual(execute(r,'HOLD',{}),'NOT_SENT');self.assertEqual(r.moves,[])
    def test_paths(self):
        for d in ('PASS','REJECT'):
            r=Fake();p={n:[60+i]*4 for i,n in enumerate(POSES)}
            self.assertEqual(execute(r,d,p),'MOTION_ACK_UNVERIFIED');self.assertEqual(r.moves,[p[n] for n in sequence(d)])
    def test_invalid_limit(self):
        d={'validated_on_hardware':True,'limits':[[60,120]]*4,'poses':{n:[90]*4 for n in POSES}}
        d['poses']['HOME'][0]=121
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'poses.json';p.write_text(json.dumps(d))
            with self.assertRaises(ValueError):load_poses(p)
    def test_valid_configuration(self):
        d={'validated_on_hardware':True,'limits':[[60,120]]*4,'poses':{n:[90]*4 for n in POSES}}
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'poses.json';p.write_text(json.dumps(d));self.assertEqual(load_poses(p),d['poses'])
