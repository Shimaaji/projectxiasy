import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gu import *
import hashlib
s=stage();s.render.resolution_x=352;s.render.resolution_y=626;s.cycles.samples=4
s.render.threads_mode='FIXED';s.render.threads=7
folder=TEMP/'cameras';folder.mkdir(exist_ok=True)
def renderCam(cam,path):
 s.camera=cam;s.render.filepath=str(path)
 bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(str(path),check_existing=False)
 data=np.empty(len(im.pixels),'f');im.pixels.foreach_get(data)
 rgb=data.reshape(int(im.size[1]),int(im.size[0]),4)[::-1,:,:3].copy()
 bpy.data.images.remove(im)
 assert np.isfinite(rgb).all() and np.std(rgb)>.032 and not np.any((rgb[:,:,0]>.7)&(rgb[:,:,1]<.03)&(rgb[:,:,2]>.7))
 return dict(name=cam.name,key=cam['取景代号'],sha256=hashlib.sha256(data.tobytes()).hexdigest(),std=float(np.std(rgb)))
cams=sorted([k for k in s.objects if k.type=='CAMERA'],key=lambda k:k.name)
assert len(cams)==28 and all(n.type=='ORTHO' for n in [k.data for k in cams])
check=[]
for j,cam in enumerate(cams,1):
 assert int(cam.name[5:7])==j
 check.append(renderCam(cam,folder/('%02d.png'%j)))
assert len({q['sha256']for q in check})==len(check)
for item in s.objects:
 if item.type=='MESH':item.hide_render=item.get('分类')!='hair'
check.append(renderCam(cams[24],folder/'25_hair.png'))
writej(D/'11_观察相机复验.json',dict(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),cameraCount=28,frameSize=[352,626],samples=4,lastEntry='Camera 25 with hair isolated',renders=check))