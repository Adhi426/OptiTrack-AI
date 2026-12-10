import unittest
import math
import numpy as np
from backend.simulation.renderer import Renderer
from backend.simulation.camera import Camera
from backend.vision.detector import BeaconDetector
from backend.vision.geometry import angular_error
from backend.config import WIDTH, HEIGHT

class DetectorTests(unittest.TestCase):
    def setUp(self):
        self.renderer = Renderer()
        self.detector = BeaconDetector()
    def test_empty(self):
        d, _ = self.detector.detect(self.renderer.render(None))
        self.assertIsNone(d)
    def test_center(self):
        d, _ = self.detector.detect(self.renderer.render((480,270,32)))
        self.assertIsNotNone(d)
        self.assertLess(math.dist(d.center,(480,270)),1)
    def test_off_center(self):
        d, _ = self.detector.detect(self.renderer.render((200,150,37)))
        self.assertLess(math.dist(d.center,(200,150)),1)
    def test_noise_pixel(self):
        frame = self.renderer.render(None)
        frame[100,100] = (0,255,0)
        self.assertIsNone(self.detector.detect(frame)[0])
    def test_angles(self):
        f = Camera().f
        self.assertEqual(angular_error((WIDTH/2,HEIGHT/2),WIDTH,HEIGHT,f),(0,0))
        yaw,pitch = angular_error((WIDTH/2+f,HEIGHT/2-f),WIDTH,HEIGHT,f)
        self.assertAlmostEqual(yaw,45)
        self.assertAlmostEqual(pitch,35.26438968)
