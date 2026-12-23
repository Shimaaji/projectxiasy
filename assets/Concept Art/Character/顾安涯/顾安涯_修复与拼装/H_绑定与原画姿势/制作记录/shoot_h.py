"""Camera locations in mm, elevation in degrees. Render in an isolated background process."""
import sys,os,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from basis_h import *
from mathutils import Matrix,Vector
s=bpy.context.scene
def frame(f):
 i=math.floor(f);s.frame_set(i,subframe=f-i)
def aim(o,p,h,az=0,el=0,roll=0,D=0,w=960,H=1080):
 r,e,t=np.deg2rad([az,el,roll]);unit=Vector((math.sin(r)*math.cos(e),-math.cos(r)*math.cos(e),math.sin(e)))
 o.location=Vector(p)*.001+unit*(.001*D if D else 4.)
 o.rotation_euler=((-unit).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(t,3,'Z')).to_euler()
 o.data.type='ORTHO';o.data.ortho_scale=h*.001*max(1.,w/H);o.data.clip_start=.003;o.data.clip_end=50
 if D:
  o.data.type='PERSP';o.data.sensor_fit='VERTICAL';o.data.sensor_height=36.;o.data.lens=36.*D/h
def ready(quality=6,persistent=True,gpu=False):
 s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.cycles.samples=quality
 s.render.use_persistent_data=persistent
 s.render.threads_mode='FIXED';s.render.threads=18
 if gpu:enable_gpu()
def enable_gpu():
 prefs=bpy.context.preferences.addons['cycles'].preferences
 try:
  prefs.compute_device_type='OPTIX';prefs.refresh_devices()
  for dev in prefs.devices:dev.use=dev.type=='OPTIX'
  if any(d.use for d in prefs.devices):
   s.cycles.device='GPU'
   print('GPU',[(d.type,d.name)for d in prefs.devices if d.use])
 except Exception as ex:print('devices',ex)
def shoot(file,dim=None,cam=None,scale=1.):
 if dim:
  w,h=dim
  if cam:aim(s.camera,*cam,w=w,H=h)
  s.render.resolution_x=round(w*scale);s.render.resolution_y=round(h*scale)
 s.render.filepath=str(file);file.parent.mkdir(parents=True,exist_ok=True)
 t=time.perf_counter();bpy.ops.render.render(write_still=True)
 print('Rendered',file.name,round(time.perf_counter()-t,2),flush=True)
tests={'face':((980,1056),((0,-3,1509),289)),'smile':((1030,650),((0,-87,1426),53)),'eyes':((1442,742),((0,-75,1486),86)),'slant':((908,987),((0,-9,1509),284,0,0,-9.1)),'left':((972,1024),((0,-48,1485),236,39,3)),'right':((972,1024),((0,-48,1485),236,-39,3)),'neck':((980,990),((0,-22,1425),386)),'profile':((980,924),((0,-48,1471),214,75,2)),'full':((883,1566),((0,0,824),1738))}
def previews(args):
 key,views=args[:2];ready(int(args[2]) if len(args)>2 else 6,gpu='gpu'in args)
 for a in args[3:]:
  if a=='save':
   bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(TMP/(key+'.blend')),compress=True,relative_remap=False)
  elif a=='bald':
   for o in s.objects:
    if o.get('分类')=='hair':o.hide_render=True
  elif '=' in a:
   k,num=a.split('=');s[k]=float(num);s.update_tag()
 frame(1)
 for k in views.split(','):shoot(TMP/f'{key}_{k}.png',*tests[k])
if __name__=='__main__':previews(sys.argv[sys.argv.index('--')+1:])
