from parts import *
def eye_curve(t):
 # coordinates measured from the dedicated front head plate in scan units
 x=62.6+31.2*np.cos(t)
 s=0.5+np.cos(t)*.5
 z=738.+4.9*s+np.where(np.sin(t)>=0,13.8,-16.5)*np.abs(np.sin(t))**1.28
 return x,z
def eye_y(x,z):
 return -144.6+.327*(x-31.4)-5.24*(1-((x-62.6)/31.2)**2)+.012*(z-740.2)**2-.116*(z-740.2)
def eye_rings(v,q):
 # Remove the inward funnel and its trapped faces, retaining outer orbital loop.
 b=np.array([53,480])
 for i in range(5):
  q=q[~np.isin(q,b).any(1)]
  bs=[l for l in boundary(q) if abs(v[l,0].mean())>30 and len(l)>10]
  b=np.hstack(bs)
 pids=[]
 for l in bs:
  s=np.sign(v[l,0].mean())
  p=v[l].copy();x=abs(p[:,0]);z=p[:,2]
  t=np.unwrap(np.arctan2((z-737.7-.08*(x-62.6))/25.,(x-62.6)/38.))
 
  sign=np.sign(np.median(np.diff(t)))
  unif=np.arange(len(t))*2*pi*sign/len(t)
  t0=unif+np.median(t-unif);t1=t0*.54+t*.46
  # ensure the inner and outer corners coincide with a lid vertex
  t2=np.unwrap(t1);knots=[]
  for k in np.arange(-6,7)*pi:
   j=np.argmin(abs(t2-k))
   if abs(t2[j]-k)<.19:knots.append((j,k-t2[j]))
  for j,bias in knots:t2+=bias*np.exp(-.5*((np.arange(len(t))-j)/1.42)**2)
  x,z=eye_curve(t2)
  mid=xyz(s*x,eye_y(x,z),z)
  border=p*.81+(np.roll(p,1,0)+np.roll(p,-1,0))*.095
  v[l]=border
  inner=mid.copy()
  inner[:,0]+=s*np.cos(t2)*1.1
  inner[:,1]-=1.29
  inner[:,2]+=np.sin(t2)*1.26
  ledge=mid.copy();ledge[:,1]-=.54
  ledge[:,0]+=.19*s*np.cos(t2);ledge[:,2]+=.28*np.sin(t2)
  rim=.54*inner+.46*border;rim[:,1]-=.60
  v,q,ix=tail(v,q,l,[rim,inner,ledge,mid])
  base=len(q)
  rows=[]
  for r in [.92,.77,.59,.4,.21]:
   a=62.6+(x-62.6)*r;h=740+(z-740)*r
   rows.append(xyz(s*a,eye_y(a,h),h))
  v,q,j=tail(v,q,ix,rows)
  idx=len(v);v=np.vstack([v,[s*62.6,eye_y(62.6,740),740]])
  q=np.vstack([q,np.stack([np.roll(j,-1),j,np.full(len(j),idx),np.full(len(j),idx)],axis=1)])
  pids.append([int(s),base,len(q)])
 lens=np.r_[0,(3+(q[:,2]!=q[:,3]).astype(int)).cumsum()]
 return v,q,[(s,int(lens[a]),int(lens[b])) for s,a,b in pids]
def guided_face(v):
 # match the high-density front surface only on exposed areas. Limit the high/low expression drift.
 if (TMP/'faceref.npy').exists():z=np.load(TMP/'faceref.npy')
 else:
  a=np.load(TMP/'h_high.npz');p=project(a['v'],1380,1920,0,0,(0,0,818),460)
  ii,z,w=zrender(p,a['f'],1380,1920)
  np.save(TMP/'faceref.npy',z)
 x,y,h=v.T;px=(x*1920/460+689.5).astype('f');py=(959.5-(h-818)*1920/460).astype('f')
 Z=cv2.GaussianBlur(z,(0,0),5.5)
 sample=cv2.remap(Z,px,py,cv2.INTER_LINEAR).ravel()

 dx=(-sample-y)
 band=ramp(h,614,645)*ramp(h,741,702)*ramp(abs(x),76,14)*ramp(y,-97,-137)*ramp(abs(dx),24,14)
 band*=1-1.*ramp(abs(h-660),14,4)*ramp(abs(x),32,19)
 dh=np.clip(dx,-11.,11.)*.223*band
 v[:,1]+=dh
 writej(TMP/'fitnote.json',dict(affected=int((abs(dh)>.02).sum()),max_shift_mm=float(np.max(abs(dh))*.49*K*1000)))
 return v
