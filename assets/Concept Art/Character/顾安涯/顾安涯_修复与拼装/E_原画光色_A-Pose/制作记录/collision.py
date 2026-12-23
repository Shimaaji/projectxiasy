import bpy, numpy as np,collections
from mathutils.bvhtree import BVHTree
def arr(seq,key,n=1,dtype=np.int32):
 a=np.empty(len(seq)*n,dtype); seq.foreach_get(key,a)
 return a.reshape(-1,n) if n!=1 else a
def meshdata(o):
 m=o.data
 v=arr(m.vertices,'co',3,np.float32)
 M=np.array(o.matrix_world)
 return v@M[:3,:3].T+M[:3,3],arr(m.loop_triangles,'vertices',3)
def pair_report(objs,save=None):
 vs=[];fs=[];ids=[];names=[];start=0; local=[]
 for o in objs:
  v,f=meshdata(o)
  ids.append(np.full(len(f),len(names),'i'));local.append(np.arange(len(f)))
  vs.append(v);fs.append(f+start);start+=len(v);names.append(o.name)
 v=np.vstack(vs);f=np.vstack(fs);ids=np.hstack(ids);local=np.hstack(local)
 b=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True,epsilon=0.)
 overlap=np.array(b.overlap(b),dtype='i').reshape(-1,2)
 a,c=overlap[overlap[:,0]<overlap[:,1]].T
 keep=~(f[a,:,None]==f[c,None,:]).any(axis=(1,2))
 a=a[keep];c=c[keep]
 groups=collections.defaultdict(list)
 for ia,ic in zip(a,c):
  groups[(names[ids[ia]],names[ids[ic]])].append((int(local[ia]),int(local[ic])))
 if save: np.savez(save,names=names,v=v,f=f,ids=ids,local=local,pairs=np.stack((a,c),1))
 return [dict(A=i,B=j,n=len(g),examples=g[:4]) for (i,j),g in sorted(groups.items())]

