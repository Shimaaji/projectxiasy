"""Depth stacking of the fringe. The forehead fan has two overlapping
planes and a forward return at the cheek. Each lock keeps its own complete
path from the part, including thin secondary points."""
from flow_gu import *
def fan_surface(x,z):
 base=curve(z,[731,743,750,758,765,775,790,807,831,855,879,901,920,933,943,950],
 [163.,166.,174.,181.,185.5,191.,195.,198.,199.,198.3,194.,187.,175.,162.,146.,133.])
 falloff=curve(z,[741,757,775,801,829,863,901,933,948],[.00295,.00318,.00335,.00378,.00404,.00426,.00467,.0054,.00465])
 return base-falloff*x*x
def overlap_fan(j,g):
 w=g.shape[1];U,S=ring(w)
 x,y,z=np.moveaxis(g,2,0)
 t=z.mean(1)[:,None]
 if j in [0,8]:
  s=-1 if j==0 else 1
  edge=U if j==0 else 1.-U
  # Long face-framing arcs overlap both the thinner outer fringe and
  # short sideburns, turning back up under the rising crest.
  t0=R(t,946.,887.)*R(t,703.,794.)
  xt=x+s*(.94*G(t-932.,7.4))*edge**1.62-s*t0*edge**1.5*(4.5+3.4*G(t-848.,44.))
  depth=-y+t0*(.6+6.7*edge**1.7+1.9*G(t-755.,30.))
  under=fan_surface(xt,z)+1.6+4.75*signedpow(S,.61)
  wgt=R(t,944.,920.)*R(t,749.,774.)*R(edge,.23,.92)
  depth=mix(depth,np.maximum(under,depth),wgt)
  return xyz(xt,-depth,z)
 # At the high crest the rails start close. They first turn in depth and
 # subsequently change width. The furthest and nearest planes never coincide.
 start=.0+R(t,943.,911.)
 end=g[-1,:,2].mean();rise=R(t,end+.1,end+38.)
 blend=R(t,945.,909.)
 cover=R(t,921.,863.)*R(t,end+4.,end+56.)**.68
 lo,hi=[(0.,0.),(-4.,4.7),(-4.4,3.8),(-5.6,8.2),(-3.1,3.2),(-8.,3.),(-2.,4.3),(-4.,4.2),(0.,0.)][j]
 motion=[0.,-2.,-2.8,-1.8,1.4,.77,3.,2.][j]
 arc=motion*R(t,921.,864.)*R(t,end+1.,end+41.)*np.sin((t-809.)*.026+.51*j)
 xt=x+((1.-U)*lo+U*hi)*cover+arc
 # Change each point independently so it reads as a taper at eye level.
 turnp=R(t,end+54.,end+5.)
 mid=x.mean(1)[:,None]
 tipcurve=[0.,-.2,2.45,1.6,-1.6,-1.35,-1.1,-1.4][j]
 xt+=turnp*tipcurve
 xt-=(x-mid)*R(t,end+46.,end+8.)*R(t,end+.01,end+11.)*[0.,.31,.29,.18,.32,.19,.21,.13][j]
 d0=fan_surface(xt,z)
 # Thin lens sections sit against one another on a slant. A slight torsion
 # crosses the secondary locks beneath the primary ones at different heights.
 top=j in (2,4,6)
 shift=[0.,-11.36,.2,-10.2,-.4,-10.,-1.,-11.4][j]
 th=[0.,3.36,5.4,4.15,5.82,4.25,4.6,3.53][j]
 width=R(t,end-.7,end+29.)
 scale=.11+.89*width**.55
 torsion=[0.,-1.47,-1.6,1.3,-2.35,1.45,1.5,-.8][j]*(2.*U-1.)*scale*np.sin(.014*t+.13*j)
 roll=(.48+1.95*np.sin(pi*U)**2.2)*scale
 layer=d0-3.5+shift+roll+torsion+th*signedpow(S,.68)*scale
 dep=mix(-y,layer+R(t,end+49,end)*R(abs(xt),23.,88.)*4.05,blend)
 return roundcaps(fair(xyz(xt,-dep,z),1.01))
def forelock(m):
 fringe_set(m)
 for j in range(9):
  k=lockname(20+j);a=m[k]
  g=unplace(a['v'][:-2].reshape(a['rows'],a['cols'],3),'h')
  new=overlap_fan(j,g)
  m.pop(k)
  if j in (1,2,4,6):new=filaments(m,j,new,a)
  saveflow(m,20+j,new,a['kind'],a['zone'],a['side'],j)

def filaments(m,j,g,a):
 # Thin points are cut back up the whole length of the clump. Vary the
 # relative width as the overlying lip crosses the neighbouring section.
 z=g[:,:,2].mean(1)
 end=z[-1]; p=R(z,end+50.,end+7.)
 t=R(z,end+37.,end)
 w=g.shape[1]
 main=g
 def sub(plane,edge,width,thin,stagger,reach,side,offset,dx,depth,number):
  # A tucked face of the blade rotates into view just before the tip.
  # Close the smaller end on its own curved path.
  quarter=R(z,920.,829.)*R(z,end+13.,end+52.)
  split=width+stagger*R(z,end+114.,end+35.)+reach*R(z,end+45.,end+9.)
  sk=-edge*((.274 if j==4 else .202)*quarter+.036*p)
  gap=.003+(.038 if j in [1,6] else .008)*R(z,920.,944.)
  if edge<0:
   base=portion(plane,split+gap,1.,w,.56,skew=sk)
   blade=portion(plane,0.,split-gap,12,.74,1.-thin*.42*quarter,-.19*quarter,skew=sk)
  else:
   base=portion(plane,0.,1.-split-gap,w,.54,skew=sk)
   blade=portion(plane,1.-split+gap,1.,12,.76,1.-thin*.42*quarter,-.15*quarter,skew=sk)
  # A different delay on each side keeps the three tips from forming a fork comb.
  if j==4:
   # Increase the slant of the meeting chord on the two longer blades.
   u,cs=ring(blade.shape[1])
   roll=R(z,908.,822.)*R(z,end+22.,end+56.)
   blade[:,:,1]-=(.34+.23*edge)*roll[:,None]
  trail=R(z,end+39.,end+.1)**1.72
  blade[:,:,0]+=(edge*(offset*p+dx*trail))[:,None]
  blade[:,:,1]+=(depth*t+.63*quarter)[:,None]
  blade[:,:,2]+=(side*trail)[:,None]
  key='22 刘海 %02d · 分梢%s'%(j,number)
  saveflow(m,20+j,roundcaps(fair(blade,.91)),'bang','刘海',a['side'],j+3,key)
  return roundcaps(fair(base,.65))
 if j==4:
  main=sub(main,-1,.085,.8,.07,.065,1.2,1.06,3.75,2.5,'A')
  main=sub(main,1,.09,.87,.091,.053,-.74,.72,4.23,1.5,'B')
 if j==2:main=sub(main,1,.135,.78,.069,.026,2.9,.42,.91,1.35,'A')
 if j==1:main=sub(main,-1,.215,.81,.085,.027,.9,.48,2.67,1.04,'A')
 if j==6:main=sub(main,1,.181,.63,.071,.022,2.7,.73,1.29,.94,'A')
 return main
# Coordinates on a shared transverse chart. The first parameter runs across
# the high grooves, the second from the cloth side to the lit surface. A
# variable oblique divide lets one lock fold over another, even on the
# reverse side where the inner curtain is visible through the forearms.
def sample_rail(arr,u):
 i=np.clip(np.floor(u).astype(int),0,arr.shape[1]-2)
 t=u-i
 a=np.take_along_axis(arr,i,axis=1)
 b=np.take_along_axis(arr,i+1,axis=1)
 c=np.take_along_axis(arr,np.maximum(i-1,0),axis=1)
 d=np.take_along_axis(arr,np.minimum(i+2,arr.shape[1]-1),axis=1)
 c=np.where(i==0,2*a-b,c);d=np.where(i==arr.shape[1]-2,2*b-a,d)
 return a+t*(b-a)+.39*t*(1.-t)*((1.-t)*(2*a-c-b)+t*(2*b-a-d))
def curtain(z,u,v,s):
 # This frame continues out of the high-poly crown into the fan below
 # the nape. Keep the measured outer lip of the free wing.
 Z=z[:,None]
 cols=[]
 for side in (-s,s):
  table=np.zeros((len(z),7,4))
  for k in range(1,6):
   a,b=coat_profiles(k,side,8,z)
   for i,j in [(k,0),(k+1,4)]:
    table[:,i,:2]=a[:,j,:2]
    table[:,i,2:]=b[:,j,:2]
  table[:,0,1]=section(yo,z)[:,0]
  table[:,0,3]=table[:,0,1]-section(dy,z)[:,0]
  alpha=R(Z,300.,135.)
  for axis in [0,2]:
   table[:,1:,axis]=mix(table[:,1:,axis],drift(z,side),alpha)
   table[:,:,axis]*=side*s
  cols.append(table)
 fr=np.concatenate([cols[0][:,::-1],cols[1][:,1:]],axis=1)
 xs,ys,xi,yi=[sample_rail(col,u+6) for col in np.moveaxis(fr,2,0)]
 return xyz(mix(xi,xs,v),mix(yi,ys,v),Z)
# The rolls have different phases and reach around the head. Left and
# right are keyed independently to offset the lower fork elevations.
ROLL={1:np.array([
 [907.,0,0,0,0,0,0,0],
 [803.,0,.24,-.57,-.42,.21,-.54,0],
 [691.,0,.56,-.89,-.95,.47,-.85,0],
 [550.,0,.81,-.91,-.89,.66,-.85,0],
 [415.,0,1.14,-.91,-.97,.84,-.89,0],
 [298.,0,.93,-.78,-1.04,.92,-.98,0],
 [201.,0,.64,-.78,-.85,1.16,-.84,0],
 [115.,0,.84,-.79,-.73,.68,-.58,0],
 [46.,0,.88,-.41,-.59,.72,-.38,0],
 [-18.,0,.72,-.49,-.42,.74,-.36,0]]),
 -1:np.array([
 [902.,0,0,0,0,0,0,0],
 [796.,0,.19,-.3,.14,.076,.31,0],
 [691.,0,.42,-.89,.53,.28,.54,0],
 [550.,0,.69,-.95,.62,.11,.72,0],
 [415.,0,.71,-1.,.78,.43,.59,0],
 [298.,0,1.16,-.83,.78,.32,.81,0],
 [201.,0,1.18,-.93,.52,-.23,.82,0],
 [115.,0,.98,-1.11,.68,-.47,1.02,0],
 [46.,0,.82,-1.13,.46,-.31,.61,0],
 [-18.,0,.44,-1.05,.39,-.36,.38,0]])}
def overlap_curtain(j,s,base):
 h,w,_=base.shape
 U,S=ring(w);z=base[:,:,2].mean(1);Z=z[:,None]
 # Start tapering the section at the crest. Each tier gets its own
 # focal plane, with some locks draping over two adjacent base locks.
 dif=spline(z,ROLL[s],.64)
 left=dif[:,j:j+1] if j else -spline(z,ROLL[-s],.64)[:,1:2]
 right=dif[:,j+1:j+2]
 e=z[-1]
 p=np.clip((TIP[s][j][0]-Z)/(TIP[s][j][0]-e),0.,1.)
 active=R(Z,931.,693.)
 lip=(right-left)*.109+.046*np.sin(Z*.013+j*1.84*s)
 lip=np.clip(lip,-.213,.215)*active
 if j==0:lip*=.83
 if j==5:lip=lip*(1.-U**1.65)
 sig=signedpow(S,.57+.16*p)
 # Giving the endpoints more of the roll keeps the contact tangent
 # while the high point of each clump stays free.
 bend=(1.-U)*left+U*right
 rim=(.064*np.sin(pi*U)**2-.017)*active
 a=.49-.81*abs(lip)+rim
 v=.5+lip+sig*a
 q=.006+.988*U
 baseu=j+q if j else 2.*q-1.
 # Follow the inner edge on the descent into an individual, soft point.
 H,offset,Y,end,mv,d1,k=TIP[s][j]
 point=0.05 if not j else j+.032
 pinch=(.065*p**1.87+.265*p**3.32+.67*p**(k*1.21))
 if j==0:pinch*=.29+.27*p**4.25
 # Late tucks differ in sweep and reach. The section continues to rotate
 # as the underside of each lock meets the turn into the next.
 else:
  change=[0.,-2.7,1.94,1.81,-2.4,2.76][j] if s>0 else [0.,1.67,-2.7,2.6,-2.6,.94][j]
  point+=change*.041
  dx=[0.,-1.2,-13.9,3.1,-10.,-13.7][j] if s>0 else [0.,-4.,1.9,6.8,.1,-6.][j]

 u=mix(baseu,point,pinch*.99)
 u+=.038*np.sin(pi*p)**2*(mv/3.)
 shrink=(.13*p**1.93+.87*p**4.17)
 v=mix(v,.48,.991*shrink)
 u+=bend*(v-.5)*(1.-.91*pinch)
 rail=curtain(z,u,v,s)
 C=cuts(z)[:,:6]
 lut=np.concatenate([-C[:,::-1],np.zeros(Z.shape),C],axis=1)
 ang=sample_rail(lut,u+6)
 A,B=bandarc(z,0,s,(ang/C[:,0:1]+1.)*.5)
 root=mix(B,A,v)
 rail=mix(root,rail,R(z,804.,743.))
 if j==0:rail[:,:,0]-=R(Z,56.,-16.)**2*3.03
 rail[:,:,1]+=6.7*R(Z,635.,484.)*R(Z,201.,349.)*R(abs(rail[:,:,0]),129.,82.)*(1.-v)
 rail[:,:,1]+=R(Z,580.,448.)*R(Z,307.,403.)*G(abs(rail[:,:,0])-112.,68.)*5.5*(1.-v)
 mid=rail[:,:,1].mean(1,keepdims=True)
 if j==2 and s==1:d1=1.2
 rail[:,:,1]+=(Y-mid)*shrink+d1*np.sin(pi*p)**2
 if j:
  rail[:,:,0]+=dx*p**4.16
  turn=[0.,.54,.37,.86,.68,.33][j] if s>0 else [0.,.61,.34,.64,.54,.47][j]
  rail[:,:,0]+=turn*(23.*(p**2.4-p**7.7)-6.6*p**8.3)
  rail[:,:,2]+=np.maximum(.0,turn-.61)*11.*p**4.1
  lean=[0.,2.55,.49,-.22,-2.3,1.3][j] if s>0 else [0.,-3.34,2.5,1.02,4.18,-3.9][j]
  rail[:,:,1]+=lean*R(Z,227.,84.)

 # Blend through whole stations above the shoulder, preserving the high
 # arc of the crown as well as the turning edge by the ear.
 return roundcaps(fair(mix(base,rail,R(z,936.,877.)),1.16))
def group_stack(m):
 nape(m);inside(m)
 for j,s in [(0,1)]+[(i,s) for s in (1,-1) for i in range(1,8)]:
  if j in (6,7):
   side_stack(m,j,s)
   continue
  w=24 if j in (1,2,4,5) else 28
  U,S=ring(w);H=depth(*upper(j,s,w),S,.53)
  hz=H[-15:,:,2].mean(1)
  H[-15:]=mix(H[-15:],depth(*coat_profiles(j,s,w,hz),S,.52),R(hz,803.,747.))
  guide=roundcaps(fair(np.concatenate([H,fall(j,s,w)]),1.63))
  g=overlap_curtain(j,s,guide)
  if j==5:g=lap(g,s)
  if 'branch' in globals():g=branch(m,j,s,g)
  g[:,:,0]*=s
  saveflow(m,sideidx(j,s),g,'fall','后发',s,j)
def side_base(m,j,s,w=None):
 if w is None:w=24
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
  w=R(Z,957.,850.)*R(Z,540.,610.)*G(U+j-6.,.444)
  g[:,:,1]+=w*(signedpow(S,.61)*(7.5+3.97*R(Z,810.,686.))-1.08)

 if j in [6,7]:
  # Follow the forward curl of the ear crease across the return surface.
  t=G(U+j-7.,.355)
  w=R(Z,907.,808.)*R(Z,543.,615.)*t
  d=R(Z,783.,670.)
  g[:,:,1]-=w*(signedpow(S,.6)*(4.25+d*3.9)+2.8*d)
  g[:,:,0]+=w*R(Z,800.,707.)*(1.7 if j==6 else -1.35)
 if j==7:
  g[:,:,1]+=spline(Z.ravel(),[(775.,0),(709.,0),(670.,-4.1),(624.,-10.4),(582.,-10.7),(544.,-3.5),(507.,2.9),(441.,8.9),(397.,9.3),(352.,7.15),(329.,7.3),(302.,10.1),(276.,14.),(243.,15.2)])


 return g

def lap(g,s):
 z=g[:,:,2].mean(1)[:,None];U,S=ring(g.shape[1])
 weight=R(z,957.,850.)*R(z,540.,610.)*G(1.-U,.393)
 g[:,:,1]+=weight*(signedpow(S,.61)*(7.5+3.97*R(z,810.,686.))-1.08)
 g[:,:,0]+=(12.4+1.32*s)*R(z,497.,223.)*R(z,20.,159.)*U**1.3
 return roundcaps(fair(g,.92))
def side_stack(m,j,s):
 g=side_base(m,j,s)
 if j==6:
  z=g[:,:,2].mean(1)[:,None];U,S=ring(g.shape[1])
  g[:,:,0]-=R(z,515.,233.)*R(z,65.,178.)*(6.8-1.5*s)*(1.-U)**2
 g=sidefork(m,j,s,g)
 g[:,:,0]*=s
 saveflow(m,sideidx(j,s),g,'fall' if j<7 else 'sidelock','后发' if j<7 else '长鬓发',s,j)
def rotate_section(g,delta):
 # Move the separating chord around the transverse contour to let the
 # smaller lock sit on top of (or behind) its parent. Rotation is in turns.
 h,n,_=g.shape
 q=np.arange(n)[None,:]+n*delta[:,None];i=np.arange(h)[:,None]
 j=np.floor(q).astype(int);t=(q-j)[...,None]
 a=g[i,(j-1)%n];b=g[i,j%n];c=g[i,(j+1)%n];d=g[i,(j+2)%n]
 return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
def sidefork(m,j,s,g):
 Z=g[:,:,2].mean(1);w=g.shape[1]
 if j==6:
  turn=R(Z,925.,752.)*R(Z,215.,418.)*(.115+.033*np.sin(.014*Z+1.4*s))
  g=rotate_section(g,-turn)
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
  turn=R(Z,829.,660.)*R(Z,405.+28.*s,534.+17.*s)*(.196+.034*np.sin(.015*Z+.81*s))
  g=rotate_section(g,turn)
  start=.834-.096*R(Z,678.,362.)+.023*G(Z-338.,45.)
  primary=portion(g,0.,start-.004,w,.5)
  ribbon=portion(g,start+.011,1.,12,.66,.87,-.02)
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

# Secondary locks share their parent's long arc at the crown. Different
# exposed sides and release heights keep the branch points away from a row.
FORK_REAR={
 # side, root fraction, main drift and lower fraction, z of last swell, breadth
 # projection, y, z at the free tip, skew, lean through the final sweep.
 (0, 1):(-1,.123,.031,.041,172.,101.,12.9,13.5,1.7,.153,2.4,'27 中束偏右'),
 (3, 1):(-1,.102,.081,.102,224.,120.,26.7,43.1,22.,.145,4.52,'27 左侧内梢'),
 (5, 1):( 1,.146,.043,.143,264.,88.,19.8,-18.6,25.,.125,-1.47,'27 左侧外梢'),
 (4,-1):(-1,.129,.075,.103,240.,114.,21.6,22.3,73.,.174,3.63,'27 右侧分梢'),
 (2,-1):( 1,.136,.071,.105,184.,81.,11.4,5.9,22.,.133,3.1,'27 右侧小束')}
def branch(m,j,s,g):
 if (j,s) not in FORK_REAR:return g
 edge,root,sw,low,st,breadth,dtx,dty,tz,tilt,dx,label=FORK_REAR[j,s]
 z=g[:,:,2].mean(1);e=z[-1]
 crest=R(z,934.,731.)
 swirl=R(z,329.,136.)
 release=R(z,st,e)
 p=(root+sw*G(z-st,breadth)+low*R(z,st+40.,e+31.)
  +.04*crest*np.sin(z*(.008+j*.0005)-.87*s*j))
 sk=-edge*tilt*R(z,892.,654.)*R(z,e+15.,st+.08*breadth)
 gap=.004+.012*R(z,914.,975.)
 if j==0:
  rotation=-.145*R(z,793.,559.)*R(z,126.,476.)+.102*R(z,542.,265.)*R(z,-195.,272.)
  g=rotate_section(g,rotation)
  sk*=.73;gap+=.004*crest
 if j==2:
  rotation=(.146+.028*np.sin(z*.011-.4))*R(z,924.,639.)*R(z,112.,385.)
  g=rotate_section(g,rotation)
  sk*=.41;gap+=.005*crest
 if j==5:
  rotation=-.128*R(z,941.,661.)*R(z,133.,326.)
  g=rotate_section(g,rotation)
  sk*=.21;gap+=.004*crest
 if j in (3,4):
  rotation=(.16+.024*np.sin(z*.009+s*.87))*R(z,951.,671.)*R(z,e-13.,e+127.)
  g=rotate_section(g,rotation)
  sk*=.14;gap+=.006*crest
 w=g.shape[1]
 # Tuck the root of the smaller return face below the lip of the main lock.
 thin=1.-.23*crest-.247*swirl
 bias=-.08*crest+.057*swirl
 if edge<0:
  main=portion(g,p+gap,1.,w,.54,skew=sk)
  fine=portion(g,0.,p-gap,12,.64,thin,bias,skew=sk)
 else:
  main=portion(g,0.,1.-p-gap,w,.54,skew=sk)
  fine=portion(g,1.-p+gap,1.,12,.68,thin,bias,skew=sk)
 # The tip peels away first in depth, then in profile. Don't pinch the
 # neighbouring lock to force a slit where the strand passes behind it.
 t=release**1.34
 fine[:,:,0]+=(edge*dtx*t**1.69)[:,None]
 fine[:,:,1]+=(dty*t**(.84 if j in (3,4,0) else 1.45))[:,None]
 fine[:,:,2]+=((tz-e)*t**1.47)[:,None]
 fine[:,:,0]*=s
 saveflow(m,sideidx(j,s),roundcaps(fair(fine,.96)),'wisp','发尾细缕',s,6+j,label)
 return roundcaps(fair(main,.67))
def hairline(m):
 a=m['01 头型与颈部'];v=unplace(a['v'],'h');q=a['q']
 x,y,z=v[q].mean(1).T
 mark=z>814.+6.*G(x,63)-133.*R(y,-77.,104.)-41.*R(y,24.,86.)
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

def nape(m):
 # Two underlying falls start on the lower occiput and follow the measured
 # back of the jacket. Each ends in a separate point underneath the hem.
 for s in [-1,1]:
  e=11. if s>0 else 27.
  # height, centre x & y, half width, depth, transverse slope
  tab=[
   [799.,48.,141.,2.,.62,-.29],
   [778.,49.,136.,15.,2.5,-.31],
   [753.,49.,128.,23.,3.58,-.32],
   [725.,45.,115.,30.,5.4,-.28],
   [698.,42.,98.,33.,7.5,-.28],
   [669.,42.,86.,35.,9.2,-.26],
   [635.,43.,82.,37.,9.5,-.23],
   [602.,44.,84.,37.,6.8,-.18],
   [571.,46.,91.,38.,4.9,-.16],
   [535.,48.,103.85,37.,3.2,-.13],
   [509.,49.,114.,36.,3.1,-.082],
   [485.,50.,121.,34.,2.94,-.073],
   [456.,51.,128.,33.,2.78,-.061],
   [424.,52.,132.,33.,2.66,-.055],
   [389.,53.,131.7,33.,2.72,-.048],
   [351.,54.,126.,34.,3.03,-.046],
   [303.,56.,116.,34.,4.42,-.049],
   [247.,57.,108.,34.,6.1,-.067],
   [187.,56.,104.,32.,7.5,-.074],
   [143.,54.,103.,30.,7.34,-.087],
   [107.,51.,106.,26.,6.96,-.103],
   [74.,48.,113.,21.,5.37,-.117],
   [52.,42.,119.,14.,4.43,-.16],
   [e+11.,32. if s>0 else 41.,124.,7.,2.12,-.18],
   [e,19. if s>0 else 37.,122.,.38,.28,-.15]]
  z=np.r_[np.arange(799.,112.,-6.),np.linspace(111.,e,27)]
  c,d,w,h,r=[a[:,None] for a in spline(z,tab,.61).T]
  b=G(z[:,None]-151.,142.)
  U,S=ring(20)
  drift=(s*4.8*np.cos(.012*z[:,None])+.19)*b
  dx=(U*2.-1.)*w
  reach=G(z[:,None]-643.,111.)*R(z[:,None],761.,676.)*R(z[:,None],486.,550.)
  dx+=reach*U**1.68*(25. if s<0 else 15.6)
  x=c+drift+dx
  y=d+r*dx-.001*dx*dx+h*signedpow(S,.68)
  y-=reach*(U**2)*(7.1 if s<0 else 1.5)
  g=roundcaps(fair(xyz(x*s,y,z[:,None]),1.32))
  key='28 枕下内层'+('.L' if s>0 else '.R')
  saveflow(m,sideidx(1,s),g,'fall','内层长发',s,2,key)
def inside(m):
 # Secondary inner layer behind each ear. Follow the curved ear opening,
 # widen on the flanks of the nape and flatten where the shoulder passes.
 # The two tips turn at different heights and on different planes.
 for s in (1,-1):
  e=79. if s>0 else 58.
  h0=(1.-s)*.5
  tab=[
   [867.,144.,-37.,2.1,.78,-99.],
   [844.,147.,-36.,12.,2.79,-100.],
   [816.,148.,-37.,21.7,3.5,-101.],
   [789.,149.,-35.,22.6,3.92,-102.],
   [766.,148.,-31.,21.6,4.25,-106.],
   [746.,148.,-25.,19.24,4.26,-112.],
   [732.,147.87,-21.9,20.06,3.93,-113.],
   [718.,147.,-17.,22.,4.71,-108.],
   [702.,141.,-13.,24.,6.2,-99.],
   [685.,131.,-6.,29.,8.2,-78.],
   [658.,121.,7.,36.,10.,-49.],
   [627.,117.,21.,45.,10.,-35.],
   [598.,123.,32.,46.,10.,-31.],
   [574.,130.,44.,47.,8.4,-28.],
   [548.,135.,62.,42.,6.,-25.],
   [523.,143.,76.,34.,5.03,-22.],
   [507.,151.,87.,29.,4.44,-18.],
   [492.,159.,92.,24.,3.65,-16.5],
   [475.,167.,96.,22.,3.44,-16.8],
   [454.,176.,101.,22.,3.02,-16.6],
   [433.,187.,100.4,21.,3.25,-15.8],
   [412.,197.,99.,21.,3.52,-11.3],
   [388.,210.,98.,21.,3.74,-6.7],
   [363.,220.,97.,20.,4.12,-1.],
   [339.,229.,95.6,19.,4.65,1.7],
   [308.,236.,94.,18.,5.32,2.6],
   [270.,241.,89.,17.,5.53,3.5],
   [228.,244.,82.,15.,5.86,6.1],
   [193.,243.,77.,14.,5.4,7.1],
   [159.,239.,74.,12.,5.16,9.3],
   [133.,232.-2.*h0,73.4,10.3,4.6,8.1],
   [109.,223.-1.4*h0,74.,7.5,3.,8.4],
   [e+12.,209.-6.*h0,75.6,4.68,1.74,7.2],
   [e,190.-10.*h0,78.,.36,.27,5.4]]
  z=np.r_[np.arange(864.,158.,-5.),np.linspace(157.,e,24)]
  g=roundcaps(fair(ellipse(z,tab,16,False,.655),1.25))
  g[:,:,0]*=s
  key='28 耳后内层'+('.L' if s>0 else '.R')
  saveflow(m,sideidx(5,s),g,'fall','内层长发',s,5,key)
def combine(tag='stack'):
 m=body();hairline(m)
 if 'group_stack' in globals():group_stack(m)
 else:group(m)
 forelock(m)
 if 'fiber' in globals():fiber(m)
 m.dump(tag,False)
 inspect(m)
 if 'fast' not in sys.argv:headview(tag)
 return m
if __name__=='__main__':combine()
