"""Expression controls and the two-dimensional iris window. Project the atlas through the lid motion."""
import sys,bpy,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_h import *
from node_h import mesh_attr
BLINK='轻眨眼'
def follow_eye(t,uv,factor):
 src=next(x for x in t.nodes if x.type=='UVMAP' and x.uv_map==uv)
 links=[l.to_socket for l in src.outputs[0].links]
 def new(typ,label,x,y,**setters):
  a=t.nodes.new('ShaderNode'+typ);a.name=label;a.label=label;a.location=src.location+Vector((x,y));a.hide=True
  for k,v in setters.items():setattr(a,k,v)
  return a
 v=new('Value','开合',-531,-242);driver(v.outputs[0],'default_value','a',{'a':prop_var(s,BLINK)})
 h=new('Attribute','眼皮覆盖高度',-531,-323,attribute_name='开合高度')
 w=new('Math','有效高度',-292,-252,operation='MULTIPLY')
 t.links.new(v.outputs[0],w.inputs[0]);t.links.new(h.outputs['Fac'],w.inputs[1])
 d=new('VectorMath','换算采样位置',-49,-228,operation='SCALE')
 d.inputs[0].default_value=(0.,factor,0.);t.links.new(w.outputs[0],d.inputs[3])
 u=new('VectorMath','保持虹膜高度',196,-151,operation='ADD')
 t.links.new(src.outputs[0],u.inputs[0]);t.links.new(d.outputs[0],u.inputs[1])
 for target in links:t.links.new(u.outputs[0],target)
def install():
 set_prop(s,BLINK,0.,'整个睑缘在脸上开闭。虹膜绘色和映光使用同一个视窗。')
 q=dict(np.load(TMP/'lid.npz'))
 for k,v in q.items():
  a=ob[k]
  if '虹膜' in k:
   height=np.zeros_like(v,dtype='f');a.data.vertices.foreach_get('co',height.ravel())
   mesh_attr(a.data,'开合高度','FLOAT',v[:,2]-height[:,2]*1000.)
  if not a.data.shape_keys:a.shape_key_add(name='睁眼 · 原形',from_mix=False)
  d=a.shape_key_add(name='眨眼 · 睑缘',from_mix=False)
  d.data.foreach_set('co',np.ascontiguousarray(v*.001,'f').ravel())
  driver(d,'value','a',{'a':prop_var(s,BLINK)})
  a.data.update()
 follow_eye(ob['16 虹膜.L'].active_material.node_tree,'UV0',.02081521)
 follow_eye(bpy.data.node_groups['顾安涯 | 烟紫虹膜与瞳面映光'],'draw',.03615924)
 bpy.context.view_layer.update()
if __name__=='__main__':
 install();save(TMP/'lids.blend')
 if '--' in sys.argv:
  ready(5,gpu=True)
  for x in [0.,.3,.6,.84,1.]:
   s[BLINK]=x;s.update_tag();frame(1)
   for k in ['eyes']+(['face','left'] if x in (1.,.6) else []):shoot(TMP/('blink%02d_'%round(x*100)+k+'.png'),*tests[k])
