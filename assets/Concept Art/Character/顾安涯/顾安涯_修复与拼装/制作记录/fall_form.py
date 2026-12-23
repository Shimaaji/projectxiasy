"""Re-topology of the upper and rear mass. Horizontal rings follow radial
measurements of the registered scan. The open splits are cut into the grid."""
from high_sample import *
from testgeo import test
from high_form import headview
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from collections import defaultdict
# Cross-sections as a function of height in registered head space.
def front_limit(z):
 a=[360,395,437,457,475,490,510,542,567,590,612,632,653,674,692,716,732,744,760,777,795,823,853,878,900,921,936,944,948,951,955,960]
 b=[56,58,61.5,62.8,64.,67.,73.,80.,84.,88.,90.8,93.,95.,96.,97.3,100.,103.,106.,111.,118.,124.,130.,134.,136.,139.,143.7,149.7,155.6,161.,168.,180.,180.]
 return curve(z,a,b)
def topcap(v0,inner):
 n=len(v0)//4
 assert n*4==len(v0)
 g=np.arange((n+1)**2).reshape(n+1,n+1)
 q=squaretopo(n+1,n+1,False)
 # Tie the axis of the width of the grid to the central part.
 rim=np.r_[g[0,:-1],g[:-1,-1],g[-1,:0:-1],g[:0:-1,0]]
 rim=np.roll(rim,-n//2)
 m=g.size;ids=g[1:-1,1:-1].ravel()
 xy=np.zeros((m,2));xy[rim]=v0[:,:2]
 row,col=edges(q)[0].T
 a=sparse.csr_matrix((-np.ones(len(row)),(row,col)),shape=(m,m));a=a+a.T
 b=a+sparse.diags(-a.sum(1).A1)
 xy[ids]=spsolve(b[ids][:,ids],(-b[ids]@xy))
 h=topz(*xy.T)
 t=topz(*v0[:,:2].T)
 # Fit the boundary without altering the sampled crown.
 offset=np.zeros(m);offset[rim]=v0[:,2]-t
 offset[ids]=spsolve(b[ids][:,ids]+sparse.eye(len(ids))*.43,-b[ids]@offset)
 peak=xyz(xy[:,0],xy[:,1],h+offset)
 peak[rim]=v0
 return peak,q,rim
def maskgeo(u,z):
 # Sides follow the hair from the high scan down to the beginning of the shoulder.
 u,z=np.broadcast_arrays(u,z)
 th=front_limit(z);t=th*u
 hi=radial(z,t)
 # Suppress the small spikes introduced by the triangulated scan.
 sections=(radial(z,t-1.85)+radial(z,t+1.85))*.5
 hi=.64*hi+.36*sections
 s=xyzr(t,hi,z)
 return s
def outer(u,z):
 u,z=np.broadcast_arrays(u,z)
 T=abs(u);side=np.sign(u)
 # High-poly crown and flanks.
 a=maskgeo(u,np.maximum(z,383.))
 ax,ay=a[...,:2].transpose(*range(a.ndim-1),a.ndim-1).reshape(-1,2).T
 xh,yh=ax.reshape(z.shape),ay.reshape(z.shape)
 # Natural fall towards the centre, with a wide shoulder and slight deflection.
 levels=[-37,0,62,123,179,223,290,340,392,434,480,531,579,620]
 width=curve(z,levels,[225,232,239,246,249,247,244,240,238,231,221,211,202,193])
 back=curve(z,levels,[161,168,190,201,206,205,198,191,185,181,174,166,157,153])
 fr=curve(z,levels,[119,118,116,114,114,115,113,110,103,96,85,46,1,-25])
 ang=curve(z,levels,[.74,.76,.81,.88,.87,.86,.86,.86,.89,.94,1.08,1.24,1.38,1.49])
 XX=width*np.sin(u*ang)/np.sin(ang)
 YY=back-(back-fr)*((1.-np.cos(u*ang))/(1.-np.cos(ang)))**1.08
 d=R(z,526.,365.)
 x=xh*(1-d)+XX*d;y=yh*(1-d)+YY*d
 y+=R(z,589.,457.)*(1.-d)*(6.+2.*T)
 x+=np.sign(u)*R(T,.6,1.)*(15.35*G(z-472.,47.)-2.37*G(z-535.,25.))
 # A few shallow varied ridges give the broad mass a continuous highlight.
 y+=R(z,698,436)*(1.7*np.sin(u*23.+.0075*z-.4)+1.04*np.sin(u*41.+.002*z))
 return xyz(x,y,z)
def skins(u,z):
 ps=outer(u,z)
 x,y,z=np.moveaxis(ps,-1,0);u,z=np.broadcast_arrays(u,z)
 th=front_limit(z)*u;t=th*pi/180
 # Variable thickness, including the return by the ears and the nape.
 r=np.hypot(x,y+15.)
 skull=radial(z,th,'skull')
 thk=curve(z,[0,160,330,445,535,628,730,772,819,895,935,955],
            [21,33,39,43,46,49,29,13,8.3,8.2,10.2,10.])
 T=np.abs(u)
 arc=np.minimum(np.maximum(2.8,r-skull-3.8),thk)
 arc=arc*(1-R(z,765.,677.))+thk*R(z,765.,677.)
 # Back over the shoulder seam.
 angle=t*(1.-.49*R(z,668.,445.))
 thickness=arc*(1.-(.46+.17*R(z,740.,502.))*R(T,.74,1.)*R(z,797.,610.))
 dx=-np.sin(angle)*thickness;dy=-np.cos(angle)*thickness
 X=x+dx;Y=y+dy
 jacket=face(X,z,'coat_b')
 # The front edge of the mantle never goes through the coat.
 floor=curve(z,[375,419,454,489,508,519,548,588,640],[126,132,129,121,114,110,101,89,72])-T**2*curve(z,[389,461,502,539,591,640],[57,56,59,79,85,95])
 minimum=np.maximum(np.minimum(jacket+6.,floor+9.),floor+1.5)
 # Blend a smooth shoulder guard across adjoining rows.
 Y+=R(z,634.,521.)*R(z,295.,369.)*np.maximum(0.,minimum-Y)
 Y+=7.7*R(T,.6,.91)*G(z-472.,45.)
 delta=np.maximum(Y-y+5,0.)*R(z,735.,574.)
 y+=delta
 # Ease the outer boundaries over the return.
 return xyz(x,y,z),xyz(X,Y,z)
class Shell:
 def __init__(self):
  self.v=[];self.q=[];self.groups=defaultdict(set)
  self.centers=[];self.offs=[];self.sheet=[]
 def add(self,v):
  n=len(self.v);self.v.extend(v)
  return np.arange(n,n+len(v))
 def quad(self,q,which):
  self.q.extend(q); self.sheet.extend([which]*len(q))
 def save(self,m):
  v=np.array(self.v);q=np.array(self.q)
  # Smooth the shared parts of the arch and redistribute the quad rows.
  mix=R(v[:,2],912.,946.)*R(v[:,2],991.,964.)
  mix[np.unique(q[np.array(self.sheet)==2])]*=.43
  mix[np.unique(q[np.array(self.sheet)==3])]*=.43
  v=lap(v,q,mix*.49,6)
  # Restore the convex transverse line at the swept forehead.
  w=np.zeros(len(v));w[np.unique(q[np.isin(self.sheet,[20,21])])]=1.
  w*=R(v[:,2],785.,822.)*R(v[:,2],954.,937.)
  v=lap(v,q,w*.47,5)
  # A broad, low-contrast crest traverses the front panel. Match the original
  # downturn at eye height. Keep the corner at the wishbone soft.
  x,y,z=v.copy().T
  u=abs(x)
  shell=R(-y,66.,114.)
  gap=R(z,783.,842.)*R(z,921.,867.)
  side=G(u-111.,19.)*shell
  X=R(u,62.,103.)*shell
  v[:,1]+=X*(5.2*G(z-798.,32.)+1.3*G(z-763.,14.)-4.6*G(z-860.,28.))
  v[:,1]-=G(z-936.,11.8)*G(x,61.)*10.9*shell
  shadow=R(z,971.,905.)*R(z,713.,779.)*shell
  u0=x/curve(z,[740,771,830,880,906,925,942,954],[114.,123.,119.,109.,98.,83.,51.,26.])
  # Fine folded relief follows the actual openings rather than parallel stripes.
  for j,(mid,tow,zd,span,depth) in enumerate([
   (-.819,-.61,792.,79.,1.55),(-.652,-.61,837.,73.,1.22),(-.37,-.409,816.,73.,1.7),
   (-.165,-.256,806.,85.,1.5),(.216,.235,825.,84.,1.9),(.528,.507,837.,86.,1.35),
   (.636,.512,890.,61.,1.23),(.837,.808,833.,82.,1.52)]):
   b=mid+(tow-mid)*R(z,810,928.)+.019*np.sin(z*.034+j*2.1)
   v[:,1]+=shadow*G(u0-b,.042)*depth*G(z-zd,span)
  # softly bring the centre lower and turn the two cheek strands independently
  v[:,2]-=2.63*G(x+3.,17.)*R(z,788.,750.)*R(z,721.,741.)*shell
  v[:,1]-=R(z,764.,716.)*G(z-716.,32.)*R(u,73.,91.)*shell*1.33
  # Preserve the acutely tapered tip and sharp part line, ease the two sides.
  t=np.zeros(len(v));t[np.unique(q[np.isin(self.sheet,[20,21,22,23,31])])]=1.
  t*=R(z,693.,711.)*R(z,897.,834.)*R(u,80.,109.)
  t*=1.-G(z-760.,20.)*.82
  for _ in range(2):v=lap(v,q,t*.41,1)
  v=place(v,'h')
  p=v[q]
  d0=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  if (d0*p[:,0]).sum()<0:q=q[:,::-1].copy()
  field=np.zeros((len(v),2));T=np.tile([0.,0.,-1.],(len(v),1))
  m.add('20 头顶与后发','hair',v,q,kind='mantle',zone='后发',tan=T,flowfield=field,flowUV=field[q],sheets=np.array(self.sheet),regions={k:np.array(sorted(g)) for k,g in self.groups.items()})
def main_band():
 # The hair first opens at the part over the bangs and stays joined at the back.
 Z=np.r_[961.,958.,955.,953.1,951.,949.,947.,944.,941.,937.,932.,926.,920.,np.arange(913.,775.,-7.),np.arange(773.,705.,-5.),np.arange(701.,577.,-8.),np.arange(576.,365.,-10.)]
 u=np.linspace(-1,1,129)
 g=np.stack(skins(u[None,:],Z[:,None]))
 g=gaussian_filter1d(g,.693,axis=1,mode='nearest')
 g=gaussian_filter1d(g,.76,axis=2,mode='nearest')
 r=(R(Z,758.,682.)*R(Z,358.,419.))[None,:,None,None]
 g[:,:,:,:2]+=r*(gaussian_filter1d(g[:,:,:,:2],2.32,axis=1,mode='nearest')-g[:,:,:,:2])
 g[:,:3,0]=g[:,:3,-1]=.5*(g[:,:3,0]+g[:,:3,-1])
 return g,Z,u
# The forehead joins the mantle along the scanned arch, then fans out.
# Each tip starts to separate exactly at its own row, never at the crown.
def full_fringe(sh,body):
 J=18;M=J-2
 u=np.linspace(-1.,1.,2*M+1);b=np.array(body)
 ends=[0,4,7,10,13,19,23,26,29,32]
 rag=np.array([-117.,-91.,-76.,-46.4,-18.4,29.,61.5,75.,93.,117.])
 startx=np.interp(np.arange(2*M+1),ends,rag)
 root=np.concatenate([b[:,J:2:-1,0],b[:,2:J+1,-1]],axis=1)
 rootv=np.array(sh.v)[root]
 # y follows the measured front, until it reaches the inside of the folded lip.
 r0=rootv[0];d0=rootv[1]-r0
 ts=np.linspace(0.,1.,24)[:,None];r=ts[1:]
 hw=1.-np.abs(u)
 y0=-r0[:,1]
 x=(1-r)*r0[:,0]+r*startx[None,:]
 z=(1-r)*r0[:,2]+r*837.
 F=face(x,z)
 F0=face(r0[:,0],r0[:,2])
 # Root recess below a rounded, taller central part. Fine regularity of the
 # dense FBX surface is retained, relief from isolated triangles is smoothed.
 dep=curve(z,[820,837,860,880,900,920,930,940,946,955],[201,201,199.4,196,189,177,167,149,137,125])
 env=dep-x*x*curve(z,[820,869,899,928,951],[.0044,.0045,.0047,.00485,.004])
 D=env+.43*np.clip(F-env,-6.,4.5)
 D+=np.exp(-((z-850.)/74.)**2)*1.2
 D=D*R(r,.01,.245)+y0*(1.-R(r,.01,.245))
 D-=G(r-.13,.122)*2.9*R(r,0.,.12)*R(abs(u),1.,.45)
 # Lead edge in front of the temples, with a softer transition at the ear.
 D+=R(abs(u),.65,.995)*R(r,.08,.86)*7.2
 W=R(r,0.,.46)
 delta=d0[None,:,:]*(1-W[:,:,None])+W[:,:,None]*xyz(-3.7*u[None,:],8.6+1.34*np.cos(x*.051),-.37+0.*x)
 A=xyz(x,-D,z);B=A+delta
 ROWS=np.stack([A,B])
 I=sh.add(ROWS.reshape(-1,3)).reshape(*ROWS.shape[:-1])
 I=np.concatenate([root[:,None,:],I],1)
 for j in range(2):
  sh.quad(I[j].ravel()[squaretopo(I.shape[1],len(u),False,reverse=(j==1))],20+j)
 sh.groups['前额发根'].update(I.ravel())
 frontwalls(sh,I,0,0,22)
 fringe_ends(sh,I[:,-1],np.stack([ROWS[0,-1],ROWS[1,-1]]),ends)
def frontwalls(sh,I,c0,c1,key):
 for side,(ci,k) in enumerate([(c0,0),(c1,-1)]):
  a,b=I[:,ci:,k];q=np.stack([a[:-1],a[1:],b[1:],b[:-1]],1)
  sh.quad(q if side==0 else q[:,::-1],key)
def fringe_ends(sh,root,g,ends):
 # Positions measured at z=805 and z=780, independently on each side.
 rim1=[-121.,-97.,-77.,-46.,-21.8,29.6,62.,72.,94.,122.]
 rim2=[-122.,-101.,-79.,-44.,-19.7,26.,57.,78.,95.,125.]
 tip=[-77.,-86.5,-48.7,-17.8,2.,24.5,91.0,105.2,81.6]
 low=[685.6,758.3,755.2,747.2,749.8,744.4,768.6,759.8,682.9]
 # split heights of the edge shared by each pair of adjoining locks
 d=[837.,797.,821.,790.,780.,800.,827.,797.,791.,837.]
 turn=[-7.,-3.,.5,-.75,1.,.71,1.8,1.7,6.]
 t0=np.arange(837.,737.,-3.)
 zlev=np.r_[t0,np.arange(t0[-1]-3.,678.,-3.)]
 zcut=[np.argmin(abs(zlev-f)) for f in d]
 zedge=zlev[zcut]
 xx=g[0,:,0];dx=g[1,:,0]-xx
 D0=-g[0,:,1];dD=g[1,:,1]+D0
 a1=np.interp(np.arange(len(xx)),ends,rim1);a2=np.interp(np.arange(len(xx)),ends,rim2)
 previous=None
 for j,(l,r) in enumerate(zip(ends[:-1],ends[1:])):
  zz=low[j]
  z=np.r_[zlev[zlev>zz+2.1],zz+.98,zz][:,None]
  cnt=r-l+1;C=np.linspace(0.,1.,cnt)[None,:];s=slice(l,r+1)
  # width and arch of tapered cards are independent of the tip curvature
  rootz=zedge[j]*(1.-C)+zedge[j+1]*C
  t=np.clip((rootz-z)/(rootz-zz),0.,1.)
  end=R(z,837,804)
  a=xx[s]+(a1[s]-xx[s])*end+(a2[s]-a1[s])*R(z,814,778)
  if j in [0,8]:
   f=.088*t+.21*t**1.97+.69*t**3.76
  elif j in [1,2,6,7]:
   f=.071*t+.18*t**1.96+.737*t**5.2
  else:f=.101*t+.237*t**1.72+.65*t**3.16
  # Vary each boundary independently, keeping the horizontal rings monotone.
  e0,e1=f[:,:1],f[:,-1:]
  bias=turn[j]*np.sin(t*pi)**2
  xl=a[:,:1]*(1.-e0)+tip[j]*e0+bias[:,:1]
  xr=a[:,-1:]*(1.-e1)+tip[j]*e1+bias[:,-1:]
  if j==0:
   xl=curve(z,[zz,699,720,747,767,784,805,837],[-77.4,-96.,-113.,-123.,-124.,-122.,-121.,-117.])
   xr=curve(z,[zz,699,720,747,767,784,795,805,837],[-76.7,-85.,-95.,-103.,-103.,-101.8,-99.1,-97.,-91.])
   xr=np.where(z>=zedge[1],a[:,-1:],np.where(z>=761,np.minimum(xr,a[:,-1:]-.137*(zedge[1]-z)),xr))
  if j==8:
   xl=curve(z,[zz,701,721,738,758,767,778,789,802,837],[81.3,92.,98.,102.,108.,106.7,102.5,97.1,94.,93.])
   xr=curve(z,[zz,699,720,747,767,784,805,837],[81.95,99.,116.,125.,127.,126.2,122.,117.])
   xl=np.where(z>=zedge[-2],a[:,:1],np.where(z>=774,np.maximum(xl,a[:,:1]+.12*(zedge[-2]-z)),xl))
  if j==1:
   xl=np.where(z>=zedge[1],a[:,:1],curve(z,[zz,768.,780.,789.,797.,810.],[-86.75,-95.,-99.8,-100.1,-99.,-96.]))
  if j==6:xr=np.minimum(xr,curve(z,[zz,778,789,797,802,837],[91.43,86.4,81.,76.,75.,75.]))
  if j==7:
   # The small open triangle at the outside of the left brow is intentionally higher.
   xl=np.where(z>=zedge[j],a[:,:1],curve(z,[zz,768,778,789,795,802,837],[104.9,97.4,90.6,84.,78.,74.,75.]))
   xr=curve(z,[zz,768,778,789,802,837],[105.65,104.46,99.,94.98,94.,93.])
   xr=np.where(z>=zedge[j+1],a[:,-1:],xr)
  x=xl*(1.-C)+xr*C
  rate=R(z,837.,808.)
  dep=curve(z,[676,689,704,721,742,750,758,768,785,805,822,837],
    [153.,158.,162.,166.,172.,177.,182.,189.,196.,200.,201.,201.])
  D=dep-x*x*curve(z,[676,700,719,745,758,781,811,837],[.00231,.00217,.00218,.00291,.00329,.00396,.00419,.00421])
  D+=.88*np.sin(x*.115)*R(z,804.,762.)
  D=D*rate+D0[s]*(1-rate)
  bulge=np.sin(C*pi)
  D+=bulge*R(z,838.,784.)*(1-t**2)*(3.8 if j in [0,4,8] else 2.38)
  # No change on shared edge vertices before a split.
  depth=(dD[s]*(1-rate)+rate*(9.1-.47*np.cos(x*.12)))*(1.-.979*t**2.11)
  inx=dx[s]*(1.-R(z,837.,828.))*(1.-t)
  F=xyz(x,-D,z);B=xyz(x+inx,-D+depth,z-.37*(1.-rate))
  rows=np.stack([F,B])
  a=[root[:,s]]
  c0=zcut[j];c1=zcut[j+1]
  for i in range(1,len(z)):
   if j and i<=c0:
    a.append(np.c_[previous[:,i,-1],sh.add(rows[:,i,1:].reshape(-1,3)).reshape(2,cnt-1)])
   else:a.append(sh.add(rows[:,i].reshape(-1,3)).reshape(2,cnt))
  I=np.stack(a,1);previous=I
  for layer in range(2):
   sh.quad(I[layer].ravel()[squaretopo(len(z),cnt,False,reverse=layer==1)],20+layer)
  frontwalls(sh,I,c0,c1,23+j)
  a,b=I[:,-1];sh.quad(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1),23+j)
  sh.groups['刘海 · %02d'%(j+1)].update(I[:,1:,:].ravel())
def build():
 sh=Shell();g,Z,u=main_band()
 n=g.shape[2];h=len(Z)
 body=[]
 for j,G in enumerate(g):
  rim=G[0,:-1]
  cap,qc,ix=topcap(rim,j)
  # Interior of the scalp lies below the external cap.
  if not j:upper=cap.copy()
  if j:
   cap[:,2]=upper[:,2]
   X,Y=cap[:,:2].T
   d=topz(X,Y)-cap[:,2]
   cap[:,2]-=(6.7+0.*d)*R(np.minimum.reduce([np.arange(len(X))%33,32-np.arange(len(X))%33,np.arange(len(X))//33,32-np.arange(len(X))//33]),0,3)
  ic=sh.add(cap)
  sh.quad(ic[qc] if j==0 else ic[qc[:,::-1]],10+j)
  sh.groups['顶区'].update(ic)
  ids=[np.r_[ic[ix],ic[ix[0]]]]
  for i in range(1,h):
   r=sh.add(G[i,:-1] if i<=2 else G[i])
   if i<=2:r=np.r_[r,r[0]]
   ids.append(r)
  idx=np.asarray(ids)
  body.append(idx)
  sh.quad(idx.ravel()[squaretopo(len(idx),n,False,reverse=(j==0))],j)
  sh.groups['耳侧左'].update(idx[3:,-12:].ravel())
  sh.groups['耳侧右'].update(idx[3:,:12].ravel())
 # Return down the two edges.
 full_fringe(sh,body)
 borders(sh,body[0][18:],body[1][18:])
 finish(sh,np.stack(body)[:,-1],u,Z[-1])
 return sh
def borders(sh,a,b):
 for side,i in enumerate([0,-1]):
  q=np.stack([a[:-1,i],a[1:,i],b[1:,i],b[:-1,i]],1)
  sh.quad(q if side==1 else q[:,::-1],2+side)
CUT=np.array([0,11,23,39,52,73,89,101,117,128])
# Split onsets deliberately independent of the tip lengths. In the side
# projection the inner points curve back earlier than the visible outer layer.
BEGIN=np.array([0,13,22,19,27,16,25,14,21,0])
TIPX=np.array([-168,-120,-86,-49.,-12.6,35.,83.,124.,159.])
TIPY=np.array([112.,129.,151.,175.,163.,173.,152.,141.,102.])
TIPZ=np.array([68.,28.,-1.7,19.8,-16.6,6.,30.,13.6,46.])
def finish(sh,root,u,z):
 g=np.array(sh.v)[root];R0=48
 rd=np.linspace(0,1,R0+1)
 t=1-(1-rd)**1.18
 mid=.5*(CUT[:-1]+CUT[1:])
 tab=np.arange(129)
 # A common moving frame keeps the split area continuous. Final offsets define
 # the asymmetry in the lower part, independent of the mirrored head scan.
 XS=PchipInterpolator(np.r_[0,mid,128],np.r_[-207.,TIPX,208.])(tab)
 lim=np.interp(tab,mid,TIPY)
 mv=np.interp(tab,mid,[12.,4.,-7.,-8.4,9.,17.,12.,1.,6.])
 xroot=g[:,:,0].mean(0)
 sway=(2*np.sin(tab*.091-.65)-4.*np.cos(tab*.027))
 lower=[]
 for j,(l,r) in enumerate(zip(CUT[:-1],CUT[1:])):
  S=t[:,None];p=np.linspace(0.,1.,r-l+1)[None,:];w=1-abs(2*p-1)
  sl=slice(l,r+1)
  ids=[root[:,sl]]
  # Change taper and break height from one side to the next.
  c0=BEGIN[j];c1=BEGIN[j+1]
  L,R1=(np.clip((S-t[c])/(1-t[c]),0.,1.) for c in (c0,c1))
  tl=(1-p)*L+p*R1
  curve0=R(S,.14,1.)
  z0=366*(1-S)+TIPZ[j]*np.maximum(0.,(tl-.31)/.69)**2.3
  rise=G(S-.49,.255)*S
  p0=g[0,sl];p1=g[1,sl]
  # Outermost width turns at the waist and rolls inwards near the hem.
  xorig=xroot[sl]
  dist0=(xorig[None,:]+(9.1*u[sl]+sway[sl])*np.sin(pi*S))
  pos=dist0+(XS[sl]-dist0)*S**4.35+rise*mv[sl]*1.77
  # Use the same basis at every shared boundary vertex.
  off=1.-(.43*tl**2.68+.565*tl**5.42)
  xp0=pos[:,[0,-1]]
  xl=xp0[:,:1]* (1.-(.152*L+.212*L**2.41+.619*L**5.9))+TIPX[j]*(.152*L+.212*L**2.41+.619*L**5.9)
  xr=xp0[:,1:]* (1.-(.152*R1+.212*R1**2.41+.619*R1**5.9))+TIPX[j]*(.152*R1+.212*R1**2.41+.619*R1**5.9)
  x=(1-p)*xl+p*xr+(pos-(1-p)*xp0[:,0:1]-p*xp0[:,1:])*off*.46
  # Broad section bows only very slightly where tips have not separated yet.
  yorig=.5*(p0[:,1]+p1[:,1])
  deep=yorig+np.sin(pi*S)*(14.3+3.81*np.sin(.143*tab[sl]+S*2.31))
  fy=tl**3.7
  y=deep+(TIPY[j]-deep)*fy
  y+=np.sin(pi*tl)*(1.3*np.sin(j*2.+.16)+w*(2.7+2.*np.sin(j*4.4)))
  y+=(lim[sl]-yorig)*S**2.24*(1-fy)
  dep=.5*(p0[:,1]-p1[:,1])*(1.-.23*R(S,.15,.75))
  dep=dep*(1-.989*tl**2.61)*(1.-.14*(1-w)*np.sin(pi*tl)) 
  dx=.5*(p0[:,0]-p1[:,0])*(1.-.994*tl**2.3)*(1.-.994*R(S,.0,.175))
  stride=G(S-.84,.158)*R(S,.18,.82)
  x+=stride*(5.*np.sin(x*.038+1.17)+3.3*np.cos(x*.063))
  XX=(x+dx,x-dx);YY=(y+dep,y-dep)
  for i in range(1,R0+1):
   row=np.stack([xyz(XX[a][i],YY[a][i],z0[i]) for a in (0,1)])
   head=j>0 and i<=c0
   if head:
    tail=lower[-1][:,i,-1]
    # rows still share their edge until the point of separation.
    rowinds=np.c_[tail,sh.add(row[:,1:].reshape(-1,3)).reshape(2,r-l)]
   else:rowinds=sh.add(row.reshape(-1,3)).reshape(2,r-l+1)
   ids.append(rowinds)
  I=np.stack(ids,1);lower.append(I)
  for a,H in enumerate(I):
   sh.quad(H.ravel()[squaretopo(len(H),r-l+1,False,reverse=a==0)],a)
  sh.groups['后发 · '+('L'+str(j-4) if j>4 else 'R'+str(4-j) if j<4 else '中')].update(I[:,1:,1:-1].ravel())
  for side,(ci,k) in enumerate([(c0,0),(c1,-1)]):
   a,b=I[:,ci:,k]
   q=np.stack([a[:-1],a[1:],b[1:],b[:-1]],1)
   sh.quad(q if side==1 else q[:,::-1],4+j)
  a,b=I[:,-1]
  sh.quad(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1)[:,::-1],4+j)
def inspect(m):
 for k,a in m.items():
  if a['mat']!='hair':continue
  v=a['v'];q=a['q'];p=v[q]
  cr=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
  r=(cr*cr.sum(1)[:,None]).sum(2).min(1)
  if np.any(r<=0):
   bad=unplace(p[r<=0].mean(1),'h')
   print(k,'concave',len(bad),bad.min(0).round(1),bad.max(0).round(1))
   print(bad[:4].round(1))
  ee,c=edges(q)
  if c.max()>2:print('bad edges',k)
  h=np.r_[q.ravel(),np.roll(q,-1,axis=1).ravel()]
  e=q.ravel()*len(v)+np.roll(q,-1,1).ravel()
  if len(np.unique(e))!=len(e):print(k,'directions',len(e)-len(np.unique(e)))
  if np.sum(c==1): print(k,'boundary',np.sum(c==1))
 return test(m)
def body():
 m=Model().load('base')
 for k in list(m):
  if m[k]['mat']=='hair':m.pop(k)
 return m
def trial(tag,preview=True):
 m=body();sh=build();sh.save(m);inspect(m)
 m.dump(tag,False)
 if preview:headview(tag)
if __name__=='__main__':trial('sh0')

