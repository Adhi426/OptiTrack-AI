import time
from backend.simulation.disturbances import Disturbances, LEVELS
import cv2
import math
from collections import deque
from backend.controller.alignment import Alignment, ray
from backend.vision.learned import LearnedDetector
from backend.vision.detector import BeaconDetector
from backend.vision.geometry import angular_error
from backend.config import WIDTH, HEIGHT
from backend.config import FPS, PAN_STEP
from backend.simulation.camera import Camera
from backend.simulation.environment import Environment
from backend.simulation.renderer import Renderer

def main():
    camera, world, renderer = Camera(), Environment(), Renderer()
    detector = BeaconDetector()
    learned = LearnedDetector()
    alignment = Alignment()
    auto = True
    effects = Disturbances()
    robust = True
    trail = deque(maxlen=60)
    use_ml, distractor, hidden = True, False, False
    show_mask = False
    t, paused = 0.0, False
    last = time.perf_counter()
    fps = 0.0
    try:
        while True:
            start = time.perf_counter()
            dt = start - last
            last = start
            if dt > 0:
                fps = 0.9*fps + 0.1/dt if fps else 1/dt
            if not paused:
                t += dt
            actual = effects.camera(camera,t)
            projection = effects.projection(actual.project(world.update(t)))
            raw = renderer.render(None if hidden else projection)
            if distractor:
                cv2.circle(raw,(760,390),24,(15,65,15),-1)
                cv2.circle(raw,(760,390),12,(30,255,30),-1)
            raw = effects.apply(raw, None if hidden else projection,t)
            detect_start = time.perf_counter()
            detection, mask = (learned if use_ml else detector).detect(raw)
            latency = (time.perf_counter() - detect_start)*1000
            view = renderer.display(raw, camera, projection is not None, fps, paused)
            def hud(text, y, color=(220,220,220)):
                cv2.putText(view, text, (20,y), cv2.FONT_HERSHEY_SIMPLEX, .55, color, 1, cv2.LINE_AA)
            hud(f'Detector: {latency:.1f} ms | M: toggle mask', 150)
            # Reproject world-bearing history into the current camera frame.
            estimate = alignment.tracker.future(0)
            if estimate is not None:
                trail.append(tuple(v/20 for v in estimate))
                projected=[camera.project(ray(*p)*100) for p in trail]
                for a,b in zip(projected,projected[1:]):
                    if a is not None and b is not None: cv2.line(view,a[:2],b[:2],(255,190,40),1)
                future=camera.project(ray(*(v/20 for v in alignment.tracker.future(.2)))*100)
                if future is not None: cv2.circle(view,future[:2],8,(0,220,255),1)
                hud('World-bearing track | yellow: +200 ms',300)
            else: trail.clear()
            hud(f"Mode: {'ML forest' if use_ml else 'HSV baseline'} | T: switch | H: hide | B: distractor",270)
            if detection:
                x,y,w,h = detection.bbox
                u,v = detection.center
                cv2.rectangle(view,(x,y),(x+w-1,y+h-1),(80,255,100),1)
                cv2.drawMarker(view,(round(u),round(v)),(80,255,100),cv2.MARKER_CROSS,12,1)
                yaw,pitch = angular_error(detection.center,WIDTH,HEIGHT,camera.f)
                hud(f'DETECTED | Candidate score: {detection.score:.2f}',180,(80,255,100))
                hud(f'Yaw error: {yaw:+.2f} deg | Elevation error: {pitch:+.2f} deg',210)
                if projection is not None and not hidden:
                    hud(f'Ground truth pixel error: {math.hypot(u-projection[0],v-projection[1]):.2f} px',240)
                else:
                    hud('Ground truth: false positive',240)
            else:
                hud('NO DETECTION',180,(80,180,255))
            # Control uses only image measurements and camera orientation.
            # Draw telemetry before applying the next-frame camera command.
            error = alignment.step(camera, detection.center if detection else None, dt, auto, robust=robust and effects.level>0)
            hud(f"{'AUTO' if auto else 'MANUAL'} | {alignment.state} | C: toggle | coarse tolerance 1 deg",330,(80,255,100) if alignment.state=='LOCK' else (80,220,255))
            hud(f"Measured RMS: {alignment.rms:.2f} deg" if alignment.rms is not None else 'Measured RMS: N/A',360)
            hud(f"First lock: {alignment.first_lock:.2f} s" if alignment.first_lock is not None else 'First lock: pending',390)
            hud(f"Lock duty: {100*alignment.locked_time/max(alignment.elapsed,.001):.1f}% | readiness: {'COARSE READY' if alignment.state=='LOCK' else 'NOT READY'}",420)
            hud(f'Environment: {LEVELS[effects.level]} | 0-3: level | G: gate {robust}',450)
            if show_mask:
                cv2.imshow('Beacon mask',mask)
            cv2.imshow('OptiTrack AI', view)
            delay = max(1, int(1000*(1/FPS - (time.perf_counter()-start))))
            key = cv2.waitKey(delay) & 0xFF
            if key in (ord('q'), 27): break
            if key in map(ord,'awsdrt'):
                trail.clear()
            if key in map(ord,'0123'): effects=Disturbances(key-ord('0')); alignment.reset(); trail.clear()
            if key == ord('g'): robust=not robust; alignment.reset(); trail.clear()
            if key == ord('c'): auto = not auto; alignment.reset()
            if key == ord('t'): use_ml = not use_ml; alignment.reset()
            if key in map(ord,'awsd'): auto = False; alignment.reset()
            if key == ord('r'): alignment.reset()
            if key == ord('h'): hidden = not hidden
            if key == ord('b'): distractor = not distractor
            if key == ord('a'): camera.rotate(pan=-PAN_STEP)
            if key == ord('d'): camera.rotate(pan=PAN_STEP)
            if key == ord('w'): camera.rotate(tilt=PAN_STEP)
            if key == ord('s'): camera.rotate(tilt=-PAN_STEP)
            if key == ord('r'): camera.pan = camera.tilt = 0.0
            if key == 32: paused = not paused
            if key == ord('m'):
                show_mask = not show_mask
                if not show_mask:
                    try: cv2.destroyWindow('Beacon mask')
                    except cv2.error: pass
            if cv2.getWindowProperty('OptiTrack AI', cv2.WND_PROP_VISIBLE) < 1: break
    finally:
        cv2.destroyAllWindows()
