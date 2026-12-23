from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gu import *
s=stage();tag=Path(bpy.data.filepath).stem
for az in [0,43,77,120,154]:
 render(s,TEMP/(tag+str(az)+'.png'),(435,552),((266,4,605),142,az,0),7)
render(s,TEMP/(tag+'side.png'),(450,737),((0,23,592),1263,90,0),6)
