"""Classical image-only beacon detector; score is heuristic, not probability."""
from dataclasses import dataclass
import cv2
import numpy as np

@dataclass(frozen=True)
class Detection:
    center: tuple[float, float]
    bbox: tuple[int, int, int, int]
    score: float

class BeaconDetector:
    def candidates(self, frame):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, np.array([40, 100, 45]), np.array([85, 255, 255]))
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        candidates = []
        for c in contours:
            area = cv2.contourArea(c)
            perimeter = cv2.arcLength(c, True)
            if area < 12 or perimeter <= 0:
                continue
            m = cv2.moments(c)
            if not m['m00']:
                continue
            circularity = min(1., 4*np.pi*area/perimeter**2)
            x,y,w,h = cv2.boundingRect(c)
            score = float(circularity * min(w,h)/max(w,h))
            candidates.append((score * area, Detection((m['m10']/m['m00'], m['m01']/m['m00']), (x,y,w,h), score)))
        return candidates, mask

    def detect(self, frame):
        candidates, mask = self.candidates(frame)
        return (max(candidates, key=lambda item:item[0])[1] if candidates else None), mask
