"""A stand-alone local player. All timelines, minimum distances and SVG sections use the saved meshes."""
import json,sys,math
from catalog_j import *
from shots_j import *
from reel_j import SEG,REELS
from quality_j import read
T=stage();O=release()
PAGE='顾安涯_J_动作与裙褶对照.html'
focus={'hop':45,'leap':39,'side':49,'sit':78,'repeat':63,'run':7}
marks2={
'hop':[(20,'蓄力'),(27,'蹬离'),(34,'腾空'),(40,'落地'),(45,'展褶'),(51,'发尾回落')],
'leap':[(31,'蹬离'),(39,'提膝展褶'),(46,'左脚落地'),(49,'右脚接重'),(52,'缓冲'),(57,'发尾回落')],
'side':[(28,'蹬离'),(34,'侧移'),(40,'右脚先落'),(42,'左脚接重'),(49,'裙褶展开'),(52,'衣袖避让')],
'sit':[(30,'下压'),(47,'最低点'),(58,'停留'),(78,'褶面展开'),(83,'再次下压'),(106,'起身')],
'repeat':[(25,'小跳'),(33,'落地借力'),(43,'再次蹬离'),(57,'双脚着地'),(63,'落地展褶'),(89,'蹲停')],
'run':[(1,'左脚承重'),(5,'抬膝'),(7,'右膝前送'),(11,'右脚承重'),(16,'左侧展褶'),(19,'腾空')]}
def add_metrics(k,temp=False):
 f=T/('final_run.json'if k=='run'else 'accepted_'+k+'.json')
 if not f.is_file() and temp:f=T/('j2_'+k+'.json')
 r=read(f)
 distance=[[float(t['t']),*[float(p[0])for p in t['pairs']]]for t in r]
 whole=[v[1:]for v in distance if v[0].is_integer()]
 near=[]
 for j in (1,2):
  u=min(distance,key=lambda v:v[j])
  near.append([round(u[0],5),round(u[j],6)])
 motion=None
 if k in KEYS:
  from quality_j import inertia
  motion,ground,air=inertia(k)
 return dict(minimum=near,distances=[[round(w,6)for w in z]for z in whole],motion=motion,feet=ground if motion else None,air=air if motion else None,hits=sum(bool(t['hits'])for t in r),count=len(r))
def source(which,k):
 if which=='full':
  if k=='run':return None
  return [TAG[k]+'.mp4',1,NFR[k],0,1]
 fn,windows=REELS[which]
 if k not in windows:return None
 mult=1 if which=='floor'else 2
 start=0
 for tag,(a,b)in windows.items():
  if k==tag:return [fn+'.mp4',a,b,start,mult]
  start+=(b-a+1)*mult
def metadata(k,q,dev=False):
 modes={}
 for which in ['full','detail','ab','floor','spring']:
  s=source(which,k)
  if not s:continue
  if not(O/'预览'/s[0]).exists():
   if dev:
    if k=='leap'and which=='ab' and (T/'mix/ab_leap.mp4').exists():
     s[0]=(T/'mix/ab_leap.mp4').as_uri();s[3]=0
    elif k=='run':
     s[0]=(T/'mix/ab_run.mp4').as_uri();s[3]=0
    else:continue
   else:raise ValueError(s)
  if not s[0].startswith('file:'):s[0]='预览/'+s[0]
  modes[which]=s
 if not modes and dev:return None
 title=CN.get(k,'高抬膝跑步')
 num=TAG[k][:2]if k!='run'else '02'
 data=add_metrics(k,dev)
 d=q[k]['strip']
 return dict(**data,key=k,num=num,prefix='I'if k=='run'else'J',abbr={'hop':'轻跳','leap':'前跃','side':'侧跳','sit':'下蹲','repeat':'连跳','run':'跑步复查'}[k],title=title,
   length=NFR.get(k,20),modes=modes,marks=marks2[k],phase=SEG.get(k,marks2[k]),focus=focus[k],
   strip=d,file=namefile(k))
def build(dev=False):
 q=read(T/'fold_metrics.json')
 data={k:t for k in [*KEYS,'run'] if (t:=metadata(k,q,dev))}
 tmpl=Path(__file__).with_name('viewer_j.html.in').read_text('utf-8')
 out=O/('draft.html'if dev else PAGE)
 out.write_text(tmpl.replace('@@TABLE@@',json.dumps(data,separators=(',',':'),ensure_ascii=False)),'utf-8')
 print('view',out.name,len(data),'sections',out.stat().st_size)
if __name__=='__main__':build('dev'in sys.argv)