import unittest
import cv2
from vision import inspect, consensus, demo_frame
class VisionTests(unittest.TestCase):
    def test_samples(self):
        for k,d in [('yellow','PASS'),('white','REJECT'),('unknown','HOLD'),('mixed','HOLD'),('empty','HOLD')]:
            with self.subTest(k=k):
                r,_=inspect(demo_frame(k)); self.assertEqual(r['decision'],d)
    def test_consensus(self):
        a,_=inspect(demo_frame('yellow')); b,_=inspect(demo_frame('white'))
        self.assertEqual(consensus([a,a,a])['decision'],'PASS')
        self.assertEqual(consensus([a,a,b])['decision'],'HOLD')
        c={**a,'center':[a['center'][0]+100,a['center'][1]]}
        self.assertEqual(consensus([a,c,a])['decision'],'HOLD')
    def test_multiple(self):
        f=demo_frame('empty'); cv2.circle(f,(240,240),45,(15,165,250),-1); cv2.circle(f,(400,240),45,(235,235,235),-1)
        self.assertEqual(inspect(f)[0]['decision'],'HOLD')
    def test_partial(self):
        f=demo_frame('empty'); cv2.circle(f,(170,240),65,(15,165,250),-1)
        self.assertEqual(inspect(f)[0]['decision'],'HOLD')
if __name__=='__main__': unittest.main()
