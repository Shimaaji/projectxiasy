"""Consolidated numerical evidence from the saved files, baked / live / no extra spring. Millimetres."""
from catalog_j import *
import numpy as np,sys,os,gzip,shutil,csv,json,hashlib
from pathlib import Path
T=stage();W=release()/'制作记录';QA=W/'核验'
AIR=dict(hop=[[(27,40)],[(27,40)]],leap=[[(31,46)],[(31,48.5)]],side=[[(28,42)],[(28,40)]],sit=[[],[]],repeat=[[(25,33),(43,57)],[(25,33),(43,57)]])
def read(path):return json.loads(path.read_text('utf-8'))
def write(path,obj,pretty=True):path.write_text(json.dumps(obj,ensure_ascii=False,indent=1 if pretty else None,allow_nan=False),'utf-8')
def load(prefix,k):
 return read(T/(prefix+'_'+k+'.json')),dict(np.load(T/(prefix+'_'+k+'_motion.npz')))
def size(x):return np.linalg.norm(x,axis=-1)
def num(x):return round(float(x),6)
def inertia(k):
 import numpy as np
 with np.load(T/('accepted_'+k+'_motion.npz')) as a,np.load(T/('stable_'+k+'_motion.npz')) as b:
  pick=a['f']==np.round(a['f'])
  assert np.array_equal(b['f'],a['f'][pick])
  x=a['a'][pick].astype(float);y=b['a'].astype(float)
  assert np.max(abs(x[:,21:]-y[:,21:]))==0
  d=np.linalg.norm(x-y,axis=-1)
  motion=np.stack([d[:,:3].max(axis=1),d[:,3:21].max(axis=1)],axis=1).round(5).tolist()
  ground=a['floor'][pick,:,0].round(5).tolist()
  air=[[a[0],min(a[1],b[1])]for a,b in zip(*AIR[k])]
 return motion,ground,air
def floor_report(m,k):
 ts=m['f'];obj=m['floor'];out=[]
 for j,flight in enumerate(AIR[k]):
  ground=np.ones(len(ts),bool)
  for a,b in flight:ground&=~((ts>a)&(ts<b))
  slips=obj[1:,j,1][ground[1:]&ground[:-1]]
  err=obj[ground,j,0]
  out.append(dict(support_count=int(ground.sum()),max_vertical_mm=num(abs(err).max()),min_mm=num(obj[:,j,0].min()),
      slip_max_step_mm=num(max(slips)),slip_sum_mm=num(sum(slips)),high_mm=num(obj[:,j,0].max())))
 return out
def when(k):return {'hop':40.,'leap':46.,'side':40.,'sit':47.,'repeat':57.}[k]
def assess(prefix,k,details=True):
 events,m=load(prefix,k)
 assert len(events)==len(m['f'])
 assert np.array_equal(np.array([s['t'] for s in events]),m['f'])
 collisions=[(t['t'],t['hits'])for t in events if t['hits']]
 data=dict(samples=len(events),hits=len(collisions),minimum=[])
 pairs=np.array([x['pairs']for x in events])
 for j,tag in enumerate(('hair_arms','skirt_legs')):
  i=int(pairs[:,j,0].argmin());p=pairs[i,j]
  data['minimum'].append(dict(group=tag,mm=num(p[0]),frame=float(events[i]['t']),objects=[int(p[1]),int(p[2])],point_mm=p[3:].round(3).tolist()))
 if 'margins'in events[0]:
  M=np.array([x['margins']for x in events],float)
  extras=[(67,69),(5,6),(5,111),(5,112),(6,111),(6,112)]
  data['secondary']=[dict(pair=[a,b],mm=num(M[:,i].min()),frame=float(m['f'][M[:,i].argmin()]))for i,(a,b)in enumerate(extras)]
 if collisions:print(prefix,k,'hits',len(collisions),str(collisions[0])[:240],flush=True)
 if k not in KEYS:return data
 data['ground']=floor_report(m,k)
 if not details:return data
 # Compare the same sets of surface vertices in chest space and hip space.
 A=m['a'].astype('d');t=m['f'];true=t==np.round(t);frames=t[true]
 assert np.array_equal(frames,np.arange(1,NFR[k]+1))
 on=A[true]
 own=on[:,22];h=own[:,2];floor=m['floor'][true,:,0]
 knee=on[:,29:31];ankle=on[:,31:33]
 data['root_mm']=(on[-1,21]-on[0,21]).round(3).tolist()
 data['hips_mm']=[num(h.min()),num(h.max())]
 data['both_clear_mm']=num(floor.min(1).max())
 data['travel_mm']=num(size(own[-1,:2]-own[0,:2]))
 data['touchdown']=when(k) if k!='sit' else None
 data['last12_hair_mm']=num(size(on[-12:,:3]-on[-1,:3]).max())
 data['last12_hem_mm']=num(size(on[-12:,3:21]-on[-1,3:21]).max())
 data['last2_mm']=num(size(on[-2,:21]-on[-1,:21]).max())
 # Maximum displacement relative to the control condition. No vertex selection from the contact results.
 for cond in ['stable','live']:
  file=T/(cond+'_'+k+'_motion.npz')
  if file.exists():
   rec=np.load(file);V=rec['a'].astype(float);assert np.array_equal(rec['f'],frames)
   diff=size(V-on)
   data[cond+'_peak_mm']=[num(diff[:,:3].max()),num(diff[:,3:21].max())]
   data[cond+'_bones_mm']=num(diff[:,21:].max())
   if cond=='stable':
    tab={}
    for a in [when(k)] if k!='repeat'else [33.,57.]:
     idx=(frames>=a)&(frames<=a+19.)
     ans=[]
     for g in [diff[idx,:3],diff[idx,3:21]]:
      i,j=np.unravel_index(g.argmax(),g.shape);ans.append([int(frames[idx][i]),num(g[i,j])])
     tab[str(int(a))]=ans
    data['response_peaks']=tab
 if prefix=='accepted':
  QA.mkdir(exist_ok=True,parents=True)
  near=pairs[...,0];margin=np.array([x['margins']for x in events])
  with (QA/(TAG[k]+'_采样.csv')).open('w',encoding='utf-8-sig',newline='')as f:
   w=csv.writer(f)
   w.writerow(['帧','相交组数','发与袖臂_mm','裙与腰腿_mm','衣摆与裙_mm','左鞋最低_mm','右鞋最低_mm','髋部高度_mm','后发中央_相对胸部Y_mm','后发中央_相对胸部Z_mm','前裙折边_相对髋部Y_mm','前裙折边_相对髋部Z_mm'])
   w.writerows(np.column_stack([t,[len(x['hits']) for x in events],near,margin[:,1],m['floor'][...,0],A[:,22,2],A[:,1,1:],A[:,3,1:]]).round(6))
  view=dict(label=CN[k],ticks=frames.astype(int).tolist(),mm=near[true].round(3).tolist(),foot=floor.round(2).tolist(),height=h.round(2).tolist(),minima=data['minimum'])
  write(T/(k+'_view.json'),view,False)
 return data
def summarize():
 QA.mkdir(exist_ok=True,parents=True)
 out={}
 for prefix,ks in [('accepted',KEYS),('stable',KEYS),('live',KEYS),('final',['rest','run']),('old',['walk','run','stop','cut','link','H1','H2'])]:
  data=out[prefix]={}
  for k in ks:
   if not (T/(prefix+'_'+k+'.json')).exists():continue
   data[k]=a=assess(prefix,k,prefix=='accepted')
   print(prefix,k,a['samples'],a['hits'],[x['mm']for x in a['minimum']],flush=True)
 write(QA/'动作与交叉检查.json',out)
 return out
def packed():
 QA.mkdir(exist_ok=True,parents=True)
 info={}
 for k in ['rest',*KEYS,'run']:
  f=read(T/('solo_'+k+'.json'));expected=read(T.parent/'rebuild1/scan'/('proof_'+k+'.json'))
  keys=['action','range','camera','images','actions','mesh_n','bone_n','libraries','verts','polys','tris','texts','view','weights','drivers','invalid','hash','hidden','landmarks']
  check={z:f[z]==expected[z]for z in keys}
  assert all(check.values()),(k,check)
  assert not f['hidden'] and not f['invalid'] and f['drivers']==495
  info[k]=dict(loaded=f,reconstructed=check)
 other=T.parent/'rebuild1/scan'
 out=dict(content=info,resample=read(other/'resample.json'),simulation=read(T/'verified_motion.json'))
 assert read(T/'fold_metrics.json')==read(other/'fold_metrics.json')
 out['measures_same']=True
 write(QA/'独立重建与单文件复核.json',out)
 d=read(T/'fold_metrics.json')
 write(QA/'裙褶形变.json',{k:x['summary']for k,x in d.items()})
 with (QA/'截面变化.csv').open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow(['动作','帧','褶片序号','横排索引','静姿褶面宽_mm','原蒙皮褶面宽_mm','展开后褶面宽_mm','原蒙皮内褶开口_mm','展开后内褶开口_mm','总跨度_mm','静姿布长_mm','原蒙皮布长_mm','展开后布长_mm'])
  for k,x in d.items():
   q=x['strip'];r=q['rest']
   for i,(a,b)in enumerate(zip(q['raw'],q['opened'])):
    w.writerow([TAG.get(k,'I_02_跑步'),i+1,q['pleat'],q['row'],r['exterior'],a['exterior'],b['exterior'],a['gap'],b['gap'],b['span'],r['length'],a['length'],b['length']])
 print('independent and single-file checks passed')
if __name__=='__main__':
 summarize()
 if 'full'in sys.argv:packed()
