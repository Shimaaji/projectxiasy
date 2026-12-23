"""One continuous closed quad strip per high-scan flow. Every station carries
a full cross section; there are no welded neighbour strips or loose patches.
Coordinates throughout this file are head-space, before registration."""
from guide_strips import *
from locknames import *
from fall_form import body,inspect,headview
from tresses_gu import make_lock
from testgeo import test
from scipy.interpolate import CubicSpline,make_interp_spline
from collections import OrderedDict
def spline(z,tab,c=.73):
 t=np.array(tab,dtype=float);u=-t[:,0]
 x=np.clip(-np.asarray(z),u[0],u[-1])
 return CubicSpline(u,t[:,1:],axis=0,bc_type='natural')(x)*c+PchipInterpolator(u,t[:,1:],axis=0)(x)*(1.-c)
def ring(w):
 phi=np.arange(w)*2*pi/w
 u=.5-.5*np.cos(phi);sn=np.sin(phi)
 return u[None,:],sn[None,:]
def signedpow(x,b):return np.sign(x)*np.maximum(1.e-20,abs(x))**b
def mix(a,b,w):
 while np.ndim(w)<np.ndim(a):w=w[...,None]
 return a*(1.-w)+b*w
def depth(a,b,s,p=.63):
 k=.5+.5*signedpow(s,p);return mix(b,a,k)
def saveflow(m,code,g,tag,zone,side,stripe=0,key=None):
 if key is None:key=lockname(code)
 assert key not in m
 make_lock(m,key,place(g,'h'),tag,side,zone,stripe=stripe)
 a=m[key];a['high_id']=code;a['guide']=True
 a['flowUV']=a['flowfield'][a['q']]
def sideidx(j,s):return 1+s*j
def bounds(z,j):
 C=cuts(z)
 if j==0:return -C[...,0],C[...,0]
 return C[...,j-1],C[...,j]
def bandarc(z,j,s,U):
 a,b=bounds(z,j);a=a[:,None];b=b[:,None]
 ang=(1.-U)*a+U*b
 t=ang*s
 r=radial(z[:,None],t)
 # low-pass the sharp edges of the scan without erasing the large measured arch
 r=.54*r+.23*(radial(z[:,None],t-2.4)+radial(z[:,None],t+2.4))
 # Half of the relief is already provided by the turning of the cross section.
 r+=.63+.68*np.sin(U*pi)**2 + .53*np.sin(ang*.2+z[:,None]*.012)
 pt=xyzr(ang,r,z[:,None])
 thick=curve(z,[650.,710,753,781,811,847,883,919,938],[31.,21.,13.,10.5,8.6,7.4,8.,9.6,10.])
 k=R(ang,22,89)
 th=thick[:,None]+k*curve(z,[662.,720.,775.,817.,873.,940.],[5.,5.,3.6,2.47,2.2,1.8])[:,None]
 clearance=r-radial(z[:,None],t,'skull')
 th=np.minimum(th,np.maximum(3.5,clearance-3.52))
 inn=xyzr(ang,r-th,z[:,None])
 return pt,inn
def upper(j,s,w):
 U,S=ring(w);u=.004+.992*U
 # A fan of complete rooted strokes from the median part to the occiput.
 z=np.r_[938.,np.arange(935.,746.,-4.)]
 A,B=bandarc(z,j,s,u)
 X,Y,Z=A[0].T
 # On the crown trace each side of a clump from the actual part. The first
 # posterior clump crosses the centre; all others end at the lateral part line.
 T=np.linspace(0.,1.,24,endpoint=False)[:,None]
 # Common meridian roots and seam arcs on both sides of the central fan.
 mount=np.array([.52,.54,.55,.45,.16,-.14,.67,.73])
 if j:
  x=.29+T*(X-.29)
  a=mount[j-1]*(1.-u)+mount[j]*u
  root=ROOTS[j-1]*(1.-u)+ROOTS[j]*u
  y=root+(Y-root)*T*(a+(1-a)*T)
  y+=(-3.05 if j in [5,6] else 0.)*np.sin(pi*T)**2*np.sin(pi*u)**2
 else:
  x=.32*(2*u-1.)+T*(X-.32*(2*u-1.))
  y=48.3+(Y-48.3)*T*(.52+.48*T)
 zc=topz(x*s,y)
 baseend=topz(X*s,Y)
 zc+=T**3*(Z-baseend)
 zc+=G(T-.47,.37)*np.sin(u*pi)**2*.68
 # Outer camber is taken from the scan; the inner return follows the
 # local meridian rather than the normal of any one noisy triangle.
 surf=xyz(x,y,zc)
 off=B[0]-A[0];h=np.linalg.norm(off[:,:2],axis=1)
 alpha=R(T,.023,1.095)
 offXY=off[None,:,:2]*alpha[...,None]
 inset=3.6+4.65*R(T,.006,.48)
 offZ=-inset*(1.-alpha)**.78
 inner=surf+np.concatenate([offXY,np.broadcast_to(offZ,x.shape)[...,None]],-1)
 out=np.vstack([surf,A]);inn=np.vstack([inner,B])
 # The part is kept crisp. Fair the meridian as a whole through the arch.
 return np.stack([out,inn])
def fair(g,sigma=1.,scale=1.):
 # Fair complete longitudinal lines. Preserve end sections by linear extension.
 k=int(4*sigma+2);a=np.arange(1,k+1)[:,None,None]
 dv=(g[1]-g[0])
 p=np.concatenate([g[0]-a[::-1]*dv,g,g[-1]+a*(g[-1]-g[-2])],axis=0)
 return mix(g,gaussian_filter1d(p,sigma,axis=0)[k:-k],np.asarray(scale))

# Measured transverse profiles, first at the nape and then passing behind
# both shoulders. Each has a centre sample plus six opening trajectories.
stations=np.array([805.,776.,748.,715.,678.,639.,603.,568.,536.,508.,482.,450.,412.,363.,320.,270.,217.,163.,104.,49.,0.,-30.])
xo=np.array([
[0,54,89,124,156,173,167],
[0,55,89,125,159,176,170],
[0,56,88,126,160,178,173],
[0,56,86,125,160,180,177],
[0,56,84,122,161,183,182],
[0,56,81,120,161,186,189],
[0,57,79,119,161,188,196],
[0,56,76,120,162,191,204],
[0,54,75,121,163,194,210],
[0,51,75,121,164,196,216],
[0,49,76,121,166,198,221],
[0,47,77,122,169,200,226],
[0,44,78,122,172,202,231],
[0,43,79,122,175,205,235],
[0,42,80,121,177,209,239],
[0,41,81,120,179,214,244],
[0,43,82,119,178,217,248],
[0,45,82,118,174,216,246],
[0,46,83,118,172,214,243],
[0,46,83,117,170,210,235],
[0,44,79,113,165,201,223],
[0,40,74,109,157,195,210]],float)
yo=np.array([
[161,149,138,109,76,25,-32],
[159,148,138,110,76,28,-26],
[156,146,137,111,78,32,-21],
[152,143,135,112,81,41,-13],
[149,141,133,113,85,47,-5],
[147,140,133,115,91,54,6],
[148,141,136,117,97,65,21],
[149,143,139,120,103,78,39],
[153,148,144,126,112,94,62],
[156,152,147,132,119,107,81],
[160,156,152,137,127,117,96],
[164,160,156,143,134,123,106],
[168,165,161,149,139,129,113],
[174,170,167,153,145,133,116],
[179,173,173,157,150,137,117],
[184,178,179,162,155,140,117],
[190,183,185,168,160,140,114],
[190,183,188,173,161,139,110],
[186,177,184,170,156,135,106],
[180,166,176,164,149,128,104],
[170,156,168,155,138,120,99],
[163,146,160,149,132,113,95]],float)
# Per-boundary inward offsets. The seam's generatrix is slightly slanted
# across the thickness so that it reads as a fold, without a through slot.
dx=np.array([
[0,3,6,9,11,12,12],
[0,4,8,10,13,14,14],
[0,5,9,12,15,17,18],
[0,7,12,17,20,22,22],
[0,8,16,20,24,27,25],
[0,8,15,20,26,28,26],
[0,7,14,19,24,25,24],
[0,6,14,17,20,21,21],
[0,5,13,15,18,18,17],
[0,4,12,12,14,15,14],
[0,4,12,12,12,12,12],
[0,5,12,10,11,11,12],
[0,6,12,10,11,10,12],
[0,6,12,10,11,11,12],
[0,7,13,11,12,12,11],
[0,7,13,11,12,11,10],
[0,7,13,11,12,10,8],
[0,7,12,10,11,9,8],
[0,6,10,9,10,7,7],
[0,5,8,8,8,6,6],
[0,4,6,6,6,5,5],
[0,4,6,6,6,5,5]],float)
dy=np.array([
[9,9,9,8,6,3,-1],
[10,10,10,9,7,4,-1],
[14,14,13,11,8,5,-1],
[22,21,19,15,11,6,-2],
[36,34,29,23,17,9,-2],
[47,45,38,30,22,13,1],
[50,48,41,34,27,18,5],
[49,48,41,35,29,23,8],
[44,44,40,36,31,23,11],
[40,39,36,33,31,23,13],
[35,34,33,30,28,22,15],
[34,33,31,29,27,23,17],
[35,34,32,30,27,23,19],
[43,41,39,33,28,23,19],
[53,51,46,41,34,25,19],
[64,61,54,48,40,31,22],
[69,66,61,52,46,36,25],
[68,65,62,54,45,35,25],
[63,60,55,49,41,32,24],
[52,49,46,39,32,25,20],
[40,38,34,31,24,21,16],
[33,30,29,24,21,18,15]],float)
def section(v,z):return spline(z,np.c_[stations,v],.74)
def coat_profiles(j,s,w,z):
 U,S=ring(w);Z=z[:,None]
 X=section(xo,z);Y=section(yo,z);DX=section(dx,z);DY=section(dy,z)
 # Offset the turning points on the two sides instead of mirroring the back.
 k=np.arange(7)[None,:];v=R(Z,763.,453.);b=R(Z,420.,129.)
 ax=v*s*(1.63*np.sin(1.617*k+.0037*Z)+1.72*np.sin(3.1*k-.011*Z))
 ax+=b*s*(4.74*np.cos(1.239*k-.012*Z)+3.7*np.sin(2.13*k+.52))
 ay=v*(.86*np.sin(2.113*k+.0133*Z)*s+1.55)
 ay+=b*(2.5*np.cos(k*1.341+.01*Z)*s+1.75*np.sin(k*2.18+.43))
 align=R(Z,747.,681.)*R(Z,506.,564.)
 ax[:,6:]*=1.-align
 ay[:,6:]=ay[:,6:]*(1.-align)+1.73*align
 X+=ax;Y+=ay
 # Edges share centre stations but no vertices. Two shallow concave cuts sit
 # behind wider sections to separate them in a grazing view.
 t=.004+U*.992
 if j==0:
  xx=-(1-t)*(X[:,1:2]-2*ax[:,1:2])+t*(X[:,1:2])
  xx+=(1-(2*t-1)**2)*X[:,:1]*s
  m=1.-(2*t-1.)**2
  yy=m*(Y[:,0:1]-ay[:,0:1])+(1.-m)*(Y[:,1:2]-2.*(1.-t)*ay[:,1:2])
  ddx=(2*t-1.)*DX[:,1:2]
  ddy=m*DY[:,:1]+(1.-m)*DY[:,1:2]
 else:
  def interp(data):return (1.-t)*data[:,j:j+1]+t*data[:,j+1:j+2]
  xx,yy,ddx,ddy=map(interp,[X,Y,DX,DY])
 # Use individual curved cross sections instead of parallel slab faces.
 kx=(np.sin(pi*t)**2)
 ang=np.deg2rad([0,24,38,51,69,84][j])*(1.-.62*R(Z,627.,399.))
 bump=[.62,2.5,3.3,4.2,4.1,4.3][j]*(1+.19*np.sin(Z*.017+s*j*.73))*kx
 A=xyz(xx+bump*np.sin(ang),yy+bump*np.cos(ang),Z)
 B=xyz(xx-ddx-.47*bump*np.sin(ang),yy-ddy-.47*bump*np.cos(ang),Z)
 return np.stack([A,B])

# A surface described at both creases, giving an outward and return face.
# Values: z, leading outer/trailing outer, leading inner/trailing inner,
# camber X & Y. All rows run on a common length parameter.
def section4(table,z,w,p=.68):
 U,S=ring(w);t=.007+.986*U
 a=spline(z,table,.64)
 def xy(i,j):
  return a[:,i:i+1]*(1-t)+a[:,j:j+1]*t
 P=np.sin(t*pi)**1.46
 sagx=a[:,8:9]*P;sagy=a[:,9:10]*P
 A=xyz(xy(0,2)+sagx,xy(1,3)+sagy,z[:,None])
 B=xyz(xy(4,6)-sagx*.41,xy(5,7)-sagy*.41,z[:,None])
 return depth(A,B,S,p)
def ellipse(z,table,w,reverse=False,p=.72):
 u,s=ring(w);t=(1.-2*u if reverse else 2*u-1.)
 x,y,W,D,rot=(b[:,None] for b in spline(z,table,.65).T)
 r=np.deg2rad(rot);h=signedpow(s,p)*np.maximum(.23,D)
 t=t*np.maximum(W,.24)
 return xyz(x+t*np.cos(r)+h*np.sin(r),y+t*np.sin(r)-h*np.cos(r),z[:,None])
WING=[
 [790,169,-29,154,-85,155,-27,142,-79,8.,-3.8],
 [765,172,-25,156,-76,156,-24,141,-70,9.,-3.1],
 [745,174,-21,158,-69,156,-20,141,-63,10.,-2.4],
 [715,177,-13,161,-56,156,-11,143,-51,9.,-2.2],
 [679,182,-5,166,-43,157,-4,145,-36,8.,-2.6],
 [639,189,6,172,-32,163,4,148,-27,7.5,-2.3],
 [603,196,21,180,-21,172,16,157,-16,7.,-2.3],
 [568,204,39,191,-1,183,31,172,3,6.5,-2.2],
 [536,211,62,208,25,194,51,191,30,6.,-1.5],
 [508,219,81,223,54,205,67,211,51,4.6,.9],
 [483,226,93,235,70,215,77,225,64,3.8,1.3],
 [458,232,104,246,82,222,87,234,74,4.4,2.],
 [419,242,114,259,89,233,95,247,82,4.2,3.],
 [377,251,120,270,91,241,100,257,82,5.3,4.],
 [333,261,122,279,93,251,102,266,84,5.2,3.8],
 [291,270,121,285,92,261,100,274,84,4.8,3.7],
 [244,277,116,290,90,268,96,281,82,4.5,3.5],
 [202,279,108,289,84,271,91,282,78,4.2,3.3],
 [173,276,98,285,78,269,84,279,71,3.6,2.7]]
def wings(s,w):
 e=57 if s>0 else 79
 z=np.r_[np.arange(743.,168.,-6.),np.linspace(165.,e,22)]
 a=section4(WING,z,w,.71)
 if s==1:
  keys=[(292,269,103,17,11,-63),(242,276,99,16,10,-62),
  (207,278,93,15.1,9.4,-61),(170,276,85,13,8.9,-58),
  (138,270,75.,10.7,7.1,-51),(112,262,69.,8.5,5.4,-45),
  (92,252.,65.,6.1,4.6,-40),(74,239.,61.,4.,3.5,-32),
  (63,225.,59.,1.98,1.6,-23),(e,211.,58.,.3,.24,-18)]
 else:
  keys=[(292,270,104,17,11,-63),(246,275,100,16,10,-62),
  (207,277,94,14.9,9.5,-58),(175,275.,86,13.3,9.,-57),
  (149,272,77,11.2,7.9,-52),(124,266,69.,9.1,6.55,-49),
  (104,257.,65.,6.8,5.3,-38),(91,245.,63.,4.1,3.4,-34),
  (83,231.,62.,1.87,1.62,-28),(e,216.,62.,.37,.27,-26)]
 # the outer normal in the local frame is (+x,+y)
 b=ellipse(z,keys,w,False,.88)
 u,sn=ring(w)
 b=np.roll(b[:,::-1],1,axis=1)
 return mix(a,b,R(z,293.,178.))
SIDE=[
 [787.,154,-83,132,-112,142,-78,121,-104,7.,-4.2],
 [765.,156,-77,131,-102,141,-71,119,-95,8.3,-5.4],
 [748.,157,-70,128,-96,140,-64,116,-86,9.1,-6.3],
 [732.,158,-64,125,-89,141,-58,114,-79,8.2,-8.3],
 [712.,161,-56,121,-77,143,-51,111,-66,7.1,-9.1],
 [692.,159,-50,117,-68,144,-44,108,-55,5.2,-10.1],
 [671.,150,-45,114,-58,141,-37,103,-44,4.4,-9.7],
 [649.,143,-40,109,-49,137,-28,99,-35,3.2,-9.2],
 [619.,136,-37,103,-46,132,-23,97,-30,1.5,-8.]]
def sidefall(s,w):
 b=1. if s>0 else 0.
 table=[
 (701,139.,-59.,21.35,14.25,18),(679,133.85,-50.2,20.,14.27,7),
 (653,128.2,-43.64,19.15,14.2,3),(616,118.,-37.,18.3,13.3,1),
 (574,112.,-45.,18.,12.8,-4.),(512,107.,-66.,17.,11.8,-5.),
 (465,104.,-100.,16.,11.2,6),(403,104.+b,-148.,15.7,11.1,8),
 (361,105.+1.7*b,-174.,15.1,10.2,10),(326,103.+2.*b,-188.8,14.,9.3,11.7),
 (301,100.+1.*b,-193.,11.7,7.6,14.),(281,94.7-b,-192.,8.44,5.9,15.9),
 (264,85.-1.55*b,-189.8,4.75,3.75,15.),(252.-4.5*b,75.-3.*b,-184.3,.29,.25,13.)]
 z=np.r_[np.arange(743.,578.,-4.),np.arange(574.,308.,-6.),np.linspace(303.,table[-1][0],17)]
 a=section4(SIDE,z,w,.69);e=ellipse(z,table,w,True,.68)
 return mix(a,e,R(z,686.,622.))

# The fan underneath the part. Horizontal intervals follow the front scan,
# including the distinct triangular opening at the character's left brow.
FAN=np.array([
 [949.,-12.,-8.1,-5.2,-3.7,-1.55,2.1,4.3,6.5,9.,12.],
 [944.,-26.,-18.,-12.,-8.,-3.8,5.1,11.,15.,20.,26.],
 [935.,-55.,-41.,-29.,-18.,-8.6,11.,22.,30.,41.,55.],
 [919.,-80.,-57.,-44.,-27.,-13.,17.,34.,42.,59.,80.],
 [900.,-98.,-73.,-54.,-33.,-17.,22.,42.,53.,71.,100.],
 [870.,-116.,-84.,-66.,-39.,-21.,28.,53.,64.,84.,116.],
 [840.,-125.,-94.,-73.,-43.,-23.,31.,59.,74.,92.,126.],
 [813.,-130.,-98.,-77.,-46.,-23.,31.,61.,81.,96.,130.],
 [793.,-131.,-100.,-78.,-46.,-22.,30.,60.,85.,99.,131.],
 [777.,-130.,-101.,-77.,-45.,-20.,27.,58.,90.,102.,130.],
 [758.,-128.,-99.,-75.,-42.,-17.,23.,51.,93.,104.,128.],
 [730.,-118.,-95.,-75.,-40.,-15.,21.,54.,96.,103.,120.]])
# Paired rails continue above and below angles with different split heights.
SWISH=[
 [(792,-130,-100),(776,-130,-101),(754,-127,-103),(742,-123,-103),
 (725,-117,-98),(708,-106.,-91.),(694,-92.,-82.),(685.5,-76.9,-76.1)],
 [(794,-99.7,-78.6),(781,-98.5,-79.5),(769,-95.,-81.),(762,-91.,-84.3),(758.,-86.2,-85.5)],
 [(812,-76.8,-46.1),(795,-76.7,-46.6),(778,-73.3,-45.3),(766.,-69.,-44.4),(758,-61.,-45.6),(754.,-48.2,-47.5)],
 [(801,-45.6,-22.4),(782,-43.6,-21.2),(767,-40.,-18.8),(758,-35.,-17.8),(750,-27.,-17.),(745.,-17.7,-17.)],
 [(791,-21.7,29.4),(779,-19.7,26.7),(766,-15.7,22.7),(757.,-11.1,17.2),(751.,-6.,10.),(747.,1.5,2.3)],
 [(811,31.4,60.),(795,31.,59.4),(778,28.,56.),(769.,26.8,53.),(759.,26.,48.5),(750.,24.3,39.3),(744.,23.4,24.1)],
 [(837,60.4,74.4),(821,63.,79.6),(805,66.6,82.3),(791.,71.1,85.5),(778,77.5,89.3),(772,82.1,90.1),(766.,90.1,90.9)],
 [(817,82.7,95.8),(801,85.,97.3),(790.,88.1,98.7),(779.,92.5,101.),(770.,96.,102.),(762.,102.,102.65)],
 [(791,100.,130.6),(776,103.,130.),(757.,104.,127.7),(743.,103.2,124.1),
 (725.,98.8,117.8),(707.,91.3,106.),(693.,83.9,93.4),(682.3,75.4,76.15)]]
ARCH=np.array([
 [958.,6.,14.,130.,124.,3.1],
 [955.,7.,28.,130.,125.,4.2],
 [952.,11.,40.,133.,129.,6.1],
 [949.,16.,58.,134.,131.,7.],
 [944.,20.,69.,137.,134.,8.],
 [935.,41.,79.6,142.,137.,9.],
 [919.,58.,91.,150.,138.,10.],
 [900.,73.,100.,156.,138.,11.7],
 [870.,84.,116.,160.,137.4,13.7],
 [840.,94.,126.,159.,133.,14.8],
 [815.,98.,130.,154.,128.7,15.],
 [797.,100.,131.,147.,124.1,15.4],
 [780.,101.,131.,141.,122.7,15.3],
 [757.,103.,128.,137.,121.,14.6],
 [737.,102.,122.,135.,120.,13.6],
 [717.,95.,111.,133.,121.,11.7],
 [698.,86.,99.,133.,126.,8.],
 [680.,76.,77.,131.6,131.1,.58]])
def fanrails(z,j):
 c=spline(z,FAN,.5)
 a,b=c[:,j],c[:,j+1]
 if j in [0,8]:
  base=spline(z,ARCH,.44)
  if j==0:
   a=-base[:,1];b=-base[:,0]
  else:a=base[:,0];b=base[:,1]
  blend=R(z,936.,915.)
  if j==0:b=mix(b,c[:,1],blend)
  else:a=mix(a,c[:,8],blend)
 track=SWISH[j]
 start=track[0][0];w=R(z,start+1,start-11.)
 rail=spline(z,track,.46)
 a=mix(a,rail[:,0],w);b=mix(b,rail[:,1],w)
 return a,b
def bangs(j,w=16):
 side=-1 if j<4 else 1
 U,S=ring(w)
 tag=SWISH[j];end=tag[-1][0]
 t=np.linspace(0.,1.,62 if j not in [0,8] else 74)
 hi=946.5
 if j in [0,8]:hi=951.
 p=.42*t+.58*(.5-.5*np.cos(pi*t))
 z=hi+(end-hi)*p
 z0=z[:,None]
 a,b=fanrails(z,j)
 u=.010+.98*U
 x=(1.-u)*a[:,None]+u*b[:,None]
 if j in [0,8]:
  dat=spline(z,ARCH,.61);t0=u if j==8 else 1.-u
  d0=dat[:,2:3];d1=dat[:,3:4]
  thickness=dat[:,4:5]
  # Inner and outer crease depths are measured separately on the cheek.
  widthfix=np.minimum(1.,(b-a)[:,None]/10.)
  peak=R(z0,947.,903.)
  dep=(1.-t0)*d0+t0*d1+(.8+2.4*peak)*np.sin(pi*t0)**1.37
  dep+=G(z0-907.,32.)*3.2+G(z0-872.,21.)*1.25
  dep+=R(z0,784.,727.)*1.8
  dep=dep*widthfix+(.5*(d1+d0))*(1.-widthfix)
  thickness*=.18+.82*widthfix
  tilt=R(z0,753.,698.)
  tdepth=.5*thickness*signedpow(S,.62)
  depth0=dep-.22*thickness+tdepth
  depth0-=R(z0,940.,951.)*6.5
  z0=z0+R(z0,929.,951.)*(-.48+10.9*G(abs(x)-38.,23.))
  x+=side*(1.3+1.3*peak)*widthfix*signedpow(S,.69)
 else:
  # Mean profile behind the individual highlights. The eye line sits
  # beneath a taper, including a wider central point veering to the left.
  fz=[735,744,750,757,766,775,788,805,829,854,879,899,920,933,943,950]
  dm=curve(z0,fz,[164,168,174,180,186,191,194,198,199,198,194,187,175,162,145,133.])
  falloff=curve(z0,[742,758,774,798,828,863,901,933,948],[.0031,.0033,.00362,.00404,.00405,.0042,.00473,.0054,.00465])
  d0=dm-falloff*x*x
  critical=[0.,2.4,2.6,3.6,1.6,3.8,2.4,1.,0.][j]
  extra=[0.,2.4,2.1,1.3,1.4,1.2,2.35,2.,0.][j]
  m=R(z0,946.,910.)
  taper=np.minimum(1.,(b-a)[:,None]/[1,14.,22.,17.,37.,20.,12.,10.,1][j])
  width=np.minimum(1.,(b-a)[:,None]/4.7)
  depthmax=curve(z0,[745,765,801,828,877,930,949],[5.,9.,14.,14.,12.,9.,4.])
  depthmax*=.35+.65*taper
  margin=[0.,6.5,7.,8.3,10.,8.,6.3,5.6,0.][j]
  tdepth=np.minimum(depthmax,2*margin)
  tdepth=np.maximum(.43,tdepth*width)
  # The lips of the locks separate by varying amounts as they reach the brows.
  centre=d0+critical*.31+np.sin(pi*u)**1.37*(1.7+m*extra)*taper
  centre+=R(z0,820.,760.)*(.4+1.35*R(abs(x),44.,94.))
  centre+=R(z0,798.,768.)*R(abs(x),44.,75.)*3.8
  depth0=centre-.38*tdepth+.5*tdepth*signedpow(S,.59)
  depth0-=R(z0,938.,946.5)*9.65
  z0=z0+R(z0,925.,946.5)*(.3+3.5*R(abs(x),0.,22.))
 return roundcaps(fair(xyz(x,-depth0,z0),1.09))
def fringe_set(m):
 for j in range(9):
  k=20+j;s=-1 if j<4 else 1 if j>4 else 0
  g=bangs(j,20 if j in [0,4,8] else 16)
  saveflow(m,k,g,'temple' if j in [0,8] else 'bang','鬓发' if j in [0,8] else '刘海',s,j)
 for s in (1,-1):
  b=1. if s==1 else 0.
  table=[
   (852,111.,-132.8,1.12,.65,21),(834,113.6,-131.,5.6,3.9,24),
   (812,116.35,-124.4,8.1,4.62,33),(787,120.9,-117.,8.1,4.35,37),
   (772,121.68,-114.73,9.4,4.71,42),(757,121.0,-112.4,9.6,5.25,36),
   (735,119.5,-108.7,8.47,4.59,37),(702,111.2+b,-105.,6.36,4.03,32),
   (671,103.6-2.3*b,-101.5,3.17,2.,28),(652.+2.*b,96.-3.*b,-101.+b,.27,.23,21)]
  z=np.linspace(852.,table[-1][0],45)
  g=roundcaps(fair(ellipse(z,table,16,False,.72),1.07))
  mid=g.mean(1,keepdims=True)
  g=mix(g,mid,.26*G(z-792.,44.))
  g[:,:,0]+=((1.21+b*.94)*G(z-821.,26.)-2.55*G(z-771.,19.))[:,None]
  g[:,:,1]+=(7.12*G(z-815.,40.)+1.39*G(z-840.,24.)-1.4*G(z-801.,24.))[:,None]
  g[:,:,0]*=s
  saveflow(m,31 if s==1 else 30,g,'temple','鬓发',s,3)

def hairline(m):
 a=m['01 头型与颈部'];v=unplace(a['v'],'h');q=a['q']
 x,y,z=v[q].mean(1).T
 mark=z>814.+6.*G(x,63)-133.*R(y,-77.,104.)
 P,Q,J=split(v,q[mark]);n=norm(v,tris(q))[J]
 n=unit(P-[0.,-12.,808.])
 total=len(P)
 e,c=edges(Q);rim=e[c==1]
 assert np.all(np.unique(rim,return_counts=True)[1]==2)
 directed=np.c_[Q.ravel(),np.roll(Q,-1,1).ravel()]
 mask=np.isin(directed[:,0]*total+directed[:,1],rim[:,0]*total+rim[:,1])|np.isin(directed[:,1]*total+directed[:,0],rim[:,0]*total+rim[:,1])
 E=directed[mask][:,::-1];assert len(E)==len(rim)
 # Thin backing only over the scalp. Start and end on a single closed loop.
 Z=P[:,2]
 wide=R(Z,812.,940.)*R(P[:,1],25.,-63.)
 l=.69+.19*R(Z,783.,825.)+1.25*wide
 u=1.58+.34*R(Z,790.,864.)+2.22*wide
 verts=np.concatenate([P+u[:,None]*n,P+l[:,None]*n])
 faces=np.vstack([Q,Q[:,[0,3,2,1]]+total,np.c_[E,E[:,::-1]+total]])
 t=np.tile([0.,0.,-1.],(len(verts),1))
 m.add('20 贴头发底','hair',place(verts,'h'),faces,kind='inner',zone='内层',tan=t,flowfield=np.zeros((len(verts),2)),flowUV=np.zeros((len(faces),4,2)))

def portion(g,lo,hi,w,ease=.61,thin=1.,bias=0,skew=0.):
 # Rebuild TWO complete rings over longitudinal sectors of the measured
 # section. The innermost rail does not become a cap half way down the lock.
 h,n,_=g.shape
 U,S=ring(w);r0=np.broadcast_to(np.asarray(lo).reshape(-1,1),(h,1))
 r1=np.broadcast_to(np.asarray(hi).reshape(-1,1),(h,1))
 phi=np.arccos(np.clip(1.-2.*((1.-U)*r0+U*r1),-1.,1.))*n/(2*pi)
 i=np.arange(h)[:,None]
 def sample(q):
  j=np.floor(q).astype('i');v=q-j;A=g[i,(j-1)%n];B=g[i,j%n];C=g[i,(j+1)%n];D=g[i,(j+2)%n]
  t=v[...,None]
  return B+.5*t*(C-A+t*(2*A-5*B+4*C-D+t*(3*(B-C)+D-A)))
 if np.ndim(skew):skew=skew[:,None]
 f0=np.where(r0<=0.,U,1.-U)
 def reach(t):return np.arccos(np.clip(1.-2.*((1.-U)*r0+U*r1+f0*skew*t),-1.,1.))*n/(2*pi)
 A=sample(reach(-.28));B=sample(-reach(.72))
 roll=(1.-abs(S)**ease)*np.where(r0<=0.,U**2,np.where(r1>=1.,(1.-U)**2,1.))
 a=(S>0)*1.-(S<0)*1.
 f=a*(1.-roll)
 f[:,0]=0;f[:,w//2]=0
 if np.ndim(thin):thin=thin[:,None]
 if np.ndim(bias):bias=bias[:,None]
 return mix(B,A,.5+.5*((f*thin)+bias))
def fork(m,j,s,g):
 Z=g[:,:,2].mean(1);w=g.shape[1]
 if j==6:
  start=.805-.155*R(Z,590.,233.)+.046*G(Z-205.,71.)
  start+=.012*s*np.sin(.011*Z+1.4)
  step=R(Z,434.,176.)
  primary=portion(g,0.,start-.004,20,.55)
  ribbon=portion(g,start+.006,1.,12,.64,1.-.17*step,.06*step)
  # Physical fork, with the two tips taking different arcs across the silhouette.
  if s>0:
   table=[(301.,277.,93.,7.,4.,20.),(250.,284.,90.,7.4,4.2,22.),(201.,285.7,84.,7.1,4.5,24.),
   (171.,284.,73.,6.,4.1,22.),(138.,280.,61.,5.,3.4,18.),(107.,270.,54.,3.9,2.65,17.),
   (83.,257.5,53.,3.3,2.1,14.),(62.,240.,54.,1.85,1.12,10.),(51.,220.,59.,.3,.25,7.)]
  else:
   table=[(303.,277.,92.,7.,4.,20.),(260.,283.,91.,7.7,4.4,21.),(198.,286.,82.,6.7,4.4,24.),
   (171.,285.,73.,6.6,4.,26.),(141.,284.,61.,5.35,3.2,23.),(109.,278.,54.,4.1,3.1,19.),
   (76.,265.,54.,3.,2.15,13.),(56.,250.,56.,1.76,1.31,8.),(44.,233.,60.,.33,.25,4.)]
  # nape side form preserved where the hair passes the arm
  nz=Z+(table[-1][0]-Z[-1])*R(Z,197.,Z[-1])
  target=ellipse(nz,table,12,False,.75)
  target=np.roll(target[:,::-1],1,axis=1)
  target=target[:,np.roll(np.arange(12),-3)]
  ribbon=mix(ribbon,target,R(Z,265.,171.))
  primary[:,:,0]-=(G(Z-108.,53.)*6.44*R(Z,230.,144.))[:,None]
  primary[:,:,2]+=((32. if s>0 else -3.6)*R(Z,173.,Z[-1]))[:,None]
  kind='wisp';zone='外发';label='25 外弧细束'
 if j==7:
  start=.834-.118*R(Z,620.,356.)+.023*G(Z-338.,45.)
  primary=portion(g,0.,start-.004,w,.5)
  ribbon=portion(g,start+.009,1.,12,.66,.87,-.02)
  h=289. if s>0 else 277.
  table=[(427.,93.,-130.,6.,7.,6.),(364.,94.,-176.,5.7,6.3,8.),
   (334.,94.,-190.,5.4,6.,9.),(311.,91.,-194.,4.45,4.9,8.),
   (297. if s>0 else 288.,84. if s>0 else 85.,-195.,2.4,2.2,9.),(h,77. if s>0 else 76.,-193.,.27,.26,14.)]
  nz=Z+(h-Z[-1])*R(Z,417.,Z[-1])
  target=ellipse(nz,table,12,True,.69)
  target[:,:,0]-=((3.41-.72*s)*R(nz,h,328.))[:,None]
  ribbon=mix(ribbon,target,R(Z,421.,354.))
  kind='sidefine';zone='长鬓发';label='26 耳前细束'
 ribbon[:,:,0]*=s
 key=label+('.L' if s==1 else '.R')
 saveflow(m,sideidx(j,s),roundcaps(fair(ribbon,.93)),kind,zone,s,j+3,key)
 return roundcaps(fair(primary,.68))

def weft(m,j,s,g):
 # These subtle divisions ascend all the way to the root.
 Z=g[:,:,2].mean(1);n=g.shape[1]
 if j==0:
  u=.136+.085*G(Z-433.,233.)-.028*G(Z-726.,147.)+.127*G(Z-110.,94.)
  targetZ=-2.
  sk=.086*R(Z,797.,697.)*R(Z,137.,307.)
  main=portion(g,u+.003,1.,n,.43,skew=sk)
  fine=portion(g,0.,u-.003,12,.63,1.-.18*R(Z,391.,136.),.09*R(Z,495.,126.),skew=sk)
  phase=R(Z,182.,Z[-1])
  scale=1.-.49*R(Z,236.,148.)
  mid=fine.mean(1,keepdims=True);mid2=mid.copy()
  mid2[:,:,1]+=((12.6*G(Z-8.,71.)+2.2*G(Z-159.,44.))*R(Z,291.,160.))[:,None]
  mid2[:,:,0]-=(13.1*phase**1.63-1.37*G(Z-89.,54.))[:,None]
  label='27 偏右细束'
 else:
  u=.844-.095*G(Z-629.,176.)-.17*G(Z-177.,83.)
  targetZ=29.6
  sk=-.085*R(Z,819.,701.)*R(Z,140.,264.)
  main=portion(g,0.,u-.004,n,.48,skew=sk)
  fine=portion(g,u+.006,1.,12,.67,1.-.16*R(Z,415.,282.),-.09*R(Z,337.,143.),skew=sk)
  phase=R(Z,166.,Z[-1])
  scale=1.-.54*R(Z,230.,100.)
  mid=fine.mean(1,keepdims=True);mid2=mid.copy()
  mid2[:,:,1]-=(10.9*G(Z-50.,82.)*R(Z,267.,146.))[:,None]
  mid2[:,:,0]+=(8.2*phase+1.73*G(Z-52.,42.)*R(Z,130.,68.)-.34*G(Z-100.,32.))[:,None]
  label='27 左侧细束'
 mid2[:,:,2]+=(phase*(targetZ-Z[-1]))[:,None]
 fine=mid2+(fine-mid)*np.stack([.4+.6*scale,scale,np.ones(len(scale))],1)[:,None,:]
 fine[:,:,0]*=s
 saveflow(m,sideidx(j,s),roundcaps(fair(fine,1.04)),'wisp','发尾细缕',s,8+j,label)
 return roundcaps(fair(main,.72))

hem=np.array([
 [279.,41,78,116,173,208,239],
 [223.,42,78,115,172,211,243],
 [164.,43,78,114,169,209,242],
 [118.,44,78,113,164,207,237],
 [88.,43,77,110,157,199,230],
 [68.,41,74,106,149,189,221],
 [46.,37,70,100,138,176,206],
 [29.,32,64,93,126,161,193],
 [14.,23,56,84,115,148,181],
 [2.,14,47,75,105,138,170],
 [-10.,8,35,64,97,131,163],
 [-19.,2,29,52,89,122,154]])
# z of onset, lateral offset from the inner contour at the tip, depth of
# the point and its height, amount of delayed rotation and curl.
TIP={1:[(193.,-2.7,151.,-15.8,-.9,2.3,3.6),
 (138.,2.,140.,5.,.6,2.4,6.35),(194.,3.,154.,-6.,1.7,-3.,5.7),
 (159.,.4,130.,19.,-.7,-4.1,5.92),(197.,1.,122.,7.,3.8,-2.9,5.27),
 (211.,1.4,101.,38.,3.7,-2.1,6.6)],
 -1:[None,(210.,2.,161.,-11.,1.7,-3.6,5.4),
 (164.,3.,139.,16.,2.7,2.6,4.35),(161.,2.6,124.,.1,1.,4.3,6.2),
 (188.,1.,138.,36.,1.5,1.2,5.61),(171.,5.,110.,24.,1.7,-3.5,6.6)]}
def drift(z,s):
 zz=np.asarray(z)[:,None]
 base=spline(z,hem,.69)
 delta=np.array([
 [305.,0,0,0,0,0,0],
 [222.,5,-5,-4,3,-1,2],
 [147.,8,1.5,7,4,4,2],
 [97.,2,6,6,-3,5,2],
 [58.,-5.8,-1.,5.,-6,1,1.],
 [21.,-5.,-7.,2.,-4.,-.5,-3.],
 [-15.,-5.,-6.,-.7,-2.,0,-6.]]) if s>0 else np.array([
 [305.,0,0,0,0,0,0],
 [213.,-2.5,5.,3.,-6.,3.,-3.],
 [155.,-6.,7.5,-4.,-6.,1.,-8.],
 [98.,-4.,.5,-9.,2.,-1.,-11.],
 [58.,5.,-7.,-4.,6.,-.5,-7.],
 [25.,8.,-5.,1.,1.4,-4.,-6.],
 [-15.,5.,-2.,-3.,-3.,-7.,-8.]])
 return base+spline(z,delta,.65)*R(zz,331.,233.)
def drop(G,z,j,s,w):
 A,B=G;H,offset,Y,e,mv,d1,k=TIP[s][j]
 U,S=ring(w);Z=z[:,None]
 c=.5*(A+B)
 D=.5*(A-B)
 C=drift(z,s)
 lo=C[:,j-1:j] if j>0 else -drift(z,-s)[:,0:1];hi=C[:,j:j+1]
 p=np.clip((H-Z)/(H-e),0.,1.)
 if j:
  X=lo+offset
  edge=lo+(.27*offset*p**1.46+.73*offset*p**3.42)+mv*np.sin(pi*p)**2
  edge2=hi-(hi-X)*(.089*p**1.94+.214*p**3.24+.68*p**k)
 else:
  X=offset
  edge=lo+(X-lo)*(.992*p**5.3)
  edge2=hi+(X-hi)*(.992*p**5.3)
 a=R(Z,298.,148.)
 # The outer and return face converge into the same projected cut.
 u=.005+.99*U
 x0=c[...,0]
 xx=mix(x0,edge*(1.-u)+edge2*u,a)
 sig=signedpow(S,.52+.39*p)
 xx+=sig*(D[...,0]*(1.-.93*a)+.21*a)*(1.-.98*p**3.24)
 yp=.24*p**1.44+.76*p**4.09
 yy=c[...,1]*(1.-yp)+Y*yp+d1*np.sin(pi*p)**2
 yy+=D[...,1]*sig*(1.-.988*(.11*p**1.25+.89*p**3.85))
 q0=np.clip((e+116.-Z)/116.,0.,1.)
 bias=[.52,.74,.86,.89,.86,.94][j]
 Z=Z-116.*bias*q0**2.39*(1.-q0)
 return xyz(xx,yy,Z)
def roundcaps(g):
 # Replace only end cross-sections by the corresponding first harmonic:
 # each cap is coplanar and convex even where the root follows the part.
 w=g.shape[1];A=np.arange(w)*2*pi/w
 co,si=(a[None,:,None] for a in (np.cos(A),np.sin(A)))
 mid=g.mean(1,keepdims=True)
 d=g-mid
 flat=mid+2.*(co*(d*co).mean(1,keepdims=True)+si*(d*si).mean(1,keepdims=True))
 k=np.arange(len(g))
 cap=mix(g,flat,R(k,3,0)+R(k,len(g)-5,len(g)-2))
 # Similar cross-sections for the final pair of rings prevent a twist where
 # the swept centreline is nearly horizontal.
 r=np.linalg.norm(cap[-2]-mid[-2],axis=1).max()
 shrink=np.clip(.285/max(r,.01),.095,.66)
 cap[-1]=mid[-1]+shrink*(cap[-2]-mid[-2])
 return cap
def fall(j,s,w):
 E=TIP[s][j][3]
 z=np.r_[np.arange(741.,279.,-7.),np.linspace(278.,E,52)]
 # Sample heights join the same longitudinal rails as interpolate over the crown.
 G=coat_profiles(j,s,w,z)
 low=drop(G,z,j,s,w)
 return low
def triallock(m,j,s,w=None):
 if w is None:w=20 if j not in (0,3,5) else 24
 head=upper(j,s,w)
 U,S=ring(w)
 H=depth(*head,S,.53)
 hz=H[-15:,:,2].mean(1)
 if j<6:
  H[-15:]=mix(H[-15:],depth(*coat_profiles(j,s,w,hz),S,.52),R(hz,803.,747.))
 elif j==6:H[-15:]=mix(H[-15:],section4(WING,hz,w,.71),R(hz,788.,747.))
 elif j==7:H[-15:]=mix(H[-15:],section4(SIDE,hz,w,.69),R(hz,783.,747.))
 if j<6:low=fall(j,s,w)
 elif j==6:low=wings(s,w)
 elif j==7:low=sidefall(s,w)
 g=np.concatenate([H,low])
 g=roundcaps(fair(g,1.63))
 Z=g[:,:,2].mean(1)[:,None]
 if j in [5,6]:
  # Angle the front lip of the two shoulder ribbons. The longitudinal
  # surfaces lap in profile while keeping a shared, positive part line.
  w=R(Z,957.,850.)*R(Z,540.,610.)*G(U+j-6.,.697)
  g[:,:,1]+=w*(signedpow(S,.61)*(2.42+1.55*R(Z,810.,686.))-1.08)
  g[:,:,1]-=w*((5.68+.59*R(Z,693.,751.))*G(U+j-6,.042))
 if j in [6,7]:
  # Follow the forward curl of the ear crease across the return surface.
  t=G(U+j-7.,.355)
  w=R(Z,907.,808.)*R(Z,543.,615.)*t
  d=R(Z,783.,670.)
  g[:,:,1]-=w*(signedpow(S,.6)*(4.25+d*3.9)+2.8*d)
  g[:,:,0]+=w*R(Z,800.,707.)*(1.7 if j==6 else -1.35)
 if j==7:
  g[:,:,1]+=spline(Z.ravel(),[(775.,0),(709.,0),(670.,-2.3),(624.,-6.),(582.,-5.2),(544.,2.4),(507.,7.1),(441.,8.9),(397.,9.3),(352.,7.15),(329.,7.3),(302.,10.1),(276.,14.),(243.,15.2)])

 if j in [6,7]:g=fork(m,j,s,g)
 if (j,s) in [(0,1),(3,1)] and 'weft' in globals():g=weft(m,j,s,g)
 g[:,:,0]*=s
 saveflow(m,sideidx(j,s),g,'fall' if j<7 else 'sidelock','后发' if j<7 else '长鬓发',s,j)
def group(m):
 triallock(m,0,1)
 for s in (1,-1):
  for j in range(1,8):
   if j==6 and 'wings' not in globals():continue
   if j==7 and 'sidefall' not in globals():continue
   triallock(m,j,s)
def study(tag='flow',show=True):
 m=body();hairline(m);group(m)
 if 'fringe_set' in globals():fringe_set(m)
 if 'secondary' in globals():secondary(m)
 m.dump(tag,False)
 inspect(m)
 if show:headview(tag)
 return m
if __name__=='__main__':study(show='fast' not in sys.argv)

