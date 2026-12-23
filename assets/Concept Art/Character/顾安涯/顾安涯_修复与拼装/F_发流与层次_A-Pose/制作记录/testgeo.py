from parts import *
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
def test(m,printout=True):
 v,q,c=m.flatten();f=tris(q);A=mn.meshFromFacesVerts(f.astype('i'),v.astype('f'))
 assert A.topology.numValidFaces()==len(f)
 pairs=mr.findSelfCollidingTriangles(A)
 if not len(pairs):return {}
 af=np.array([(int(pair.aFace),int(pair.bFace)) for pair in pairs])
 adj=c[f[af][:,:,0]]
 res={}
 for a,b in np.unique(adj,axis=0):
  x=af[(adj[:,0]==a)&(adj[:,1]==b)];p=v[f[x]].mean((1,2))
  k=(list(m)[a],list(m)[b]);res[k]=p
  if printout:print(*k,len(p),p.min(0).round(2),p.max(0).round(2))
 return res
if __name__=='__main__':test(Model().load(*sys.argv[1:]))

