"""Real Cycles imagery from the open Blender actions. Neutral floor, no trails, no body masking."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_j_b import *
from cinema_b import set_preview,root,shoot,FLOOR
ANG={'hop':(-23.,92.),'leap':(43.,-100.),'side':(-13.,128.),'sit':(-31.,83.),'repeat':(27.,-85.)}
VIEW={'hop':(949.,2115.),'leap':(984.,2200.),'side':(926.,2060.),'sit':(795.,1850.),'repeat':(985.,2190.)}
PICKS={'hop':[1,20,28,34,40,47,60],'leap':[23,31,38,44,46,52,69],'side':[20,28,34,40,47,64],'sit':[1,30,47,75,96,111],'repeat':[19,29,38,43,50,57,68,89,112]}
def shot(k,x,r,mode):
 o=root(r);z,h=VIEW[k]
 eye=ANG[k][mode=='B']
 if mode in ('A','B','C','P','Q'):
  if mode=='C':eye={'hop':155.,'leap':131.,'side':-92.,'sit':161.,'repeat':157.}[k]
  if mode=='P':eye=0.
  if mode=='Q':eye=90.
  return (960,1112),((o[0],o[1],z),h,eye,7. if mode=='A' else 5.2)
 H=np.array(r.pose.bones['hips'].head)*1000.
 if mode in ('D','E'):
  return (976,864),((H[0],H[1]-95.,H[2]-96.),872.,-27. if mode=='D'else 78.,7.8)
 if mode in ('F','G'):
  return (976,864),((H[0],H[1]+92.,H[2]+239.),1020.,147. if mode=='F'else -100.,6.6)
 if mode=='W':
  x0,y0={'hop':(0,0),'leap':(0,-600),'side':(-371,0),'sit':(0,0),'repeat':(0,-235)}[k]
  return (1920,1112),((x0,y0,z),h,86. if k=='leap'else 13.,4.1)
 raise ValueError(mode)
def batch(args):
 folder,modes,res,*tokens=args
 quick=res=='test';saved='saved'in tokens
 set_preview(4 if quick else int(os.getenv('GU_SAMPLES',10)))
 s.render.threads=6
 ob[FLOOR].hide_render=False
 for tok in tokens:
  if tok=='saved':continue
  k,*ids=tok.split(':')
  if saved:
   r=ob[RIG];assert r.animation_data.action.name==title(k)
  else:r=activate(k)
  seq=PICKS[k]if quick else range(1,NFR[k]+1)
  if ids:seq=list(map(int,ids[0].split(',')))if len(ids)==1 else range(int(ids[0]),int(ids[1])+1)
  for i in seq:
   frame(i)
   for name in modes:
    path=stage()/folder/k/(name+f'_{i:04}.png')
    if path.exists():continue
    dims,settings=shot(k,i,r,name)
    shoot(path,dims,settings,scale=.56 if quick else 1.)
if __name__=='__main__':batch(sys.argv[sys.argv.index('--')+1:])