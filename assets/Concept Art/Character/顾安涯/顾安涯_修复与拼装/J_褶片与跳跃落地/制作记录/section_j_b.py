"""Extract the hidden contact surfaces at the precise times of the closest approaches."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inspect_j_b import *
if __name__=='__main__':
 k,t=sys.argv[sys.argv.index('--')+1:]
 assert ob[RIG].animation_data.action.name==title(k)
 sh=shapes_of(ob[RIG]);f=float(t);frame(f)
 V=np.empty((sh['nv'],3),'f');T=np.empty((sh['nf'],3),'i')
 verts(sh,bpy.context.evaluated_depsgraph_get(),V,T)
 np.savez(stage()/('section_'+k+'.npz'),v=V*1000.,f=T,t=f,raw=raw(sh),starts=[v[0]for v in sh['ranges'].values()])
 print(k,f,'complete',flush=True)