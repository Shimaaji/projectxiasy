"""Audit saved object memberships, isolation, editing weights and packed assets."""
import sys,os,hashlib,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
from collision import arr
s=bpy.context.scene;L=bpy.context.view_layer
assert len([o for o in s.objects if o.type=='MESH'])==101
assert len([o for o in s.objects if o.type=='CAMERA'])==15
assert s['原画光色']==1. and s.render.engine=='CYCLES' and s.camera.name=='取景 · 01 正面'
assert L.objects.active.name=='22 刘海 04' and not list(bpy.context.selected_objects)
groups={};items={};visible=[]
for sub in sorted(bpy.data.collections['03 头发'].children,key=lambda c:c.name):
 ks=sorted(o.name for o in sub.objects);groups[sub.name]=ks
 for k in ks:
  ob=s.objects[k]
  assert ob['分类']=='hair' and len(ob.users_collection)==1 and not ob.hide_render and ob.visible_get()
  if not ob.get('发束纵向段数'):continue
  assert len(ob.data.users_library) == 0 if hasattr(ob.data,'users_library') else ob.data.library is None
  assert ob.data.users==1
  assert [t.name for t in ob.data.uv_layers]==['UVMap','矩形']
  w,h=int(ob['发束横向段数']),1+int(ob['发束纵向段数'])
  me=ob.data
  v=arr(me.vertices,'co',3,np.float32).astype(float)
  c=v[:w*h].reshape(h,w,3).mean(1)
  d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  z=np.r_[np.repeat(d/d[-1],w),0.,1.]
  exp=np.where(z<=.14,'发根',np.where(z>=.76,'发梢','中段'))
  assert len(v)==len(z) and all(len(vtx.groups)==1 and vtx.groups[0].weight==1. for vtx in me.vertices)
  names=np.array([ob.vertex_groups[vtx.groups[0].group].name for vtx in me.vertices])
  assert (names==exp).all(),k
  assert abs(ob['中心线长度_mm']-d[-1]*1000.)<.006
  items[k]=dict(zone=ob['分区'],groups={a:int((names==a).sum()) for a in ['发根','中段','发梢']},length_mm=round(1000.*d[-1],2),rootOf=ob.get('发根对应'))
assert len(items)==51 and len(groups)==8
for group,prefix,n in [('03.02 前脸刘海',('22 ','24 '),18),('03.03 中分长束',('23 ',),2),('03.04 耳下细发',('26 ',),5)]:
 keys=groups[group]
 assert len(keys)==n and all(k.startswith(prefix) for k in keys),keys
 assert set(keys)==set(k for k in items if k.startswith(prefix))
 assert all(items[k]['zone']==group[6:] for k in keys)
# Hide all hair subcollections except the fringe in this disposable session.
def walk(c):
 yield c
 for child in c.children:yield from walk(child)
children=next(c for c in walk(L.layer_collection) if c.name=='03 头发').children
for sub in children:sub.hide_viewport=not sub.name.startswith('03.02')
L.update()
visible=sorted(o.name for o in s.objects if o.type=='MESH' and o['分类']=='hair' and o.visible_get())
assert visible==groups['03.02 前脸刘海']
for sub in children:sub.hide_viewport=False
L.update()
assert all(o.visible_get() for o in s.objects if o.type=='MESH' and o['分类']=='hair')
cams=[o.name for o in s.objects if o.type=='CAMERA']
assert all('取景 · '+u in cams for u in ['13 刘海正面','14 刘海左侧','15 刘海右侧'])
screens={}
for sc in bpy.data.screens:
 if sc.name not in ('Layout','Modeling'):continue
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;screens[sc.name]=[sp.shading.type,sp.shading.color_type,sp.region_3d.view_perspective]
assert screens['Layout'][0]=='MATERIAL' and screens['Modeling'][:2]==['SOLID','OBJECT'],screens
hashfile=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
tex={}
for i in bpy.data.images:
 if i.source!='FILE':continue
 h=hashlib.sha256(i.packed_file.data).hexdigest()
 dest=Path(bpy.path.abspath(i.filepath))
 if dest.is_file():assert hashfile(dest)==h,(i.name,dest)
 tex[i.name]=[h,tuple(i.size),i.filepath]
assert len(tex)==15 and len(list(TX.glob('*.png')))==14
for p in TX.glob('*.png'):
 assert hashfile(p) in {v[0] for v in tex.values()},p
report=dict(hash=hashfile(Path(bpy.data.filepath)),groups=groups,fringeVisibleWithOtherLayersHidden=visible,curves=items,images=tex,cameras=sorted(cams),views=screens)
writej(D/'06_分组与编辑检查.json',report)
print({k:len(v) for k,v in groups.items()},screens,len(tex))
