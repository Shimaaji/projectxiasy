# Reopen the shipped project after relocation, with auto-execution disabled.
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from qcheck import get,C
from mathutils import Vector
kind,run=sys.argv[-2:]
assert kind in ['main','alt']
sc=bpy.context.scene
qc=json.loads((C/f'verify_{kind}.json').read_text('utf8'))
checks=json.loads((C/f'audit_{kind}.json').read_text('utf8'))
pack=checks['packed']
print('portable',sc.name,bpy.data.filepath,flush=True)
meshes=[o for o in sc.objects if o.type=='MESH']
assert len(meshes)==qc['objects'] and len(bpy.data.scenes)==2
assert sum(len(o.data.polygons) for o in meshes)==qc['quads']
assert all(len(f.vertices)==4 for o in meshes for f in o.data.polygons)
assert all(m.data.uv_layers.active.name=='UVMap' for m in meshes)
assert not bpy.data.libraries and not bpy.data.armatures
imgs={};have=0
for imgname,kw in pack.items():
    im=bpy.data.images[imgname]
    digest=hashlib.sha256(im.packed_file.data).hexdigest()
    assert digest==kw['sha256'] and list(im.size)==kw['dimensions']
    exists=Path(bpy.path.abspath(im.filepath)).is_file()
    have+=int(exists)
    imgs[imgname]=dict(size=list(im.size),packed_equal=True,external_present=exists,sha256=digest)
assert have==(7 if run=='unzip' else 0)
assert len(imgs)==7
g=bpy.context.evaluated_depsgraph_get()
controllers=0
for o in meshes:
    if not o.modifiers:continue
    c=bpy.data.objects[o['引导线']]
    c.hide_set(False)
    v=get(o.data.vertices,'co',3,'f')
    k=c.data.splines[0].points
    item=k[len(k)//2];p=item.co.copy()
    item.co.x+=.002
    c.data.update_tag();bpy.context.view_layer.update()
    t=get(o.evaluated_get(g).data.vertices,'co',3,'f')
    assert (t-v)[:,0].max()>.0019
    item.co=p;c.data.update_tag();bpy.context.view_layer.update()
    assert np.array_equal(v,get(o.evaluated_get(g).data.vertices,'co',3,'f'))
    controllers+=1
    c.hide_set(True)
assert controllers==qc['controllers']
scenes=[]
for s in bpy.data.scenes:
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    s.render.resolution_percentage=40
    s.eevee.taa_render_samples=12
    s.render.image_settings.file_format='PNG'
    s.render.filepath=str(C/f'portable_{run}_{kind}_{s.name[:2]}.png')
    bpy.ops.render.render(write_still=True)
    scenes.append(dict(scene=s.name,engine=s.render.engine,camera=s.camera.name,ok=Path(s.render.filepath).is_file()))
assert all(s['ok'] for s in scenes)
assert all(a.type in ['CAMERA','MESH','CURVE','EMPTY'] for a in sc.objects)
data=dict(blend=Path(bpy.data.filepath).name,hash=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),scenes=scenes,meshes=len(meshes),textures=imgs,controllers=controllers,scripts='disabled',external_files=have)
(C/f'portable_{run}_{kind}.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
print('PASS portable',run,kind,controllers,have,flush=True)