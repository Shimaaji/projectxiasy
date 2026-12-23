from clothbase_g import *
from scipy.sparse.csgraph import connected_components
def weave(a,amount=1.):
 q=a['q']
 v=a['v'];p=a['org']['paintRest']
 e=np.stack([q,np.roll(q,-1,1)],2)
 e,rep=np.unique(np.sort(e,axis=2).reshape(-1,2),axis=0,return_inverse=True)
 r=rep.reshape(-1,4)
 k=r[:,:2].ravel();o=r[:,2:].ravel()
 grp=sparse.csr_matrix((np.ones(len(k)),(k,o)),shape=(len(e),len(e)))
 ng,code=connected_components(grp,directed=False)
 l=length(v[e[:,0]]-v[e[:,1]])
 x,y,z=p[e].mean(1).T;X=abs(x)
 u=(X-240)*.48-(z-651)*.877
 active=(X>89.)&(u<-28.)&(u>-300.)&(np.abs((X-240)*.877+(z-651)*.48+7)<38.)
 front=(X<100.)&(z>649)&(z<922.)
 back=(X<95.)&(z>697)&(z<932)&(y>32.)
 lapel=(X<70.)&(z>828)&(z<972)&(y<15)
 waist=(X<80.)&(z>743)&(z<817)&(y<48.)
 target=np.select([active,lapel,waist,back,front],[3.15,4.25,3.85,4.28,5.6],9.5)
 return ng,code,e,r,l,l/target

def refine_mask(a,high=.819):
 ng,id,e,r,l,level=weave(a)
 v,q=a['v'],a['q']
 x,y,z=a['org']['paintRest'][e].mean(1).T
 u=(abs(x)-240)*.48-(z-651)*.877
 arm=R(abs(x),88.,115.)*R(u,-312.,-285.)*R(u,-27.,-55.)
 # Subdivide complete strips along opposite pairs. Do not introduce new poles.
 cap=np.bincount(id,np.minimum(l,11.))
 n=np.bincount(id)
 rating=np.bincount(id,level+.27*arm+.11*R(y,27.,46.)-.14*R(l,1.2,.41))/n
 on=(rating[id]>high)&(cap[id]>1.87*n[id])
 code=on[r]@(1<<np.arange(4))
 return e,r,on,code
def piece(mask):
 # source corners 0..3, shared edge centers 4..7, interior 8.
 if mask==0:return [[0,1,2,3]],None
 if mask==15:return [[0,4,8,7],[1,5,8,4],[2,6,8,5],[3,7,8,6]],(.5,.5)
 if mask==5:return [[0,4,6,3],[4,1,2,6]],None
 if mask==10:return [[0,1,5,7],[7,5,2,3]],None
 raise RuntimeError('Opposite edges must be split in pairs')
def refine(a,thresh=.819):
 v,q=a['v'],a['q'];n=len(v)
 e,r,on,code=refine_mask(a,thresh)
 pos=np.flatnonzero(on)
 midpoint=np.full(len(on),-1)
 midpoint[pos]=np.arange(len(pos))+n
 simple=[np.arange(n)[:,None].repeat(4,1),e[pos].repeat(2,1)]
 gain=[np.full((n+len(pos),4),.25)]
 start=n+len(pos)
 faces=[];origin=[];weight=[]
 for item in np.unique(code):
  sel=np.flatnonzero(code==item);mat=np.eye(4)
  patch,p=piece(item)
  ix=np.asarray(patch);weights=np.vstack([mat,(mat+np.roll(mat,-1,0))*.5])
  grid=np.c_[q[sel],midpoint[r[sel]]]
  if p:
   u,t=p
   b=np.array([(1-u)*(1-t),u*(1-t),u*t,(1-u)*t])
   weights=np.vstack([weights,b])
   ids=np.arange(start,start+len(sel))
   grid=np.c_[grid,ids];start+=len(sel)
   simple.append(q[sel]);gain.append(np.broadcast_to(b,(len(sel),4)))
  faces.append(grid[:,ix].reshape(-1,4))
  origin.append(np.repeat(sel,len(ix)))
  weight.append(np.tile(weights[ix],(len(sel),1,1)))
 q1=np.vstack(faces);previous=np.concatenate(origin);weights=np.concatenate(weight)
 idx=np.vstack(simple);coef=np.vstack(gain)
 def apply(v):return np.einsum('ij,ij...->i...',coef,v[idx])
 assert q1.min()==0 and q1.max()==start-1
 newuv=np.einsum('ijk,ikl->ijl',weights,a['uv'][previous])
 b=dict(mat=a['mat'],v=apply(v),q=q1,uv=newuv,uvs={'UVMap':newuv},
        org={k:apply(p) for k,p in a['org'].items() if p.shape[0]==n},
        attrs={k:apply(p) for k,p in a['attrs'].items()},
        sel={k:apply(p) for k,p in a['sel'].items()})
 b['parent']=previous
 b['source']=idx
 b['coeff']=coef
 return b
def check_uv(a):
 uv=a['uv'];P=np.roll(uv,-1,1)-uv
 cross=-P[:,:,0]*np.roll(P,1,axis=1)[:,:,1]+P[:,:,1]*np.roll(P,1,axis=1)[:,:,0]
 return np.flatnonzero((cross.sum(1)[:,None]*cross).min(1)<=0),np.percentile(abs(cross),[0,.1,5,50])
def summary(a):
 v,q=a['v'],a['q'];qual=shapeq(v,q)
 print('faces',len(q),'concave uv',check_uv(a)[0].shape,'min',check_uv(a)[1].round(10),'bad 3D',(qual<=0.).sum(),'mincos',round(qual.min(),4),'edges',np.percentile(length(v[q]-v[np.roll(q,1,1)]),[0,5,50,95,100]).round(3))
def prepare():
 m=rigged()
 a=m[COAT];summary(a)
 m[COAT]=b=refine(a)
 summary(b)
 return m
if __name__=='__main__':
 m=prepare()
 test(m)
