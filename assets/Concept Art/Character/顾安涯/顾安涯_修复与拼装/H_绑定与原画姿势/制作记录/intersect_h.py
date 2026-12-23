from basis_h import *
from meshlib import mrmeshpy as mr, mrmeshnumpy as mn
def merge(m,split=0):
 vs,fs,ids,local,starts=[],[],[],[],[];n=0
 for i,a in enumerate(m.values()):
  starts.append(n);v=a['v']
  f=a['f'] if not split else tris(np.roll(a['q'],split-1,axis=1))
  vs.append(v);fs.append(f+n);ids.append(np.full(len(f),i,'i'));local.append(np.arange(len(f),dtype='i'));n+=len(v)
 return np.vstack(vs),np.vstack(fs),np.hstack(ids),np.hstack(local),np.asarray(starts)
def hits(v,f):
 a=mn.meshFromFacesVerts(np.ascontiguousarray(f,'i'),np.ascontiguousarray(v,'f'))
 assert a.topology.numValidFaces()==len(f)
 pts=mr.findSelfCollidingTriangles(a)
 if not len(pts):return np.empty((0,2),'i')
 return np.array([(int(t.aFace),int(t.bFace))for t in pts],'i')
def inspect(m,split=0,verbose=True,alt=None):
 v,f,ids,loc,st=merge(m,split)
 if alt is not None:v=alt
 p=hits(v,f);res={}
 if len(p):
  u=ids[p];k=np.where(u[:,0]>u[:,1])[0];p[k]=p[k,::-1];u=ids[p]
  for i,j in np.unique(u,axis=0):
   w=(u[:,0]==i)&(u[:,1]==j)
   faces=p[w];pos=v[f[faces]].mean((1,2));key=(list(m)[i],list(m)[j]);res[key]=(pos,loc[faces],f[faces]-st[[i,j]][None,:,None])
   if verbose:print(*key,len(pos),brief(pos))
 return res
