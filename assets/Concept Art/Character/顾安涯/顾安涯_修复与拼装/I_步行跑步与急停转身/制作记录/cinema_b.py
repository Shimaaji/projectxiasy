"""Preview generation. Render the loaded action unchanged. In walk/run contact reels repeat the closed stride with its root offset."""
from pathlib import Path
import sys,os,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assemble_i import *
from stage_b import FLOOR
from shoot_h import shoot
LOOPS={'walk':3,'run':5}
SHOW={'walk':96,'run':100,'stop':118,'cut':97,'link':207}
MAIN={'walk':-29.,'run':34.,'stop':-98.,'cut':21.,'link':-54.}
SIDE={'walk':90.,'run':-96.,'stop':59.,'cut':152.,'link':110.}
PIC={'walk':[1,6,9,17,33,65,96],'run':[1,6,9,15,19,42,98],'stop':[1,36,44,49,55,61,69,86,110],'cut':[1,41,45,49,54,58,65,82],'link':[1,17,42,65,73,81,90,110,130,138,147,161,180,207]}
def smooth(t,a,b):
 q=min(1.,max(0.,(t-a)/(b-a)))
 return q*q*(3.-2.*q)
def root(r):return np.array(r.pose.bones['root'].head)*1000.
def shot(k,x,r,mode):
 o=root(r);az=MAIN[k];el=4.35
 if k=='link':az-=74.*smooth(x,111.,178.)
 if mode=='B':
  az=SIDE[k];el=5.7
  if k=='cut':az+=41.*smooth(x,31.,71.)
 if mode=='W':
  # Stationary camera. The base position is measured in world coordinates, in mm.
  opt={'walk':[(0,-1830,815),1920,88.],'run':[(0,-4980,820),3520,88.],
       'stop':[(-135,-2225,819),1980,-94.],
       'cut':[(2285,-2350,820),2520,-45.],
       'link':[(-135,-4230,820),2990,-89.]}
  p,h,deg=opt[k]
  return (2880,852),(tuple(p),h,deg,3.9)
 return (960,1112),((o[0],o[1],838.),1852.,az,el)
def repeat(r,k):
 a=r.animation_data.action
 if k not in LOOPS:return
 for f in action_bag(a).fcurves:
  m=f.modifiers.new('CYCLES')
  m.mode_before=m.mode_after='REPEAT_OFFSET' if f.data_path=='pose.bones["root"].location' else 'REPEAT'
 a.update_tag();s.frame_end=SHOW[k];r.update_tag()
def camera():
 c=ob['I · 动作主镜头'].copy();c.data=c.data.copy()
 s.collection.objects.link(c);c.constraints.clear();s.camera=c
 c.hide_set(False);c.hide_render=False
 return c
def set_preview(n=7):
 camera();ready(n,gpu=True)
 s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
 s.render.dither_intensity=.37;s.render.use_motion_blur=False
 s.render.film_transparent=False;s.render.use_stamp=False
def movie(k,types,sc=1.,quick=False,sel=None,folder='rush'):
 r=ob[RIG]
 assert r.animation_data.action.name==title(k)
 assert not any(r[n]for n in SWITCH)
 repeat(r,k)
 seq=sel if sel else PIC[k]if quick else range(1,SHOW[k]+1)
 dest=stage()/folder/k
 for i in seq:
  frame(i)
  if k in LOOPS:
   assert abs(root(r)[1]+(i-1)*dict(walk=38.125,run=100.5)[k])<.04
  for name in types:
   dims,settings=shot(k,i,r,name)
   file=dest/f'{name}_{i:04}.png'
   if not file.exists():shoot(file,dims,settings,scale=sc)
def main(args):
 k,types,*etc=args
 quick='check'in etc;sel=None
 for q in etc:
  if q.startswith('pick='):sel=list(map(int,q.split('=')[1].split(',')))
 set_preview(4 if quick else 8)
 movie(k,types,.62 if quick else 1.,quick,sel,'tests'if quick else 'rush')
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
