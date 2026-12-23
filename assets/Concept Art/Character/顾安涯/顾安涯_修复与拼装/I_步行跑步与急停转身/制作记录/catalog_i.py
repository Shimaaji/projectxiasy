"""Library order and original contact frame labels. 30 fps."""
from pathlib import Path
import os
KEYS=['walk','run','stop','cut','link']
CN=dict(zip(KEYS,['从容步行','轻快跑步','急停回身','侧切续跑','步行起跑与急停']))
TAG={k:f'{i+1:02}_{CN[k]}' for i,k in enumerate(KEYS)}
def title(k,source=False,fixed=False):
 tag=TAG[k].replace('_',' · ')
 return ('源 I ' if source else 'I ')+tag+(' · 原地'if fixed else '')
NFR={'walk':33,'run':21,'stop':118,'cut':97,'link':207}
CAMERA={'walk':34,'run':64,'stop':-101,'cut':125,'link':-87}
def marks(k):
 stop=[(41,'左脚制动'),(45,'压低'),(50,'右跟换向'),(57,'转体'),(61,'左脚接重'),(72,'收步'),(92,'回眸'),(112,'回落')]
 return {
  'walk':[(1,'左脚落跟'),(9,'右脚通过'),(17,'右脚落跟'),(25,'左脚通过'),(33,'闭环')],
  'run':[(1,'左脚承重'),(6,'右膝前送'),(9,'腾空'),(11,'右脚承重'),(16,'左膝前送'),(19,'腾空'),(21,'闭环')],
  'stop':[(1,'跑入'),(21,'第二步幅')]+stop,
  'cut':[(1,'跑入'),(41,'右脚制动'),(45,'倾身左转'),(49,'左脚接重'),(53,'右膝送出'),(57,'提速'),(67,'续跑'),(97,'左脚落地')],
  'link':[(1,'步行'),(27,'轻眨眼'),(65,'起跑'),(79,'右脚着地'),(90,'进入跑步')]+[(i+89,tag)for i,tag in stop]
 }[k]
AP='顾安涯_I_动作库_A-Pose.blend'
def namefile(k):return AP if k=='rest'else '动作/顾安涯_I_'+TAG[k]+'.blend'
def release():return Path(os.environ.get('GU_RELEASE',Path(__file__).resolve().parent.parent))
def stage():return Path(os.environ.get('GUA_WORK',Path(__file__).resolve().parent.parent))/'scan'
