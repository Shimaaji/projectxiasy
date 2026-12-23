from testgeo import *
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d
H=np.array([0,38,82,120,175,220,262,323,400,460,510,565,603,631,671,704,740,772,805,835,865,892,920,942,958,971,981,989,994,997,999,1000],float)
# Radius, depth, angular extent and half-profile are fitted to horizontal Tripo slices.
WIDTH=[246,252,262,270,275,276,274,265,244,228,216,206,198.7,194.5,189,185,181,177,174,170,164,155.6,143,128,113,99,83,65,51,38,23,9]
BACK=[168,185,195,202,205,204,199,189,176,167,160,154,152,152,153,155,160,163,165,165,160.7,152,137,117,99,82,67,49,34,23,9,-3]
EDGE=[70,70,70,70,77,78,78,79,63,46,31,12,-4,-10,-23,-32,-49,-78,-111,-124,-120,-117,-108,-99,-86,-75,-67,-53,-40,-32,-22,-15]
ANG=[53,53,52,51,51,50,50,51,55,60,66,74,80.5,86,92,96.5,103,111,119,124,124,124,124,124,123,122,122,121,120,118,118,118]
THICK=[14,14.5,18.4,19,21,22,23,24,24.5,25,26,27,28,27,25,21,16,10.5,9.2,8.5,7.4,7,6.7,6.4,6.25,6.2,6.2,5.9,5.6,4.9,3.7,2.5]
# Additional clearance derived from shoulder and blade sections, expressed in head scan units.
SWEEP=[101,99,97,96,92,90,89,83,72,65,60,47,35,23,9,3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
levels=np.array([WIDTH,BACK,EDGE,ANG,THICK,SWEEP]).T
coef=PchipInterpolator(H,levels)
def table(z):return np.moveaxis(coef(np.clip(z,0,1000)),-1,0)
def shiftZ(z):
 # do not stretch the cranium; distribute the added length below the nape only
 return 695+.49*z-71*ramp(z,644,0)
def surf(u,z,dep=0,normal=False):
 w,cy,ed,arc,th,sw=table(z)
 tht=arc*pi/180
 b=u*tht;st=np.sin(b);ct=np.cos(b)
 aa=w/np.sin(np.minimum(tht,pi/2));cc=(cy-ed)/(1-np.cos(tht))
 xx=st*aa;yy=cy-cc*(1-ct)
 N=unit(xyz(st/aa,ct/cc,0))
 # broad inner curve at the occiput, softer than a cylinder
 bulge=2.15*ramp(z,730,395)*np.sin(b*2.1)**2
 xx+=N[...,0]*(bulge+dep);yy+=N[...,1]*(bulge+dep)
 # split at the crown; avoid changing the rest of the hair height
 zz=z-3.4*ramp(z,958,996)*np.exp(-((xx-2)/15.8)**2)
 out=xyz(xx*.49,10+(yy+sw)*.49,shiftZ(zz))
 if normal:return out,N
 return out
def make_lock(m,name,g,kind,side=0,region='',**kwargs):
 # section ring starting at the left crease; first semicircle is outward
 h,w=g.shape[:2];v,q=squaremesh(g,caps=(True,True))
 v,q=formfix(v,q)
 # consistently keep root at v=1 and tip at v=0 in the strand shader
 centre=g.mean(1);arclen=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
 line=1-arclen/arclen[-1];u=np.linspace(0,1,w+1)
 uv=uvgrid(h,w);uv[:,:,1]=np.interp(uv[:,:,1],np.linspace(0,1,h),line)
 uv=np.vstack([uv,np.zeros((w,4,2))])
 for j,ix in enumerate(q[-w:]):
  pts=ix[ix<h*w];k=pts[0]//w
  uv[-w+j]=np.c_[np.arange(4)/3,np.full(4,line[k])]
 p=np.c_[np.tile(u[:-1],h),np.repeat(line,w)]
 p=np.vstack([p,[.25,1.],[.25,0.]])
 T=unit(np.gradient(centre,axis=0));tn=np.vstack([np.repeat(T,w,axis=0),T[0],T[-1]])
 m.add(name,'hair',v,q,flowUV=uv,flowfield=p,tan=tn,length=arclen[-1],cols=w,rows=h,kind=kind,zone=region,side=side,**kwargs)
def root_z(last,tip,spec=None):
 a=np.array([998.4,997.9,997,995.8,994,991.9,989.5,986.5,983,979,974,968,961,954,946,937,927,916,904,892,878,863,847,831,814,797,779,760,741,722,704,688,672,656,640,624,608,592,576,560,543,526,509,492,475,458,441,424,407,390,373,356,339,322,305,288,271,254,237,220,203,186,169,152,135])
 b=np.linspace(127,tip,15);b=tip+(b-tip)**1.45/(127-tip)**.45
 return np.r_[a[a<=last],b]
def main_path(z,i,side):
 # separation lines are measured in the broadest portion of the curtain
 bd=[-.177,.177,.375,.568,.741,.858,1.]
 l,r=bd[i],bd[i+1]
 ma=(l+r)*.5 if i else 0.
 half=(r-l)*.5
 # centre strip behind head is really about the width of its neighbours
 if i==0: half=.092
 if i==1:ma=.192;half=.100
 if i==2:ma=.392;half=.1
 if i==3:ma=.583;half=.091
 if i==4:ma=.747;half=.073
 if i==5:ma=.91;half=.09
 drop=ramp(z,700,253);fall=ramp(z,327,115)
 i0=ma
 if i!=0:ma=ma+([-0.,-.018,-.031,-.052,-.047,.013][i])*drop
 # static silhouettes with small uneven ends
 taperStart=[118,131,150,174,201,236][i]
 end=z.min()
 if i==0:
  ma=np.zeros_like(z);half=half+.04*drop
 else:
  # non-overlapping corridors, drifting apart towards the outer two locks
  lower=[.134,.316,.50,.675,.814,1.]
  upper=[.092,.292,.492,.674,.820,1.]
  a=upper[i-1]+(lower[i-1]-upper[i-1])*drop
  b=upper[i]+(lower[i]-upper[i])*drop
  ma=.5*(a+b);half=.5*(b-a)
 # gently break the outer flow around each hip
 tipGoal=[0,.063,.242,.426,.626,.805][i]
 ma=ma+(tipGoal-ma)*ramp(z,end+104,end)**1.9
 k=np.clip((z-end)/(taperStart-end),0,1)
 rate=1-(1-k)**(1.69+.27*np.cos(i*2))
 if i==5:
  ma+=.044*ramp(z,405,270)*ramp(z,86,215)
  rate*=1-.38*ramp(z,446,304)*ramp(z,60,159)
 if i==4:rate*=1-.27*ramp(z,365,227)*ramp(z,67,155)
 if i>0:ma*=side
 ma+=.0024*np.sin(z/116+.9)*ramp(z,985,830)+side*.003*ramp(z,160,54)
 half*=np.maximum(.012,rate)*.987
 return ma,half,rate
def long_hair(m):
 for i in range(6):
  for side in ([0] if i==0 else [-1,1]):
   end=[0,1.8,8,13,32,58][i]+[0,3.4,2.4,3.5,3.1,6.][i]*(side>0)
   z=root_z(998.4,end)
   cen,w,r=main_path(z,i,side)
   # angular lamina section softened at the folds
   n=[24,20,20,18,16,14][i]
   th=np.arange(n)*2*pi/n
   along=-np.cos(th)
   u=cen[:,None]+along[None,:]*w[:,None]
   thick=table(z)[4]
   # a slightly flattened lenticular cross-section with a soft centre ridge
   cross=np.sign(np.sin(th))*abs(np.sin(th))**.66
   depth=-.49*thick[:,None]+(.486*thick*np.maximum(.038,r**.56))[:,None]*cross
   depth+=r[:,None]*ramp(z,980,800)[:,None]*(.55*np.cos(u*38+z[:,None]/142)+.76*np.sin(11*u+z[:,None]/156))
   g=surf(u,z[:,None],depth)
   g[13:52]=gaussian_filter1d(g,1.36,axis=0)[13:52]
   key='.C' if side==0 else ('.L' if side==1 else '.R')
   make_lock(m,f'21 长发 {i+1:02}'+key,g,'fall',side,'后发',stripe=i)
def inside(m):
 # inner drape follows the same sections, on a separate inset surface
 z=root_z(920,117)
 z=np.r_[z[z>166],155,143,130,123,119,117]
 u=np.linspace(-.996,.996,110)
 # a fine serration on the buried edge, following the terminations of the individual outer locks
 limit=1.-.22*ramp(z,415,210)-.133*ramp(z,229,133)
 U=u[None,:]*limit[:,None];Z=z[:,None]+np.zeros_like(U)
 Z+=(33*np.abs(U)**1.7+6*np.cos(U*38))*ramp(Z,247,117)
 th=table(Z)[4]
 G=surf(U,Z,-th-3.55)
 # Hairline at the sides of the crown is hidden behind the outer bands.
 v,q=squaremesh(G,wrap=False);q=q
 m.add('20 后发内层','hair',v,q,kind='inner',zone='内层',rows=len(G),cols=G.shape[1],flowUV=uvgrid(len(G),G.shape[1],wrap=0)*[1,-1]+[0,1],flowfield=np.stack([(U.ravel()+1)*.5,(Z.ravel()-117)/803],1),tan=unit(np.gradient(G,axis=0).reshape(-1,3)))
def backset():
 m=Model();long_hair(m);inside(m);return m
def testshot(m,tag):
 v,q,cc=m.flatten()
 save(tag,np.hstack([show(v,tris(q),510,860,az=a,center=(0,30,898),height=628) for a in [0,90,180]]))
if __name__=='__main__':
 m=backset();m.dump('back')
 m.load('core','cloth','foot','trim','express')
 test(m);testshot(m,'backtest')
