"""Blink design. The eyelid margin remains a thin open strip under a sculpted lash.
An explicit sampling offset is used for the pupil highlight and painted iris.
"""
from basis_h import *
from face_h import face_y
from intersect_h import inspect
from scipy.interpolate import PchipInterpolator as Spline,CubicSpline
from scipy.ndimage import gaussian_filter1d
def border(q):
 a,b=np.unique(np.sort(np.stack([q,np.roll(q,-1,axis=1)],-1).reshape(-1,2),1),axis=0,return_counts=True);return np.unique(a[b==1])
def objects(m):return [HEAD]+list(m)[41:61]
def arc(x,s):return 1468.43+.0143*(x-41.9)**2+.058*(x-41.9)+.0023*(x-42.)**2*R(x,48.,65.)+(0 if s>0 else -.668)
def boundary(m,side):
 a=m[HEAD];v=a['v'];q=a['q'][np.load(TMP/'masks.npz')['headmat']==1];q=q[v[q].mean(1)[:,0]*side>0]
 P=v[border(q)].copy();P[:,0]*=side;P=P[P[:,0].argsort()]
 x,y,z=P.T
 up=z>1474.7+.078*(x-21)+(0. if side>0 else -.67)
 up[[0,-1]]=True;down=~up;down[[0,-1]]=True
 def sample(idx,name):
  p=P[idx].copy()
  return lambda X:Spline(p[:,0],p[:,name])(np.clip(X,x[0],x[-1]))
 return *(sample(j,n)for n in [2,1] for j in [up,down]),q
def feasible(v2,q,original,minval=.022):
 # For fixed horizontal coordinates the signed x/z area is linear in the lid displacement.
 # Enforce a positive lower bound for both triangulations, hence throughout interpolation.
 f=np.vstack([tris(q),tris(np.roll(q,1,axis=1))])
 x=v2[f,0];grad=np.roll(x,1,axis=1)-np.roll(x,-1,axis=1)
 goal=minval*(grad*original[f,2]).sum(1)
 assert np.all(goal>0)
 current=v2[:,2]
 wt=np.ones(len(v2));wt[border(q)]=.47
 df=grad*wt[f];den=(df*grad).sum(1);eps=1e-7
 for i in range(3760):
  res=goal-(grad*current[f]).sum(1)
  bad=np.where(res>eps)[0]
  if not len(bad):break
  for j in bad:
   ids=f[j];step=goal[j]-grad[j]@current[ids]
   if step>0:current[ids]+=df[j]*(step/den[j]) * 1.53
 assert ((grad*current[f]).sum(1)>.011/minval*goal).all(),(res.max(),i)
def shut(m,save,side,ratio=.081):
 s=side
 top,low,front,back,white=boundary(m,side)
 v=m[HEAD]['v'];q=m[HEAD]['q']
 x,y,z=v.T;x=x*s
 near=(y<-38.)&(x>9.)&(x<78.)&(z>1437.)&(z<1514.)
 v2=save.get(HEAD,v.copy());X=x[near];Z=z[near];Y=y[near]
 D=low(X);U=top(X)
 mid=.5*(D+U)
 extent=np.maximum(4.95,.5*(U-D));D=mid-extent;U=mid+extent
 Zc=arc(X,s)
 lift=np.clip(Z,D,U)
 # Keep the very small central quads affine. Preserve the curved eyelid silhouette at the boundary.
 centre=1468.43+.058*(X-41.9)+(0 if side>0 else -.668)
 smooth=R(abs(X-42.),13.,5.65)*R(abs(Z-mid),8.97,1.13)
 core=centre-(1.-ratio)*(1474.88+(0. if s>0 else -.67))
 Zc+=smooth*(core+(1.-ratio)*mid-Zc)
 # The corners are pinned in x. Upper and lower arcs close toward the same curved centreline.
 gate=R(X,10.,21.2)*R(X,76.5,64.2)*R(Z,1438.,1464.)*R(Z,1511.,1485.5)
 dz=gate*(Zc-mid-(1-ratio)*(lift-mid))
 factor=-.154+.033*R(X,38.,65.)
 ref=.5*(front(X)+back(X))
 d=front(X)-back(X)
 rem=(Z-mid)/np.maximum(U-D,1.)
 # Close over a gently convex eye surface so the white rim stays seated.
 eye1=ref+factor*(Zc-mid)+d*rem*ratio
 eye2=ref+d*rem
 correction=ga((Z-lift),5.)*R(X,19.,26.)*R(X,66.,60.)
 Ynew=Y+dz*factor+gate*correction*(eye1-eye2-factor*(Zc-mid-(lift-mid)*(1-ratio)))
 inside=R(X,19.,28.)*R(X,66.,61.)*ga((Z-lift),5.)
 Ynew+=inside*(1.-ratio)*(eye2-Y)
 v2[near,2]=Z+dz;v2[near,1]=Ynew
 old=v2[:,2].copy();feasible(v2,q[((x>8.)&(x<75.)&(y<-53.)&(z>1442.)&(z<1507.))[q].all(1)],v)
 v2[:,1]-=.145*(v2[:,2]-old)
 save[HEAD]=v2
 skin=dict(m[HEAD],v=v2)
 def position(k):
  v=m[k]['v'];x,y,z=v.copy().T;x*=s
  d=x-42.;v0=arc(x,s)
  if '虹膜' in k:
   z=v0+ratio*(z-.5*(top(x)+low(x)))
   dep=.139+.028*ga(d,10.)
  elif '上眼线' in k:
   t=np.tile(np.linspace(0,1.,10)[:,None],(1,96)).ravel()
   amp=(.078+.922*R(x,20.,36.)**.64)*(.024+.976*R(x,71.24,62.)**.76)
   w=amp*(2.67+1.26*R(x,42.,60.))
   z=v0+w*(t-.48)-1.45*R(x,64.,71.)-.35*ga(x-64.,3.)+1.33*R(x,64.,71.)
   z-=R(x,65.,71.)*1.75
   dep=1.11+(.89+1.55*R(x,53.,64.))*ga(t-.34,.81)
  elif '上睑褶' in k:
   h=np.repeat(np.linspace(-1.,1.,4),42)
   z=v0+.27*h*R(x,22.,33.)*R(x,62.,56.)+6.7+1.73*ga(x-43.,16.)
   dep=.24
  elif '眼尾' in k:
   h=np.repeat(np.linspace(0.,1.,7),33);a=np.tile(np.linspace(0.,1.,33),7)
   x=x-1.12*R(a,.68,1.)
   z=arc(x,s)-1.2+2.9*a+1.485*(h-.52)*np.sin(np.pi*a)
   dep=4.67+1.23*a
  elif '睫羽'in k:
   a=np.tile(np.linspace(0.,1.,20),7);h=np.repeat(np.linspace(0.,1.,7),20)
   x=x+1.4*a
   z=arc(x,s)+.92+2.5*a+.72*h*(1.-a)
   dep=.86+1.21*a
  elif '下眼线'in k:
   h=np.repeat(np.linspace(-1.,1.,4),57)
   z=v0-.64+.22*h*R(x,27.,36.)*R(x,64.,59.)
   dep=.38
  elif '下睫'in k:
   a=np.tile(np.linspace(0.,1.,10),4);h=np.repeat(np.linspace(0.,1.,4),10)
   i=int(k[6]);z=v0-.52-(1.8+.401*i)*a+.33*h*(1-a)
   dep=.76
  t=np.c_[s*x,z]
  y=face_y(skin,t)-dep
  return np.stack([s*x,y,z],1)
 for k in objects(m)[1:]:
  if (k.endswith('.L'))==(s>0):save[k]=position(k)
def keyframes(m):
 shapes={}
 for s in (1,-1):shut(m,shapes,s)
 return shapes
def checks(m,save,steps=17,split=0,show=True):
 every=[]
 for t in np.linspace(0.,1.,steps):
  sample={k:dict(a,v=a['v']+(save.get(k,a['v'])-a['v'])*t)for k,a in m.items()if k==HEAD or 15<=int(k[:2])<=26}
  r=inspect(sample,split,False)
  if len(r):
   if show:print(round(t,4),';'.join('%s/%s · %d'%(a,b,len(X))for (a,b),(X,_,_) in r.items()if not b.endswith('.R')))
   every.append((t,r))
 return every
if __name__=='__main__':
 m=read('H');u=keyframes(m)
 np.savez(TMP/'lid.npz',**u)
 checks(m,u)
