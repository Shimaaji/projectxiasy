"""Repair the three uniform materials in an open Gu Anya H/I/J library.
Usage: blender -b --factory-startup --disable-autoexec --python-exit-code 5 INPUT.blend -P uniform_k.py -- OUTPUT.blend
Choose an unused absolute output filename. Inputs, animation and geometry data are left in place.
"""
import bpy,sys,os,json
from pathlib import Path
import numpy as np
D=bpy.data
def retrieve():
 ms=[next(m for m in D.materials if m.name.startswith(tag+' · ')) for tag in ['06','07','08']]
 sub=[next(n for n in m.node_tree.nodes if n.type=='GROUP') for m in ms]
 assert len({n.node_tree for n in sub})==1
 return ms,sub,sub[0].node_tree
def inp(g,key):
 assert key not in g.interface.items_tree
 q=g.interface.new_socket(name=key,in_out='INPUT',socket_type='NodeSocketFloat'if key in ('裙料','领口')else 'NodeSocketVector')
 q.hide_value=True
 return q
def entry(g,key,xy):
 n=g.nodes.new('NodeGroupInput')
 n.location=xy;n.label=key;n.width=166
 for o in n.outputs:
  if o.name!=key:o.hide=True
 return n.outputs[key]
def transfer(g,k):
 attrib=[n for n in g.nodes if n.type=='ATTRIBUTE'and n.attribute_name==k]
 children=[n for n in g.nodes if n.type=='GROUP'and any(q.type=='ATTRIBUTE'and q.attribute_name==k for q in n.node_tree.nodes)]
 if not children and not attrib:return False
 inp(g,k)
 for n in attrib:
  q=entry(g,k,n.location[:])
  for port in n.outputs:
   if port.is_linked:
    for l in list(port.links):
     assert l.from_socket.type==q.type
     g.links.new(q,l.to_socket)
  g.nodes.remove(n)
 for i,n in enumerate(children):
  assert n.node_tree.users==1
  assert transfer(n.node_tree,k)
  q=entry(g,k,(n.location.x-215,n.location.y-360-105*list(n.inputs).index(n.inputs[k])))
  g.links.new(q,n.inputs[k])
 return True
def remap():
 ms,sub,base=retrieve()
 objs=[next(o for o in bpy.context.scene.objects if o.type=='MESH' and m.name in o.data.materials)for m in ms]
 assert base.users==3 and base.name=='顾安涯 | 校服'
 assert [o.name for o in objs]==['05 西装与衬衫领','06 百褶裙 · 18 道','10 左胸袋']
 assert all(sum(1 for o in bpy.context.scene.objects if o.type=='MESH' and m.name in o.data.materials)==1 for m in ms)
 print([o.name for o in objs])
 dg=bpy.context.evaluated_depsgraph_get()
 keys=['裙料','裙褶内外','衣袖转角','袖面标架 X','袖面标架 Y','袖面标架 Z','制服褶面','缝制服装']
 for k in keys:
  if not transfer(base,k):raise ValueError(k)
  for i,(o,b,m) in enumerate(zip(objs,sub,ms)):
   attr=o.evaluated_get(dg).data.attributes.get(k)
   if k!='裙料' and bool(attr)!=(i==(1 if k=='裙褶内外'else 0)):raise ValueError((o.name,k))
   if k=='裙料':
    values=np.empty(len(attr.data),'f');attr.data.foreach_get('value',values)
    assert (values==float(i==1)).all()
    b.inputs[k].default_value=float(i==1)
   elif attr is None:
    b.inputs[k].default_value=(0,0,0)
   else:
    g=m.node_tree
    a=g.nodes.new('ShaderNodeAttribute')
    a.attribute_name=k;a.label=k;a.hide=True;a.width=173
    a.location=(-267,-495-58*keys.index(k) if i==0 else -170)
    g.links.new(a.outputs[1],b.inputs[k])
   if not b.inputs[k].is_linked:b.inputs[k].hide=True
 bpy.context.view_layer.update()
def save(path):
 path.parent.mkdir(parents=True,exist_ok=True)
 assert not path.exists()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,check_existing=False)
if __name__=='__main__':
 if not bpy.app.background:raise RuntimeError('请在 Blender 后台进程中打开原工程并指定新文件。')
 path=Path(sys.argv[sys.argv.index('--')+1])
 if not path.is_absolute()or path.suffix.lower()!='.blend'or path.exists():raise ValueError('请选择未占用的绝对 .blend 文件路径')
 remap()
 save(path)
