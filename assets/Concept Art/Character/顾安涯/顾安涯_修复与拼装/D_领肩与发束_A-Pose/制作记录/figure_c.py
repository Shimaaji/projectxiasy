from fit_c import *
def shifts(t,keys,values):
 return curve(t,keys,values)
def head_common(p):
 x,d,t=proj(p).T
 # Eye line, mouth and jaw are measured in the same full-length drawing.
 dt=shifts(t,[39,87,129,156,176,196,210,226,246,266,281,299,329,380],
         [.0,-.18,-1.18,-2.46,-4.23,-5.15,-4.89,-4.35,-3.75,-3.32,-2.86,-2.48,-2.,0.])
 # The parted crown dips slightly at the centre, with asymmetry between the two roots.
 t=t+G(t-53.,24.)*(2.76*G(x-1.,11.8)-.92*G(x+27.,14.4))*.79
 return x,d,t+dt
def face(p):
 x,d,t=head_common(p)
 X=abs(x);s=np.sign(x)
 # The sketch shows the neck taper just below the mandible, and no uniform tube above the collar.
 neck=R(d,-43.,-12.)*R(t,240.,279.)
 x=x*(1.-(.091+.022*G(t-295.,17.))*neck)
 d=d-(d-21.)*.046*neck
 # Ease the transition from the high cheeks to the point of the chin.
 jaw=R(d,-12.,-48.)*R(t,231.,257.)*R(t,293.,279.)
 x=x+.87*jaw*s*R(X,4.,29.)
 t=t+1.13*jaw*G(X-39.,18.)+.79*G(t-287.,6.5)*G(X-9.,7.8)*R(d,-10.,-36.)
 eye=R(d,-30.,-68.)*R(t,187.,199.)*R(t,238.,221.)*R(X,3.,21.)*R(X,77.,54.)
 x=x+eye*((x-s*40.)*.037+.41*s)
 t=t+eye*((t-212.)*.054+1.56-.15*R(X,35.,52.))
 # A lighter, shallower grin in the drawing.
 mouth=R(d,-60.,-76.)*G(t-263.,9.45)*G(X,22)
 t=t+mouth*(-1.05+.64*R(X,2.,14.))
 return fromproj(xyz(x,d,t))
def face_adjust(a):
 a['v']=face(a['v'])
 if a['mat']=='face':
  p=unplace(a['v'],'h')
  a['uvs']['Face_SDF']=np.clip(p[:,[0,2]]/[298,310]+[.5,-589/310],.001,.999)[a['q']]
 update(a)
def jacket(p):
 # A single field for both panels, the shirt, the pockets and the separate hardware.
 x,d,t=proj(p).T
 X=abs(x);sg=np.sign(x)
 collar=R(X,110,41)*R(t,441.,345.)
 chest=R(X,177.,109.)
 dt=shifts(t,[298,317,351,384,411,465,540,586,621,665,720,754,797],
     [-14.7,-14.93,-13.8,-12.5,-13.1,-13.5,-10.75,-10.24,-8.28,-7.04,-5.39,-4.55,-3.95])
 dt-=collar*(1.62+1.95*G(t-343.,23.))
 # The rolled collar continues tightly round the neck and opens over the knit.
 roll=R(X,77.,36.)*R(t,382,324.)
 x=x*(1.-roll*.064)+sg*R(X,73.,115.)*R(X,230.,161.)*G(t-383.,62.)*3.65
 d=d-(d-20.)*roll*.054
 x-=roll*sg*2.72*G(t-316.,25.)*R(X,8.,32.)
 dt-=roll*1.34
 # A broader triangular point to either side of the shirt placket.
 x+=sg*8.2*R(X,3.6,20.)*R(X,58.,22.)*G(t-379.,27.)*R(d,27.,2.)
 # Keep the sharp shoulder corners of the reference. Broaden the long lines of the jacket fronts.
 x+=sg*R(X,32.,100.)*R(X,168.,135.)*(1.45*G(t-474.,76.)+.76*G(t-740.,53.))
 dt+=R(X,115.,249.)*R(t,415.,685.)*3.52
 dt-=R(X,190.,302.)*G(t-746.,78.)*5.34
 t=t+dt
 return fromproj(xyz(x,d,t))
def skirt(p):
 x,d,t=proj(p).T
 # Slightly convex lower line. Preserve the pressed box pleats and seam placement.
 t=t-3.92*R(t,870.,713.)+R(t,783.,958.)*(2.81-3.75*R(abs(x),109.,194.))
 return fromproj(xyz(x*.994,d,t))
def hair_map(p,name,kind,side):
 x,d,t=head_common(p)
 X=abs(x);s=np.sign(x)
 if kind in ('fall','inner','tip','thread','wisp') or name.startswith(('21 ','25 ','27 ','28 ')):
  # Recut the entire envelope with a common, smooth depth / lengths mapping. No point is detached.
  w=shifts(t,[115,194,245,308,362,404,468,525,580,643,714],
      [0.,0.,-.008,-.05,-.083,-.08,-.026,.053,.107,.121,.108])
  x=x*(1.+w)
  extension=shifts(t,[182,248,285,326,375,428,485,537,604,679,726],
          [0.,.15,.9,4.3,13.,28.6,50.,73.,99.,122.,132.])
  yoff=shifts(t,[193,236,272,306,338,372,413,481,552,602,674,726],
           [0.,.3,3.26,11.7,19.,25.6,35.,52.,76.5,86.,92.,87.])
  d=d+yoff+G(t-350.,46.)*10.15
  t=t+extension
 elif name.startswith(('23 ','26 ')):
  # The locks drape past the ear and in front of the lapels.
  fn=name.startswith('26 ')
  shift=shifts(t,[94,135,168,191,210,226,242,262,287,321,351,378,401,437,458,483,505,539],
        [0.,.06,.54,3.65,7.96,7.98,6.01,5.9,6.74,7.31,7.2,6.68,5.9,4.18,1.55,-.95,-1.4,0.])
  shift+=R(t,133.,189.)*R(t,278.,227.)*.43
  x=x+side*(shift*(1.-.6*R(X,85.,108.)*G(t-211.,62.))+.96*G(t-216.,17.))
  if fn:
   x-=side*(12.98 if side<0 else 8.3)*R(t,421.,510.)
  else:
   x+=side*(6.35 if side<0 else 1.68)*G(t-483.,43.)
  d=d-shifts(t,[86,125,166,181,215,251,283,318,353,390,419,448,481,505,538],
                 [0.,.07,2.28,3.3,6.85,7.1,7.29,10.47,17.13,22.26,23.54,20.1,17.94,18.19,18.93])
  t-=shifts(t,[209,264,316,363,410,461,494,539],[0.,-.42,2.76,9.41,17.4,26.3,36.6,42.5])
 elif name.startswith('24 '):
  x-=side*R(t,174.,215.)*(3.38+6.2*R(t,227.,266.)+(5.15 if side<0 else 6.18)*R(t,233.,271.))
  t+=R(t,221.,267.)*(8.1 if side<0 else 4.2)
 elif name.startswith('22 '):
  # Preserve the different split directions around the eyebrows.
  if '贴脸' in name:
   d-=R(t,100.,173.)*4.3
   t-=R(t,199.,245.)*3.02
   x-=side*R(t,184.,216.)*1.15
   # Narrow the two short cheek wedges at the outer eye and trace them back under the ear.
   bend=R(t,155.,211.)
   x+=side*bend*(.256*(74.-X)+.53-2.2*R(t,220.,245.))
   d-=bend*1.97
   x+=side*(3.07*G(t-201.,23.)*R(X,85.,67.)-.48*G(t-236.,15.))
  else:
   t-=R(t,169.,206.)*(.41+1.6*R(X,17.,34.))
   # Negative spaces between the fringe arcs measured at the brow and the lash line.
   r=R(t,118.,186.)
   if '海 05' in name:
    c=np.interp(t,[103.,141.,165.,178.,191.,202.,210.],[17.,23.,24.,23.,20.75,15.4,11.2])
    x+=r*(.32*(c-x)-1.96)
    t-=1.77*R(t,153.,203.)
   if '海 06' in name:
    x+=r*3.68
    t+=R(t,137.,191.)*(3.28 if '分' not in name else 2.04)
   if '海 03' in name:
    x+=r*(.263*(-18.73-x)+.42)
    t-=.78*R(t,167.,205.)
   if '海 01' in name:
    x-=r*1.1
    t+=R(t,141.,189.)*2.14
   if '海 02' in name:
    stage=R(t,154.,201.)
    x+=stage*(1.5+(3.9 if '分' in name else 0))
    t+=stage*(3.96 if '分' not in name else 4.7)
   if '海 04' in name:
    x+=r*.47
   # A shallow curve across the forehead, with shorter outer hair points.
   if '分' in name:t-=R(t,161,199)*.77
 return fromproj(xyz(x,d,t))
def hair_adjust(k,a):
 p=a['v'];knd=a.get('kind','');s=a.get('side',np.sign(p[:,0].mean()))
 v=hair_map(p,k,knd,s)
 if 'tan' in a:
  tan=a['tan'].astype(float)
  a['tan']=unit(hair_map(p+tan*.1,k,knd,s)-hair_map(p-tan*.1,k,knd,s)).astype('f')
 a['v']=v
 update(a)
def clear_scalp(m):
 # Move the hairline up along the scalp so it ends behind the fringe. The returned rim is closed.
 a=m['20 贴头发底'];p=a['v'];P=proj(p)
 x,d,t=P.T
 face=m[HNAME];v=face['v']
 surf=surface_map(v,face['q'],1296,1296,(0,0,1107),161)
 amount=R(-d,34.,70.)*R(t,101.,166.)*(17.38+6.74*G(abs(x)-41.,18.1))*R(abs(x),86.,51.)*R(t,218,183)
 hit=amount>.00001
 z0=p[hit,2].copy()
 z1=z0+amount[hit]/KX
 p[hit,1]+=(surf(p[hit,0],z1)-surf(p[hit,0],z0))
 p[hit,2]=z1
 update(a)
def figure(m):
 for k,a in m.items():
  t=a['mat']
  if t=='face' or a['atlas'][0]=='B':face_adjust(a)
  elif t=='hair':hair_adjust(k,a)
  elif t in ('hands','silver','coat','ivory','brass','crest','pocket','porcelain'):
   a['v']=jacket(a['v']);crisp(a)
  elif t=='skirt':a['v']=skirt(a['v']);crisp(a)
 clear_scalp(m)
 return m
if __name__=='__main__':
 m=figure(source())
 m.dump("fig",False)
 inspect_all(m)

