"""Run the two distributed manual commands in an isolated Blender instance. No writes to the opened scene."""
from pathlib import Path
import sys,bpy,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animate_h import *
from test_step import base_delta,cross
from ik_tools import chain,sync
from ik_h import LIMBS
def command(id):
 a=next(t for t in bpy.data.texts if t.name.startswith(id))
 script=a.as_string()
 allowed=(W/('ik_tools.py'if id=='03'else'inertia_h.py')).read_text(encoding='utf8')
 assert script.strip()==allowed.strip() and not a.use_module
 exec(compile(script,a.name,'exec'),{'__name__':'__main__'})
def match_selected(r):
 z=readj(archive)
 select(r)
 bpy.ops.object.mode_set(mode='POSE')
 for b in r.pose.bones:b.select=False
 names=[]
 for limb,side in LIMBS:
  a,b,c,h,p,k=chain(limb,side);names.append(k)
  r.pose.bones[b].select=True
 r.data.bones.active=r.data.bones['forearm.L']
 sync(r)
 orig=evaluated(r,z)[0]
 command('03')
 gap=float(length(evaluated(r,z)[0]-orig).max()*1000)
 print('switched',gap,{k:r[k] for k in names})
 assert all(r[k]>.999 for k in names) and gap<.05
 for k in names:r[k]=0.
 sync(r);bpy.ops.object.mode_set(mode='OBJECT')
 return dict(controls=names,max_switch_mm=gap)
def test_baking(r,i):
 z=readj(archive);a=action(r,z,i,True)
 M,Y,P=cross(r,1,s.frame_end,debug=False)
 n=len(action_bag(a).fcurves)
 f=29.5
 frame(f);command('02')
 b=r.animation_data.action
 assert b!=a and all(not r[k]for k in SWITCH)
 assert len(action_bag(a).fcurves)==n and a.use_fake_user and s.frame_current+s.frame_subframe==f
 pred=np.load(TMP/f'Y{i}.npy')
 v=[]
 for j in range(s.frame_end):
  frame(1+j);v.append(base_delta(r,P))
 v=np.asarray(v)
 def mm(delta):return float(length(delta).max()*1000.)
 errors=[]
 for x in np.random.default_rng(602).permutation(s.frame_end)[:17]:
  frame(int(x+1));errors.append(mm(base_delta(r,P)-v[x]))
 result=dict(source=a.name,copy=b.name,source_curves=n,baked_curves=len(action_bag(b).fcurves),first=1,last=len(v),loop=b.use_cyclic,live_solver_error_mm=mm(M-Y),manual_bake_error_mm=mm(v-pred),warmup_difference_mm=mm(v-M),random_access_error_mm=max(errors),peak_motion_mm=mm(v),at_rest=not bool(r[SWITCH[0]]))
 print(result,flush=True)
 return result
if __name__=='__main__':
 r=ob[RIG]
 what=sys.argv[-1]
 a=match_selected(r) if what.startswith('match') else test_baking(r,int(what[-1]))
 writej(TMP/('embedded_'+what+'.json'),a)
