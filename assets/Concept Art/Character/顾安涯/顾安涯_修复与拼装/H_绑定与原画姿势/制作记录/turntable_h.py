"""Inspect every ten degrees of the final posed mesh using two moveable orthographic cameras."""
import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lens_h import *
from bpy_extras.object_utils import world_to_camera_view
from assay_h import data_names
def run():
 assert scene_entry()=='P'
 cam=prepare_camera();ready(10,persistent=True,gpu=True);s.cycles.use_denoising=False
 s.render.dither_intensity=.42;s.cycles.use_adaptive_sampling=False;frame(1)
 for prefix,dim,pt,h in [('全身',(900,1600),(0.,-6.,825.),1754.),('近景',(1024,1280),(0.,-6.,1403.),551.)]:
  for angle in range(0,360,10):
   target=ART/'转面'/prefix/f'{angle:03d}.png'
   if target.is_file() and 'use'in sys.argv:continue
   shoot(target,dim,(pt,h,angle,0.))
if __name__=='__main__':run()
