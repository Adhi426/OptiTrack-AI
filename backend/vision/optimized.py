"""Adaptive green contrast proposals and disturbance-trained forest."""
import cv2
import numpy as np
from pathlib import Path
from .detector import BeaconDetector, Detection
from .learned import LearnedDetector, features
MODEL=Path(__file__).resolve().parents[2]/'models'/'beacon_optimized.xml'
class AdaptiveHSV(BeaconDetector):
    def candidates(self,frame):
        hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
        # Green excess is invariant to additive monochrome fog/noise before clipping.
        b,g,r=cv2.split(frame.astype(np.int16)); excess=g-np.maximum(b,r)
        threshold=max(18,float(np.median(excess))+12)
        mask=((hsv[:,:,0]>=40)&(hsv[:,:,0]<=85)&(excess>=threshold)).astype(np.uint8)*255
        mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
        contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        out=[]
        for c in contours:
            a=cv2.contourArea(c); x,y,w,h=cv2.boundingRect(c)
            if a<12 or w>150 or h>150: continue
            m=cv2.moments(c); score=min(w,h)/max(w,h)
            out.append((a*score,Detection((m['m10']/m['m00'],m['m01']/m['m00']),(x,y,w,h),score)))
        return out,mask

def dataset(seed,count):
    rng=np.random.default_rng(seed); base=AdaptiveHSV()
    for i in range(count):
        label=i%2; r=int(rng.integers(5,18)); f=np.full((96,96,3),(12,8,5),np.uint8)
        cv2.circle(f,(48,48),2*r,(15,65,15),-1); cv2.circle(f,(48,48),r,(30,255,30),-1)
        if label: cv2.circle(f,(48,48),max(2,r//3),(245,255,245),-1)
        fog=float(rng.uniform(0,.5)); blur=int(rng.choice([1,3,5,9])); f=cv2.blur(f,(blur,1)); f=cv2.addWeighted(f,1-fog,np.full_like(f,150),fog,0)
        f=np.clip(f.astype(float)+rng.normal(0,rng.uniform(0,14),(96,96,1)),0,255).astype(np.uint8)
        d,_=base.detect(f)
        if d: yield features(f,d.bbox),label

def train():
    cv2.setRNGSeed(42); X,y=zip(*dataset(910,1200)); m=cv2.ml.RTrees_create(); m.setMaxDepth(10); m.setMinSampleCount(3); m.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER,80,0)); m.train(np.array(X,np.float32),cv2.ml.ROW_SAMPLE,np.array(y,np.int32)); m.save(str(MODEL))
    X,y=zip(*dataset(911,300)); pred=m.predict(np.array(X,np.float32))[1].ravel(); print('Held-out candidate accuracy',float(np.mean(pred==y)),len(y)); return m
class OptimizedDetector(LearnedDetector):
    def detect(self,frame):
        d,mask=super().detect(frame)
        if d is not None: return d,mask
        # Fallback to the original forest when augmented classifier abstains.
        old,oldmask=self.fallback.detect(frame)
        if old is not None: return old,oldmask
        candidates,mask=self.base.candidates(frame)
        for _,candidate in sorted(candidates,key=lambda x:x[0],reverse=True):
            x,y,w,h=candidate.bbox; patch=frame[y:y+h,x:x+w].astype(float)
            if patch.size and np.max(np.minimum(patch[:,:,0],patch[:,:,2]))>100 and candidate.score>.45:
                return candidate,mask
        return None,mask
    def __init__(self):
        self.fallback=LearnedDetector(); self.base=AdaptiveHSV(); self.model=cv2.ml.RTrees_load(str(MODEL)) if MODEL.exists() else train()
