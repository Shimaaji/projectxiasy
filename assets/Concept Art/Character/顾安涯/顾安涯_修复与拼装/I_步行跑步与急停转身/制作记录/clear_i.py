"""Distances between triangulated surfaces, with no vertex-only approximation."""
import numpy as np
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
class Pairs:
 def __init__(self,rest,starts):
  idx=np.searchsorted(starts,np.arange(len(rest)),side='right')-1
  x,y,z=rest.T
  # Include jacket shoulders behind the arm seam, all sleeves, hands, ring, cuff pieces and buttons.
  arm=np.isin(idx,[2,3,4,7,8,9,10,15,16,17,18])|((idx==5)&(abs(x)>111.))
  hair=idx>=63
  leg=idx==1
  skirt=idx==6
  self.vs=[np.flatnonzero(m)for m in [arm,hair,leg,skirt]]
  self.idx=idx
  self.groups=np.full(len(idx),-1,dtype=np.int8)
  self.sub=np.empty(len(idx),dtype=np.int32)
  for j,K in enumerate(self.vs):self.groups[K]=j;self.sub[K]=np.arange(len(K))
  self.prev=None
 def meshes(self,v,t):
  G=self.groups[t]
  same=(G[:,0]==G[:,1])&(G[:,0]==G[:,2])
  for k,sub in enumerate(self.vs):
   F=t[same&(G[:,0]==k)]
   mesh=mn.meshFromFacesVerts(np.ascontiguousarray(self.sub[F],'i'),np.ascontiguousarray(v[sub],'f'))
   assert mesh.topology.numValidFaces()==len(F)
   yield mesh,F
 def check(self,v,t):
  meshes=list(self.meshes(v,t))
  def dist(pair):
   (a,fa),(b,fb)=pair
   result=mr.findDistance(a,b)
   j=fa[int(result.a.proj.face)];k=fb[int(result.b.proj.face)]
   U=result.a.proj.point
   return [float(np.sqrt(result.distSq)),int(self.idx[j[0]]),int(self.idx[k[0]]),float(U.x),float(U.y),float(U.z)]
  return [dist(meshes[:2]),dist(meshes[2:])]
