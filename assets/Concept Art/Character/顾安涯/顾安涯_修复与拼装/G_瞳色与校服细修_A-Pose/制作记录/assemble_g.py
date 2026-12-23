import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_g import *
import hair_nodes,iris_nodes,shoe_nodes,wear_g,cord_g,skirt_nodes,jewel_g,smile_nodes,amber_g,pack_cloth_g
def all_parts():
 for step in [hair_nodes,iris_nodes,shoe_nodes,wear_g,cord_g,skirt_nodes,jewel_g,smile_nodes,amber_g,pack_cloth_g]:
  print(step.__name__,flush=True)
  step.build()
if __name__=='__main__':
 all_parts()
 from pose_g import diagonal
 remove_orphans()
 bpy.context.view_layer.update()
 assert len(bpy.data.objects['01 头型与颈部'].material_slots)==2
 assert all(o.get('底色图') for o in scene.objects if o.type=='MESH')
 diagonal(options()[0])
 test_ready()