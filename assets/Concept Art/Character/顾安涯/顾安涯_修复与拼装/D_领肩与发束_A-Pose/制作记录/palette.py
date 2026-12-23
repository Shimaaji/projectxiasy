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
 # Smoky mauve limbal ring, violet glass at the lower edge and a single warm catchlight.
 x=(u-.5)*2;z=(t-.512)*2
 r=length2(x,z);theta=np.arctan2(x,z)
 col=tone(t,[0,.12,.26,.43,.55,.65,.82,1.],[[97,60,78],[150,111,128],[145,111,132],[111,85,109],[90,69,86],[72,54,69],[57,42,48],[41,34,39]])
 col=tint(col,[-5,-8,-6],R(t,.39,.55))
 col=tint(col,[22,11,22],spot(x,z,.047,-.649,.472,.232))
 col=tint(col,[13,7,11],spot(x,z,-.46,-.51,.13,.18))
 # Broken arcs and a small number of unevenly spaced radial accents.
 rib=.39*np.sin(27*theta-.45)+.42*np.sin(43*theta-1.7)+.22*np.cos(71*theta+3.4)
 col=tint(col,[14,11,19],rib*R(r,.49,.73)*R(r,.97,.79)*R(z,.13,-.43))
 arc=gauss(r-.779,.028)*R(z,-.05,-.69)*(.15+.85*np.cos(theta*3.74)**2)
 col=tint(col,[34,23,34],arc)
 col=over(col,[71,45,66],R(r,.83,.99)*(.63+.28*R(t,.17,.39)))
 col=over(col,[54,39,49],R(r,.94,.997))
 pupil=length2(x/.266,(z-.096)/.445)
 col=over(col,[72,50,75],R(pupil,1.325,.98)*.57)
 col=over(col,tone(t,[.28,.4,.55,.76],[[75,49,68],[68,53,66],[54,43,53],[45,35,39]]),R(pupil,1.068,.957))
 col=tint(col,[28,9,26],gauss(pupil-1.03,.052)*R(z,-.08,-.415))
 col=tint(col,[11,12,16],spot(x,z,.15,.129,.69,.29))
 col=tint(col,[11,13,14],spot(x,z,-.41,.119,.18,.11))
 col=tint(col,[25,8,25],spot(x,z,.372,-.526,.18,.14))
 col=tint(col,[-14,-9,-8],R(z,.24,.51)*R(r,.96,.82))
 for dx,dy,rx,ry,amount,rgb in [(-.224,.272,.068,.067,.82,[245,220,203]),(-.114,.212,.022,.019,.62,[233,206,189]),(.071,-.688,.139,.102,.601,[222,154,213]),(.178,-.634,.052,.046,.62,[254,188,243]),(-.501,-.483,.029,.031,.72,[236,184,194]),(.502,-.48,.018,.025,.59,[229,178,219])]:
  rr=length2((x-dx)/rx,(z-dy)/ry)
  col=over(col,rgb,gauss(rr,1.83)*.14)
  col=over(col,rgb,R(rr,1.115,.714)*amount)
 # Rose-grey eyes with a cool shadow and a muted lower half light.
 val=tone(t,[0,.16,.32,.63,.9,1.],[[119,77,72],[169,130,137],[148,112,117],[103,86,84],[68,56,53],[52,43,38]])
 col=col*.55+val*.45
 col+=np.array([11.,14.,-1.])
 col=tint(col,[1.,3.,7.],gauss(r-.71,.32)*R(t,.61,.28))
 col=tint(col,[-7.,-6.,-8.],R(pupil,1.062,.75))
 col=tint(col,[29.,16.,34.],gauss((x-.09)/.148)*gauss((z+.674)/.116))
 col=over(col,[253,222,184],.71*R(length2((x+.205)/.064,(z-.248)/.073),1.45,.76))
 return col
def lips(P,h):
 x,y,z=unplace(P,'h').T
 u=abs(x)/24.6
 col=tone(u,[0,.53,.842,.94,1.],[[228,163,115],[213,148,101],[153,89,53],[133,77,40],[179,123,77]])
 col=tint(col,[38,40,22],gauss(h+.71,.24)*R(u,.74,.53))
 window=1.04-.771*u**2
 shape=R(u,.774,.472)*R(h,.39,.044)*R(h,-.927,-.62)
 col=over(col,[247,208,158],shape*window)
 col=tint(col,[24,21,22],gauss(u-.12,.35)*gauss(h+.32,.23))
 return col
def facepaint(a,P,N,index):
 x,y,z=unplace(P,'h').T;X=abs(x)
 skin=R(y,-36,-85)
 base=tone(z,[495,557,611,640,690,746,833,926],[[216,160,117],[241,197,150],[239,192,141],[243,201,154],[245,202,153],[243,206,158],[241,199,152],[232,184,138]])
 col=tint(base,[1,3,5],skin)
 # cheeks, orbital and mouth planes carry the colour, independent of the triangles
 col=tint(col,[1,-7,-4],spot(X,z,77,707,40,19)*skin*.89)
 col=tint(col,[.5,-6,-4],spot(X,z,65,717,32,7.6)*skin)
 col=tint(col,[-4,-17,-15],spot(X,z,64,755,45,15)*skin)
 col=tint(col,[-3,-14,-12],spot(X,z,62,725,31,5.6)*skin)
 col=tint(col,[2,8,7],spot(X,z,51,774,20,5)*skin)
 col=tint(col,[-6,-12,-9],spot(x,z,-6,696,13.6,13.6)*skin)
 col=over(col,[252,223,183],(.74*R(length2((x-2.1)/2.35,(z-696.5)/3.11),1.24,.42)+.24*spot(x,z,.94,702.,1.4,4.1))*skin)
 col=tint(col,[-4,-6,-5],gauss(z-691-.29*x,3.11)*gauss(x+2,5.61)*skin)
 col=tint(col,[6,11,14],gauss(z-717.8+.085*(X-69),1.47)*gauss(X-72,11.3)*skin)
 col=tint(col,[1,13,11],gauss(z-714.8+.14*(X-72),.95)*gauss(X-76,2.36)*skin)
 col=tint(col,[0,-9,-5],spot(x,z,3,660,26,6)*skin)
 col=tint(col,[0,-8,-4],spot(x,z,1,659,19,2.5)*skin)
 col=tint(col,[-8,-21,-10],spot(X,z,22,663,4,2.8)*skin)
 col=tint(col,[6,14,19],spot(x,z,3.5,655,10,2.2)*skin)
 col=over(col,[250,212,171],spot(x,z,3,654.2,4.9,1.13)*skin*.95)
 col=tint(col,[-2,-7,-4],spot(x,z,-1,651,9.5,1.6)*skin)
 # very slight broken blush strokes below the outer eyelid
 for xx,zz in [(71,708),(76,709),(81,710),(86,711)]:
  col=tint(col,[-3,-13,-7],spot(X-(z-zz)*.48,z,xx,zz,.52,2.6)*skin*.52)
 ear=R(X,107,125)*R(y,-50,-25)*R(z,674,699)*R(z,776,747)
 col=over(col,[249,193,133],ear*.49)
 # The helix wraps toward the lobe. Feather it toward the temple.
 dr=R(y,-10,-21)*R(y,-57.,-45.)*R(z,696.,711.)*R(z,757.,748.)*R(X,110.,123.)
 xt=X-.32*(z-726.)+.0085*(z-727.)**2
 shell=length2((xt-128.5)/9.47,(z-726.)/19.7)
 bowl=length2((xt-126.)/7.83,(z-724.5)/14.36)
 col=over(col,[216,141,84],.48*dr*R(shell,1.03,.72))
 col=tint(col,[-8,-15,-14],gauss(shell-.8,.139)*dr*R(z,714.,732.))
 col=tint(col,[-10,-18,-16],R(bowl,.88,.42)*dr)
 col=tint(col,[11,21,17],gauss(shell-1.21,.162)*dr)
 fold=gauss(xt-127.2-.35*(z-722.)+.041*(z-722.)**2,1.45)*gauss(z-723.,8.7)
 col=tint(col,[21,27,24],fold*dr)
 col=tint(col,[6,10,6],spot(X,z,118.,704.,6.8,5.9)*ear)
 col=tint(col,[-4,-7,-7],R(z,627,607)*R(z,558,584)*R(y,104,32))
 col=tint(col,[3,8,13],R(z,640.,607.)*R(z,532.,579.))
 col=tint(col,[-2,-3,-6],skin*spot(X,z,53,701,65,51))
 # whites have an independent UV island and slot, no iris painted underneath
 ids=a['slot'][index]==1
 if ids.any():
  Z=z[ids];X=X[ids]
  upper=interp(X,[29,34,40,53,67,80,88,93,99],[737.9,741.38,745.99,751.59,753.11,751.38,747.81,742.82,742.4])
  d=upper-Z
  white=tone(d,[-1,2,7,11,13,26],[[139,101,70],[169,135,105],[204,177,138],[217,193,156],[232,211,175],[243,223,186]])
  white=tint(white,[-5,-13,-8],R(abs(X-61),18,31))
  col[ids]=white
 return col
def touch(t,p):
 x,y,z=unplace(p,'h').T;X=abs(x)
 if t=='smile':return tone(X,[0,5,16,22,25],[[188,107,84],[181,91,68],[136,61,44],[102,41,35],[138,67,46]])
 if t=='lash':
  c=tone(X,[28,47,77,97,108],[[132,96,57],[97,79,52],[79,65,44],[75,59,42],[99,84,59]])
  return tint(c,[21,17,11],spot(X,z,67,758,16,2.)*.88)
 if t=='brow':return tone(X,[26,45,69,87,110],[[108,80,53],[71,55,39],[70,52,37],[76,58,39],[117,85,57]])
 if t=='tear':return tone(X,[38,51,73,88,94],[[220,160,118],[203,148,116],[173,108,74],[131,82,53],[117,79,47]])
 return np.broadcast_to(dict(smalllash=[153,103,70],nose=[210,162,110],lid=[177,125,84])[t],(len(p),3)).astype(float)
