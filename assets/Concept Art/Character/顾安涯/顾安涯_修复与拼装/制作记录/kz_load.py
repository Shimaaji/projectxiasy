import bpy,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
bpy.ops.wm.read_factory_settings(use_empty=True)
data=np.load(TMP/'kz_input.npz')
me=bpy.data.meshes.new('Tripo · hair only');me.from_pydata(data['v'].tolist(),[],data['q'].tolist());me.update()
ob=bpy.data.objects.new('GAY_Tripo_Hair',me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;ob.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(TEMP/'kz_input.blend'))

