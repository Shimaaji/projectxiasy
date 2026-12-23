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
 gold=tone(t,[0,.3,.51,.74,1.],[[186,132,50],[239,190,78],[255,226,118],[221,183,69],[255,237,141]])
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
  return c
 v=P-a['base'];n=a['axis']
 A=unit(np.cross([0,0,1],n));B=np.cross(n,A)
 R0=np.max(np.linalg.norm(np.stack([(a['v']-a['base'])@A,(a['v']-a['base'])@B],1),axis=1))
 x=(v@A)/R0;z=(v@B)/R0;r=length2(x,z)
 if kind=='brass':
  c=tone(r,[0,.36,.61,.762,.81,.885,.927,1.],[[241,201,91],[236,194,75],[222,172,60],[204,157,53],[167,116,39],[255,226,108],[249,216,93],[150,109,43]])
  c=tint(c,[24,26,26],spot(x,z,.27,.44,.48,.26))
  c=tint(c,[27,26,15],gauss(r-.68,.034)*R(z,.0,.42))
  c=tint(c,[-28,-20,-10],R(z,.14,-.86))
 else:
  c=tone(r,[0,.6,.77,.87,1.],[[252,244,209],[237,228,186],[179,154,104],[251,238,200],[201,178,128]])
  c=tint(c,[-78,-79,-63],spot(abs(x),z,.24,0,.135,.144))
 return c
def skirt_base(a,P,N,fold,hem):
 x,y,z=P.T;X=abs(x)
 height=z-hem
 c=tone(z,[480,518,575,620,663,712],[[120,136,70],[119,133,67],[115,128,63],[107,118,55],[84,95,47],[72,78,40]])
 c=tint(c,[3,3,2],np.sin(18*np.arctan2(x/142,(14.-y)/90)+.02*z))
 c=tint(c,[-14,-16,-8],gauss(z-654,19))
 c=tint(c,[14,15,7],gauss(fold-.031,.031))
 c=tint(c,[-38,-40,-19],R(fold,.10,.85))
 c=tint(c,[-15,-16,-10],gauss(fold-.127,.012))
 c=tint(c,[-22,-22,-13],R(height,2.1,.22))
 c=tint(c,[7,7,3],edge(height-4.,.47,.22))
 c=tint(c,[1.7,1.7,1.4],fibre(P))
 return c
def legs(P,N):
 x,y,z=P.T;X=abs(x);front=R(y,37,-9)
 c=tone(z,[128,179,246,304,352,390,467,525,572],[[238,182,137],[251,205,160],[255,218,177],[253,214,167],[252,200,153],[254,211,167],[251,207,165],[235,173,126],[221,163,123]])
 c=tint(c,[0,-14,-6],spot(X,z,72,345,26,28)*front)
 c=tint(c,[5,10,12],spot(X,z,72,349,14,13)*front)
 c=tint(c,[-10,-19,-15],spot(X,z,72,342,33,11)*(1-front))
 c=tint(c,[2,6,8],spot(X,z,84,253,15,78)*front)
 c=tint(c,[-11,-20,-17],R(z,505,536))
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
 sock=tint(sock,[-12,-13,-9],gauss(z-107.-6*np.sin(phi*2.3),2.6))
 c=tint(c,[-17,-20,-19],gauss(u-.42,1.4))
 return over(c,sock,R(u,.2,-.24))
def hands(P,N):
 x,y,z=P.T;X=abs(x)
 c=tone(z,[540,570,600,624,641,664],[[249,190,152],[252,205,164],[255,214,174],[255,213,169],[236,180,130],[222,163,117]])
 c=tint(c,[-2,-16,-8],spot(X,z,278,597,24,13))
 nailX=X.copy()
 for _ in range(4):nailX=X+R(nailX,237,282)*R(z,634,573)*2.48
 right=np.stack([nailX,y,z],1);n=N.copy();n[:,0]*=np.sign(x)
 # Short natural rounded nails positioned on the existing distal phalanges.
 ends=[([240.43,-6.91,571.13],[.353,.33,.87],[-.6,-.7,.14],4.35,5.2),([284.1,-13.46,543.81],[-.245,.29,.91],[.55,-.81,.26],3.26,4.75),([304.7,4.31,546.21],[-.35,.14,.95],[.55,-.804,.26],3.27,4.8),([310.6,26.4,562.86],[-.435,-.056,.89],[.59,-.79,.26],3.16,4.5),([308.2,38.1,580.67],[-.44,-.199,.88],[.72,-.67,.3],2.53,3.79)]
 for o,axis,normal,wd,ht in ends:
  axis=unit(np.asarray(axis));normal=unit(np.asarray(normal)-axis*np.dot(normal,axis))
  P0=right-o;t=P0@axis;s=P0@np.cross(axis,normal);dep=P0@normal
  c=tint(c,[0,-18,-9],gauss(np.linalg.norm(P0,axis=1),13))
  d=(abs(s/wd)**2.35+abs((t-ht-2.35)/ht)**2.35)**(1/2.35)
  alpha=R(dep,.35,1.85)*R(n@normal,.35,.59)
  c=tint(c,[-15,-21,-13],gauss(d-.92,.137)*alpha)
  nail=tint([255,207,186],[0,16,15],gauss(t-3.,1.5))
  nail=tint(nail,[3,15,12],gauss(s-.91,.7)*gauss(t-6,3))
  c=over(c,nail,R(d,.96,.84)*alpha)
 return c
def cuffs(P):
 x,y,z=P.T;u=(abs(x)-240.)*.48-(z-651.)*.877
 c=tone(u,[-5.,0.,6.,11.,15.,17.6],[[155,149,117],[207,198,154],[239,231,196],[249,245,213],[250,245,216],[226,217,181]])
 return tint(c,[-16,-18,-11],edge(u-14.6,.4,.16))
def shoes(t,P,N,rid):
 x,y,z=P.T;X=abs(x)-86
 if t=='heel':
  c=tone(z,[0,1.5,3.5,4.,17,20.2,21],[[43,38,28],[63,57,40],[71,57,40],[39,31,24],[55,45,35],[73,60,41],[32,30,24]])
  return tint(c,[5,4,3],np.sin(z*4.))
 if t=='strap':
  c=tone(rid,[0,1.8,4.9,8.,11.,14.,16.],[[35,33,25],[70,65,47],[81,77,60],[60,56,41],[63,57,42],[79,70,50],[42,36,27]])
  c=tint(c,[25,20,11],edge(abs(rid-8)-4.6,.38,.26))
  return c
 sole=tone(rid,[0.,2.,4.,5.,7.,8.8,11.,12.,13.,14.],[[41,35,26],[57,51,37],[47,39,30],[79,68,46],[43,34,24],[83,71,44],[106,91,58],[62,51,34],[48,40,29],[50,48,36]])
 seam=R(y,-5,-69)
 leather=tone(rid,[14.,17.,20.,21.5,23.,24.,25.,28.,31.,36.,38.,41.,42.],[[54,49,35],[64,59,43],[69,64,48],[100,91,64],[42,36,26],[63,56,38],[65,61,46],[71,66,49],[54,50,39],[61,60,43],[108,92,71],[55,51,39],[28,24,19]])
 phi=np.arctan2(X*1.83,-y-11.)
 dash=R(np.sin(phi*72+.52*np.sin(2*phi)),.1,.63)*gauss(rid-24.85,.34)*seam
 leather=tint(leather,[52,42,31],dash)
 leather=tint(leather,[25,26,22],spot(X,y,6.4,-66,15,7))
 leather=tint(leather,[-18,-18,-13],gauss(y+29.,10)*R(rid,21,26))
 c=over(sole,leather,R(rid,13.,14.))
 return c
