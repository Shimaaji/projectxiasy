import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from see_g import *
from pose_g import tilt
from proof_list import *
from proof_f import multiview
import hashlib
shots.update(
 right=cm(0,69,824,1754,-90,0,1390,2448),
 left=cm(0,69,824,1754,90,0,1390,2448),
 inner=cm(0,140,1032,505,27,4,1164,1280),
 upper=cm(0,-15,1330,695,-15,2,990,1360),
 uniform=cm(0,0,1034,785,0,0,1730,1560),
 uniformB=cm(0,0,1034,785,180,0,1730,1560),
 barelap=cm(0,-65,1147,508,0,0,1180,1412),
 loose=cm(116,-28,122,295,46,16,1268,1050),
 hairall=cm(0,92,1238,912,0,0,1220,1896),
 hairback=cm(0,92,1238,912,180,0,1220,1896),
 handR=cm(-366,-3,864,217,-12,-3,892,1100))
def hide(o,m):
 k=o.name[:2]
 if m in ('hair','hairOff'):return o['分类']!='hair'
 if m=='coat':return k not in ('05','06','07','08','09','10')
 if m=='noshoes':return k in ('11','12','13')
 if m=='hideR':return k not in ('02','11','12','13','14') or o.name.endswith('.R')
 if m=='sockL':return k not in ('02','14') or o.name.endswith('.R')
 if m=='sockOnly':return not (k=='14' and o.name.endswith('.L'))
 if m=='shoeL':return not (k in ('11','12','13') and o.name.endswith('.L'))
 return False
def proof(s,isG,index=None):
 dest=PIC/('细节' if isG else '上版')
 dest.mkdir(exist_ok=True,parents=True)
 settings={k:float(s[k]) for k in ['窗下暖影','发内挑染']} if isG else {}
 # Both versions store both feet in one continuous lower body. Keep the visible left leg
 # for the isolated left shoe views. Transient modifier only, never save this scene.
 body=next(o for o in s.objects if o.type=='MESH' and o.name.startswith('02 '))
 group=body.vertex_groups.new(name='临时取景 · 左腿')
 group.add([v.index for v in body.data.vertices if v.co.x>0],1.,'REPLACE')
 mask=body.modifiers.new('只显示左腿','MASK')
 mask.vertex_group=group.name
 mask.show_render=False
 mask.show_viewport=False
 for i,(tag,caption,mode,ratio) in enumerate(VIEWS_G,1):
  if index and i not in index:continue
  if not isG and i not in PAIRS:continue
  mask.show_render=mode in ('sockL','hideR')
  mask.show_viewport=mask.show_render
  for o in s.objects:
   if o.type=='MESH':o.hide_render=hide(o,mode)
  if isG:
   for k,val in settings.items():s[k]=val
   if mode=='noWarm':s['窗下暖影']=0.
   if mode=='hairOff':s['发内挑染']=0.
   s.update_tag()
  bpy.context.view_layer.update()
  target=dest/(stem(i)+'.png')
  if tag=='art':
   s.cycles.samples=14
   s.render.resolution_x,s.render.resolution_y=tilt(s.camera)
   s.render.filepath=str(target);bpy.ops.render.render(write_still=True)
   continue
  dim,pose=shots[tag]
  render(s,target,tuple(round(d*ratio) for d in dim),pose,(16 if i in (1,5,6,9,11,19,27,47) else 11) if isG else 8)
 body.modifiers.remove(mask)
 body.vertex_groups.remove(group)
 for o in s.objects:
  if o.type=='MESH':o.hide_render=False
 for k,val in settings.items():s[k]=val
 s.update_tag();bpy.context.view_layer.update()
def main():
 s=stage();s.render.threads_mode='FIXED';s.render.threads=6
 s.render.image_settings.file_format='PNG'
 isG=s['工作版本'].startswith('G')
 tag='G' if isG else 'F'
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==readj(TMP/('read'+tag+'.json'))['sha256']
 args=sys.argv[sys.argv.index('--')+1:]
 which={int(k) for k in args if k.isdigit()}
 if not 'lineonly' in args:proof(s,isG,which)
 if isG and (not args or 'lineonly' in args):
  multiview(s,PIC/'顾安涯_三视图.png',[0,90,180],3550,2220,1263,646,592,13,correction=[(0,0,0),(0,55,0),(0,0,0)])
if __name__=='__main__':main()