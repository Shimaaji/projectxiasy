"""Action labels and marks, in native Blender frame numbers."""
import os
from pathlib import Path
KEYS=['hop','leap','side','sit','repeat']
CN=dict(zip(KEYS,['轻跳与双脚落地','前跃与错步落地','侧跳与重心回收','下蹲与起身','连续弹跳接蹲停']))
NFR=dict(hop=106,leap=115,side=110,sit=136,repeat=148)
TAG={k:f'{j+1:02}_{CN[k]}'for j,k in enumerate(KEYS)}
AP='顾安涯_J_动作库_A-Pose.blend'
def title(k,source=False,fixed=False):
 return ('源 J 'if source else 'J ')+TAG[k].replace('_',' · ')
def marks(k):
 return dict(
 hop=[(1,'准备'),(20,'屈膝蓄力'),(27,'双脚蹬离'),(34,'腾空'),(40,'前掌触地'),(47,'屈膝缓冲'),(62,'直立'),(93,'回稳')],
 leap=[(1,'准备'),(23,'蓄力'),(31,'蹬离'),(38,'左膝提起'),(46,'左脚接地'),(49,'右脚接重'),(52,'缓冲最低'),(68,'抬身'),(99,'回稳')],
 side=[(1,'准备'),(20,'向左蓄力'),(28,'蹬离'),(34,'向右腾空'),(40,'右脚触地'),(42,'左脚落下'),(47,'压低'),(64,'重心回正'),(96,'回稳')],
 repeat=[(1,'准备'),(25,'第一跳离地'),(29,'小跳高点'),(33,'前掌落地'),(38,'借力'),(43,'第二跳离地'),(50,'高点'),(57,'双脚落地'),(68,'蹲停'),(89,'再压低'),(112,'起身'),(139,'回稳')],
 sit=[(1,'准备'),(15,'屈髋'),(47,'下蹲最低'),(58,'停留'),(75,'侧移重心'),(83,'再次下压'),(106,'起身'),(126,'回稳')]
 )[k]
def namefile(k):
 if k=='rest':return AP
 if k=='run':return '复查/顾安涯_J_高抬膝跑步.blend'
 return '动作/顾安涯_J_'+TAG[k]+'.blend'
def release():return Path(os.environ.get('GU_RELEASE',Path(__file__).resolve().parent.parent))
def stage():return Path(os.environ.get('GUA_WORK',Path(__file__).resolve().parent.parent))/'scan'
