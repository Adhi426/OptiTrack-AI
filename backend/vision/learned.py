"""Image-only candidate recognition using a trained OpenCV random forest."""
from pathlib import Path
import cv2
import numpy as np
from .detector import BeaconDetector, Detection

MODEL = Path(__file__).resolve().parents[2] / 'models' / 'beacon.xml'

def features(frame, box):
    x,y,w,h = box
    patch = cv2.resize(frame[y:y+h,x:x+w], (16,16), interpolation=cv2.INTER_AREA)
    return patch.astype(np.float32).reshape(-1)/255

def samples(seed, count):
    rng = np.random.default_rng(seed)
    for i in range(count):
        label = i % 2
        frame = np.full((96,96,3), (12,8,5), np.uint8)
        x,y = map(int,rng.integers(30,66,2)); r=int(rng.integers(5,15))
        cv2.circle(frame,(x,y),2*r,(15,65,15),-1,cv2.LINE_AA)
        cv2.circle(frame,(x,y),r,(30,255,30),-1,cv2.LINE_AA)
        if label:
            cv2.circle(frame,(x,y),max(2,r//3),(245,255,245),-1,cv2.LINE_AA)
        elif i%4==0:
            cv2.rectangle(frame,(x-r,y-r),(x+r,y+r),(30,255,30),-1)
        frame = cv2.GaussianBlur(frame,(3,3),float(rng.uniform(.1,1)))
        frame = np.clip(frame.astype(np.float32)+rng.normal(0,3,frame.shape),0,255).astype(np.uint8)
        d,_ = BeaconDetector().detect(frame)
        if d: yield features(frame,d.bbox),label

def train():
    cv2.setRNGSeed(42)
    data=list(samples(42,600)); X,y=zip(*data)
    model=cv2.ml.RTrees_create(); model.setMaxDepth(8); model.setMinSampleCount(3)
    model.setTermCriteria((cv2.TERM_CRITERIA_MAX_ITER,60,0))
    model.train(np.array(X,np.float32),cv2.ml.ROW_SAMPLE,np.array(y,np.int32))
    MODEL.parent.mkdir(exist_ok=True); model.save(str(MODEL))
    test=list(samples(123,200)); X,y=zip(*test)
    pred=model.predict(np.array(X,np.float32))[1].ravel().astype(int)
    print(f'Held-out synthetic candidate accuracy: {np.mean(pred==y):.3f} ({len(y)} candidates)')
    print(f'TP={sum((pred==1)&(np.array(y)==1))} TN={sum((pred==0)&(np.array(y)==0))} FP={sum((pred==1)&(np.array(y)==0))} FN={sum((pred==0)&(np.array(y)==1))}')
    return model

class LearnedDetector:
    def __init__(self):
        self.model=cv2.ml.RTrees_load(str(MODEL)) if MODEL.exists() else train()
        self.base=BeaconDetector()
    def detect(self,frame):
        candidates,mask=self.base.candidates(frame)
        accepted=[]
        for _,d in candidates:
            row=features(frame,d.bbox)[None,:]
            votes=self.model.getVotes(row,0)
            idx=np.where(votes[0]==1)[0]
            score=float(votes[1,idx[0]]/votes[1].sum()) if len(idx) else 0.
            if score>=.5: accepted.append(Detection(d.center,d.bbox,score))
        return max(accepted,key=lambda d:d.score,default=None),mask
