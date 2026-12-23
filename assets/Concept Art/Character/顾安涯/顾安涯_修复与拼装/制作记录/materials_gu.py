from palette import *
def green_hair(a,P,N,U,T):
 x,y,z=unplace(P,'h').T;X=abs(x);nX,nY,nZ=N.T
 part=a['kind'];stripe=a.get('stripe',0.);side=a.get('side',0)
 # The interior partner rotates beneath wide locks. Compensate the weave
 # in the brush direction so that the painted sweep does not kink sideways.
 if part=='fall' and a.get('zone')=='后发':
  code=a.get('high_id',-100)
  if code==1:U=U-.133*R(z,757.,547.)*R(z,85.,445.)
  if code==-1:U=U+.088*R(z,924.,639.)*R(z,112.,385.)
  if code in (4,-3):U=U+.067*R(z,957.,686.)*R(z,30.,196.)
 phi=U*2*pi;outer=abs(np.sin(phi))
 v=T
 c=tone(z,[-165,-70,194,425,607,720,792,858,884,960,1008],[[67,71,46],[51,56,39],[49,54,36],[44,50,33],[43,46,32],[46,50,33],[44,48,33],[50,54,38],[49,53,37],[52,55,37],[72,76,54]])
 # Golden olive transmitted light on the underside of the long hair.
 back=part in ['inner','fall','wisp','thread']
 if back:
  under=R(z,716,489)*R(y,0,129)
  if part!='inner':
   n=(x*nX+(y-66)*nY)
   under*=R(n,91,-110)
  c=over(c,tone(z,[-150,10,267,500,700],[[96,105,65],[80,87,52],[86,95,54],[99,108,60],[67,72,42]]),under*(1-.48*R(X,110,266)))
 if part=='inner':
  s=R(z,788,499)
  c=shade(c,.73+.40*s)
  c=tint(c,[11,12,8],R(z,795,592)*R(z,33,160)*R(X,250,110))
  c=tint(c,[5,6,4],(np.sin(.052*x+.019*y-z*.004)+.46*np.cos(.094*x+.1*y+z*.0021))*s)
  return c
 # Darken each edge and soften the ridge in the centre of each lock.
 wvar=(.028*np.sin(stripe*4.35+side*2.77)+.048*np.cos(stripe*2.89+.18*side))
 c=shade(c,.97+wvar+.046*np.sin(2*pi*U-.3)-.163*gauss(outer,.201)-.094*gauss(outer,.053))
 diag=phi+.08*v+.4*np.sin(.019*z+.01*x)*.05
 subline=(.26*np.sin(13*diag)+.3*np.sin(26*diag+1.87)+.13*np.sin(56*diag+2.1)+.31*np.sin(6*phi+.3+.65*np.cos(v*5)))
 c=tint(c,[3.3,4.3,2.7],subline)
 # Narrow glaze over large locks and cool reflected light on their left edge.
 if part in ['fall','wisp','thread','sidelock','temple']:
  shine=R(X,132,225)*R(z,950,553)*R(z,-155,102)
  c=tint(c,[8,9,4],shine*.71)
  long=(gauss(U-.168,.062)+gauss(U-.64,.075)+gauss(U-.397,.013)*.46)*R(z,880,556)*R(z,-139,200)
  c=tint(c,[5,6,4],long)
  c=tint(c,[3,5,7],gauss(U-.084,.019)*R(z,117,540))
 if part in ['bang','temple','accent']:
  c=tint(c,[14,11,5],R(z,836,747)*(.6+.45*outer))
  c=tint(c,[5,5,2],R(z,850,749)*gauss(U-.284,.14))
  c=tint(c,[-5,-5,-3],R(z,895,982))
  if part=='accent':c=tint(c,[5,5,1],.65+outer*.48)
 if part=='top':
  c=tint(c,[-10,-9,-7],R(v,.8,1))
  c=tint(c,[6,7,3],gauss(v-.53,.23)*gauss(U-.22,.15))
  c=tint(c,[-5,-6,-3],R(v,.28,.02))
 if part=='sidefine':c=tint(c,[-8,-8,-5],.84)
 # Hand-shaped, stepped highlight across the fringe and around the side of the head.
 arc=854.2+8.7*np.cos(np.minimum(X,183)*.032+pi)+.022*x
 arc+=np.where(y>0,5.2+.087*np.clip(y,0,124),0)
 s=.4*np.sin(10*phi+stripe*1.98)+.6*np.sin(19*phi+1.8+side)
 e=z-arc-(s*2.+np.cos(2.8*phi+.34)*3.4)
 if part in ['bang','temple','accent','fall','wisp','sidelock']:
  strength=(.70+.32*np.sin(3.8*phi-1.2)+.15*s)*R(outer,.01,.45)
  strength*=.9+.58*R(x,-83,173)
  c=tint(c,[11,12,7],gauss(e,32)*strength)
  c=tint(c,[14,14,12],edge(e,8.1+1.7*s,1.5)*strength)
  c=tint(c,[14,15,13],edge(e-9.,1.24,.65)*strength*R(np.sin(3.12*phi+.33),.25,.95))
  c=tint(c,[11,13,6],edge(e+5.,9.,2.)*gauss(phi-1.29,.072)*outer)
  c=tint(c,[5,5,3],gauss(z-592-.04*x,42)*R(y,-15,160)*strength)
 if part in ['fall','tip','thread','wisp']:
  # Layer a narrow cel reflection on the convex side of each long wedge.
  bleed=R(z,760,406)*R(nY,-.24,.36)
  sheen=gauss(outer-.81,.197)
  low=R(z,337,-74)
  roll=(.48+.45*np.sin(.016*z+.037*x+stripe*.78))
  c=tint(c,[5.2,5.8,5.5],bleed*(.9+.4*roll+.38*low))
  c=tint(c,[8.4,8.6,5.7],bleed*(.56+.63*roll)*sheen)
  c=tint(c,[3.1,4.3,5.6],bleed*(1.-roll)*gauss(outer-.63,.039))
  c=tint(c,[6.5,7.4,6.5],bleed*gauss(outer-.36,.087)*low)
 if part in ['fall','tip','thread','wisp']:
  # Wide patches of reflected light crossing only a few locks, in the same
  # direction as the dark green base. Leave some broad shadow between them.
  h=(.5+.5*np.sin(stripe*2.32+side*.91+.59))
  fall=R(z,658,445)*R(y,15,112)
  rim=R(z,803,455)*R(X,117,241)*R(z,5,177)
  edgeglow=R(outer,.025,.74)*R(outer,1.005,.76)
  nback=R(nY,-.02,.76)
  c=shade(c,1.-fall*(.026+.073*(1.-h)))
  c=tint(c,[4.4,7.,10.],rim*edgeglow*(.2+.8*R(nY,.01,.71)))
  c=tint(c,[5.,7.,10.],fall*nback*(.6+.4*h)*gauss(z-378.+23.*np.cos(x*.019),153.)*outer)
  fine=R(z,289.,40.)*(.42+.58*R(z,-151.,-86.))*nback
  c=tint(c,[9.,7.,6.],fine*gauss(outer-.75,.113)*R(np.sin(phi+stripe*.5),-.88,.56))
  c=tint(c,[4.,6.,11.],fine*outer*(.36+.29*h))
  c=tint(c,[4.,4.5,7.],R(z,717.,461)*gauss(outer-.591,.061)*nback)
  c=tint(c,[3.5,4.7,13.],rim*R(x,-154,-216))
  c=tint(c,[8.,3.2,12.],rim*R(x,154,216))
  if part=='tip':c=tint(c,[9.,10.,11.],.34+.66*gauss(z-19.,142.))
 # Selective highlights follow the exposed tips. The inner curtain stays
 # quiet, while diagonal overlaps carry a thin cool or warm reflected edge.
 if a.get('zone')=='内层长发':
  c=shade(c,.93+.04*R(z,665.,209.))
 if part in ['fall','wisp','sidefine','sidelock']:
  end=R(z,364.,117.) if part not in ['sidelock','sidefine'] else R(z,509.,316.)
  facing=R(nY,-.32,.72) if part not in ['sidelock','sidefine'] else R(-nY,-.17,.74)
  spot=gauss(.69-outer,.144)*(1.-.33*np.cos(.014*z+stripe))
  c=tint(c,[8.,10.,11.],end*spot*facing)
  sidecolour=[10.,7.,12.] if side>0 else [7.,10.,15.]
  c=tint(c,sidecolour,gauss(outer-.43,.05)*end*(.4+.43*facing))
  if part in ['wisp','sidefine']:
   c=tint(c,[8.,9.,8.],(.34+.66*outer)*end)
  if part=='fall' and a.get('zone')=='后发':
   halo=gauss(z-412.-52.*np.sin(x*.015),113.)*R(y,35.,145.)
   vol=R(nY,.07,.81)*(.66+.34*np.sin(3.*phi+stripe*.72))
   wash=gauss(outer-.69,.26)
   c=tint(c,[6.,8.,13.],halo*wash*vol)
   c=tint(c,[-6.,-7.,-8.],R(z,826.,444.)*R(outer,.38,.04)*facing)
 if part=='thread':c=shade(c,1.22)
 if part=='tip':c=shade(c,1.22+(.055*np.sin(stripe*2.6))+.082*outer)
 return c
def uniform(P,N):
 x,y,z=P.T;X=abs(x-.37)
 # Moss-green twill, subtle shoulder and waist gradations.
 front=R(y,21,-12)
 torso=R(X,144,100)
 c=tone(z,[627,654,726,778,849,905,934,979],[[95,99,55],[109,118,65],[102,111,61],[91,100,54],[100,110,61],[111,120,64],[115,124,66],[102,110,59]])
 c=tint(c,[5,5,2],R(X,103,247))
 c=tint(c,[6,6,3],gauss(z-721-1.6*(x-80),25)*front)
 c=tint(c,[-13,-14,-7],gauss(y+2,22)*gauss(X-86,18)*gauss(z-836,75))
 c=tint(c,[1.7,1.6,1.2],fibre(P))
 c=tint(c,[3,4,2],np.cos(.013*x+.025*z)*np.sin(.012*z))
 # Tailored panel darts and stitch ridges at the sides.
 dart=X-curve(z,[641,683,719,741,786,821,887],[66,59,53,50,47,49,58])
 amp=R(z,912,858)*R(z,646,659)*front*(1-R(z,709,719)*R(z,744,737))
 c=tint(c,[-21,-23,-13],edge(dart,.39,.24)*amp)
 c=tint(c,[10,12,7],edge(dart-.81,.32,.16)*amp)
 shoulder=X-np.interp(z,[862,902,941,959],[82,87,96,99])
 c=tint(c,[-23,-23,-13],edge(shoulder,.58,.29)*R(z,861,884)*R(z,948,932))
 c=tint(c,[11,12,6],edge(shoulder-.88,.31,.2)*R(z,861,884)*R(z,948,932))
 # Edge of the rear collar, back seam, vents.
 cy=y-16.;radius=length2(x-.35,cy)
 neck=R(z,954,964)*R(y,-5,12)*R(radius,49,34)
 back=R(y,15,50)
 c=tint(c,[-22,-22,-15],edge(x-.4,.46,.28)*back*R(z,963,953))
 c=tint(c,[13,11,8],edge(x-1.08,.31,.21)*back*R(z,953,928))
 c=tint(c,[-28,-29,-17],edge(z-969.9-1.2*np.cos(x*.085),.65,.3)*neck)
 c=tint(c,[30,32,17],edge(z-971.1-1.2*np.cos(x*.085),.62,.24)*neck)
 # Raised flap pockets and subtle cast just below. The back of the blazer stays plain.
 X0=X-(48.+.174*(z-739)*-1)
 top=740.3+(X-47)*.09
 low=716.7+(X-50)*.135
 pocket=front*R(y,1.,-7.)*R(X,96,88)
 d=np.minimum(np.minimum(top-z,z-low),X0)
 c=tint(c,[-33,-35,-19],pocket*gauss(d+.56,1.05)*R(z,746,741))
 c=tint(c,[7,7,5],pocket*R(d,-.55,.44))
 c=tint(c,[13,11,6],pocket*edge(d-1.45,.58,.35))
 c=tint(c,[-14,-14,-9],pocket*edge(z-top+2.45,.41,.25)*R(d,.04,.71))
 c=tint(c,[-14,-13,-8],gauss(z-low+2.9,2.5)*pocket*R(X0,-1,3))
 # Tail, centre front turn and button holes.
 bottom=curve(X,[0,23,33,53,77,100,111],[649.,648.45,648.3,650.,653.1,657.6,660.5])
 s=R(z,701,687);line=interp(z,[647,656,665,674,690,699,717,734,774,805,813,819,824,830],[27.9,13.2,8.3,5.7,3.2,3.8,6.1,6.8,6.6,5.9,5.5,3.1,1.,1.])
 lineR=x-line
 lineL=(x+line-4.1)*(1-1.9*s)
 border=R(z,826,821)*R(y,-1,-45)
 c=tint(c,[-25,-28,-16],border*edge(lineR,.67,.27)*R(z,684,702))
 c=tint(c,[26,27,13],border*edge(lineR+1.13,.92,.39)*R(z,690,714))
 c=tint(c,[-17,-18,-12],border*gauss(lineR-1.9,1.14)*R(z,681,707))
 tailDist=z-bottom
 cut=R(z,718,671)
 trim=R(tailDist,5.6,2.8)*torso*R(z,693,667)
 trim=np.maximum(trim,edge(abs(x-1.86)-line+1.4,1.75,.52)*cut*front*R(z,649,663))
 c=tint(c,[24,22,10],trim*.94)
 c=tint(c,[-20,-21,-9],edge(tailDist-1.1,.46,.35)*torso)
 for z0 in [805.,741.]:
  slit=R(x,-14,-12)*R(x,-4,-7)*front
  c=tint(c,[-33,-35,-20],slit*edge(z-z0,.4,.2))
  c=tint(c,[17,17,8],slit*edge(z-z0+.95,.32,.22))
  c=tint(c,[-29,-31,-19],spot(x,z,-4.,z0-1.36,7.95,7.75)*front)
 # Low contrast woven stripe at the wrist.
 cuff=(X-240)*.48-(z-651)*.877
 c=tint(c,[-15,-16,-9],edge(cuff-3.75,.54,.32)*R(X,198,220))
 c=tint(c,[13,14,8],edge(cuff-2.32,.68,.31)*R(X,198,220))
 # Inner V with ribbed trim. The shirt continues around to the back of the collar.
 lapX=curve(z,[826,837,859,876,895,917,937,956,973,983],[0.,3.84,9.2,14.1,18.37,23.52,27.1,30.1,31.8,29.1])
 openV=lapX-X
 whole=R(y,14.,1.3)*R(z,818,825)*R(X,74,68)
 backShirt=R(radius,32.65,30.15)*R(z,961,980)*R(y,-4,12.3)
 vee=R(openV,-.21,.26)*whole*R(z,824,828)
 a=curve(X,[0,4,10,16,22,26,33],[905.,909.1,916.3,925.3,936.4,944.1,958])
 dV=z-a
 b=curve(X,[0,4,10,16,22,26,33],[891.,893.4,898.2,903.1,910.9,918.5,932.])
 g=z-b
 vest=tone(z,[823,867,905,939],[[151,153,97],[185,185,130],[198,199,143],[179,181,125]])
 vest=tint(vest,[6,6,4],np.sin(x*4.-.018*z))
 band=tint([194,196,136],[12,12,8],np.sin(2.05*(X-.32*dV)))
 band=tint(band,[10,9,5],edge(g-1.62,.52,.28))
 vest=over(vest,band,R(g,-.3,.3))
 vest=tint(vest,[-55,-48,-29],edge(g,.6,.29)*.79)
 vest=tint(vest,[-18,-15,-9],gauss(g+1,1.33))
 vest=tint(vest,[-31,-29,-16],edge(X,.4,.33)*R(g,-.2,.3))
 vest=tint(vest,[-26,-21,-13],gauss(openV-.61,2.3))
 shirt=tone(z,[905,933,955,987],[[241,236,208],[251,246,222],[249,245,220],[255,252,227]])
 strip=curve(z,[908,923,944,958],[5.65,5.69,6.06,7.14])
 shirt=tint(shirt,[-50,-43,-24],edge(X-strip,.41,.2)*whole)
 shirt=tint(shirt,[-12,-12,-6],gauss(X-strip-1.,1.43)*whole)
 shirt=tint(shirt,[-22,-20,-14],edge(z-945.,.32,.17)*R(X,12,6))
 shirt=tint(shirt,[-24,-22,-13],gauss(dV,1.57))
 cloth=over(vest,shirt,R(dV,-.14,.2))
 cloth=tint(cloth,[-46,-46,-44],edge(dV,.57,.27))
 c=over(c,cloth,vee)
 c=tint(c,[-30,-30,-24],gauss(openV,1.54)*whole*R(z,824,830))
 c=tint(c,[-19,-18,-17],edge(openV,.48,.21)*whole*R(z,824,830))
 flap=path(X,z,[(7.25,959.8),(10.3,954.),(12.32,945.8),(13.2,938.1),(13.6,933.36),(14.36,932.7),(15.25,933.27),(19.93,939.5),(24.64,946.3),(29.02,954.87),(30.,962.)])
 shirtEdge=curve(X,[0,6,8,10.2,12,13.25,14.52,16.9,21.5,27.,33],[959,959,958.5,953.3,945.,936.,932.7,935.6,942.,950.,961.])
 flapWeight=R(z-shirtEdge,-.37,.27)*R(X,32,29.3)*R(z,924,935)*R(y,20.,6)
 c=tint(c,[-50,-50,-32],gauss(flap,1.95)*whole)
 folded=tint(shirt,[5,4,3],gauss(flap-2.4,1.16))
 folded=tint(folded,[-22,-20,-12],edge(flap-1.48,.35,.26))
 c=over(c,folded,np.maximum(flapWeight,backShirt))
 c=tint(c,[-41,-42,-41],edge(flap,.53,.21)*whole)
 # Lapel edges and mitred notch, two discreet stitched lines flanking the broad trim.
 boundaryX=interp(z,[817,823,830,840,851,869,889,910,919,921,932,933.4,939,941,954,964,969,982],[1.,4.1,9.,16.1,23.54,35.6,48.3,60.2,65.2,64.3,47.1,46.3,64.6,64.9,56.1,45.,39.4,29.5])
 lap=R(boundaryX-X,-.32,.31)*R(-openV,-.31,.28)*whole*R(z,819,828)
 c=tint(c,[4,4,2],lap)
 outer=path(X,z,[(2.5,823.),(8.,830.3),(15.15,840.21),(29.,860.37),(41.25,880.18),(52.25,900.6),(62.0,919.94),(45.92,932.25)])
 # extra point on the long clean edge for a round turn into the notch
 upper=path(X,z,[(46.,934.24),(62.45,940.71),(54.64,953.77),(45.,963.01),(39.7,967.96)])
 dl=np.minimum(outer,upper)
 seam=seg(X,z,29.,950.2,48.,932.3)
 c=tint(c,[-27,-29,-15],gauss(seam,.64)*whole)
 c=tint(c,[-30,-31,-16],gauss(dl,3.14)*whole)
 c=tint(c,[-22,-23,-13],gauss(dl-2.27,.65)*whole)
 gold=tone(z,[820,889,927,963],[[164,166,89],[192,194,107],[187,191,108],[161,167,90]])
 gold=tint(gold,[23,24,11],gauss(dl-1.18,.33))
 c=over(c,gold,edge(dl,1.82,.25)*whole*R(z,821,829)*R(z,971,958))
 return c
