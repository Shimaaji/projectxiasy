import bpy,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='顾安涯 · 原始头部高模走向'
scene.unit_settings.system='METRIC'
report=readj(D/'10_高模顺发分区.json')
groups={}
for part in sorted(report['parts'],key=lambda a:a['name']):
 k=part['name'];i=part['index']
 title='00 面部余面' if i==40 else ('01 后发 · 13 束' if k[:2]=='21' else '02 刘海与脸侧 · 9 束' if k[:2]=='22' else '03 耳际与胸前 · 4 束')
 if title not in groups:
  groups[title]=c=bpy.data.collections.new(title)
  scene.collection.children.link(c)
 bag=np.load(TMP/('split_%d.npz'%i));v,f=bag['v'],bag['f']
 m=bpy.data.meshes.new(k)
 m.vertices.add(len(v));m.vertices.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
 m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 m.update(calc_edges=True)
 assert len(m.polygons)==len(f)
 ob=bpy.data.objects.new(k,m);groups[title].objects.link(ob)
 ob.color=tuple((np.array(part['colour'])/255.)**2.2)+(1.,)
 ob['源面编号']=i;ob['原表面三角形']=len(f)
 ob['备注']='原高模的共边连续区。此处为开放边界，仅用于观察走向。'
for s in bpy.data.screens:
 for ar in s.areas:
  if ar.type!='VIEW_3D':continue
  a=ar.spaces.active;a.overlay.show_overlays=False
  a.shading.type='SOLID';a.shading.color_type='OBJECT';a.shading.light='STUDIO'
  a.shading.show_object_outline=False;a.shading.show_specular_highlight=False
  rv=a.region_3d;rv.view_distance=1.22;rv.view_location=(0,.013,1.305)
  rv.view_rotation=Vector((0,1,0)).to_track_quat('-Z','Y');rv.view_perspective='ORTHO';a.clip_start=.0005
bpy.data.texts.new('请先读 · 高模选束').write('按顾安涯头部高模实测沟槽分色。后发、鬓发和刘海已按原三角面拆成独立对象。每束都能按小键盘 / 隔离查看，H 隐藏、Alt H 恢复。原高模为融合表面，耳际、内部和发尾分界为近似追踪，拆分处有开口。编辑请打开主工程中的闭合四边面发束。')
bpy.ops.wm.save_as_mainfile(filepath=str(D/'高模顺发分束_仅参考.blend'),compress=True)

