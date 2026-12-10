"""Constant velocity pixel-space Kalman filter with bounded coasting."""
import numpy as np
class Tracker:
    def __init__(self): self.reset()
    def reset(self):
        self.x=None; self.P=None; self.missing=0.
    def update(self, measurement, dt, gate=None, variance=4.):
        self.accepted=False
        dt=max(.001,float(dt))
        if self.x is None:
            if measurement is None: return None
            self.accepted=True
            self.x=np.array([*measurement,0.,0.],float); self.P=np.diag([4.,4.,400.,400.]); self.missing=0.
            return tuple(self.x[:2])
        F=np.eye(4); F[0,2]=F[1,3]=dt
        G=np.array([[dt*dt/2,0],[0,dt*dt/2],[dt,0],[0,dt]])
        self.x=F@self.x; self.P=F@self.P@F.T+4000*G@G.T
        H=np.eye(4)[:2]; R=np.eye(2)*variance
        if measurement is not None and gate is not None:
            residual=np.asarray(measurement)-H@self.x
            if residual@np.linalg.solve(H@self.P@H.T+R,residual)>gate: measurement=None
        if measurement is None:
            self.missing+=dt
            if self.missing>.6: self.reset(); return None
        else:
            self.accepted=True
            K=np.linalg.solve(H@self.P@H.T+R,H@self.P).T
            self.x+=K@(np.asarray(measurement)-H@self.x)
            A=np.eye(4)-K@H; self.P=A@self.P@A.T+K@R@K.T; self.missing=0.
        return tuple(self.x[:2])
    def future(self, horizon=.2):
        return None if self.x is None else tuple(self.x[:2]+horizon*self.x[2:])
