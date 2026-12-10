import unittest
import numpy as np
from backend.tracking.kalman import Tracker
from backend.vision.learned import LearnedDetector
from backend.simulation.renderer import Renderer
import cv2
class TrackingTests(unittest.TestCase):
    def test_initial(self):
        t=Tracker(); self.assertIsNone(t.update(None,.1)); self.assertEqual(t.update((10,20),.1),(10,20))
    def test_velocity(self):
        t=Tracker()
        for i in range(40): t.update((i*2,10),.1)
        self.assertAlmostEqual(t.future(.2)[0],82,delta=1)
    def test_loss(self):
        t=Tracker(); t.update((10,20),.1); self.assertIsNotNone(t.update(None,.2)); self.assertIsNone(t.update(None,.5)); self.assertEqual(t.update((30,40),.1),(30,40))
    def test_ml(self):
        d=LearnedDetector(); frame=Renderer().render((300,200,32)); cv2.circle(frame,(760,390),24,(15,65,15),-1); cv2.circle(frame,(760,390),12,(30,255,30),-1)
        result,_=d.detect(frame); self.assertIsNotNone(result); self.assertLess(np.linalg.norm(np.array(result.center)-[300,200]),2)
    def test_distractor(self):
        d=LearnedDetector(); frame=Renderer().render(None); cv2.circle(frame,(300,200),24,(15,65,15),-1); cv2.circle(frame,(300,200),12,(30,255,30),-1); self.assertIsNone(d.detect(frame)[0])
