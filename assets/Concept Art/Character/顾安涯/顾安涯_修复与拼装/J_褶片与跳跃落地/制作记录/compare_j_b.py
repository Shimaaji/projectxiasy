"""Verify motion recordings and GN preview directly on the evaluated Blender rig."""
import sys,bpy,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_j_b import *
from test_step import base_delta
def trace_motion(k,live):
 r=activate(k,False,live,live);a=r.animation_data.action
 s.frame_end=NFR[k]
 P=configuration(s);F={h:[]for h in SENSORS+['rig']};M=[];GN=[]
 for i in range(NFR[k]):
  frame(1+i)
  dg=bpy.context.evaluated_depsgraph_get()
  point=ob[REF].evaluated_get(dg)
  v=np.zeros((len(P),3),'f');point.data.vertices.foreach_get('co',v.ravel())
  GN.append(v)
  M.append(base_delta(r,P))
  for h in F:F[h].append(np.array(r.matrix_world if h=='rig'else ob['REF · '+h].matrix_world))
 solver=solve
 if live:
  ns={'__name__':'inertia_check'}
  exec(bpy.data.texts['02  将衣发写入动作副本.py'].as_string(),ns)
  solver=ns['solve']
 Y=cohere(P,history_warm(F,0 if live else int(a['来步周期']),30.,solver,P,a.use_cyclic and not live),0 if live else int(a['来步周期']) or (NFR[k]-1 if a.use_cyclic else 0))
 if live:
  mm=float(np.max(np.linalg.norm(GN-Y,axis=-1))*1000.)
 else:mm=0.
 error=float(np.max(np.linalg.norm(M-Y,axis=-1))*1000.)
 print('cross',k,'live'if live else 'baked','GN err',round(mm,6),'bone err mm',round(error,6),flush=True)
 return dict(active=a.name,gn_mm=mm,bone_mm=error,peak_mm=float(np.linalg.norm(M,axis=-1).max()*1000.))
def main(args):
 ledger={}
 for k in args or KEYS:
  ledger[k]=[trace_motion(k,i)for i in [False,True]]
 writej(stage()/'verified_motion.json',ledger)
 assert all(t['bone_mm']<.055 and t['gn_mm']<.055 for x in ledger.values() for t in x), ledger
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else [])
