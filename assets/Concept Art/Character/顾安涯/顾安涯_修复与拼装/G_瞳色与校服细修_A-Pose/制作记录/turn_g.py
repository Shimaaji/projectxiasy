import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from angle_list import *
from render_gu import *
import hashlib
def main():
 s=stage()
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==readj(D/'05_保存复验.json')['sha256']
 s.render.threads_mode='FIXED';s.render.threads=10
 s.render.image_settings.file_format='WEBP';s.render.image_settings.quality=94
 args=sys.argv[sys.argv.index('--')+1:]
 for key,(center,h,e,dim) in VIEWS.items():
  if args and key not in args:continue
  if key=='白袜':
   # Contrast backdrop for checking the white stocking silhouette in isolation.
   next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.132,.159,.189,1.)
  folder=PIC/'转面'/key;folder.mkdir(parents=True,exist_ok=True)
  for o in s.objects:
   if o.type=='MESH':o.hide_render=not show_part(o.name,key)
  for degree in range(0,360,5):
   cam=tuple(x/(1000*K) for x in center),h/(1000*K),degree,e
   render(s,folder/('%03d.webp'%degree),dim,cam,8 if key=='面容' else 7)
if __name__=='__main__':main()