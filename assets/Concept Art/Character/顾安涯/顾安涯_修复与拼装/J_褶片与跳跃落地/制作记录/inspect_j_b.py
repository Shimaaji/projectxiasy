"""Acceptance scan in a fresh Blender process. No hidden body parts, no pose reset on saved candidates."""
import bpy,os,sys,time,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_j_b import *
from assay_h import shapes_of,verts,deliver,wait_for
from collections import Counter
def raw(sh):
 v=np.empty((sh['nv'],3),'f')
 for k,rng in sh['ranges'].items():ob[k].data.vertices.foreach_get('co',v[slice(*rng)].ravel())
 return v*1000.
def area(keys,prefix,side=None):return [s for k,s in keys.items()if k.startswith(prefix)and(side is None or k.endswith('.'+side))]
def idx(ranges):return np.concatenate([np.arange(i,j)for i,j in ranges])
def strip(sh,U):
 # Follow the same vertices, not the bounding boxes.
 R=sh['ranges'];sids=idx(area(R,'06 '))
 leg=[idx(area(R,'12 ',s))for s in ('L','R')]
 hair=idx(area(R,('21 ','25 ','27 ','28 ')))
 tips=hair[U[hair,2]<894.]
 tips=[tips[U[tips,0]<-91.],tips[abs(U[tips,0])<66.],tips[U[tips,0]>91.]]
 assert all(map(len,tips))
 hem=sids.reshape(-1,378)[0].reshape((18,-1))
 return leg,tips,hem,sids
def relative(r,k,V):
 p=r.pose.bones[k];M=np.array(r.matrix_world@p.matrix@p.bone.matrix_local.inverted())
 return (V-M[:3,3])@M[:3,:3]
def tracker(r,V,leg,tips,hem,sids):
 soles=np.array([V[i]for i in leg],dtype='f')if len(leg[0])==len(leg[1])else None
 locks=relative(r,'upper_chest',np.array([V[i].mean(0)for i in tips]))
 folds=relative(r,'hips',V[hem].mean(1))
 root=np.array(r.pose.bones['root'].head)
 pts=np.array([r.pose.bones[k].head for k in ['hips','upper_chest','head','forearm.L','forearm.R','hand.L','hand.R','shin.L','shin.R','foot.L','foot.R']])
 return np.concatenate([locks,folds,root[None],pts],axis=0)*1000.
def stretch(V,sids,denoms):
 v=V[sids].reshape(-1,378,3)
 h=length(np.roll(v,1,axis=1)-v);u=length(np.diff(v,axis=0))
 return [h,u]if denoms is None else np.array([np.percentile(a/b,[.5,50.,98.,100.])for a,b in zip((h,u),denoms)])
def scan(name,frames,workers=3,dist=True,geom=True,save_at=()):
 dest=stage();r=ob[RIG];sh=shapes_of(r)
 assert len(sh['ranges'])==115
 sh['dist']=dist;sh['name']=name
 a=r.animation_data.action
 sh['action']=a.name if a else ''
 sh['live']=[bool(r[x])for x in SWITCH]
 writej(dest/(name+'.cfg'),sh)
 U=raw(sh);np.save(dest/(name+'.npy'),U)
 leg,tips,hem,sids=strip(sh,U)
 denoms=stretch(U,sids,None)
 V=np.empty((sh['nv'],3),'f');T=np.empty((sh['nf'],3),'i')
 tasks=[];files=[]
 begin=time.perf_counter()
 if geom:
  for i in range(workers):
   out=dest/f'{name}__job{i}.jsonl'
   tasks.append(subprocess.Popen([os.environ['GU_PY'],'-u',str(Path(__file__).resolve().parent/'worker_j.py'),str(out)],stdin=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)))
   files.append(out)
 M=[];lastsole=None;A=[];B=[];reset=None
 try:
  for i,t in enumerate(frames):
   frame(float(t))
   dg=bpy.context.evaluated_depsgraph_get()
   verts(sh,dg,V,T)
   if not i:reset=V.copy()
   if tasks:deliver(tasks[i%workers].stdin,t,V,T)
   if t in save_at:np.savez(dest/(name+'_'+str(float(t))+'.npz'),v=V.copy(),f=T.copy())
   sole=[V[ii].astype(float)*1000. for ii in leg]
   ground=[]
   for j,v in enumerate(sole):
    g=np.min(v[:,2]);u=v if lastsole is None else lastsole[j]
    z=np.argmin(u[:,2]+v[:,2]);slip=length(v[z,:2]-u[z,:2])
    ground.append([g,slip,*v[z,:2],z])
   lastsole=sole
   M.append(ground)
   A.append(tracker(r,V,leg,tips,hem,sids))
   if float(t).is_integer():B.append((t,*stretch(V*1000.,sids,denoms).ravel()))
   if i%100==0:print(name,'t',float(t),'/',float(frames[-1]),'sec',round(time.perf_counter()-begin,2),flush=True)
 finally:
  if tasks:wait_for(tasks)
 shift=np.median(V-reset,axis=0)
 closure=np.max(length(V-reset-shift))*1000.
 np.savez_compressed(dest/(name+'_motion.npz'),f=np.array(frames),a=np.array(A),b=np.array(B),floor=np.array(M),closure=closure,delta=1000.*shift)
 if tasks:
  out=[]
  for file in files:
   out.extend(json.loads(t)for t in file.read_text('utf-8').splitlines())
  out.sort(key=lambda x:x['t'])
  assert [t['t']for t in out]==list(frames)
  hits=[t for t in out if t['hits']]
  top=Counter((x['a'],x['b']) for t in hits for x in t['hits'])
  print('RESULT',name,len(frames),'samples',len(hits),'with contacts',top.most_common(12),flush=True)
  if dist:print('  minimums',np.min(np.array([t['pairs']for t in out])[...,0],axis=0).round(5),flush=True)
  writej(dest/(name+'.json'),out)
 print(name,'floor low',np.min(np.array(M)[...,0],axis=0).round(6),'elapsed',round(time.perf_counter()-begin,2),flush=True)
EVENTS={'hop':[27,34,40,46.5,51],'leap':[31,38,46,48.5,52,57],'side':[28,34,40,42,47,51.5],'sit':[46.5,74.5,83],'repeat':[25,33,38,43,50,57,67,89]}
def main(args):
 tag=args[0];rate=int(args[1]);mode=args[2]
 options=args[3:]
 for param in options:
  k,*side=param.split(':')
  lo=int(side[0])if side else 1
  hi=int(side[1])if len(side)>1 else (previous.NFR|NFR).get(k,1)
  if mode=='saved':
   r=ob[RIG]
   if k!='rest':assert r.animation_data.action.name==(previous.title(k)if k in previous.KEYS else title(k))
   else:assert r.animation_data.action is None
  elif mode=='H':
   r=ob[RIG];choose(r,bpy.data.actions[CLIPS[int(k[1])-1]]);live_mode(r,False)
  else:r=activate(k,mode=='fixed',mode=='live',mode=='live')
  if mode=='live':s.frame_end=hi
  if mode=='noinertia':
   for z in set(AREAS.values()):r[z]=0.
   r.update_tag()
  ts=np.arange(lo*rate,hi*rate+1,dtype=int)/float(rate)
  if mode=='saved'and rate>=8 and k in EVENTS:
   # 32 samples per frame within one frame on either side of release, contact and peak load.
   extra=np.concatenate([np.arange(-32,33)/32.+e for e in EVENTS[k]])
   ts=np.unique(np.r_[ts,extra[(extra>=lo)&(extra<=hi)]])
  scan(tag+'_'+k,ts,int(os.getenv('GU_WORKERS','3')),dist='NO_DIST'not in os.environ,geom='SOLE_ONLY'not in os.environ)
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
