import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from see_g import *
import math
def tilt(cam,pose='art'):
 center=(1.7,-85.,1520.7)
 dim=(1089,1140)
 _,(c,d,_,_)=cm(*center,267.)
 camera_aim(cam,c,d,0.,0.,*dim)
 cam.rotation_euler.rotate_axis('Z',math.radians(-8.39))
 return dim
def diagonal(key,n=8):
 s=stage()
 s.cycles.samples=n
 s.render.resolution_x,s.render.resolution_y=tilt(s.camera)
 s.render.filepath=str(TEMP/'render'/(key+'_art.png'))
 bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 tag=sys.argv[-1]
 diagonal(tag)