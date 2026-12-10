import argparse,csv,json
from pathlib import Path
import cv2
from benchmark import run
from backend.vision.learned import LearnedDetector
from backend.vision.optimized import OptimizedDetector

def main():
    p=argparse.ArgumentParser(); p.add_argument('--frames',type=int,default=300); p.add_argument('--seeds',type=int,nargs='+',default=[42,123,456]); a=p.parse_args()
    if a.frames<1:p.error('positive frames required')
    cv2.setNumThreads(1); rows=[]
    for seed in a.seeds:
        for level in range(4):
            for name,det,rob,opt in [('baseline',LearnedDetector(),False,False),('optimized',OptimizedDetector(),True,True)]:
                row=dict(method=name,**run(level,rob,a.frames,seed,det,opt)); rows.append(row); print(row,flush=True)
    path=Path('experiments'); path.mkdir(exist_ok=True)
    with (path/'phase9.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    (path/'phase9.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
