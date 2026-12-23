import bpy,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shoot_h import *
tests.update({'ref':((908,1605),((-1,0,824),1736,0,4.6)),'front':((788,1536),((0,0,823),1736)),'side':((760,1500),((0,-4,823),1736,90,0)),'bust':((936,1257),((0,0,1308),765)),'bustL':((892,1100),((0,-15,1310),748,39,2)),'bustR':((892,1100),((0,-15,1310),748,-47,2)),'back':((815,1424),((0,0,825),1744,180,0)),'chin':((963,1100),((0,-50,1390),282,0,0)),'chinL':((900,1070),((0,-71,1376),293,57,2)),'chinR':((900,1070),((0,-71,1376),293,-57,2)),'elbow':((1142,903),((16,-70,1179),361,5,9)),'handL':((1010,797),((50,-95,1285),316,72,8)),'arm':((900,1035),((104,-30,1160),417,114,-8)),'leg':((797,1040),((0,0,437),927)),'feet':((800,800),((0,-20,142),312,0,12)),'rest':((980,1070),((-201,8,798),262,0,1))})
for i,(az,el,D,Z) in enumerate([(0,6.8,7010,830),(5,6.8,7010,830),(-4,6.8,7010,830),(4,5.1,5200,838),(4,4.0,4310,838),(0,7.9,12500,831)]):
 tests['q'+str(i)]=((772,1374),((0,0,Z),1740,az,el,0,D))
def run(args):
 key=args[0]
 if (TMP/(key+'_v.npz')).exists():
  with np.load(TMP/(key+'_v.npz')) as v:
   for name,V in v.items():
    o=bpy.data.objects[name]
    if o.data.shape_keys:
     for kb in o.data.shape_keys.key_blocks:
      kb.data.foreach_set('co',np.ascontiguousarray(V*.001,'f').ravel())
    o.data.vertices.foreach_set('co',np.ascontiguousarray(V*.001,'f').ravel());o.data.update()
 previews(args)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for k in args[0].split('+'):run([k]+args[1:])
