import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []

"""Native F12-equivalent using saved lens, lighting, scenes, outline and render settings."""
edition=args[0];res=[]
for j,s in enumerate(bpy.data.scenes):
    if j not in [0,1]:continue
    if edition=='master' and j==1:continue
    if edition=='stand'and j==0:continue
    bpy.context.window.scene=s
    s.frame_set(1 if edition!='motion'else[325,541][j])
    item=dict(scene=s.name,camera=s.camera.name if s.camera else None,frame=s.frame_current,size=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],engine=s.render.engine,file_format=s.render.image_settings.file_format,enabled_compositor=s.render.use_compositing)
    print('check',item,flush=True)
    s.render.filepath=str(D/('native_'+edition+str(j)+'.png'))
    bpy.ops.render.render(write_still=True,scene=s.name)
    res.append(item)
savejson(D/('native_'+edition+'.json'),res)
