"""Paired seeded benchmark; truth is used only for evaluation."""
import argparse,csv,math,time
from pathlib import Path
import numpy as np
import cv2
from backend.simulation.camera import Camera
from backend.simulation.environment import Environment
from backend.simulation.renderer import Renderer
from backend.simulation.disturbances import Disturbances,LEVELS
from backend.controller.alignment import Alignment,ray
from backend.vision.learned import LearnedDetector

def run(level,robust,frames,seed,detector,optimized=False):
    camera,world,renderer,control=Camera(),Environment(),Renderer(),Alignment(optimized=optimized)
    effects=Disturbances(level,seed); errors=[]; hits=0; accepted=0; latency=[]
    for i in range(frames):
        t=i/30; target=world.update(t); actual=effects.camera(camera,t)
        truth=target/np.linalg.norm(target)
        errors.append(math.degrees(math.acos(float(np.clip(ray(actual.pan,actual.tilt)@truth,-1,1)))))
        p=effects.projection(actual.project(target)); raw=effects.apply(renderer.render(p),p,t)
        start=time.perf_counter(); d,_=detector.detect(raw); latency.append((time.perf_counter()-start)*1000)
        hits+=int(d is not None)
        control.step(camera,d.center if d else None,1/30,robust=robust and level>0,difficulty=level)
        accepted+=int(control.tracker.accepted)
    return dict(level=LEVELS[level],robust=robust,seed=seed,frames=frames,truth_rms_deg=round(float(np.sqrt(np.mean(np.square(errors)))),3),detection_pct=round(100*hits/frames,2),accepted_pct=round(100*accepted/frames,2),lock_pct=round(100*control.locked_time/control.elapsed,2),first_lock_s=control.first_lock,mean_detection_ms=round(float(np.mean(latency)),3))

def main():
    p=argparse.ArgumentParser(); p.add_argument('--frames',type=int,default=300); p.add_argument('--seed',type=int,default=42); p.add_argument('--output',default='experiments/robustness.csv'); a=p.parse_args()
    if a.frames<1: p.error('frames must be positive')
    cv2.setNumThreads(1); detector=LearnedDetector(); rows=[]
    for level in range(4):
        for robust in (False,True):
            row=run(level,robust,a.frames,a.seed,detector); rows.append(row); print(row,flush=True)
    path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
if __name__=='__main__': main()
