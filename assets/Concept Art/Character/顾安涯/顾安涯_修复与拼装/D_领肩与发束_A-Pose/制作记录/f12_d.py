"""Test the saved camera as shipped, without the preview script changing camera or sample count."""
from pathlib import Path
import os,sys,bpy,numpy as np,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
s=bpy.context.scene;camera=s.camera.data
assert camera.type=='ORTHO' and not camera.show_background_images and camera.background_images[0].image.packed_file
assert len(bpy.data.libraries)==0
assert not any(i.source=='FILE' and (not i.packed_file or Path(bpy.path.abspath(i.filepath)).exists()) for i in bpy.data.images)
sample=s.cycles.samples
print(bpy.data.filepath,s.camera.name,sample,s.render.resolution_x,s.render.resolution_y,flush=True)
f=TEMP/'独立默认相机.png';s.render.filepath=str(f)
bpy.ops.render.render(write_still=True)
def decode(file):
 image=bpy.data.images.load(str(file),check_existing=False)
 val=np.empty(len(image.pixels),'f');image.pixels.foreach_get(val);bpy.data.images.remove(image)
 assert np.isfinite(val).all()
 return val
a=decode(f);b=decode(PIC/'细节'/'01 正面.png');delta=np.abs(a-b)
audit=dict(model=Path(bpy.data.filepath).name,sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),camera=s.camera.name,packed=len([i for i in bpy.data.images if i.packed_file]),referenceDisabled=not camera.show_background_images,renderer=s.render.engine,samples=sample,resolution=[s.render.resolution_x,s.render.resolution_y],renderComparison='full-size decoded rgba vs 01 front, no external textures',sha256RGBA=hashlib.sha256(a.tobytes()).hexdigest(),maxDelta=float(delta.max()),channelDifferences=int(np.sum(delta>0)))
print(audit)
writej(D/'14_默认相机复验.json',audit)
assert not audit['channelDifferences']
