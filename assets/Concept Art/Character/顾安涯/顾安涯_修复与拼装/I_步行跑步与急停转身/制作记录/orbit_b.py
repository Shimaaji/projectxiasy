"""Dual follow cameras. Stabilize root heading only. Keep all arm, hip and spine rotations visible."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema_b import *
def track(k,t,r,mode):
 q=r.pose.bones['root']
 mat=q.matrix@q.bone.matrix_local.inverted()
 az=math.degrees(math.atan2(mat[1][0],mat[0][0]))
 # Observe opposite elbows in the two sections. The skirt is always viewed slightly from above.
 side=1. if k=='cut'else -1.
 if mode=='R':
  z=1081.;height=1329.;deg=180.+az-side*7.;elev=6.0
 else:
  height=1032. if k=='cut'else 993.;z=1262.-height*.5;deg=az+side*70.;elev=5.2
 focus=root(r)+[0,0,z]
 return (960,1056),(tuple(focus),height,deg,elev)
def main(args):
 k=args[0];quick='test'in args
 r=ob[RIG];assert r.animation_data.action.name==title(k)
 set_preview(4 if quick else 8)
 ob[FLOOR].hide_render=True
 out=stage()/('eye_test'if quick else 'orbit')/k
 keep=[3,87,108,136,145,155,170] if k=='link'else[12,43,46,50,54,67]
 for t in keep if quick else range(1,NFR[k]+1):
  frame(t)
  for m in 'RS':
   file=out/(m+f'_{t:04}.png')
   w,cam=track(k,t,r,m)
   if not file.exists():shoot(file,w,cam,scale=.45 if quick else 1.)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
