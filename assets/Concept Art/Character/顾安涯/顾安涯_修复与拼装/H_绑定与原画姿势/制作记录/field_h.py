"""Bounded influence fields. The garment sections, wrist, interphalangeal hinges and original support groups remain independent."""
from skeleton_h import *
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
def edges(q):
 a=np.sort(np.stack([q,np.roll(q,1,1)],-1).reshape(-1,2),axis=1)
 return np.unique(a,axis=0)
def lapmat(v,q):
 e=edges(q);d=length(v[e[:,0]]-v[e[:,1]])
 weights=1./np.maximum(d,.4)**1.226
 w=sp.coo_matrix((weights,e.T),shape=(len(v),len(v))).tocsr()
 w+=w.T
 return sp.diags(1./np.maximum(1.e-10,np.asarray(w.sum(1)).ravel()))@w
def diffusion(v,q,field,reps=24,a=.56):
 L=lapmat(v,q)
 for i in range(reps):field=field+a*(L@field-field)
 return field
def filter_rows(x,n=4):
 x=np.maximum(x,0)
 if x.shape[1]>n:
  drop=np.argpartition(x,-n,axis=1)[:,:-n]
  np.put_along_axis(x,drop,0.,axis=1)
 x[x<1.55e-5]=0.
 assert x.sum(1).min()>.001
 return x/x.sum(1)[:,None]
def skin_hand(b,k,a):
 sel=np.load(TMP/'masks.npz');v=a['v'];q=a['q'];ss=k[-1];suf='.'+ss;sg=1 if ss=='L' else -1
 w=b.a['hand'+suf];axis=unit(b.d('forearm'+suf))
 ids=np.zeros(len(v),'i')
 fields=['hand'+suf];axes=[];tips=[];ready=[]
 for i,(n,cn) in enumerate(zip(FNAMES,CNAMES)):
  use=sel[k+'|'+cn]>.01;ids[use]=i+1
  fields.extend([n+'.0'+str(j)+suf for j in range(1,4)])
  j0=n+'.01'+suf;j1=n+'.02'+suf;j2=n+'.03'+suf
  origin=b.a[j0];p=b.a[j1];top=b.a[j2]
  d=unit(b.d(j0));t=(v-origin)@d;tx=(v-p)@d;ty=(v-top)@unit(b.d(j1))
  T=(v-origin)-np.clip(t,0,length(b.d(j0)))[:,None]*d
  distance=length(T)
  if i==0:
   root=R(t,1.5,29.)*R((v-w)@(np.array([.71,.45,.54])*steps(sg)),3.,-12.)
   root=R(t,1.,32.)*R(distance,28.,8.)
  else:root=R(t,-13.,14.)*R(distance,17.,8.)
  axes.append((t,tx,ty));tips.append(distance)
  ready.append(root)
 D=np.stack(tips,1)
 # Find the surface patch adjacent to each web before diffusing the transitions.
 W=np.stack(ready,1)*np.exp(-.46*(D-D.min(1,keepdims=True)))
 base=np.zeros((len(v),len(fields)))
 total=W.sum(1)
 W/=np.maximum(1,total[:,None])
 for i,(t,tx,ty) in enumerate(axes):
  u=ids==i+1
  W[u]=0.;W[u,i]=1.
 base[:,0]=1.-W.sum(1)
 for i in range(5):base[:,i*3+1]=W[:,i]
 L=lapmat(v,q)
 x=base.copy()
 for _ in range(95):x+=.64*(L@x-x)
 y=base.copy()
 for _ in range(17):y+=.62*(L@y-y)
 base=mix(x,y,R((v-w)@axis,53.,87.))
 # Maintain a circular ring seat. The blind side of each fingertip retains its own hinge.
 for i,(t,tx,ty) in enumerate(axes):
  mask=(ids==i+1)
  gain=R(t,6.,19.8)*mask
  if i==0:gain=R(t,14.,26.)*mask
  base*=1.-gain[:,None]
  base[:,i*3+1]+=gain
 for i,(t,tx,ty) in enumerate(axes):
  j=3*i+1;mid=R(tx,-10.,10.5);dist=R(ty,-7.9,7.8)
  if i==3:mid=R(tx,-8.7,9.6)
  if i==0:mid=R(tx,-10.2,10.9)
  base[:,j+2]=base[:,j]*dist
  base[:,j+1]=base[:,j]*np.maximum(mid-dist,0)
  base[:,j]*=(1.-mid)
 # Feather the proximal surfaces around the interdigital web but keep the ring seat and distal hinges firm.
 blur=base.copy()
 for _ in range(72):blur+=.67*(L@blur-blur)
 depth=(v-b.tip['forearm'+suf])@b.B['hand'+suf][:,1]
 lateral=(v-b.tip['forearm'+suf])@b.B['hand'+suf][:,0]*sg
 prox=R(depth,99.,71.)
 prox=np.maximum(prox,R(lateral,14.,29.)*R(depth,95.,74.))
 if ss=='L':
  ring=mring=b.a['ring.01.L']+21.*unit(b.d('ring.01.L'))
  h=(v-ring)@b.B['ring.01.L']
  stay=R(abs(h[:,1]),8.,2.35)*R(length(h[:,[0,2]]),14.,9.2)
  prox*=1.-stay
 base=mix(base,blur,prox)
 base=filter_rows(base)
 f=R((v-w)@axis,-6.1,22.6)
 base*=f[:,None]
 result={fields[j]:base[:,j]for j in range(len(fields))}
 result['forearm.roll'+suf]=1-f
 return result
def body(v):
 x,y,z=v.T
 a=R(z,943.,1033.);b=R(z,1066.,1131.);c=R(z,1145.,1198.)
 return {'hips':1-a,'spine':a-b,'chest':b-c,'upper_chest':c}
def neck(v):
 x,y,z=v.T
 up=R(z,1370.,1408.)*R(y,89.,45.)
 head=R(z,1383.,1431.)
 head=np.maximum(head,R(z,1377.,1400.)*R(y,-19.,-42.))
 up=np.maximum(head,up)
 return {'upper_chest':1-up,'neck':up-head,'head':head}
def coat(b,v,q):
 x,y,z=v.T;X=abs(x)
 base=body(v)
 t=R(X,48.,139.)*R(y,-47.,7.)*R(z,1181.,1297.)
 # Shoulder seam to sleeve. At the axilla the side of the torso and inside sleeve are only mm apart.
 v1=(X-119.87)+.489*(1211.-z)
 sel=R(v1,-.6,5.1)*R(z,1300.,1192.)
 sel=R(X-(119.89-.512*np.maximum(1211.-z,0.)),.45,6.1)*R(z,1267.,1214.)
 # Resolve sections below the armpit by tracing connected branches.
 e=edges(q);m=1210.2
 allow=(z<m)
 e=e[allow[e].all(1)]
 g=sp.coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v)))
 ids=sp.csgraph.connected_components(g,directed=False)[1]
 good=np.unique(ids[(X>271)&(z<1021.)]);arm=np.isin(ids,good).astype(float)
 # Fallback for armpits with an unusually low fold.
 if np.any((arm>0)&(X<70)):
  m=1190.
  e=e[(z[e]<m).all(1)];g=sp.coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2)
  ids=sp.csgraph.connected_components(g,directed=False)[1];arm=np.isin(ids,np.unique(ids[(X>271)&(z<1021.)])).astype(float)
 seam=120.+.096*(1270.-z)
 sel=R(X-seam,-19.,36.)*R(z,1349.,1212.)*R(y,-60.,-13.)
 sel=np.where(z<m,arm,sel)
 # Wrist and elbow assigned in an oblique section, not by global height.
 mask=diffusion(v,q,np.stack([sel,t],1),85,.72)
 L=lapmat(v,q)
 for _ in range(160):mask+=.66*(L@mask-mask)
  # Suppress local noise on tight folds and keep the heraldry seated on the upper chest.
 shoulder=R(z,1180.,1222.)*R(X,129.,173.)
 lam=R(X,105.,152.)*R(z,1197.,1238.)
 sh=R(X+.225*(1288.-z),103.,195.)*R(z,1351.,1240.)
 arm=R(mask[:,0],.014,1.)
 arm+=lam*(sh-arm)*.923
 hold=1.-R(y,-16.,-52.)*R(X,131.,109.)
 arm*=hold
 clav=R(mask[:,1],.07,.991)*(1-arm)*hold
 both=arm+clav
 for key in list(base):base[key]*=1.-both
 for ss,sg in zip(SIDE,[1,-1]):
  suf='.'+ss
  ca='clavicle'+suf;u='upper_arm'+suf;f='forearm'+suf;rr='forearm.roll'+suf
  base[ca]=(x*sg>0.)*clav
  v1=v-b.a[f];d=unit(unit(b.d(f))+unit(b.d(u)))
  axial=v1@d;rotax=v1@unit(b.d(f))
  g=(x*sg>0.)*arm
  W=R(axial,-95.,95.)
  twist=W*R(rotax,23.,152.)
  base[u]=g*(1.-W)
  base[f]=g*(W-twist)
  base[rr]=g*twist
 return base
def leg_region(b,v,q):
 x,y,z=v.T
 side=(x>-1)*1.
 # Blend through the seat but never across the inside of separate thighs.
 s=R(x,-58.,57.)
 h=R(z,960.,818.)
 s=s+(side-s)*R(z,848.,783.)
 h*=1.-.923*R(abs(x),55.,8.)*R(z,770.,848.)
 shin=R(z,594.,453.)
 shoe=R(z,159.,106.)
 d=body(v)
 for k in list(d):d[k]*=1-h
 for ss,g in zip(SIDE,[s,1.-s]):
  suf='.'+ss
  d['thigh'+suf]=h*g*(1.-shin)
  d['shin'+suf]=g*(shin-shoe)
  t=R(y,-60.,-104.)
  d['foot'+suf]=g*shoe*(1-t)
  d['toe'+suf]=g*shoe*t
 return d
def field(b,m,k):
 a=m[k];v=a['v'];q=a['q'];n=k[:2];suf=k[-2:];x,y,z=v.T
 if k==HEAD:return neck(v)
 if n=='02':return leg_region(b,v,q)
 if n=='03':return skin_hand(b,k,a)
 if n=='04':return 'ring.01.L'
 if n=='05':return coat(b,v,q)
 if n=='06':return 'hips'
 if n=='07' or n=='09':return 'forearm.roll'+suf
 if n=='08':
  avg=body(v.mean(0,keepdims=True))
  return {k:np.full(len(v),w[0])for k,w in avg.items()}
 if n=='10':return body(v)
 if n in ('11','12','13','14'):
  f=R(z,159.,106.);t=R(y,-60.,-104.)
  return {'shin'+suf:1-f,'foot'+suf:f*(1.-t),'toe'+suf:f*t}
 if int(n)>=15:return 'head'
 raise ValueError(k)
class Binder:
 def __init__(self,m,b):
  self.m=m;self.b=b;self.weights={}
 def store(self,k,w,limit=4):
  if isinstance(w,str):w={w:np.ones(len(self.m[k]['v']))}
  f={kk:v for kk,v in w.items() if np.any(v>0.)}
  assert all(kk in self.b.n for kk in f),k
  vv=np.stack(list(f.values()),1)
  assert abs(vv.sum(1)-1.).max()<1e-5 and vv.min()>-1e-7,(k,vv.min(),vv.sum(1).min(),vv.sum(1).max())
  U=filter_rows(vv,limit)
  self.weights[k]={kk:U[:,i] for i,kk in enumerate(f) if U[:,i].max()>0}
 def init(self):
  for k in self.m:self.store(k,field(self.b,self.m,k))
  return self
 def save(self,path=TMP/'weights0.npz'):
  np.savez(path,**{k+'|'+key:v.astype('f')for k,w in self.weights.items() for key,v in w.items()})
  return self
 def load(self,path=TMP/'weights0.npz'):
  self.weights={k:{}for k in self.m}
  with np.load(path)as d:
   for u in d.files:
    k,n=u.split('|');self.weights[k][n]=d[u].astype(float)
  return self
 def array(self,keys=None):
  if keys is None:keys=list(self.m)
  v=[];ids=[];w=[];index={};n=0
  for k in keys:
   o=self.m[k];kv=self.weights[k];p=o['v']
   v.append(p);u=sp.csr_matrix(np.stack(list(kv.values()),1))
   r=np.arange(len(u.data))-np.repeat(u.indptr[:-1],np.diff(u.indptr))
   size=(len(p),max(4,int(max(r))+1));i=np.zeros(size,'i');wt=np.zeros(size,'d')
   rows=np.repeat(np.arange(len(p)),np.diff(u.indptr))
   i[rows,r]=np.array([self.b.n[name] for name in kv])[u.indices]
   wt[rows,r]=u.data
   ids.append(i);w.append(wt)
   index[k]=slice(n,n+len(p));n+=len(p)
  return np.vstack(v),np.vstack(ids),np.vstack(w),index
if __name__=='__main__':
 m=read('H');b=Skeleton().core(m);bd=Binder(m,b).init().save()
 for i in [0,1,2,5,6,14,19]:
  k=list(m)[i];print(k,{n:int(v.sum())for n,v in bd.weights[k].items()})
