import bpy,os,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'缓存'
import sys
tag=sys.argv[-1] if '--' in sys.argv else 'unwrap'
dat=np.load(D/(tag+'.npz'))
bpy.ops.wm.read_factory_settings(use_empty=True)
v=dat['v'];q=dat['q']
m=bpy.data.meshes.new('Test')
m.from_pydata((v*.01).tolist(),[],q.tolist());m.update()
assert not m.validate()
obj=bpy.data.objects.new('Test',m)
bpy.context.scene.collection.objects.link(obj)
obj.select_set(True);bpy.context.view_layer.objects.active=obj
m.uv_layers.new()
for method in ['ANGLE_BASED','CONFORMAL','MINIMUM_STRETCH']:
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method=method, margin=.00043,fill_holes=True,iterations=34,no_flip=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    arr=np.empty((len(m.loops),2),'f')
    m.uv_layers[0].uv.foreach_get('vector',arr.ravel())
    np.save(D/(tag+'_'+method+'.npy'),arr.reshape(-1,4,2))