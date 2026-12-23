"""Two actual surface sections through the closest points. No mesh or silhouette alteration."""
import sys,os,json
from pathlib import Path
from catalog_j import stage,release
sys.path.insert(0,str(Path(os.environ.get('GU_I',Path(__file__).resolve().parents[2]/'I_步行跑步与急停转身'))/'制作记录'))
from clear_i import Pairs,mr
import numpy as np
def vec(x):return np.array([x.x,x.y,x.z],float)
def unit(x):return x/np.linalg.norm(x)
def section(k,n=0):
 fn=stage()/('section_'+k+'.npz')
 r=np.load(fn)
 P=Pairs(r['raw'],r['starts']);V=r['v'];T=r['f']
 meshes=list(P.meshes(V,T))
 (a,fa),(b,fb)=meshes[2*n:2*n+2]
 q=mr.findDistance(a,b)
 p=vec(q.a.proj.point);s=vec(q.b.proj.point)
 fids=[int(q.a.proj.face),int(q.b.proj.face)]
 ids=[int(P.idx[j[u,0]])for j,u in zip((fa,fb),fids)]
 # Fix the plane through both closest surface points and a nondegenerate reference direction.
 dist=np.linalg.norm(s-p);mid=.5*(p+s);hor=unit(s-p)
 direction=np.eye(3)[2 if abs(hor[2])<.9 else 1]
 z_=unit(np.cross(hor,direction));up=unit(np.cross(z_,hor))
 print(k,r['t'],ids,p,s,dist,hor)
 def segments(group):
  vs=V[group];q=(vs-mid)@np.stack((hor,up,z_),1)
  idx=(np.max(q[:,:,2],axis=1)>=0)&(np.min(q[:,:,2],axis=1)<=0)
  a=q[idx]
  b=np.roll(a,-1,axis=1)
  valid=(a[:,:,2]>0)!=(b[:,:,2]>0)
  u=a[valid];v=b[valid]
  lines=(u+(v-u)*(-u[:,2:]/(v-u)[:,2:]))[:,:2].reshape(-1,2,2)
  keep=(np.max(lines[:,:,0],1)>-24)&(np.min(lines[:,:,0],1)<24)&(np.max(lines[:,:,1],1)>-15)&(np.min(lines[:,:,1],1)<15)
  return lines[keep].round(5).tolist()
 sub=segments(fa),segments(fb)
 ref=json.loads((stage()/('accepted_'+k+'.json')).read_text('utf-8'))
 d=min(x['pairs'][n][0]for x in ref)
 assert abs(dist-d)<.0005
 return dict(frame=float(r['t']),endpoints=[p.tolist(),s.tolist()],distance=dist,ids=ids,section=sub)
if __name__=='__main__':
 data={'hop':section('hop',0),'repeat':section('repeat',1)}
 (stage()/'sections.json').write_text(json.dumps(data),'utf-8')