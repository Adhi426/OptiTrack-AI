import unittest
import numpy as np
from backend.controller.alignment import Alignment, PID, bearing, ray, wrap
from backend.simulation.camera import Camera
from backend.simulation.renderer import Renderer
from backend.vision.learned import LearnedDetector
class AlignmentTests(unittest.TestCase):
    def test_bearing(self):
        c=Camera(); c.rotate(20,10); p=c.project(ray(25,15)*100)
        a,b=bearing(c,p[:2]); self.assertAlmostEqual(a,25,delta=.15); self.assertAlmostEqual(b,15,delta=.15)
    def test_pid_limit(self): self.assertEqual(PID().step(100,.03),65)
    def test_lock(self):
        c=Camera(); a=Alignment()
        for _ in range(180):
            p=c.project(ray(20,8)*100); a.step(c,p[:2] if p else None,1/30)
        self.assertEqual(a.state,'LOCK'); self.assertLess(abs(c.pan-20),1)
    def test_loss(self):
        c=Camera(); a=Alignment(); a.step(c,(480,270),.03)
        a.step(c,None,.03); self.assertEqual(a.state,'COAST')
        for _ in range(30): a.step(c,None,.03)
        self.assertEqual(a.state,'SEARCH')
    def test_image_loop(self):
        c=Camera(); a=Alignment(); d=LearnedDetector(); r=Renderer()
        for _ in range(100):
            det,_=d.detect(r.render(c.project(ray(15,5)*32))); a.step(c,det.center if det else None,1/30)
        self.assertEqual(a.state,'LOCK')
    def test_search(self):
        c=Camera(); a=Alignment(); a.step(c,None,.1); self.assertNotEqual(c.pan,0)
