import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
"""Isolate the jacket fasteners to verify the two corresponding stitched openings on each sleeve."""
import hashlib
from see_g import *
s=stage()
s.render.threads_mode='FIXED';s.render.threads=6
where=PIC/'袖衩与扣眼';where.mkdir(exist_ok=True)
saved=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert saved==readj(D/'05_保存复验.json')['sha256']
items=[o for o in s.objects if o.type=='MESH' and o.name.startswith('09 袖扣 ')]
assert len(items)==4
report={}
for side,k in [('左','lookcuff'),('右','lookcuffR')]:
 dim,cam=shots[k];dim=(1085,1220)
 for enabled in [False,True]:
  for o in items:o.hide_render=not enabled
  bpy.context.view_layer.update()
  file=where/(side+'袖扣眼.png') if not enabled else PIC/'细节'/('39 左袖扣眼.png' if k=='lookcuff' else '42 右袖扣眼.png')
  if not enabled:render(s,file,dim,cam,11)
  im=bpy.data.images.load(str(file),check_existing=False)
  assert list(im.size)==list(dim)
  arr=np.empty(len(im.pixels),'f');im.pixels.foreach_get(arr)
  pix=arr.reshape(dim[1],dim[0],4)[::-1,:,:3].copy()
  bpy.data.images.remove(im)
  if not enabled:src=pix
  else:
   mask=np.max(np.abs(src-pix),axis=2)>.15
   y,x=np.nonzero(mask)
   assert 1000<len(x)<.09*dim[0]*dim[1]
   report[side]=dict(removed=[o.name for o in items if o.name.endswith('.L' if k=='lookcuff' else '.R')],pixels=len(x),bounds=[int(z)for z in [x.min(),y.min(),x.max(),y.max()]])
writej(D/'12_双侧袖口复验.json',dict(sha256=saved,cases=report))
