"""Blender contact sheet views of the working pose, no files saved to the source location."""
import sys,os,bpy
from pathlib import Path
WI=Path(__file__).resolve().parent
sys.path[:0]=[str(WI),str(Path(os.environ['GU_H'])/'制作记录')]
from animate_h import *
from mathutils import Vector,Quaternion
from assay_h import shapes_of,verts
LEG='02 腰腿与足弓'
def replace_knees():
 for side in ['L','R']:
  d=ob['28 枕下内层.'+side].data
  v=np.empty((len(d.vertices),3),'f')
  d.vertices.foreach_get('co',v.ravel())
  back=.00068*np.exp(-((v[:,2]*1000.-1095.)/78.)**2)
  for grp in [d.vertices]+([k.data for k in d.shape_keys.key_blocks]if d.shape_keys else []):
   grp.foreach_get('co',v.ravel());v[:,1]-=back;grp.foreach_set('co',v.ravel())
  d.update()
 d=ob['25 外弧细束.L'].data
 v=np.empty((len(d.vertices),3),'f')
 d.vertices.foreach_get('co',v.ravel())
 delta=np.exp(-((v[:,2:3]*1000.-1336.)/36.)**2)*np.array([.00054,-.00016,0.])
 for grp in [d.vertices]+([k.data for k in d.shape_keys.key_blocks]if d.shape_keys else []):
  grp.foreach_get('co',v.ravel());v+=delta;grp.foreach_set('co',v.ravel())
 d.update()
 a=ob[LEG];U=np.load(TMP/'knee.npz')
 w=U['w'];idx=U['idx'];K=U['keys'].tolist()
 v=np.empty((len(a.data.vertices),3),'f');a.data.vertices.foreach_get('co',v.ravel())
 vs=np.flatnonzero((abs(v[:,2]-.523)<.127)|((v[:,2]>.724)&(v[:,2]<.943)))
 for name in ['hips','thigh.L','thigh.R','shin.L','shin.R']:
  j=K.index(name);group=a.vertex_groups[name]
  g=((idx[vs]==j)*w[vs]).sum(1)
  group.remove(vs.tolist())
  for i,u in zip(vs,g):
   if u>0.:group.add([int(i)],float(u),'REPLACE')
 a.data.update();bpy.context.view_layer.update()
def state(r,D,i):
 # Set the same properties the Blender action will control.
 for k,q in zip(D['qkeys'],D['q'][i]):r.pose.bones[k].rotation_quaternion=Quaternion(q)
 for k,t in zip(D['lkeys'],D['t'][i]):r.pose.bones[k].location=Vector(t)
 for name,y in zip(D['lkeys'][2:],D['Y'][i]):
  c=r.pose.bones[name].constraints[BAKE]
  for j,ax in enumerate('xyz'):setattr(c,'to_min_'+ax,float(y[j]))
 if 'exp'in D:
  for k,x in zip(D['expressions'],D['exp'][i]):r[k]=float(x)
 else:r['微露齿']=.4
 if 'scale'in D:
  for k,x in zip(('肩背托发','裙褶让位'),D['scale']):r[k]=float(x)
 r.update_tag()
 frame(1);bpy.context.view_layer.update()
def data(kind):
 D=dict(np.load(TMP/('scene_'+kind+'.npz')))
 for k in ['qkeys','lkeys']:D[k]=D[k].tolist()
 return D
def snapshot(name,r):
 sh=shapes_of(r);V=np.empty((sh['nv'],3),'f');T=np.empty((sh['nf'],3),'i')
 verts(sh,bpy.context.evaluated_depsgraph_get(),V,T)
 np.savez(TMP/(name+'.npz'),v=V,f=T)
def cam():
 c=s.camera.copy();c.data=c.data.copy();s.collection.objects.link(c)
 s.camera=c;c.hide_set(False);c.hide_render=False
 return c
def draw(args):
 tag=args[0];r=ob[RIG];c=cam()
 ready(5,gpu=True);s.cycles.use_denoising=False;s.render.dither_intensity=.43;s.cycles.use_adaptive_sampling=False
 if 'old'not in tag:replace_knees()
 live_mode(r,False)
 r['肩背托发']=.2;r['裙褶让位']=.32
 scale=float(os.getenv('GU_SCALE','1.0'))
 for rec in args[1:]:
  kind,nums,angles,*take=rec.split(':');D=data(kind)
  for n in nums.split(','):
   i=int(n)-1;state(r,D,i)
   pos=tuple((r.pose.bones['root'].head*1000.+Vector((0,0,835.))))
   if 'snap'in take:snapshot(tag+kind+n,r)
   for a in angles.split(','):
    if a=='-':continue
    az=float(a)
    dim=(617,1100);camera=(pos,1754,az,1.8)
    if 'close'in take:dim=(833,873);camera=((pos[0],pos[1],982),944,az,1.6)
    if 'low'in take:dim=(833,873);camera=((pos[0],pos[1],504),1164,az,1.5)
    if 'wide'in take:dim=(818,1140);camera=(pos,1801,az,2.65)
    shoot(TMP/f'{tag}{kind}{n}_{a}.png',dim,camera,scale=scale)
if __name__=='__main__':draw(sys.argv[sys.argv.index('--')+1:])
