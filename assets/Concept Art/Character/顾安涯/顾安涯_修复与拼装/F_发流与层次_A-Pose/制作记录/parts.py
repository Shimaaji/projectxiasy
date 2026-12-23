from source_parts import *
from scale_gu import *
from scipy.spatial.distance import cdist
from scipy.optimize import linear_sum_assignment
import pickle
def boundary(q):
 # oriented edge loops of a mixed triangle and quad mesh
 e=np.stack([q,np.roll(q,-1,1)],2).reshape(-1,2);e=e[e[:,0]!=e[:,1]]
 _,i,k=np.unique(np.sort(e,1),return_index=True,return_counts=True,axis=0)
 d=dict(e[i[k==1]])
 assert len(d)==sum(k==1),('pinched boundary',sum(k==1),len(d))
 b=[]
 while d:
  a=next(iter(d));l=[a]
  while True:
   a=d.pop(a)
   if a==l[0]:break
   l.append(a)
  b.append(np.array(l))
 return sorted(b,key=len,reverse=True)
def validq(v,q):
 assert q.shape[1]==4
 e,c=edges(to_tri(q))
 print('max uses',max(c),'bdy',sum(c==1),'chi',len(v)-len(e)+sum(q[:,2]!=q[:,3])+len(q))
def lap(v,q,rate=.35,steps=1):
 e=np.stack([q,np.roll(q,-1,1)],2).reshape(-1,2);e=e[e[:,0]!=e[:,1]]
 g=sparse.coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v)))
 g=(g+g.T).tocsr();g.data[:]=1
 r=np.maximum(g.sum(1).A,1)
 for _ in range(steps):v=v+np.asarray(rate).reshape(-1,1)*(g@v/r-v)
 return v
def quadrify(v,q,s=.0,steps=1):
 # one topology-only corner subdivision, optionally relaxed on stable quads
 lens=3+(q[:,2]!=q[:,3]).astype(int)
 ix=q[np.arange(4)<lens[:,None]];pos=lens.cumsum()-lens
 nx=np.arange(len(ix))+1;nx[pos+lens-1]=pos;pr=np.argsort(nx)
 e,ei=np.unique(np.sort(np.c_[ix,ix[nx]],1),axis=0,return_inverse=True);ei=ei.ravel()
 nv=np.vstack([v,v[e].mean(1),np.add.reduceat(v[ix],pos,axis=0)/lens[:,None]])
 nf=np.stack([ix,len(v)+ei,len(v)+len(e)+np.arange(len(lens)).repeat(lens),len(v)+ei[pr]],1)
 if s:nv=lap(nv,nf,s,steps)
 return nv,nf
def xyz(a,b,c):
 return np.stack(np.broadcast_arrays(a,b,c),-1)
def squaretopo(h,w,wrap=True,loop=False,reverse=False):
 i=np.arange(h*w).reshape(h,w)
 q=np.stack([i,np.roll(i,-1,1),np.roll(np.roll(i,-1,1),-1,0),np.roll(i,-1,0)],2)
 q=q[:h-1+int(loop),:w-1+int(wrap)].reshape(-1,4)
 return q[:,::-1].copy() if reverse else q
def even_cap(n,idx,flip):
 # even polygon to n/2 quads via a single centre
 q=np.arange(n).reshape(-1,2)
 f=np.stack([q[:,0],q[:,1],np.roll(q[:,0],-1),np.full(len(q),idx)],1)
 return f[:,::-1] if flip else f
def squaremesh(g,wrap=True,loop=False,reverse=False,caps=(False,False)):
 h,w=g.shape[:2]
 q=squaretopo(h,w,wrap,loop);v=g.reshape(-1,3)
 for i,cap in enumerate(caps):
  if not cap:continue
  a=(h-1)*w*i
  f=even_cap(w,len(v)-a,i==0)+a
  v=np.vstack([v,g[i*(h-1)].mean(0)]);q=np.vstack([q,f])
 return v,q[:,::-1].copy() if reverse else q
def uvgrid(h,w,wrap=1,loop=0,reverse=False):
 u,v=np.meshgrid(np.linspace(0,1,w+wrap),np.linspace(0,1,h+loop))
 return np.c_[u.ravel(),v.ravel()][squaretopo(h+loop,w+wrap,False,False,reverse)]
def fromgrid(mesh,name,mat,g,**kw):
 kwargs={k:kw.pop(k) for k in list(kw) if k in ['wrap','loop','reverse','caps']}
 v,q=squaremesh(g,**kwargs)
 mesh.add(name,mat,v,q,**kw)
def bridge(a,b,rev=False):
 f=np.stack([a,np.roll(a,-1),np.roll(b,-1),b],1)
 return f[:,::-1] if rev else f
def tail(v,q,loop,rows):
 f=[q];b=loop
 for p in rows:
  a=np.arange(len(p))+len(v)
  v=np.vstack((v,p));f.append(bridge(b,a,True));b=a
 return v,np.vstack(f),b
def close_center(v,q,loop):
 cap=even_cap(len(loop),len(loop),True)
 f=np.r_[loop,len(v)][cap];return np.vstack([v,v[loop].mean(0)]),np.vstack([q,f])
def clean(v,q):
 return split(v,q)[:2]
def flip(q):
 r=q[:,::-1].copy();t=q[:,2]==q[:,3];r[t]=q[t][:,[2,1,0,0]];return r
def formfix(v,q):
 m=trimesh.Trimesh(v,to_tri(q),process=False)
 if not m.is_winding_consistent:print('inconsistent')
 if m.volume<0:q=flip(q)
 return v,q
def checkmesh(v,q):
 t=tris(q);e,k=edges(q)
 m=trimesh.Trimesh(v,t,process=False)
 return [len(v),len(q),int((k==1).sum()),int((k>2).sum()),int(np.count_nonzero(m.area_faces<1e-10)),m.is_winding_consistent,round(float(m.volume),2)]
def fair(v,q):
 for i in range(18):
  p=v[q];vn=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
  dots=(unit(vn)*unit(vn.sum(1))[:,None]).sum(2)
  bad=dots.min(1)<.075
  if not bad.any():break
  rate=np.zeros(len(v));rate[q[bad].ravel()]=.61
  rate[q[(rate[q]>0).any(1)].ravel()]+=.075
  v=lap(v,q,rate,2)
 return v
class Model(dict):
 def add(self,name,mat,v,q,**kw):
  assert name not in self and np.isfinite(v).all() and (q>=0).all() and q.shape[1]==4 and (q[:,2]!=q[:,3]).all() and len(np.unique(q))==len(v),name
  self[name]=dict(mat=mat,v=v.astype(float),q=q.astype(int),**kw)
 def dump(self,tag,check=True):
  if check:
   for k,a in self.items():
    stats=checkmesh(a['v'],a['q'])
    if len(self)<17 or stats[3] or stats[4] or not stats[5] or stats[6]<0:print(k,stats)
  with open(TMP/(tag+'.pkl'),'wb') as file:pickle.dump(dict(self),file,protocol=4)
 def load(self,*tags):
  for tag in tags:
   with open(TMP/(tag+'.pkl'),'rb') as file:self.update(pickle.load(file))
  return self
 def flatten(self,keys=None):
  vs=[];fs=[];cs=[];i=0
  if keys is None:keys=self.keys()
  for k in keys:
   a=self[k];v=a['v'];vs.append(v);fs.append(a['q']+i);cs.append(np.full(len(v),len(vs)-1));i+=len(v)
  return np.vstack(vs),np.vstack(fs),np.hstack(cs)
def surface_map(v,q,width=1200,h=1200,center=(0,0,0),size=300,az=0,el=0):
 p=project(v,width,h,az,el,center,size)
 ind,z,b=zrender(p,tris(q),width,h)
 def depth(x,y):
  px,py=np.broadcast_arrays((x-center[0])*(h/size)+width*.5-.5,(center[2]-y)*(h/size)+h*.5-.5)
  s=px.shape
  return center[1]-cv2.remap(z,px.astype('f').reshape(-1,1),py.astype('f').reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(s)
 return depth
def staple(p,width,thick,normal,n=8):
 tangent=unit(np.gradient(p,axis=0));side=unit(np.cross(tangent,normal));nrm=unit(np.cross(side,tangent));t=np.arange(n)*2*pi/n
 g=p[:,None,:]+(np.asarray(width).reshape(-1,1,1)*np.cos(t)[None,:,None]*side[:,None,:]+np.asarray(thick).reshape(-1,1,1)*np.sin(t)[None,:,None]*nrm[:,None,:])
 return squaremesh(g,reverse=True,caps=(True,True))
