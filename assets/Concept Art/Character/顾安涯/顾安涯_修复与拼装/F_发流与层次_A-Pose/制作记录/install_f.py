"""Install new hair in an isolated open copy of the user E master."""
from pathlib import Path
import sys,bpy,hashlib
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
from collision import arr
from scale_gu import K
import e_pass
ORIG='29c86d5bda8916e66e32743d5d3dcb0a0b51d90d50d2d0649d168ec8ad1e5b00'
def put(data,name,coords):
 att=data.attributes.get(name)
 if att:data.attributes.remove(att)
 e_pass.attr(data,name,coords)
def modify(layout=True):
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==ORIG
 changes=np.load(TMP/'hair_F.npz')
 for i,k in enumerate(changes['names'].tolist()):
  o=bpy.data.objects[k];me=o.data
  def val(key):return changes[str(i)+'_'+key]
  p=val('v')
  assert len(me.vertices)==len(p)
  assert np.array_equal(arr(me.loops,'vertex_index'),val('q').ravel())
  me.vertices.foreach_set('co',p.ravel())
  if layout:
   for attr in list(me.attributes):
    if attr.domain=='POINT' and attr.data_type in ('FLOAT','FLOAT_VECTOR') and not attr.name.startswith('.') and attr.name!='position':me.attributes.remove(attr)
   for key in changes['attrs'].tolist():put(me,key,val(key))
   me.uv_layers['UVMap'].data.foreach_set('uv',val('uv').ravel())
   me.uv_layers['矩形'].data.foreach_set('uv',val('flow').ravel())
   me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
   edge=arr(me.edges,'vertices',2)
   t=np.array([len(p),1],np.int64)
   mark=np.isin(np.sort(edge,axis=1)@t,np.sort(val('seam'),axis=1)@t)
   me.edges.foreach_set('use_seam',mark)
   if not k.startswith('20 '):
    o['另附曲线引导']='顾安涯_F_发束引导.hairmesh / '+k
    o['UV说明']='UVMap 用于独占底色与光泽。矩形横向按弧段宽度归一，V 从根 1 到梢 0。'
    o['发流']='主束与副梢分别沿整条弧线求解，保留发根、中段、发梢选区。'
  me.update()
 bpy.context.view_layer.update()
 if layout:
  head=bpy.data.objects['01 头型与颈部'].data
  head.attributes.remove(head.attributes['刘海近距遮蔽'])
  e_pass.hair_shade()
  for key in ['C','I','J']:
   old=next(im for im in bpy.data.images if im.name.startswith('顾安涯 · '+key+'_'))
   from shader_gu import image
   new=image(key)
   oldname=old.name
   old.user_remap(new);bpy.data.images.remove(old)
   new.name=oldname
  bpy.context.view_layer.update()
def save_f(name):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(name),compress=True,relative_remap=False)
 print('Saved',name)
if __name__=='__main__':
 options=sys.argv[sys.argv.index('--')+1:]
 if options[0]=='geometry':
  modify(False)
  save_f(TEMP/'test'/'geometry.blend')
  from look_f import go
  if len(options)>1:go(options[1:])
 else:
  modify(True)
  save_f(TEMP/'test'/'surface.blend')
