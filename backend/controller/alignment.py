"""Image-derived world bearings, rate-limited PID and bounded raster search."""
import math
import numpy as np
from backend.config import WIDTH, HEIGHT
from backend.tracking.kalman import Tracker

def wrap(a): return (a+180)%360-180

def ray(pan,tilt):
    a,b=map(math.radians,(pan,tilt)); return np.array([math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)])

def bearing(camera, pixel):
    a,b=map(math.radians,(camera.pan,camera.tilt))
    right=np.array([math.cos(a),0,-math.sin(a)])
    up=np.array([-math.sin(a)*math.sin(b),math.cos(b),-math.cos(a)*math.sin(b)])
    r=ray(camera.pan,camera.tilt)+right*(pixel[0]-WIDTH/2)/camera.f+up*(HEIGHT/2-pixel[1])/camera.f
    return math.degrees(math.atan2(r[0],r[2])),math.degrees(math.atan2(r[1],math.hypot(r[0],r[2])))

class PID:
    def __init__(self,kp=5.,ki=.3,kd=.08,limit=65.):
        self.kp,self.ki,self.kd,self.limit=kp,ki,kd,limit; self.reset()
    def reset(self): self.integral=0.; self.previous=None
    def step(self,error,dt):
        dt=max(.001,dt); d=0 if self.previous is None else (error-self.previous)/dt
        candidate=float(np.clip(self.integral+error*dt,-15,15))
        u=self.kp*error+self.ki*candidate+self.kd*d
        if abs(u)<=self.limit or u*error<0: self.integral=candidate
        self.previous=error
        return float(np.clip(u,-self.limit,self.limit))

class Alignment:
    def __init__(self, optimized=False): self.optimized=optimized; self.reset()
    def reset(self):
        self.tracker=Tracker(); self.pan_pid=PID(7.,.15,.035) if self.optimized else PID(); self.tilt_pid=PID(7.,.15,.035) if self.optimized else PID(); self.state='SEARCH'; self.dwell=0.; self.index=0; self.elapsed=0.; self.first_lock=None; self.count=0; self.squares=0.; self.locked_time=0.; self.measured_time=0.; self.last_bearing=None
    def step(self,camera,pixel,dt,auto=True, robust=False, difficulty=0):
        dt=max(.001,min(.1,dt)); self.elapsed+=dt
        measurement=None
        # Tracker is scaled to retain its pixel-tuned noise model (20 units/degree).
        # Unwrap relative to the scaled state, not the raw degree value.
        if pixel is not None:
            a,b=bearing(camera,pixel)
            if self.tracker.x is not None:
                ref=self.tracker.x[0]/20; a=ref+wrap(a-ref)
            measurement=(a*20,b*20)
        estimate=self.tracker.update(measurement,dt,gate=(64 if self.optimized else 16) if robust else None,variance=(4+12*difficulty**2 if self.optimized else 36) if robust else 4)
        if not self.tracker.accepted: pixel=None
        error=None
        if pixel is not None:
            x=(pixel[0]-WIDTH/2)/camera.f; y=(pixel[1]-HEIGHT/2)/camera.f
            error=math.degrees(math.atan(math.hypot(x,y)))
            self.count+=1; self.squares+=error**2; self.measured_time+=dt
        self.dwell=self.dwell+dt if error is not None and error<=1.0 else 0.
        if self.dwell>=.35:
            self.state='LOCK'; self.locked_time+=dt
            if self.first_lock is None: self.first_lock=self.elapsed
        elif pixel is not None: self.state='TRACK'
        elif estimate is not None: self.state='COAST'
        else: self.state='SEARCH'
        if auto:
            if estimate is not None:
                future=self.tracker.future(.12); a,b=(v/20 for v in future)
                camera.rotate(self.pan_pid.step(wrap(a-camera.pan),dt)*dt,self.tilt_pid.step(b-camera.tilt,dt)*dt)
            else:
                self.pan_pid.reset(); self.tilt_pid.reset()
                waypoints=[(a,b) for b in (0,30,-30,60,-60) for a in range(-180,180,45)]
                a,b=waypoints[self.index]; da=wrap(a-camera.pan); db=b-camera.tilt
                if abs(da)<1 and abs(db)<1: self.index=(self.index+1)%len(waypoints)
                camera.rotate(float(np.clip(da,-45*dt,45*dt)),float(np.clip(db,-35*dt,35*dt)))
        return error
    @property
    def rms(self): return math.sqrt(self.squares/self.count) if self.count else None
