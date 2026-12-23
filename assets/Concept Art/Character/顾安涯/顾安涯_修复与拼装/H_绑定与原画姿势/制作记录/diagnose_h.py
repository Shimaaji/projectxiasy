"""Surface contacts localized in rest and posed space, ignoring shared-vertex triangles via MRMesh."""
from acting_h import *
def clusters(pos,tol=10.):
 pairs=cKDTree(pos).query_pairs(tol,output_type='ndarray')
 g=sp.coo_matrix((np.ones(len(pairs)),pairs.T),shape=(len(pos),)*2)
 n,ids=sp.csgraph.connected_components(g,directed=False)
 return [np.where(ids==i)[0]for i in np.bincount(ids).argsort()[::-1]]
def show(sk,p,limit=10,cut=9.,ignore=None,short=False,alt=None,split=0):
 c=sk.model(sk.warp(p) if alt is None else alt);res=inspect(c,split,False)
 for (ka,kb),(q,j,f) in res.items():
  if ignore and ignore(ka,kb):continue
  print(ka,kb if ka!=kb else '',len(q),end=' ')
  r=sk.m[ka]['v'][f[:,0]].mean(1);s=sk.m[kb]['v'][f[:,1]].mean(1)
  if short:print(q.mean(0).round().astype(int));continue
  print()
  for ids in clusters(q,cut)[:limit]:
   def tiny(v):
    t=v[ids]
    return '/'.join(map(str,t.mean(0).round().astype(int)))+' ±'+'/'.join(map(str,(np.ptp(t,axis=0)*.5).round().astype(int)))
   a=(r[:,2]<s[:,2]) if ka==kb else np.zeros(len(r),bool)
   print(len(ids),tiny(q),'<<',tiny(np.where(a[:,None],s,r)),tiny(np.where(a[:,None],r,s)))
 return res
def pick(bd,keys):
 return Skin(bd,[list(bd.m)[i] if type(i)==int else i for i in keys])
if __name__=='__main__':
 m,b,d,sk=sample();p=scene0(b);sk=pick(d,[0,1,2,3,4,5,6,7,8,19,22])
 show(sk,p)
