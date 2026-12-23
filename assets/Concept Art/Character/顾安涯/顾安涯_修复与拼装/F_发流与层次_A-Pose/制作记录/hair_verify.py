import bpy
from pathlib import Path
import os,sys,numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
from scale_gu import *
from collision import *
sys.path.insert(0,os.environ['HAIRMESH_SRC'])
from hairmesh.core import hairmesh_io, conversion,scene,rows,convert
from hairmesh.blender import scene_build,props,ops_outliner,import_project
from hairmesh.blender.coords import auto_scale
bpy.ops.wm.read_factory_settings(use_empty=True)
p=DEST/'顾安涯_F_发束引导.hairmesh'
proj=hairmesh_io.read_project(str(p))
conversion.restoreConv(proj)
scale=auto_scale(proj.S.headH)
props.register()
ops_outliner.register()
bpy.utils.register_class(import_project.HAIRMESH_OT_import_project)
result=bpy.ops.hairmesh.import_project(filepath=str(p),import_head=True,curve_objects=True)
assert 'FINISHED' in result
root=bpy.context.view_layer.objects.active
stats=dict(groups=sum(1 for c in bpy.data.collections if 'hairmesh_id' in c),curves=sum(1 for o in bpy.data.objects if o.type=='CURVE'),head=root.get('hairmesh_head') in bpy.data.objects,operator=list(result))
bpy.context.view_layer.update()
print('HairMesh native build',stats,'scale',scale,flush=True)
scene.settle(proj);table=rows.buildRowTables(proj)
hair=convert.convert_groups(proj,table.T)
obs=[];metrics=[]
def put(name,v,f):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 assert not me.validate(verbose=False)
 obs.append(o)
for a in hair:
 v=[(p.x*scale,-p.z*scale,p.y*scale) for p in a.data.pos]
 types=[len(f) for f in a.data.faces]
 metrics.append(dict(name=a.name,faces=len(types),quads=types.count(4),vertices=len(v)))
 put(a.name,v,a.data.faces)
prefix='readF' if (TMP/'readF.json').is_file() else 'readE'
model=readj(TMP/(prefix+'.json'))['objects']
with np.load(TMP/(prefix+'.npz')) as fd:
 for name,a in model.items():
  if a['mat']!='hair' or not a['cols']:put(name,fd['v'+a['id']].tolist(),fd['q'+a['id']].tolist())
bpy.context.view_layer.update()
rpt=pair_report(obs)
obj=dict(blender=bpy.app.version_string,hairmesh='1.2.0',commit='f7187ded5911e88e58cceef23958bd1a70fa4d74',file=p.name,import_stats=stats,automatic_scale=scale,curves=len(list(proj.curves())),anchors=len(proj.anchors),walls=sum(i.type=='surface' for i in proj.items.values()),rebuilt=len(metrics),quads=sum(i['quads'] for i in metrics),nonquads=sum(i['faces']-i['quads'] for i in metrics),assembly_test_including_inner_layer_and_body=len(obs))
print(obj,flush=True)
obj['intersections']=rpt;obj['detail']=metrics
writej(D/'04_HairMesh重建验证.json',obj)
print('contacts',len(rpt),[(a['A'],a['B'],a['n']) for a in rpt[:10]],flush=True)
import hashlib
obj['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
obj['origin']=readj(TMP/'readF.json')['sha256']
obj['categories']={item.name:len(item.children) for item in proj.items.values() if item.type=='group' and item.name.startswith('顾安涯 · ')}
assert obj['categories']['顾安涯 · 前脸刘海']==18 and obj['categories']['顾安涯 · 中分长束']==2
assert not rpt and obj['nonquads']==0 and obj['rebuilt']==51 and obj['assembly_test_including_inner_layer_and_body']==101
writej(D/'04_HairMesh重建验证.json',obj)
print(obj['categories'])
