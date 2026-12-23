import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
from take import *
sc=bpy.context.scene
rig=bpy.data.objects['LXG_Rig']
def setup(s,dev=True):
    s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=12
    s.render.use_persistent_data=True;s.render.resolution_percentage=100
    s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
    s.render.image_settings.file_format='PNG';s.render.image_settings.compression=22
    s.render.use_motion_blur=False;s.render.use_compositing=False
    cam=s.camera
    print('camera',cam.name,cam.location[:],cam.rotation_euler[:],cam.data.ortho_scale,s.view_settings.view_transform,s.render.resolution_x,s.render.resolution_y,flush=True)
def frame(s,key,t):
    if key=='rest':return
    if key!='show':select(rig,bpy.data.actions[CLIPS[key]])
    f=t+1
    s.frame_set(int(f),subframe=f%1)
def camera(s,az=0,el=2,ctr=(0.,0.,.82),scale=1.816,size=(742,1216)):
    s.render.resolution_x,s.render.resolution_y=size
    cam=s.camera;R=view(az,el)
    cam.matrix_world=Matrix.Translation(Vector(ctr)+Vector(R[2])*4.)@Matrix(R.T).to_4x4()
    cam.data.type='ORTHO';cam.data.ortho_scale=scale
    cam.data.shift_x=0.;cam.data.shift_y=0.
    return cam
def snap(s,path):
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True,scene=s.name)
if __name__=='__main__':
    setup(sc)
    for item in args:
        a=item.split(':');k=a[0];t=float(a[1]);az=float(a[2]);frame(sc,k,t)
        mode=a[3]if len(a)>3 else'full'
        cfg={'full':(1.805,(0.,0.,.83),(660,1120),1.5),'face':(.64,(.028,0.,1.41),(836,850),4.),'chest':(.782,(0.,-.08,1.041),(940,880),4.),'lap':(1.08,(0.,.095,.737),(868,900),5.)}
        scale,ctr,size,el=cfg[mode]
        camera(sc,az,el,ctr,scale,size)
        snap(sc,C/('r_'+'_'.join(a)+'.png'))