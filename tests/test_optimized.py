import unittest
from backend.vision.optimized import AdaptiveHSV, OptimizedDetector
from backend.simulation.renderer import Renderer
from backend.simulation.disturbances import Disturbances
from backend.controller.alignment import Alignment
class OptimizationTests(unittest.TestCase):
    def test_clear(self):
        d,_=OptimizedDetector().detect(Renderer().render((480,270,32)))
        self.assertIsNotNone(d)
    def test_fog_proposal(self):
        p=(480,270,32); f=Disturbances(3).apply(Renderer().render(p),p,2.)
        d,_=AdaptiveHSV().detect(f); self.assertIsNotNone(d)
    def test_empty(self):
        d,_=OptimizedDetector().detect(Renderer().render(None)); self.assertIsNone(d)
    def test_pid(self):
        self.assertEqual(Alignment(True).pan_pid.kp,7.)
