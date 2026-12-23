"""Check packed images and actual Cycles pixels on a file isolated from external PNG paths."""
from pathlib import Path
import os,sys,hashlib,bpy,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gu import *
s=stage()
folder=Path(bpy.data.filepath).parent
kind='D'
isolated=folder!=DEST
if isolated:
 assert not (folder/'贴图').exists()
 for i in bpy.data.images:
  if i.source=='FILE':assert i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists(),i.name
result={}
for index,frame in enumerate([((0,-9,971),495,18,2),((0,4,592),1263,0,0)]):
 f=TEMP/(('离线' if isolated else '校验')+kind+str(index)+'.png')
 render(s,f,[(611,641),(542,874)][index],frame,7)
 im=bpy.data.images.load(str(f),check_existing=False)
 values=np.empty(len(im.pixels),'f');im.pixels.foreach_get(values)
 assert np.isfinite(values).all() and np.std(values)>.13
 result[str(index)]=hashlib.sha256(values.tobytes()).hexdigest()
 bpy.data.images.remove(im)
path=TMP/('check_'+kind+'.json')
if not isolated:writej(path,result)
else:
 assert readj(path)==result
 report=dict(file=Path(bpy.data.filepath).name,source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),external_atlases_in_directory=False,compared_pixels='Exact equality of the two decoded renders in this Blender build, at 611x641 and 542x874, 7 samples.',hash=result)
 writej(D/('17_独立载入_'+kind+'.json'),report);print('ISOLATED_MATCH',kind,result)

