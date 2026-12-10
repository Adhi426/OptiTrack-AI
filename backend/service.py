"""Single producer; all consumers share the same frame and telemetry."""
import math, time, threading
import cv2
import numpy as np
from backend.simulation.camera import Camera
from backend.simulation.environment import Environment
from backend.simulation.renderer import Renderer
from backend.simulation.disturbances import Disturbances, LEVELS
from backend.controller.alignment import Alignment, ray
from backend.vision.learned import LearnedDetector
from backend.vision.optimized import OptimizedDetector, AdaptiveHSV

class Engine:
    def __init__(self):
        self.lock=threading.RLock(); self.ml=OptimizedDetector(); self.hsv=AdaptiveHSV()
        self.settings=dict(level=0,robust=True,auto=True,detector='ml',hidden=False,distractor=False,paused=False)
        self.sequence=0; self.reset()
    def reset(self):
        with self.lock:
            self.camera=Camera(); self.world=Environment(); self.renderer=Renderer(); self.control=Alignment(optimized=True)
            self.effects=Disturbances(self.settings['level']); self.t=0.; self.squares=0.; self.hits=0; self.frames=0
            self.jpeg=b''; self.telemetry=self.snapshot(None,None,None)
    def snapshot(self,error,truth,latency):
        c=self.control
        return dict(sequence=self.sequence,simulation_s=round(self.t,3),frames=self.frames,settings=self.settings.copy(),state=c.state,pan_deg=self.camera.pan,tilt_deg=self.camera.tilt,angular_error_deg=error,truth_error_deg=truth,measured_rms_deg=c.rms,truth_rms_deg=math.sqrt(self.squares/self.frames) if self.frames else None,first_lock_s=c.first_lock,lock_pct=100*c.locked_time/max(c.elapsed,.001),detection_pct=100*self.hits/max(self.frames,1),detection_ms=latency,coarse_ready=c.state=='LOCK' and not self.settings['paused'])
    def configure(self,changes):
        with self.lock:
            changed=any(self.settings[k]!=v for k,v in changes.items() if k in ('level','robust','detector','auto'))
            self.settings.update(changes)
            if changed: self.reset()
            else:
                self.telemetry={**self.telemetry,'settings':self.settings.copy(),'coarse_ready':self.control.state=='LOCK' and not self.settings['paused']}
            return self.telemetry.copy()
    def step(self):
        with self.lock:
            s=self.settings
            if s['paused'] and self.jpeg: return
            dt=1/30; self.t+=0 if s['paused'] else dt
            actual=self.effects.camera(self.camera,self.t); target=self.world.update(self.t)
            truth=math.degrees(math.acos(float(np.clip(ray(actual.pan,actual.tilt)@(target/np.linalg.norm(target)),-1,1))))
            p=self.effects.projection(actual.project(target)); raw=self.renderer.render(None if s['hidden'] else p)
            if s['distractor']:
                cv2.circle(raw,(760,390),24,(15,65,15),-1); cv2.circle(raw,(760,390),12,(30,255,30),-1)
            raw=self.effects.apply(raw,None if s['hidden'] else p,self.t)
            start=time.perf_counter(); d,_=(self.ml if s['detector']=='ml' else self.hsv).detect(raw); latency=(time.perf_counter()-start)*1000
            view=self.renderer.display(raw,self.camera,p is not None,30,s['paused'])
            if d:
                x,y,w,h=d.bbox; cv2.rectangle(view,(x,y),(x+w,y+h),(80,255,100),1)
            frame_pan,frame_tilt=self.camera.pan,self.camera.tilt
            error=None
            if not s['paused']:
                self.frames+=1; self.hits+=int(d is not None); self.squares+=truth**2
                error=self.control.step(self.camera,d.center if d else None,dt,s['auto'],s['robust'] and s['level']>0, s['level'])
            self.sequence+=1; self.telemetry=self.snapshot(error,truth,latency)
            self.telemetry.update(frame_pan_deg=frame_pan,frame_tilt_deg=frame_tilt,target_position=[float(v) for v in target],actual_pan_deg=actual.pan,actual_tilt_deg=actual.tilt)
            cv2.putText(view,f'{LEVELS[s["level"]]} | {self.control.state}',(20,180),cv2.FONT_HERSHEY_SIMPLEX,.7,(80,255,100),1)
            ok,encoded=cv2.imencode('.jpg',view,[cv2.IMWRITE_JPEG_QUALITY,80])
            if ok: self.jpeg=encoded.tobytes()
    def read(self):
        with self.lock: return self.telemetry.copy(),self.jpeg
