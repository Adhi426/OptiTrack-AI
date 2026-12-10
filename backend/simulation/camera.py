import math
import numpy as np
from backend.config import WIDTH, HEIGHT, HFOV_DEG

class Camera:
    def __init__(self):
        self.pan = 0.0
        self.tilt = 0.0
        self.f = WIDTH / (2 * math.tan(math.radians(HFOV_DEG / 2)))

    def rotate(self, pan=0, tilt=0):
        self.pan = (self.pan + pan + 180) % 360 - 180
        self.tilt = max(-85, min(85, self.tilt + tilt))

    def project(self, position):
        a, b = map(math.radians, (self.pan, self.tilt))
        right = np.array([math.cos(a), 0, -math.sin(a)])
        up = np.array([-math.sin(a)*math.sin(b), math.cos(b), -math.cos(a)*math.sin(b)])
        forward = np.array([math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b)])
        x, y, z = (float(axis @ position) for axis in (right, up, forward))
        if z <= 0.01:
            return None
        u, v = WIDTH / 2 + self.f*x/z, HEIGHT / 2 - self.f*y/z
        if not (0 <= u < WIDTH and 0 <= v < HEIGHT):
            return None
        return int(u), int(v), z
