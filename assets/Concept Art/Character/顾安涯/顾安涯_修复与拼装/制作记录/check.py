import bpy,sys,pickle
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from paths import *
from scale_gu import *
from collision import *
def check(tags):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 objs=[]
 for tag in tags:
  with open(TMP/(tag+'.pkl'),'rb') as file:data=pickle.load(file)
  for k,a in data.items():
   m=bpy.data.meshes.new(k);m.from_pydata((a['v']*K).tolist(),[],a['q'].tolist());m.update()
   o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o);objs.append(o)
 bpy.context.view_layer.update()
 rpt=pair_report(objs,TMP/'test.npz');writej(TMP/'test.json',rpt)
 count=0
 for i in rpt:
  if i['A']==i['B']:print('SELF',i['A'],i['n'])
  elif count<45:print(i['A'],i['B'],i['n']);count+=1
 print('total',len(objs),len(rpt))
if __name__=='__main__':check(sys.argv[sys.argv.index('--')+1:])

