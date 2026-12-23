from materials_gu import *
def medallion(P,u,t,kind):
 # Wheat embroidery follows its own clean UV, matched to the shield's turned edge.
 x=(u-.5)*2;X=abs(x)
 margin=np.minimum.reduce([.5-.5*X,t,1-t])
 if kind=='pocket':
  c=tone(t,[0,.6,.79,.84,1],[[84,95,49],[97,108,58],[91,103,55],[103,114,62],[109,121,66]])
  c=tint(c,[-25,-27,-16],gauss(margin,.026))
  c=tint(c,[13,16,9],edge(margin-.043,.009,.009))
  c=tint(c,[-26,-27,-16],edge(t-.824,.008,.007)*R(X,1,.9))
  c=tint(c,[12,13,6],edge(t-.838,.008,.007))
  c=tint(c,[-18,-17,-9],spot(x,t,.01,.41,.71,.36))
  return c
 bg=tone(t,[0,.15,.7,1],[[55,58,36],[77,92,48],[92,113,67],[94,111,62]])
 bg=tint(bg,[-40,-39,-26],R(margin,.041,-.015))
 gold=tone(t,[0,.3,.51,.74,1.],[[159,113,47],[210,169,77],[235,200,104],[183,154,61],[241,216,131]])
 # Shield contour parallel to the seam, with two glinted borders.
 outer=curve(t,[0,.18,.45,.69,1],[.704,.797,.845,.88,.894])
 rim=np.minimum((outer-X)*.52,np.minimum((t-.062)-.095*X,(.934-t)-.068*X))
 d=np.minimum(abs(rim),abs(rim-.05)*2.7)
 # Stalk and mirrored grain heads. Lower leaves run from the base toward the rim.
 a=np.maximum(0.,X-.014)
 g=np.minimum(t-.198,.812-t)
 stalk=np.maximum((a-.02)*.5,-g)
 for f0,f1,w,r in [(.23,.421,.536,.063),(.457,.594,.392,.053),(.561,.684,.32,.044),(.657,.765,.216,.037)]:
  r0=(X-.018)/w
  curveZ=f0+(f1-f0)*(r0*.72+.28*r0*r0)
  arc=np.maximum(0.,np.sin(pi*np.clip(r0,0,1)))**.63
  d1=np.maximum(abs(t-curveZ)-arc*r*.62,(abs(r0-.5)-.5)*.21)
  stalk=np.minimum(stalk,d1)
 blade=length2(X/.073,(t-.802)/.069)
 stalk=np.minimum(stalk,(blade-1)*.04)
 mark=np.minimum(d-.027,stalk)
 bg=tint(bg,[-26,-24,-13],gauss(mark-.005,.025))
 ink=R(mark,.005,-.004)
 bright=tint(gold,[14,14,21],edge(d-.018,.007,.002)+edge(stalk+.007,.007,.003))
 col=over(bg,bright,ink)
 col=tint(col,[10,9,6],ink*np.sin(t*489+x*44))
 return col
def metal(a,P,N):
 kind=a['mat']
 if kind=='silver':
  x,y,z=P.T
  h=(P-a['ringCenter'])@np.array(a['axis'])
  c=tone(h,[-1.3,-1.13,-.72,-.565,-.421,-.22,.58,.89,1.12,1.25],[[76,66,65],[207,209,192],[152,160,155],[73,74,69],[213,210,197],[136,143,138],[182,181,172],[132,130,121],[231,220,210],[85,78,69]])
  c=over(c,[81,80,83],.62)
  c=tint(c,[-40,-37,-39],gauss(h+.69,.105))
  return c
 v=P-a['base'];n=a['axis']
 A=unit(np.cross([0,0,1],n));B=np.cross(n,A)
 R0=np.max(np.linalg.norm(np.stack([(a['v']-a['base'])@A,(a['v']-a['base'])@B],1),axis=1))
 x=(v@A)/R0;z=(v@B)/R0;r=length2(x,z)
 if kind=='brass':
  c=tone(r,[0,.36,.61,.762,.81,.885,.927,1.],[[193,153,71],[192,155,69],[208,167,70],[184,141,51],[116,79,42],[249,222,123],[242,206,105],[129,92,47]])
  # Small pressed wheat head echoes the school shield.
  grain=np.minimum(np.abs(x)+R(abs(z),.32,.44)*.37,abs(length2(abs(x)-.158,(z+.016-abs(x)*.69)*1.15)-.122))
  for dh in [-.203,.035,.243]:
   q=seg(abs(x),z,.03,dh-.16,.287,dh+.061)
   grain=np.minimum(grain,q)
  c=tint(c,[-35,-25,-11],gauss(grain,.046)*R(r,.54,.406))
  c=tint(c,[23,18,11],gauss(grain-.063,.032)*R(r,.57,.421))
  c=tint(c,[29,29,23],spot(x,z,.292,.349,.51,.236))
  c=tint(c,[27,26,15],gauss(r-.68,.034)*R(z,.0,.42))
  c=tint(c,[-28,-20,-10],R(z,.14,-.86))
 else:
  c=tone(r,[0,.6,.77,.87,1.],[[225,220,191],[225,219,182],[151,147,102],[233,230,201],[164,155,107]])
  c=tint(c,[-94,-92,-73],spot(abs(x),z,.264,0,.154,.17))
 if kind=='brass':c=c*[.89,.925,.855]+[-4.,3.,2.]
 else:c=over(c,[224,221,194],.33)
 return c
def skirt_base(a,P,N,fold,hem,panel):
 x,y,z=P.T;X=abs(x)
 height=z-hem
 c=tone(z,[480,518,575,620,663,712],[[134,143,82],[135,141,81],[129,138,76],[117,124,66],[94,100,54],[78,83,48]])
 c=tint(c,[3,3,2],np.sin(18*np.arctan2(x/142,(14.-y)/90)+.02*z))
 c=tint(c,[-14,-16,-8],gauss(z-654,19))
 # Warmer ribs along the facing turn, cool colour carried right down into the return.
 c=tint(c,[6,5,4],gauss(panel-.16,.21))
 c=tint(c,[-7,-7,-5],gauss(panel-.77,.28))
 c=tint(c,[11,11,7],gauss(panel-.94,.045)*R(fold,.31,.115))
 c=tint(c,[6,6,4],gauss(fold-.031,.031))
 c=tint(c,[-29,-28,-13],R(panel,.17,0)*R(fold,.033,.135))
 c=tint(c,[-18,-16,-6],gauss(fold-.31,.16)*R(panel,.61,.04))
 c=tint(c,[-23,-24,-11],R(fold,.119,.68))
 c=tint(c,[-11,-11,-8],gauss(fold-.127,.012))
 c=tint(c,[-22,-22,-13],R(height,2.1,.22))
 c=tint(c,[4,4,2],edge(height-3.1,.24,.18))
 c=tint(c,[1.7,1.7,1.4],fibre(P))
 c=tint(c,[-6.,-6.,-3.],R(x,-16,-111)*R(y,0.,-29.))
 # Small cold accents along the valley under the hip and on the inner fold.
 left=R(y,8.,-32.)*R(x,-29.,-94.)
 w=R(X-.24*(623.-z)-80.,3.,13.)*R(X-.12*(623.-z)-113.,6.,-4.)
 split=R(x,-8.,-37.)*R(x,-62.,-37.)*R(y,-33.,-68.)
 c=tint(c,[0.,10.,21.],left*w*R(z,666,522)*R(panel,.29,.04))
 c=tint(c,[1.,8.,14.],split*R(z,603.,491.)*R(fold,.22,.06))
 c=tint(c,[2.,3.,4.],R(x,-55.,40.)*R(z,678.,588.))
 return c
def legs(P,N):
 x,y,z=P.T;X=abs(x);front=R(y,37,-9)
 c=tone(z,[128,179,246,304,352,390,467,525,572],[[238,182,137],[251,205,160],[255,218,177],[253,214,167],[252,200,153],[254,211,167],[251,207,165],[235,173,126],[221,163,123]])
 # Light over the patella with a faint lower plane, soft colour bounces opposite the sun.
 k0=X-interp(z,[166,221,256,315,350,382,430,507],[86.,84.,82.,76.,69.,63.,62.,61.])
 c=tint(c,[0,-18,-9],spot(X,z,70,349,25.8,25.7)*front)
 c=tint(c,[-7,-10,-8],gauss(z-333.-.17*k0,3.2)*gauss(k0+3,12)*front)
 c=tint(c,[3,10,11],spot(k0,z,-3.,354.,12.7,11.9)*front)
 c=tint(c,[3,9,15],gauss(z-355.+.28*k0,4.3)*gauss(k0+9.,5.8)*front)
 c=tint(c,[-2,-5,-3],gauss(z-366.-.11*k0,8.1)*gauss(k0-14.,8.1)*front)
 c=tint(c,[5,5,10],gauss(k0-4.+.014*(z-250.),7.96)*gauss(z-261.,52.)*front)
 c=tint(c,[-5,-6,-6],gauss(k0+18.,15.9)*gauss(z-290.,34.)*front)
 c=tint(c,[5,6,8],spot(X,z,72,349,14,13)*front)
 c=tint(c,[-10,-19,-15],spot(X,z,72,342,33,11)*(1-front))
 c=tint(c,[2,6,8],spot(X,z,84,253,15,78)*front)
 c=tint(c,[-12,-17,-15],R(z,453,519))
 c=tint(c,[-6,-10,-10],R(z,469,475)*R(z,515,494)*front*R(k0,-3,-27))
 # One angular cast from the skirt split carries across the two legs.
 diag=446.1+.775*(x-58.)-1.59*np.maximum(x-87,0.)-.0054*(x-80.)**2+.044*y
 top=R(z-diag,-1.45,.11)*R(x,0.,25.)*front
 c=tint(c,[-5.,-14.,-14.],top)
 c=tint(c,[-2.,-8.,-4.],edge(z-diag,2.15,.58)*R(x,0.,25.)*front)
 shine=R(z-diag,-.6,-3.8)*R(z,334.,379.)*R(k0,-31.,-6.)*R(x,1.,44.)*front
 c=tint(c,[1.,6.,12.],shine)
 c=tint(c,[6.,9.,7.],R(z,362.,474.)*R(x,1.,42.)*front)
 k=R(x,-10.,-60.)*R(z,145.,459.)*R(z,539.,462.)
 facet=R(k0+.306*(z-345.),6.,-1.)
 c=tint(c,[-17.,-12.,-25.],k)
 c=tint(c,[-11.,-16.,-14.],k*facet*front)
 c=tint(c,[4.,9.,12.],spot(k0,z,-4.,384.,19.,39.)*R(x,3.,50.)*front)
 # Opaque dark underlayer ending well above the pleated hem.
 level=556.+.036*(X-43)
 c=over(c,tint([48,50,40],[13,13,10],gauss(z-level-2.,1.)),R(z-level,-.26,.34))
 # Separate knit and ivory welt at the actual Tripo sock edge.
 phi=np.arctan2(X-86.45,28.-y)
 edgeH=165.05+.041*(y-23.)+.51*np.sin(phi*2.)
 u=z-edgeH
 sock=tone(z,[27,80,91,114,138,167],[[109,103,79],[189,181,142],[225,220,185],[239,236,209],[246,244,220],[242,241,215]])
 sock=tint(sock,[6,7,5],(np.cos(48*phi+.05*np.sin(z*.18))-.27*np.cos(96*phi))*R(z,106,157))
 sock=tint(sock,[-14,-15,-11],gauss(u+11.7,.84))
 sock=tint(sock,[11,11,9],gauss(u+2.5,.95))
 sock=tint(sock,[-25,-22,-16],gauss(u+.29,.76))
 S=np.sign(x);A=np.sin(phi);B=np.cos(phi)
 f1=z-112.-7.6*A-3.1*A*A+2*S
 f2=z-118.+6.44*A-.85*S
 main=R(B,-.25,.74)
 sock=tint(sock,[-24,-21,-14],gauss(f1-.15,2.28)*gauss(A-.42,.78)*main)
 sock=tint(sock,[12,11,9],gauss(f1-3.,1.4)*gauss(A-.31,.53)*main)
 sock=tint(sock,[-25,-21,-15],gauss(f2-.4,1.91)*gauss(A+.51,.48)*main)
 sock=tint(sock,[8,9,10],gauss(f2-2.74,1.43)*gauss(A+.61,.52)*main)
 sock=tint(sock,[-8,-10,-8],gauss(z-109.+4.*B+.87*S,2.01)*R(abs(A),.32,.88))
 sock=tint(sock,[-15,-13,-11],gauss(u+8.16,7.1)*gauss(A+.82,.51))
 sock=tint(sock,[-3,-1,5],R(z,86.,143.))
 c=tint(c,[-17,-20,-19],gauss(u-.42,1.4))
 return over(c,sock,R(u,.2,-.24))
def hands(P,N):
 x,y,z=P.T;X=abs(x)
 c=tone(z,[540,570,600,624,641,664],[[249,190,152],[252,205,164],[255,214,174],[255,213,169],[236,180,130],[222,163,117]])
 c=tint(c,[-2,-16,-8],spot(X,z,278,597,24,13))
 knuckle=R(N[:,0]*np.sign(x)*.63-.72*N[:,1]+.25*N[:,2],.08,.78)
 for j,(xk,yk,zk) in enumerate([(267.,-1.,590.),(277.,7.,590.),(284.,17.,596.),(286.,27.,605.)]):
  d=length2(X-xk,y-yk)
  c=tint(c,[6,8,11],gauss(d,5.2)*gauss(z-zk,5.73)*knuckle)
  c=tint(c,[-6,-8,-8],gauss(d-5,3.54)*gauss(z-zk+1.7,5.2)*knuckle)
  tendon=length2(X-xk+.51*(z-zk),y-yk-.075*(z-zk))
  c=tint(c,[3.5,5.8,5.3],gauss(tendon,2.8)*gauss(z-zk-13.,17.1)*knuckle)
 c=tint(c,[-6,-11,-8],gauss(z-628.-.51*(X-241.),3.9)*R(N[:,1],-.3,.44))
 nailX=X.copy()
 for _ in range(4):nailX=X+R(nailX,237,282)*R(z,634,573)*2.48
 right=np.stack([nailX,y,z],1);n=N.copy();n[:,0]*=np.sign(x)
 # Short natural rounded nails positioned on the existing distal phalanges.
 ends=[([240.43,-6.91,571.13],[.353,.33,.87],[-.6,-.7,.14],4.35,5.2),([284.1,-13.46,543.81],[-.245,.29,.91],[.55,-.81,.26],3.26,4.75),([304.7,4.31,546.21],[-.35,.14,.95],[.55,-.804,.26],3.27,4.8),([310.6,26.4,562.86],[-.435,-.056,.89],[.59,-.79,.26],3.16,4.5),([308.2,38.1,580.67],[-.44,-.199,.88],[.72,-.67,.3],2.53,3.79)]
 for o,axis,normal,wd,ht in ends:
  axis=unit(np.asarray(axis));normal=unit(np.asarray(normal)-axis*np.dot(normal,axis))
  P0=right-o;t=P0@axis;s=P0@np.cross(axis,normal);dep=P0@normal
  c=tint(c,[0,-19,-10],gauss(np.linalg.norm(P0,axis=1),13))
  flat=R(n@normal,.15,.72)
  height=ht*2.92-.09*s
  c=tint(c,[-6,-13,-10],gauss(t-height,1.02)*gauss(s,3.27)*flat)
  c=tint(c,[-5,-10,-7],gauss(t-height-1.36,.45)*gauss(s+.67,2.14)*flat)
  c=tint(c,[4,9,8],gauss(t-height+2.1,1.42)*gauss(s-.82,2.69)*flat)
  d=(abs(s/wd)**2.35+abs((t-ht-2.35)/ht)**2.35)**(1/2.35)
  alpha=R(dep,.35,1.85)*R(n@normal,.35,.59)
  c=tint(c,[-15,-21,-13],gauss(d-.92,.137)*alpha)
  nail=tint([255,207,186],[0,16,15],gauss(t-3.,1.5))
  nail=tint(nail,[6,21,16],gauss(s-.91,.7)*gauss(t-6,3))
  nail=tint(nail,[9,25,24],gauss(s-1.03,.55)*gauss(t-5.1,.86))
  c=over(c,nail,R(d,.96,.84)*alpha)
 return tint(c,[-5.,-5.,-12.],.91)
def cuffs(P):
 x,y,z=P.T;u=(abs(x)-240.)*.48-(z-651.)*.877
 c=tone(u,[-5.,0.,6.,11.,15.,17.6],[[155,149,117],[207,198,154],[239,231,196],[249,245,213],[250,245,216],[226,217,181]])
 return tint(c,[-16,-18,-11],edge(u-14.6,.4,.16))*.957
def shoes(t,P,N,rid):
 x,y,z=P.T;X=abs(x)-86
 if t=='heel':
  c=tone(z,[0,1.5,3.5,4.,17,20.2,21],[[43,38,28],[63,57,40],[71,57,40],[39,31,24],[55,45,35],[73,60,41],[32,30,24]])
  return tint(c,[5,4,3],np.sin(z*4.))
 if t=='strap':
  c=tone(rid,[0,1.8,4.9,8.,11.,14.,16.],[[35,33,25],[70,65,47],[81,77,60],[60,56,41],[63,57,42],[79,70,50],[42,36,27]])
  c=tint(c,[31,23,13],edge(abs(rid-8)-4.6,.36,.22))
  c=tint(c,[-14,-12,-10],edge(abs(rid-8)-3.27,.44,.21))
  c=tint(c,[28,24,16],R(np.sin((X+.37*y)*1.58),-.13,.17)*gauss(abs(rid-8)-2.82,.26))
  c=tint(c,[-20,-18,-12],gauss(rid-8.35,.45)*R(abs(X),14,10))
  return c
 sole=tone(rid,[0.,2.,4.,5.,7.,8.8,11.,12.,13.,14.],[[41,35,26],[57,51,37],[47,39,30],[79,68,46],[43,34,24],[83,71,44],[106,91,58],[62,51,34],[48,40,29],[50,48,36]])
 seam=R(y,-5,-69)
 leather=tone(rid,[14.,17.,20.,21.5,23.,24.,25.,28.,31.,36.,38.,41.,42.],[[54,49,35],[64,59,43],[69,64,48],[100,91,64],[42,36,26],[63,56,38],[65,61,46],[71,66,49],[54,50,39],[61,60,43],[108,92,71],[55,51,39],[28,24,19]])
 phi=np.arctan2(X*1.83,-y-11.)
 dash=R(np.sin(phi*72+.52*np.sin(2*phi)),.1,.63)*gauss(rid-24.85,.34)*seam
 leather=tint(leather,[63,50,34],dash)
 # Counter and side-quarter panel with twin fine edge stitches.
 quarter=y-(.91*(z-62.)+12.-2.6*gauss(z-32,11))
 active=R(y,-38,-11)*R(rid,15,20)*R(rid,39,36)*R(y,78,62)
 leather=tint(leather,[-23,-21,-13],edge(quarter,.59,.38)*active)
 leather=tint(leather,[17,15,9],edge(quarter-1.31,.56,.28)*active)
 leather=tint(leather,[29,23,17],edge(quarter-3.76,.46,.25)*active*R(np.cos(z*1.69),-.38,.03))
 leather=tint(leather,[-15,-14,-11],gauss(rid-33.,.51)*R(y,-25,-2))
 leather=tint(leather,[13,12,10],gauss(rid-34.3,.5)*R(y,-25,-2))
 leather=tint(leather,[-18,-14,-10],R(rid,20,23)*gauss(y+44.6,3.7))
 leather=tint(leather,[-15,-13,-8],gauss(rid-37.4,.54))
 leather=tint(leather,[12,10,9],gauss(rid-35.6,.71))
 leather=tint(leather,[-17,-14,-9],spot(X,y,1.2,-65.,16.,12.))
 leather=tint(leather,[9,10,7],spot(X,y,13.8,-70.,9.3,5.2))
 leather=tint(leather,[-11,-8,-5],gauss(X-16.6,.5)*R(y,-31,-12)*R(y,1,-13))
 leather=tint(leather,[8,10,7],spot(X,y,6.4,-66,18,8))
 leather=tint(leather,[-18,-18,-13],gauss(y+29.,10)*R(rid,21,26))
 leather=tint(leather,[6,9,8],R(y,19,-52)*R(rid,15.,29.))
 leather=tint(leather,[9,9,6],spot(X,y,-14,-73,14.,20.))
 c=over(sole,leather,R(rid,13.,14.))
 return c
