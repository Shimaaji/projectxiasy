"""Read the isolated E project and test both ends of the scene slider in a fresh session."""
from pathlib import Path
import bpy,sys,numpy as np,hashlib,json,os
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('GUA_WORK',D.parent))
SRC=ROOT/'对照'
scene=bpy.context.scene
master=bpy.data.node_groups['顾安涯 | 总控 · 局部光向与画面']
control='原画光色'
target=master.nodes[control].outputs[0]
driver=master.animation_data.drivers[0]
assert len(master.animation_data.drivers)==1 and driver.driver.type=='AVERAGE'
assert driver.driver.variables[0].targets[0].id==scene
assert driver.driver.variables[0].targets[0].data_path=='["原画光色"]'
assert scene[control]==1. and target.default_value==1.
plate=scene.camera.data.background_images[0]
assert not scene.camera.data.show_background_images and plate.image.packed_file
imgs=[i for i in bpy.data.images if i.source=='FILE']
assert len(imgs)==14 and all(im.packed_file for im in imgs) and len(bpy.data.libraries)==0
assert not any(Path(bpy.path.abspath(im.filepath)).exists() for im in imgs)
def h(b):return hashlib.sha256(b).hexdigest()
audit=dict(filename=Path(bpy.data.filepath).name,sha256=h(Path(bpy.data.filepath).read_bytes()),packedFiles=len(imgs),externalImagesPresent=False,libraries=0,
        pythonAutoExecution=bpy.context.preferences.filepaths.use_scripts_auto_execute,
        driver=driver.driver.type,valid=bool(driver.driver.is_valid),camera=scene.camera.name,
        engine=scene.render.engine,samples=scene.cycles.samples,referenceVisible=scene.camera.data.show_background_images,variable=control,states={})
def read(p):
 im=bpy.data.images.load(str(p),check_existing=False)
 assert im.size[:]==(1882,3344)
 pix=np.empty(len(im.pixels),'f');im.pixels.foreach_get(pix);bpy.data.images.remove(im)
 assert np.isfinite(pix).all()
 return pix
def draw(v,first=False):
 if not first:
  scene[control]=float(v);scene.update_tag()
 bpy.context.view_layer.update()
 assert abs(scene[control]-target.default_value)<.00001
 f=ROOT/('proof_'+str(v)+'.png')
 scene.render.filepath=str(f)
 bpy.ops.render.render(write_still=True)
 pix=read(f)
 src=SRC if v==1 else SRC/'D版'
 ref=read(src/'细节'/'01 正面.png')
 delta=np.abs(pix-ref)
 audit["states"][str(v)]=dict(value=scene[control],shaderValue=target.default_value,hashRGBA=h(pix.tobytes()),comparedWith=src.name,dimensions=[1882,3344],changedChannels=int((delta>0).sum()),maxDelta=float(delta.max()),meanDelta=float(delta.mean()))
 print('ACTUAL',v,audit["states"][str(v)],flush=True)
draw(1,True);draw(0)
for v in [.25,.5,.75,1.]:
 scene[control]=v;scene.update_tag();bpy.context.view_layer.update()
 assert abs(v-target.default_value)<.00001 and driver.driver.is_valid
audit['intermediateControls']=[.25,.5,.75,1.]
assert audit['states']['0']['hashRGBA']!=audit['states']['1']['hashRGBA']
(D/'14_默认相机复验.json').write_text(json.dumps(audit,indent=1,ensure_ascii=False),encoding='utf8')
assert not any(v['changedChannels'] for v in audit['states'].values())

