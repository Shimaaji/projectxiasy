import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from shader_gu import *
bpy.ops.wm.read_factory_settings(use_empty=True)
for k,atlas in [('face','A'),('hair','C'),('coat','D'),('legs','F'),('iris','B'),('smile','B'),('brass','H'),('loafer','G')]:
 print(k,get_mat(k,atlas).name)

