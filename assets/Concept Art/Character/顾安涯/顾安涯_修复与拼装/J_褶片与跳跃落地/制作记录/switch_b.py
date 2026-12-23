"""Reopen the candidate. For each pose read exact skirt vertices with only the correction factor changed.
Conserve hip-space coordinates for direct measurement. Keep the baseline body and leg hashes.
"""
from pathlib import Path
import sys,os,time,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_j_b import *
from base_b import pointset
def pair(k,ids):
 r=activate(k)
 o=ob[piece['skirt']];md=o.modifiers[1];gain=md.properties.inputs.Socket_1
 assert gain.value==1.
 A=[];B=[];error=0.
 leg=ob[piece['leg']]
 for i in ids:
  frame(i)
  H=local(r)
  las=None
  for level,dest in [(0.,A),(1.,B)]:
   gain.value=level;o.update_tag();bpy.context.view_layer.update()
   dg=bpy.context.evaluated_depsgraph_get()
   v=pointset(o.evaluated_get(dg),H);dest.append(v)
   if not i%3 or i in (1,7,17,38,47,50,89):
    u=pointset(leg.evaluated_get(dg),H)
    if las is not None:error=max(error,float(np.max(abs(las-u))))
    las=u
  assert not list(md.node_warnings)
 print('pair',k,'samples',len(ids),'leg err mm',error,flush=True)
 assert error==0.
 np.savez(TMP/('ab_'+k+'.npz'),a=A,b=B,f=ids)
if __name__=='__main__':
 for k in sys.argv[sys.argv.index('--')+1:]:
  pair(k,list(range(1,(previous.NFR|NFR)[k]+1)))