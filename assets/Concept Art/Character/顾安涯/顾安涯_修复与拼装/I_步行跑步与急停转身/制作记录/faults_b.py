"""Matched views in the original H rig and saved I clips. All geometry remains visible."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cinema_b import *
from stage_b import setup
def matched(k,t,label):
 if label=='sleeve':return ((104.,25.,1118.),706.,111.,2.6)
 if label=='outer':return ((104.,25.,1118.),706.,146.,2.6)
 if label=='hem':return ((-26.,-75.,709.),671.,-76.,2.3)
 if label=='arm':return ((81.,8.,1033.),825.,85.,3.2)
 if label=='knee':return ((-26.,-75.,709.),671.,-24.,3.5)
 if label=='rear':return ((0.,5.,1050.),956.,-146.,6.)
 if label=='pivot':return ((0.,0.,972.),1031.,51.,4.)
 if label=='end':return ((0.,2.,1120.),807.,3.,3.)
 raise KeyError(label)
def capture(k,version,quick,wanted):
 if version=='H':
  setup();r=activate(k)
 else:
  r=ob[RIG];assert r.animation_data.action.name==title(k)
 set_preview(4 if quick else 10)
 if ob.get(FLOOR):
  ob[FLOOR].hide_render=True
 dest=stage()/('fault_test'if quick else 'proof')/version/k
 for rec in wanted:
  label,inds=rec.split(':')
  if ','in inds:frames=list(map(int,inds.split(',')))
  elif '-'in inds:
   a,b=map(int,inds.split('-'));frames=range(a,b+1)
  else:frames=[int(inds)]
  for i in frames:
   file=dest/f'{label}_{i:04}.png'
   if file.exists():continue
   frame(float(i))
   pt,h,az,el=matched(k,i,label)
   shoot(file,(960,892),(tuple(root(r)+pt),h,az,el),scale=.54 if quick else 1.)
if __name__=='__main__':
 k,ver,mode,*spec=sys.argv[sys.argv.index('--')+1:]
 capture(k,ver,mode=='test',spec)
