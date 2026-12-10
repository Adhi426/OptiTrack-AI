import unittest
import numpy as np
from backend.simulation.disturbances import Disturbances
from backend.simulation.camera import Camera
from backend.simulation.renderer import Renderer
from backend.tracking.kalman import Tracker
class DisturbanceTests(unittest.TestCase):
    def test_clear(self):
        f=Renderer().render((480,270,32)); self.assertTrue(np.array_equal(f,Disturbances().apply(f,None,0)))
    def test_seed(self):
        f=Renderer().render((480,270,32)); self.assertTrue(np.array_equal(Disturbances(2,7).apply(f,None,2),Disturbances(2,7).apply(f,None,2)))
    def test_vibration(self):
        c=Camera(); a=Disturbances(3).camera(c,.1); self.assertNotEqual(a.pan,c.pan); self.assertEqual(c.pan,0)
    def test_occlusion(self):
        f=Renderer().render((480,270,32)); d=Disturbances(1); out=d.apply(f,(480,270,32),0); self.assertLess(int(out[270,480,1]),100)
    def test_gate(self):
        k=Tracker(); k.update((0,0),.03); k.update((1000,1000),.03,gate=16); self.assertFalse(k.accepted); self.assertAlmostEqual(k.x[0],0)
    def test_reacquire(self):
        k=Tracker(); k.update((0,0),.03)
        for _ in range(22): k.update(None,.03,gate=16)
        self.assertIsNone(k.x); k.update((100,100),.03,gate=16); self.assertTrue(k.accepted)
