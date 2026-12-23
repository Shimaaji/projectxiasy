"""Matched comparison, shoulder and hem shots. Run on one saved motion file per Blender process."""
from pathlib import Path
import sys,bpy,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from camera_j_b import *
from shots_j import *
def closeup(k,mode,r):
 h=np.array(r.pose.bones['hips'].head)*1000.
 z=np.array(r.pose.bones['upper_chest'].head)*1000.
 # No zoom change on impact. Track the thorax or hips rather than the moving end of a lock.
 if mode in ('F','S'):
  center=.60*h+.40*z+np.array([0.,102.,51.])
  return (tuple(center),934.,ANGLES[k][0],6.2)
 if mode=='D':
  center=h+np.array([0.,-67.,-87.])
  return (tuple(center),754.,ANGLES[k][1],9.)
 if mode in ('off','on'):
  if k=='run':return (tuple(root(r)+(-26.,-75.,709.)),671.,-76.,2.3)
  center=h+np.array([0.,-77.,-102.])
  v={'hop':66.,'side':60.,'leap':70.,'sit':61.,'repeat':64.}[k]
  return (tuple(center),655.,v,7.2)
def batches(k,which,folder='proof2',quick=False):
 r=ob[RIG]
 assert r.animation_data.action.name==(previous.title(k)if k=='run'else title(k))
 set_preview(4 if quick else int(os.getenv('GU_SAMPLES',9)))
 s.render.threads=6;ob[FLOOR].hide_render=True
 o=ob[piece['skirt']];mod=o.modifiers[1];gain=mod.properties.inputs.Socket_1
 assert gain.value==1.
 baseline={z:r[z]for z in set(AREAS.values())}
 for mode in which.split('+'):
  selected=mode.split(':');tag=selected.pop(0)
  a,b=(COMPARE if tag in ('off','on')else WINDOWS)[k]
  if selected:frames=[float(t)for t in selected[0].split(',')]
  else:frames=range(a,b+1)
  gain.value=0. if tag=='off' else 1.
  if tag=='S' or len(which.split('+'))>1:
   for z,value in baseline.items():r[z]=0. if tag=='S'else value
   r.update_tag()
  o.update_tag();bpy.context.view_layer.update()
  for i in frames:
   t=f'{int(i):04}'if int(i)==i else str(i)
   file=stage()/folder/k/f'{tag}_{t}.png'
   if file.exists():continue
   frame(float(i));setting=closeup(k,tag,r)
   shoot(file,(960,892),setting,scale=.61 if quick else 1.)
 gain.value=1.
 for z,value in baseline.items():r[z]=value
 r.update_tag()
if __name__=='__main__':
 k,modes,*options=sys.argv[sys.argv.index('--')+1:]
 batches(k,modes,options[0]if options else 'proof2','test'in options)
