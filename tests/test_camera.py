import unittest
import numpy as np
from backend.simulation.camera import Camera
from backend.config import WIDTH, HEIGHT

class CameraTests(unittest.TestCase):
    def test_center(self):
        self.assertEqual(Camera().project(np.array([0,0,30]))[:2], (WIDTH//2, HEIGHT//2))
    def test_behind(self):
        self.assertIsNone(Camera().project(np.array([0,0,-30])))
    def test_pan(self):
        c = Camera(); p = np.array([10,0,30]); before = c.project(p)[0]
        c.rotate(pan=10)
        self.assertLess(c.project(p)[0], before)
    def test_tilt(self):
        c = Camera(); p = np.array([0,5,30]); before = c.project(p)[1]
        c.rotate(tilt=5)
        self.assertGreater(c.project(p)[1], before)

if __name__ == '__main__': unittest.main()
