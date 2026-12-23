from contacts_f import *
def root_stats(m,lim=.38,report=True):
 records={}
 keys=paths(m)
 v,q,ids=m.flatten(keys+['20 贴头发底'])
 fv=q[ids[q[:,0]]>=0];p=proj(v);f=tris(fv)
 for i,k in enumerate(keys):
  g=proj(rings(m[k]));root=g[0]
  x=p[f[:,0]];sel=(ids[f[:,0]]!=i)&(length(x-root.mean(0))<length(root-root.mean(0)).max()+45.)
  tri=f[sel]
  ds,ind,ct=igl.point_mesh_squared_distance(root,p,tri)
  ix=ds.argmin();dp=ct[ix]-root[ix]
  j=ids[tri[ind[ix],0]]
  rec=[k,round(ds[ix]**.5,4),(keys+['20 贴头发底'])[j],*np.round(dp,2).tolist()]
  records[k]=rec
  if report and rec[1]>lim:print(*rec)
 return records
if __name__=='__main__':root_stats(Model().load(sys.argv[1]))