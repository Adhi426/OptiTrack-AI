import cv2
import numpy as np
from backend.config import WIDTH, HEIGHT

class Renderer:
    def render(self, projection):
        frame = np.full((HEIGHT, WIDTH, 3), (12, 8, 5), dtype=np.uint8)
        if projection is not None:
            x, y, depth = projection
            r = max(4, min(30, int(320 / depth)))
            cv2.circle(frame, (x,y), r*2, (15,65,15), -1, cv2.LINE_AA)
            cv2.circle(frame, (x,y), r, (30,255,30), -1, cv2.LINE_AA)
            cv2.circle(frame, (x,y), max(2,r//3), (245,255,245), -1, cv2.LINE_AA)
        return frame

    def display(self, frame, camera, visible, fps, paused):
        image = frame.copy()
        cx, cy = WIDTH//2, HEIGHT//2
        cv2.drawMarker(image, (cx,cy), (255,200,40), cv2.MARKER_CROSS, 40, 1)
        cv2.circle(image, (cx,cy), 25, (255,200,40), 1)
        def text(s, y, color=(230,230,230)):
            cv2.putText(image,s,(20,y),cv2.FONT_HERSHEY_SIMPLEX,.6,color,1,cv2.LINE_AA)
        text('OPTITRACK AI | VIRTUAL CAMERA 01', 30)
        text(f'PAN {camera.pan:+.1f} deg | TILT {camera.tilt:+.1f} deg | FPS {fps:.1f}', 60)
        text('SIMULATOR TRUTH: '+('IN VIEW' if visible else 'OUT OF VIEW'), 90)
        text('PAUSED' if paused else 'RUNNING | PHASE 6', 120, (80,220,255))
        text('C: auto/manual | WASD: manual | R: reset | SPACE: pause | Q: quit', HEIGHT-20)
        return image
