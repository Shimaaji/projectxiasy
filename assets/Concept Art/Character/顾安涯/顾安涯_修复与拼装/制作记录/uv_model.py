from parts import *
import shapely as shp
from collections import defaultdict, Counter
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull
from scipy.linalg import orthogonal_procrustes
from scipy.ndimage import gaussian_filter1d
def length(x):return np.linalg.norm(x,axis=-1)
def topo(q):
 # Opposite edge pairs correspond by end points. Outer boundaries have degree 1.
 a=q.ravel();b=np.roll(q,-1,1).ravel();num=len(a)
 key=np.minimum(a,b)*(a.max()+1)+np.maximum(a,b)
 s=np.argsort(key);p=key[s][:-1]==key[s][1:]
 l=s[:-1][p];r=s[1:][p];assert np.array_equal(a[l],b[r])
 return l,r
def comp_adj(l,r,n):
 return connected_components(sparse.coo_matrix((np.ones(len(l)),(l,r)),(n,n)),directed=False)
def segs(q,tag):
 a,b=topo(q);x=a//4;y=b//4
 keep=(tag[x]==tag[y])
 n,ids=comp_adj(x[keep],y[keep],len(q))
 return [np.flatnonzero(ids==i) for i in range(n)]
def unpinch(q):
 a,b=topo(q)
 aa=np.r_[a,b];bb=np.r_[b,a];bb=bb//4*4+(bb+1)%4
 n,inv=comp_adj(aa,bb,q.size);idx=np.zeros(n,'i');idx[inv]=q.ravel()
 return idx,inv.reshape(-1,4).astype('i')
def area3(p):return length(np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]))*.5
def wedge(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def area2(p):return wedge(p[:,2]-p[:,0],p[:,3]-p[:,1])*.5
def corners(p):return wedge(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
def cent(p):return p.reshape(-1,p.shape[-1]).mean(0)
def flat(v,q,relax=1.):
 # Each quad is split around its centre only in the parameterization solve.
 u,f=unpinch(q);p=v[u]
 a=f.ravel();b=np.roll(f,-1,1).ravel()
 tri=np.c_[a,b,len(p)+np.arange(len(f)).repeat(4)].astype('int64')
 outer=igl.boundary_loop(tri)
 if len(outer)==0:raise ValueError('closed')
 ia=outer[np.argmax(length(p[outer]-p.mean(0)))]
 ib=outer[np.argmax(length(p[outer]-p[ia]))]
 X=np.vstack([p,p[f].mean(1)])
 fit=igl.lscm(X,tri,np.array([ia,ib],'int64'),np.array([[0.,0.],[1.,0.]]))[0]
 if relax and len(q)>20 and np.isfinite(fit).all() and corners(fit[f]).min()>1.e-16:
  fit*=np.sqrt(area3(p[f]).sum()/abs(area2(fit[f]).sum()))
  solver=igl.slim_precompute(np.asfortranarray(X),np.asfortranarray(tri,dtype='i'),np.asfortranarray(fit),igl.MappingEnergyType.SYMMETRIC_DIRICHLET,np.array([ia],dtype='i'),np.asfortranarray(fit[[ia]]),1.e4)
  fit=relax*igl.slim_solve(solver,5)+(1.-relax)*fit
 fit=fit[:len(p)]
 # Fit vertical axis to the world up direction.
 if not np.isfinite(fit).all() or length(fit-fit.mean(0)).mean()<1.e-9:raise ValueError('nonfinite')
 h=fit-fit.mean(0);axis=h.T@(p[:,2]-p[:,2].mean())
 r=unit(axis)
 uv=(h@np.array([[r[1],r[0]],[-r[0],r[1]]]))[f]
 if area2(uv).sum()<0:uv[:,:,0]*=-1
 uv*=np.sqrt(area3(v[q]).sum()/abs(area2(uv).sum()))
 return uv
def smooth_groups(q,tag,fixed,steps=3):
 l,r=topo(q);i=np.r_[l,r]//4;j=np.r_[r,l]//4
 adj=sparse.coo_matrix((np.ones(len(i)),(i,j)),(len(q),len(q))).tocsr()
 for _ in range(steps):
  score=adj@np.eye(tag.max()+1)[tag]
  mask=(~fixed)&(score.max(1)>score[np.arange(len(q)),tag])
  tag[mask]=score.argmax(1)[mask]
 return tag
def parts(a):
 v,q=a['v'],a['q'];p=v[q].mean(1);x,y,z=p.T;X=abs(x)
 mat=a['mat'];fix=z<0
 ng=unit(np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]]))
 if mat=='face':
  # Seam behind the cheek, underneath the jaw. Never through a painted feature.
  tag=np.where(y<-11,0,1)
  ear=(X>55)&(y> -10.5)&(y<13)&(z>1022)&(z<1069)
  tag[ear]=2+(ng[ear,1]>0)
  tag[(z<1009)&(y> -10.5)]=4+(y[(z<1009)&(y> -10.5)]>16)
  tag[z<948]=6
  tag[z>1138]=7
  tag[a['slot']==1]=8;fix=a['slot']==1
 elif mat=='coat':
  # Lower edge and collar fold back into the jacket.
  tag=(y>7).astype(int)
  sleeve=X>np.interp(z,[620,826,868,912,960],[130,92,84,79,91])
  tag[sleeve]=2+(y[sleeve]>8)
  collar=(X<41)&(z>950)&(z>952+.23*(y+31))
  tag[collar]=4+(y[collar]>17)
  tag[(tag==4)&(x<0)]=12
  # avoid long, skinny lapel UVs at the notch
  tag[(abs(x)<51)&(z>890)&(z<=952+.23*(y+31))&(y<0)&(abs(x)<(z-898)*.67+15)]=6
  inside=((z<729)&(X<115)&(ng[:,0]*x+ng[:,1]*(y-10)<-8))
  tag[inside]=7+(y[inside]>0)
  tag[(z<672)&(X>190)]+=8
  tag[(y>20)&(z<726)&(X<9)]=20+(x[(y>20)&(z<726)&(X<9)]>0)
  tag[(y<-35)&(z<708)&(X<8)]=22+(x[(y<-35)&(z<708)&(X<8)]>2)
  tag[(ng[:,1]>.4)&(y< -30)&(z>817)&(X<73)]=18
  tag[(ng[:,1]>.4)&(y< -30)&(z<766)&(z>686)&(X>33)]=19
 elif mat=='hands':
  n=np.linalg.eigh(np.cov(v.T))[1][:,0]
  n=n*np.sign(-n[1])
  tag=(ng@n>0).astype(int)
  tag[z>661]=2
 elif mat=='legs':
  tag=(y>np.interp(z,[30,160,293,348,403,500,630,715],[24,29,23,13,2,5,11,9])).astype(int)
  tag[z>592]+=2;tag[z<60]=4;tag[z>700]=5
 elif mat=='hair':
  tag=(z>1138).astype(int)
  tag[(y<6)&(z>1090)&(z<=1138)]=2
 else:raise ValueError(mat)
 if mat=='coat':
  tag[(tag==23)&(ng[:,0]<-.45)]=24
  tag[(tag==0)&(x<1.97)]=25
  tag[((tag==0)|(tag==25))&(abs(x)>36)&(abs(x)<77)&(z>686)&(z<748)&(y< -24)]=26
 if mat=='face':
  tag[(tag==1)&(x<0)]=9
 return smooth_groups(q,tag,fix,3)
def overlap(p,eps=1e-9):
 # A zero-area shared edge is allowed. All positive-area intersections are checked.
 a=shp.polygons(p)
 ii,jj=shp.STRtree(a).query(a)
 mask=(ii<jj)
 ii=ii[mask];jj=jj[mask]
 # avoid exact boundary and vertex queries for most manifold neighbours
 lo=p.min(1);hi=p.max(1)
 mask=np.all(np.minimum(hi[ii],hi[jj])-np.maximum(lo[ii],lo[jj])>1e-10,1)
 ii=ii[mask];jj=jj[mask]
 if not len(ii):return ii,jj
 area=shp.area(shp.intersection(a[ii],a[jj]))
 return ii[area>eps],jj[area>eps]
def stats(a):
 v,q=a['v'],a['q'];tag=parts(a)
 groups=segs(q,tag)
 data=[]
 for i in groups:
  if len(i)<12:continue
  try:uv=flat(v,q[i])
  except Exception as e:print(e);continue
  bad=(corners(uv).min(1)<1.e-8)
  x,y=overlap(uv[~bad])
  area=area3(v[q[i]]);frac=area2(uv)/area
  data.append((int(tag[i[0]]),len(i),int(bad.sum()),len(x),np.round(np.percentile(frac,[5,95]),2).tolist()))
 print(len(groups),'groups',sorted(data,key=lambda x:-x[1])[:19])
if __name__=='__main__':
 m=Model().load('shape')
 for k,a in m.items():
  if a['mat'] not in ['face','hands','coat','legs'] and a.get('kind')!='inner' or k.endswith('.R'):continue
  print(k);stats(a)
