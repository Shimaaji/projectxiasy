"""Read the actual geometry of a saved Blender action in pelvis space. All samples in millimetres."""
from pathlib import Path
import bpy,sys,os,time
WI=Path(__file__).resolve().parent
ISRC=Path(os.environ.get('GU_I',WI.parent.parent/'I_步行跑步与急停转身'))
sys.path[:0]=[str(WI),str(ISRC/'制作记录')]
from assemble_i import *
from assay_h import shapes_of
piece={'leg':'02 腰腿与足弓','skirt':'06 百褶裙 · 18 道','coat':'05 西装与衬衫领'}
def local(r,bone='hips'):
 b=r.pose.bones[bone]
 return np.array(r.matrix_world@b.matrix@b.bone.matrix_local.inverted(),float)
def pointset(oo,H):
 V=np.empty((len(oo.data.vertices),3),'f')
 oo.data.vertices.foreach_get('co',V.ravel())
 F=np.linalg.inv(H)@np.array(oo.matrix_world)
 return ((V@F[:3,:3].T+F[:3,3])*1000.).astype('f')
def full():
 r=ob[RIG];sh=shapes_of(r)
 print('armature',r.name,len(r.data.bones),sh['nv'],sh['nf'])
 a=ob[piece['skirt']];print('skirt',[(m.name,m.type)for m in a.modifiers])
 print('attrs',[(u.name,u.domain,u.data_type) for u in a.data.attributes])
 print('keys',[(o.name,o.value)for o in a.data.shape_keys.key_blocks])
 print('weights',len(a.vertex_groups),[g.name for g in a.vertex_groups][:10])
 print('list',list(bpy.data.actions.keys()),flush=True)
 data={}
 for tag,k in piece.items():
  o=ob[k];data[tag]=pointset(o,np.eye(4))
  tri=np.empty((len(o.data.loop_triangles),3),'i')
  o.data.loop_triangles.foreach_get('vertices',tri.ravel());data['f'+tag]=tri
  faces=np.empty((len(o.data.polygons),4),'i')
  o.data.polygons.foreach_get('vertices',faces.ravel());data['q'+tag]=faces
 np.savez(TMP/'mesh_j.npz',**data)
def samples0(r,k,frames,prefix,coat=False):
 start=time.perf_counter();P=np.array(frames)
 controls=configuration(s);keys=[key for key in controls if key.startswith('pleat.')]
 arr={}
 for tag,key in piece.items():
  if tag=='coat'and not coat:continue
  arr[tag]=np.empty((len(P),len(ob[key].data.vertices),3),'f')
 chain=[]
 for j,n in enumerate(frames):
  frame(float(n));dg=bpy.context.evaluated_depsgraph_get()
  A=local(r)
  for tag,X in arr.items():X[j]=pointset(ob[piece[tag]].evaluated_get(dg),A)
  chain.append([(np.linalg.inv(A)@local(r,name))[:3,3]*1000 for name in keys])
  if j%80==0:print(prefix,k,j,n,time.perf_counter()-start,flush=True)
 np.savez(TMP/(prefix+'_'+k+'.npz'),**arr,t=P,c=np.array(chain),keys=keys)
 print('done',k,len(frames),time.perf_counter()-start,flush=True)
def main(args):
 prefix=args[0];r=ob[RIG];live_mode(r,False)
 if 'inspect'in args:full()
 for tok in args[1:]:
  if tok in ('inspect','coat'):continue
  k,*sel=tok.split(':')
  if k=='rest':assert not r.animation_data.action;frames=[1]
  elif k in KEYS:
   activate(k);frames=range(1,NFR[k]+1)
  elif k in ['H1','H2']:
   a=bpy.data.actions[CLIPS[int(k[-1])-1]];choose(r,a);frames=range(1,round(a.frame_range[-1])+1)
  else:
   a=next(a for a in bpy.data.actions if a.name.startswith('J '+k+' · '));choose(r,a);frames=range(1,round(a.frame_range[-1])+1)
  if sel:frames=[float(x)for x in sel[0].split(',')]
  samples0(r,k,list(frames),prefix,coat='coat'in args)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
