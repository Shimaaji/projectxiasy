import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []

"""Load the original bytes in an empty directory without external map files."""
assert not (Path(bpy.data.filepath).parent/'贴图').exists()
packed={}
for im in bpy.data.images:
    if not im.packed_file:continue
    assert im.size[0]>0 and im.size[1]>0
    packed[im.name]=hashlib.sha256(im.packed_file.data).hexdigest()
    assert not Path(bpy.path.abspath(im.filepath)).exists(),im.filepath
assert len(packed)==9
path=Path(bpy.data.filepath)
kind={ANIM.name:'motion',MASTER.name:'master',STAND.name:'stand'}[path.name]
ref=js(A/('工程核对_'+kind+'.json'))
assert packed==ref['maps'] and sha(path)==ref['sha256']
name,frame={'master':('master0',1),'motion':('motion1',541),'stand':('stand1',1)}[kind]
scene=bpy.data.scenes[int(name[-1])];bpy.context.window.scene=scene;scene.frame_set(frame)
scene.render.filepath=str(D/('portable_'+name+'.png'))
bpy.ops.render.render(write_still=True,scene=scene.name)
savejson(D/('portable_'+name+'.json'),dict(filename=path.name,sha256=sha(path),scene=scene.name,frame=frame,maps=len(packed),external_maps_available=False))
print(kind,'portable ok',len(packed),'maps',frame,flush=True)