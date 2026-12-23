from pathlib import Path
import bpy,sys,math,os,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene_gu import *
def render(s,file,dim,cam,samples=3,offset=None,extra=1.):
 w,h=dim;s.render.filepath=str(file)
 s.render.resolution_x=w;s.render.resolution_y=h
 centre,span,az,el=cam
 camera_aim(s.camera,centre,span*extra,az,el,w,h)
 if offset:s.camera.location+=Vector(offset)*K
 s.cycles.samples=samples
 t=time.perf_counter()
 bpy.ops.render.render(write_still=True)
 print('Rendered',file.name,round(time.perf_counter()-t,2),flush=True)
def stage():
 s=bpy.context.scene
 s.render.use_persistent_data=True;s.render.resolution_percentage=100
 s.render.image_settings.color_mode='RGB'
 return s
if __name__=='__main__':
 s=stage()
 args=sys.argv[sys.argv.index('--')+1:]
 for arg in args:
  key,w,h,samples=arg.split(',')
  render(s,TEMP/(key+'.png'),(int(w),int(h)),PORT[key][1:],int(samples))

