import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
"""Render each property at default and 0 on a single-file copy. Never modify the saved file."""
from see_g import *
import hashlib
s=stage();s.render.threads_mode='FIXED';s.render.threads=6
out=PIC/'材质调节';out.mkdir(exist_ok=True,parents=True)
source=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert source==readj(D/'05_保存复验.json')['sha256']
drivers=[]
for t in list(bpy.data.node_groups)+[m.node_tree for m in bpy.data.materials if m.node_tree]:
 if not t.animation_data:continue
 for d in t.animation_data.drivers:
  val=d.driver.variables[0].targets[0]
  key=val.data_path[2:-2]
  assert d.driver.type=='AVERAGE' and val.id==s and d.driver.is_valid
  drivers.append((key,t,d))
def apply(k,val):
 s[k]=val;s.update_tag();bpy.context.view_layer.update()
 for key,t,d in drivers:
  if key!=k:continue
  assert d.driver.is_valid and abs(t.path_resolve(d.data_path)-val)<1.e-5
cfg={'原画光色':'blazer','窗下暖影':'direct','瞳底紫光':'iris','瞳面映光':'iris','发内挑染':'lock','皮鞋反光':'pair','鞋口遮光':'pair','褶面明暗':'elbow'}
assert set(cfg)==set(k for k,t,d in drivers)
def decode(p):
 im=bpy.data.images.load(str(p),check_existing=False)
 a=np.empty(len(im.pixels),'f');im.pixels.foreach_get(a)
 a=a.reshape(int(im.size[1]),int(im.size[0]),4)[::-1,:,:3].copy()
 bpy.data.images.remove(im)
 assert np.isfinite(a).all() and np.std(a)>.05
 assert not np.any((a[:,:,0]>.72)&(a[:,:,1]<.035)&(a[:,:,2]>.72))
 return a
records={}
for j,(prop,view) in enumerate(cfg.items(),1):
 old=float(s[prop])
 for o in s.objects:
  if o.type=='MESH':o.hide_render=view=='lock' and o.get('分类')!='hair'
 (w,h),cam=shots[view]
 size=tuple(round(n*860/max(w,h)) for n in (w,h))
 results=[]
 for value,tag in [(old,'默认'),(0.,'关闭')]:
  apply(prop,value)
  f=out/(str(j).zfill(2)+' '+prop+' · '+tag+'.png')
  render(s,f,size,cam,6)
  results.append(decode(f))
 apply(prop,old)
 delta=np.abs(results[0]-results[1])
 count=int((np.max(delta,axis=2)>1.e-5).sum())
 print(prop,old,delta.max(),delta.mean(),count,flush=True)
 assert count>50 and delta.max()>.003
 records[prop]=dict(default=old,drivers=sum(key==prop for key,t,d in drivers),maxRGB=float(delta.max()),mae=float(delta.mean()),changedPixels=count,view=view)
writej(D/'09_场景调节复验.json',dict(sha256=source,drivers=len(drivers),engine=s.render.engine,properties=records))
