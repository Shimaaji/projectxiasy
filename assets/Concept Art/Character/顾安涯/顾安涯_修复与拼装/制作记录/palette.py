from parts import *
from functools import lru_cache
R=ramp
def gauss(t,width=1.):return np.exp(-np.square(t/width))
def spot(x,y,x0,y0,r,s):return gauss(x-x0,r)*gauss(y-y0,s)
def tint(c,delta,f):return np.asarray(c)+np.asarray(delta)*np.asarray(f)[...,None]
def over(c,d,f):return tint(c,np.asarray(d)-np.asarray(c),np.clip(f,0,1))
def edge(t,w,s=.125):return R(abs(t),w+s,w-s)
def shade(c,f):return np.asarray(c)*np.asarray(f)[...,None]
def interp(x,a,b):return np.interp(x,a,b)
def tone(t,positions,colors):
 pal=np.asarray(colors).T
 return np.stack([np.interp(t,positions,p) for p in pal],1)
def length2(x,y):return np.sqrt(x*x+y*y)
def seg(x,y,x0,y0,x1,y1):
 a=x1-x0;b=y1-y0;x=x-x0;y=y-y0
 t=np.clip((x*a+y*b)/(a*a+b*b),0,1)
 return length2(x-a*t,y-b*t)
def path(x,y,points):
 ds=seg(x,y,*points[0],*points[1])
 for a,b in zip(points[1:],points[2:]):ds=np.minimum(ds,seg(x,y,*a,*b))
 return ds
def fibre(p):
 x,y,z=p.T
 return np.sin(.36*x+.74*z-y*.2)*np.sin(.44*x-.33*z+y*.2)*.56+np.sin(3.84*x+1.26*z-1.17*y)*np.sin(2.8*z-1.38*x-.36*y)*.74
def iris(u,t):
 # Warm grey-violet iris, smoked upper lid, graduated pupil, light caught on the lower arc.
 x=(u-.5)*2;z=(t-.52)*2
 r=length2(x,z);theta=np.arctan2(x,z)
 col=tone(t,[0,.1,.23,.38,.52,.66,.82,1.],[[96,60,83],[155,113,134],[162,121,147],[121,90,115],[91,64,87],[64,44,62],[51,36,46],[37,27,37]])
 glow=spot(x,z,.05,-.77,.28,.32)
 col=tint(col,[42,34,17],glow)
 strand=(.46*np.sin(37*theta+.76)+.44*np.cos(22*theta-1.3)+.19*np.sin(76*theta+2.5))
 col=tint(col,[12,10,8],strand*R(r,.42,.72)*R(r,.98,.78)*R(t,.61,.15))
 arc=edge(r-.812,.023,.027)*R(z,-.06,-.64)*(.4+.6*np.cos(theta*2.9)**2)
 col=tint(col,[38,24,15],arc)
 col=over(col,[52,35,51],R(r,.865,.974)*(.69+.31*R(t,.23,.5)))
 col=over(col,[54,39,47],R(r,.93,.996))
 pupil=length2(x/.287,(z-.043)/.484)
 col=over(col,[68,43,63],R(pupil,1.26,.97)*.58)
 col=over(col,tone(t,[.24,.4,.6,.76],[[82,54,73],[61,45,64],[45,33,44],[39,27,36]]),R(pupil,1.06,.93))
 col=tint(col,[28,16,18],gauss(pupil-.93,.054)*R(t,.56,.23))
 col=tint(col,[21,25,32],spot(x,z,-.29,.157,.6,.35))
 col=tint(col,[28,23,26],spot(x,z,.47,-.56,.20,.17))
 for dx,dy,rx,ry,amount,rgb in [(-.305,.259,.093,.086,.98,[255,249,244]),(-.177,.205,.027,.025,.92,[255,244,238]),(.486,-.491,.052,.04,.84,[255,218,199]),(.354,-.56,.019,.017,.85,[255,221,221]),(-.46,-.52,.04,.024,.55,[224,190,200])]:
  rr=length2((x-dx)/rx,(z-dy)/ry)
  col=over(col,rgb,gauss(rr,1.8)*.22)
  col=over(col,rgb,R(rr,1.12,.8)*amount)
 return col
def facepaint(a,P,N,index):
 x,y,z=unplace(P,'h').T;X=abs(x)
 skin=R(y,-36,-85)
 base=tone(z,[495,557,611,640,690,746,833,926],[[231,176,137],[249,207,171],[248,201,159],[252,209,168],[252,214,175],[251,214,175],[244,199,164],[241,194,158]])
 col=tint(base,[1,3,5],skin)
 # cheeks, orbital and mouth planes carry the colour, independent of the triangles
 col=tint(col,[0,-19,-10],spot(X,z,78,706,39,22)*skin*.95)
 col=tint(col,[0,-11,-5],spot(X,z,62,718,31,8)*skin)
 col=tint(col,[-7,-28,-21],spot(X,z,64,755,45,15)*skin)
 col=tint(col,[-6,-34,-22],spot(X,z,62,725,31,4.6)*skin)
 col=tint(col,[2,8,7],spot(X,z,51,774,20,5)*skin)
 col=tint(col,[-1,-12,-8],spot(x,z,-4,695,12.7,14)*skin)
 col=over(col,[255,240,212],(.72*R(length2((x-2.)/3.,(z-696.5)/3.7),1.22,.34)+.38*spot(x,z,1.,701.,2.,6.))*skin)
 col=tint(col,[0,-6,-3],spot(x,z,3,660,26,6)*skin)
 col=tint(col,[0,-15,-8],spot(x,z,1,659,17,2.3)*skin)
 col=tint(col,[-8,-21,-10],spot(X,z,22,663,4,2.8)*skin)
 col=tint(col,[6,14,19],spot(x,z,3.5,655,10,2.2)*skin)
 col=over(col,[255,238,208],spot(x,z,3,654.2,3.6,1.)*skin*.95)
 col=tint(col,[-4,-13,-7],spot(x,z,-1,651,11,1.8)*skin)
 # very slight broken blush strokes below the outer eyelid
 for xx,zz in [(71,708),(76,709),(81,710),(86,711)]:
  col=tint(col,[-3,-13,-7],spot(X-(z-zz)*.48,z,xx,zz,.62,3.1)*skin)
 ear=R(X,107,125)*R(y,-50,-25)*R(z,674,699)*R(z,776,747)
 col=over(col,[242,169,126],ear*.67)
 col=tint(col,[-26,-33,-32],spot(X,z,126,727,6.,17.)*ear)
 col=tint(col,[10,13,9],spot(X,z,133,727,4.,23.)*ear)
 col=tint(col,[-10,-19,-13],R(z,627,607)*R(z,558,584)*R(y,104,32))
 # whites have an independent UV island and slot, no iris painted underneath
 ids=a['slot'][index]==1
 if ids.any():
  Z=z[ids];X=X[ids]
  upper=interp(X,[29,34,40,53,67,80,88,93,99],[737.9,741.38,745.99,751.59,753.11,751.38,747.81,742.82,742.4])
  d=upper-Z
  white=tone(d,[-1,2,7,11,13,26],[[166,113,105],[198,150,138],[228,198,177],[239,215,193],[254,238,218],[255,246,228]])
  white=tint(white,[-5,-13,-8],R(abs(X-61),18,31))
  col[ids]=white
 return col
def touch(t,p):
 x,y,z=unplace(p,'h').T;X=abs(x)
 if t=='smile':return tone(X,[0,5,16,22,25],[[188,107,84],[181,91,68],[136,61,44],[102,41,35],[138,67,46]])
 if t=='lash':
  c=tone(X,[28,47,77,97,108],[[105,61,47],[62,37,34],[53,35,34],[50,34,31],[73,46,40]])
  return tint(c,[17,14,11],spot(X,z,68,758,15,2.1)*.85)
 if t=='brow':return tone(X,[26,45,69,87,110],[[108,80,53],[71,55,39],[70,52,37],[76,58,39],[117,85,57]])
 if t=='tear':return tone(X,[38,51,73,88,94],[[209,141,107],[197,127,101],[152,82,63],[111,60,44],[91,50,39]])
 return np.broadcast_to(dict(smalllash=[121,67,49],nose=[185,108,79],lid=[179,107,85])[t],(len(p),3)).astype(float)
