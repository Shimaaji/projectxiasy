"""Region growth on the dual graph preserves continuous pieces. Erode
uncertain borders, keep a single connected seed, regrow along the scan."""
from guide_strips import *
from numba import njit
import heapq
@njit(cache=True)
def islands(labels,A):
 n=len(labels)
 comps=np.zeros(n,np.int32)
 buf=np.zeros(n,np.int32)
 largest=np.zeros(100,np.int32);idx=np.zeros(100,np.int32)
 seq=1;freq=np.zeros(100,np.int32)
 for i in range(n):
  if comps[i]!=0 or labels[i]==-100:continue
  k=labels[i];buf[0]=i;j=0;end=1;comps[i]=seq
  while j<end:
   for t in A[buf[j]]:
    if t<0 or comps[t] or labels[t]!=k:continue
    buf[end]=t;comps[t]=seq;end+=1
   j+=1
  if end>largest[k]:largest[k]=end;idx[k]=seq
  seq+=1;freq[k]+=1
 use=np.zeros(n,np.bool_)
 for i in range(n):
  if labels[i]!=-100 and idx[labels[i]]==comps[i]:use[i]=True
 return use,freq,largest
@njit(cache=True)
def expand(c,A,dist):
 INF=10000000.
 score=np.full(len(c),INF)
 que=[(0.,0)];heapq.heappop(que)
 for i in range(len(c)):
  if c[i]==-100:continue
  score[i]=0.
  for j in A[i]:
   if j>=0 and c[j]==-100:
    heapq.heappush(que,(0.,i));break
 while len(que):
  w,i=heapq.heappop(que)
  if w>score[i]:continue
  for t in range(3):
   j=A[i,t]
   if j<0:continue
   cost=w+dist[i,t]
   if cost<score[j]:
    score[j]=cost;c[j]=c[i]
    heapq.heappush(que,(cost,np.int64(j)))
@njit(cache=True)
def distances(p,n,A):
 d=np.empty((len(p),3),np.float32)
 for i in range(len(p)):
  for k in range(3):
   j=A[i,k];dn=0.;dx=0.;dot=0.
   for m in range(3):
    u=p[i,m]-p[j,m];v=n[i,m]-n[j,m]
    dn+=v*v;dx+=u*u;dot+=u*v
   arc=np.sqrt(dx)+.12
   d[i,k]=arc*(1.+min(40.,(280. if dot<0 else 44.)*dn))
 return d
@njit(cache=True)
def erode(c,A,t):
 depth=np.zeros(len(c),np.int32)
 for j in range(1,t+1):
  for i in range(len(c)):
   if depth[i]>0:continue
   for k in A[i]:
    if k>=0 and (c[k]!=c[i] or (depth[k] and depth[k]<j)):
     depth[i]=j;break
 return depth
def refine(force=False):
 v,f,c=partition(force)
 path=TMP/'tri_adj.npy'
 if not path.exists():
  import igl
  np.save(path,igl.triangle_triangle_adjacency(f)[0].astype('i'))
 A=np.load(path)
 p=v[f].mean(1).astype('f');N=norm(v,f)
 n=unit(N[f].mean(1)).astype('f')
 d=distances(p,n,A)
 good,freq,big=islands(c,A)
 print('seed',np.sum(~good),flush=True)
 for k in sorted(np.unique(c)):
  J=p[(c==k)&good,2]
  print(k,np.sum(c==k)-big[k],len(J),int(J.min()),int(J.max()))
 c[~good]=-100
 expand(c,A,d)
 T=erode(c,A,15)
 dep=np.where(c==40,4,np.where(c<11,np.where(p[:,2]>922,7,14),4))
 dep=np.where(p[:,2]<370,5,dep)
 seed=c.copy();seed[((T>0)&(T<=dep))|(p[:,2]<48.)]=-100
 expand(seed,A,d)
 good,_,_=islands(seed,A)
 seed[~good]=-100
 expand(seed,A,d)
 print('changes',np.sum(c!=seed),'connected',islands(seed,A)[0].all())
 np.save(TMP/'ribbon_ids.npy',seed)
 return v,f,seed
def done():
 v,f=scan();return v,f,np.load(TMP/'ribbon_ids.npy')
def show(v,f,c,tag='rou'):
 col=tint(c);n=norm(v,f)
 for p,angles,w,h,mid,H in [(tag,[(0,0),(77,0),(180,0),(-143,0)],378,654,(0.,0.,495.),1046.),(tag+'f',[(0,0),(46,0),(0,90)],404,394,(0,-8.,826.),412.)]:
  pix=[ridges(v,f,n,a,e,w,h,mid,H,col) for a,e in angles];save(p,np.hstack(pix))
if __name__=='__main__':show(*refine('update' in sys.argv))

