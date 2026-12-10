import math
import numpy as np

class Target:
    def position(self, t):
        return np.array([12 * math.sin(t * 0.55),
                         5 * math.cos(t * 0.7),
                         32 + 5 * math.sin(t * 0.25)])
