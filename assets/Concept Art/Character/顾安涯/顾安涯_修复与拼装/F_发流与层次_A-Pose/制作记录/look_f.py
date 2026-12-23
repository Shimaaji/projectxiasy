"""Controlled renders from the saved master, no changes to the saved camera."""
import bpy,numpy as np,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gu import camera_aim,stage,render,PORT,K,TEMP
from mathutils import Vector
def framing(az,t,span,dim,depth=23.,el=0.,x=0):
 return dim,((x/1.338,depth/1.338,(1629.35-t)/1.338),span/1.338,az,el)
shots={
 'ridge':framing(0,89.,191.,(1370,715),-66.),
 'ridgeL':framing(39,93.,214.,(1270,785),-51.,9),
 'profile':framing(90,181.,341.,(1000,1030),-14.),
 'profileR':framing(-90,181.,341.,(1000,1030),-14.),
 'framer':framing(0,262.,475.,(870,1483),-59.),
 'front':framing(0,266.,506.,(860,1240),0),
 'crown':framing(0,174.,312.,(940,1000),0),
 'angle':framing(37,197.,369.,(948,1040),0,3),
 'other':framing(-53,190.,342.,(834,890),0,-2),
 'fronttop':framing(0,124.,352.,(960,940),0,47),
 'rear':framing(180,445.,850.,(776,1320),0),
 'left':framing(90,439.,852.,(730,1320),58.),
 'right':framing(-90,439.,852.,(730,1320),58.),
 'three':framing(137,441.,854.,(843,1320),77.),
 'threeR':framing(-124,441.,854.,(843,1320),77.),
 'tips':framing(173,702.,325.,(1250,878),158.),
 'part':framing(106,328.,397.,(889,1000),60.),
 'bust':framing(13,301.,567.,(935,1210),0),
 'fore':framing(-23,364.,299.,(1110,1030),-28.),
 'head':framing(-12,170.,305.,(950,996),0,7),
 'full':((1882,3344),PORT['front'][1:]),
 'back':((1338,2275),PORT['back'][1:]),
 'hero':((1398,2336),PORT['hero'][1:])
}
def observe(label,angles,quality=4,scale=.77,comp=True):
 s=stage()
 if not comp:
  s.render.use_compositing=False
  for effect in s.compositor_effects:effect.enable_for_render=False
 s.render.threads_mode='FIXED';s.render.threads=11
 for key in angles:
  (w,h),cam=shots[key]
  dest=TEMP/'render'/f'{label}_{key}.png';dest.parent.mkdir(parents=True,exist_ok=True)
  render(s,dest,(round(w*scale),round(h*scale)),cam,quality)
def go(args):
 label,n,r,views=args[:4]
 if 'ee' in args:
  s=bpy.context.scene;s.render.engine='BLENDER_EEVEE'
  if hasattr(s,'eevee'):s.eevee.taa_render_samples=int(n)
 if 'only' in args:
  for ob in bpy.context.scene.objects:
   if ob.type=='MESH' and ob['分类']!='hair':ob.hide_render=True
 observe(label,views.split(','),int(n),float(r),'raw' not in args)
if __name__=='__main__':go(sys.argv[sys.argv.index('--')+1:])