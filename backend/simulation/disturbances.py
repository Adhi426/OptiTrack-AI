"""Seeded phenomenological image disturbances; not a physical optical model."""
import math
import cv2
import numpy as np
from backend.simulation.camera import Camera

LEVELS = ('clear','mild','moderate','severe')
# fog blend, wander px, vibration deg, noise sigma, blur length, occlusion duty
PARAMS = ((0,0,0,0,1,0),(.12,1,.12,3,3,.04),(.28,3,.35,7,5,.10),(.48,6,.8,14,9,.20))
class Disturbances:
    def __init__(self, level=0, seed=42):
        self.level=level; self.rng=np.random.default_rng(seed)
        self.wander=np.zeros(2)
    def camera(self, nominal, t):
        actual=Camera(); actual.pan=nominal.pan; actual.tilt=nominal.tilt
        v=PARAMS[self.level][2]
        actual.rotate(v*math.sin(2*math.pi*3.1*t),v*math.cos(2*math.pi*4.3*t))
        return actual
    def projection(self, p):
        s=PARAMS[self.level][1]
        self.wander=.8*self.wander+self.rng.normal(0,s*.6,2) if s else np.zeros(2)
        if p is None: return None
        return round(p[0]+self.wander[0]),round(p[1]+self.wander[1]),p[2]
    def apply(self, frame, p, t):
        fog,w,v,noise,blur,duty=PARAMS[self.level]
        if not self.level: return frame
        out=frame.copy()
        if p is not None:
            r=max(4,min(30,int(320/p[2])))
            phase=t%5
            if phase<5*duty:
                x,y=p[:2]; cv2.rectangle(out,(x-2*r,y-2*r),(x+2*r,y+2*r),(12,8,5),-1)
            elif phase<5*duty+.15:
                x,y=p[:2]; cv2.rectangle(out,(x,y-2*r),(x+2*r,y+2*r),(12,8,5),-1)
        out=cv2.convertScaleAbs(out,alpha=float(self.rng.uniform(1-w*.025,1+w*.025)))
        if blur>1:
            k=np.zeros((blur,blur),np.float32); k[blur//2,:]=1/blur; out=cv2.filter2D(out,-1,k)
        out=cv2.addWeighted(out,1-fog,np.full_like(out,150),fog,0)
        # Shared monochrome sensor noise, inexpensive at full resolution.
        n=self.rng.normal(0,noise,out.shape[:2]).astype(np.float32)
        return np.clip(out.astype(np.float32)+n[:,:,None],0,255).astype(np.uint8)
