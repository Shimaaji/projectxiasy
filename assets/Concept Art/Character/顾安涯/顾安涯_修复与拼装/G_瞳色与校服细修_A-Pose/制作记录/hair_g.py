"""Paint strokes on the inward faces of the accepted locks. Coordinates are bound to the rest mesh."""
from work_g import *
def profile(k,U,V,p,nn,inside,sh,occ,offset):
 x,y,t=p.T;X=abs(x);nx,ny,nz=unit(nn).T
 sign=1 if k.endswith('.L') or '左' in k else -1
 phase=((crc32(k.encode())%30121)/30121.)*2*pi
 pi2=2.*pi
 D=1.-V
 isouter=k.startswith(('25 外','27 左侧外'))
 ear=k.startswith('28 耳')
 side=k.startswith(('21 后发 06','21 后发 05','21 后发 04','27 左侧外')) or ear or isouter
 back=k.startswith(('21 ','28 ','27 ','25 外'))
 U=U-.0047*np.sin(phase+2.3*D)+.016*(D-.5)
 u=pi2*U
 nf=np.clip(.68*R(-ny,-.15,.46)+.71*inside,0,1)
 free=1.-.34*sh-.53*occ
 # Hues measured on the chin opening and the exposed lower ends of the standing illustration.
 warm=tone(t,[105,179,244,296,367,441,609,747,829],
 ['363a2e','434835','797e51','999d69','898d5c','707849','545d3e','49533d','4f634c'])
 cold=tone(t,[105,179,255,344,433,530,677,765,846],
 ['2f3326','32372a','53614a','57674c','45574a','374f4b','3a5151','405e63','537077'])
 # The long lines on the nape descend with very little lateral change, then follow the rail under the shoulder.
 # The material coordinates are periodic and never mix adjacent locks.
 xn=x-.16*offset
 no=phase
 guides=(.48*np.cos(u*2.+no*2.2)+.28*np.sin(u*4.-.73+no)+.24*np.sin(u*7.-no*.79)+.11*np.cos(u*14.+no*.5))
 paper=.62*np.sin(u*10.+no+V*.47)+.43*np.sin(u*19.-no*.24-V*.4)+.24*np.sin(u*35.+2.7*V+no)
 brush=R(np.sin(u*4.+no*.28),-.39,.03)*.5+.5*R(np.cos(u*2.-no),-.33,.28)
 base=warm.copy()
 a=R(t,473.-32.*np.sin(phase),733.+24.*np.sin(phase))
 band=R(X,59.,139.)
 depth=R(t,265.,387.)
 backfade=R(t,300.,500.)
 # Dark tone closes the ear-side glint between the cheek and upper shoulder.
 cel=R(x,57.,-68.)*.34+R(x,-33.,121.)*.11
 base*=1.-(band*(.075+.12*depth))[:,None]
 q=(.205+.41*brush+.226*guides+.13*np.cos(phase))
 tint=(.08+.20*depth)*R(X,22.,108.)+a*(.05+.34*band+q*.6)
 data=np.clip(tint,0,1)
 if ear: data=np.clip(.07+.23*depth+q*backfade*.91+.51*a,0,1)
 if k.startswith('21 后发 05'):data=np.clip(.092+.54*depth*(.55+q)+a*.58,0,1)
 if k.startswith('21 后发 06'):data=np.clip(.15+.23*depth*(.42+q)+a*.24,0,1)
 if isouter:data*=.42
 data=np.clip(data+R(x,-33.,-96.)*.24*depth,0,1)
 # A cool cast develops inside first. Keep the green visible under each arm.
 contrast=.45+.55*R(t,413.+37.*np.sin(no),714.+24.*np.cos(no))
 if not ear:contrast*=.48+.24*R(x,-44.,-128.)+.23*R(np.sin(2.*u+no+.1*V),.15,.48)
 elif sign>0:contrast*=.73+.26*R(t,601.,748.)
 if k.startswith('21 后发 06'):contrast*=.56
 if k.startswith('21 后发 04') and sign>0:contrast*=.46
 data=data*contrast
 base=blend(base,cold,data)
 # Rounded wedges; a subset continues along a surface strip almost all the way to the fine tip.
 pen=1.43*paper+5.97*guides
 pos=.065*D+.075*np.sin(phase)+phase*.172
 for j in range(11):
  phasej=phase*(j+1.17)+2.013*j
  start=162.+90.*np.sin(phasej)+41.*(j%3)+67.*np.sin(j+no)**2
  stop=805.-87.*np.cos(phasej)-120.*(j%4==0)
  env=R(t,start,start+106.)*R(t,stop+32.,stop-113.)
  loc=(phase*.09+j*.08971+.025*np.sin(phasej))-.0033*D*np.sin(phasej)
  width=(.0022+.0058*np.sin(phasej*3.)**2+.0087*(j%5==1))*(.79+.38*env)
  a0=R(abs((U-loc+.5)%1.-.5),width+.0038,width*.53)*env
  pen+=a0*(16. if j%4==1 else -14. if j%3!=0 else 7.)
  pen+=a0*ga(D-.75,.33)*4.6
 # Fine descending hair below chin; emphasize a few clustered short calligraphic shadows.
 vertical=R(t,198.,261.)*R(t,419.,326.)*R(X,91.,54.)
 xx=x-.117*offset
 line=np.zeros_like(x)
 for v,w,c,top,bottom in [(-57.,.62,-14,235,329),(-54.,1.24,10,247,345),(-50.,.35,-15,217,320),(-46.,.70,-21,251,357),(-44.,.47,-9,258,337),(-38.,.56,-19,241,330),(-25.,1.,6,231,336),(-12.,.71,-13,215,326),(8.,.47,-11,257,322),(24.,.63,12,237,311),(36.,1.16,-12,228,318),(46.,.59,-10,251,338),(49.,.67,6,223,340),(51.,.36,-10,248,318),(56.,1.1,-13,261,336)]:
  e=R(t,top,top+43.)*R(t,bottom,bottom-47.)
  line+=c*ga(xx-v-(t-293.)*.013*np.sign(v),w*(.61+.39*e))*e
 pen=pen*(.98-.21*vertical)+line*vertical
 base+=pen[:,None]*[.92,1.,.91]
 # Contain the strongest dyed streaks to a few groups. Other ends stay olive.
 pick=1. if ear else (.74 if k.startswith('21 后发 05') else .3 if side else .14)
 sea=R(t,337.+68*np.cos(no),727.)*R(X,82.,133.)
 strokes=R(np.cos(2.*u+no*.71),.1,.55)+.51*R(np.cos(5.*u+1.3*no),.67,.98)
 dye=np.clip((.021+.64*strokes+.1*guides)*pick*sea,0,1)
 base=blend(base,tone(t,[378.,607.,790.],['344643','395b65','50848b']),dye)
 base+=(7.*guides+.61*paper)[:,None]*[.88,.91,1.]
 if ear or k.startswith(('21 后发 05','21 后发 04')):
  a1=R(t,521.+63.*np.sin(no),763.)*R(X,97.,153.)
  divisions=np.cos(u*2.+.27*no+.58*V)
  hue=R(divisions,.2,.42)*(.66+.34*R(np.cos(u*4.-no),-.2,.81))
  cool=tone(t,[459.,709.,772.,835.],['28403f','336070','5393a1','609591'])
  base=blend(base,cool,a1*hue*(1. if ear else .53))
  accent=R(np.sin(u*5.-V*.52+.48),.941,.991)*R(t,532.,709.)*R(t,803.,692.)
  base+=accent[:,None]*[6.,18.,25.]
 # The violet and pale straw facing the window are narrow; the dark face of the same wisp is preserved.
 outward=R(nx*sign,-.71,.54)
 sheen=R(-ny,-.52,.22)
 daylight=R(x,83.,171.)
 flour=R(X,92.,165.)*R(t,228.,545.)
 strand=R(np.cos(u+no+.4*V),-.84,.55)
 if isouter:
  base=blend(base,tone(t,[152,277,419,654,750,810],['646241','717848','79854e','989e63','a1b47f','697f66']),daylight*(.72+.27*strand))
  base=blend(base,rgb('3b5659'),R(x,-88.,-154.)*R(t,288.,490.)*(.47+.41*strand))
  accent=R(np.sin(u+.97*no),.0,.839)*R(t,149.,391.)*R(t,811.,770.)*daylight
  base=blend(base,tone(t,[233.,501.,684.,756.],['c48ac8','d9bbbc','e0b2cf','c59cb6']),accent*.91)
  amp=(.07+.87*R(t,143.,372.))*(.16+.84*R(ny,.52,-.34))*R(t,822.,773.)
 elif k.startswith('21 后发 06'):
  glass=(.34+.64*strand)*daylight*flour*R(nx*sign,-.67,.51)
  base=blend(base,rgb('9eab71'),glass)
  amp=(.45+.55*nf)*(.41+.4*daylight+.2*strand)*(.72+.26*sheen)
 else:
  amp=(.63+.28*nf)*nf
  if ear:amp=(.47+.53*nf)*(.64+.34*sheen)
 amp=amp*R(y,-38.,33.)*R(t,161.,259.)
 # Taper over the lower turn without producing horizontal bands.
 amp*=R(ny,.75,-.33)*.54+.46
 amp*=.88+.11*R(-ny,-.14,.39)
 amp*=R(t,845.,792.)*.53+.47
 if not side:
  amp*=.6+.4*inside
 base*=(1.-.22*sh-.26*occ)[:,None]
 return np.c_[np.clip(base,8,245)/255.,np.clip(amp,0,.965)]
def hair(m,res=4096):
 start=time.time()
 tex=np.full((res,res,4),[40,46,32,0],np.uint8);vis=np.zeros((res,res),'u1')
 for k,a in m.items():
  if not k.startswith(('21 ','28 ','25 外','27 ')):continue
  v=proj(a['v']);n=norm(a['v'],a['f']);h=a['rows'];w=a['cols']
  A=a['attrs'];uv=a['flowUV'].reshape(-1,2)
  offset=v[:,0].copy();offset[:h*w]-=v[:h*w,0].reshape(h,w).mean(1).repeat(w)
  vals=[uv,v,n,A['右侧入光'][:,2],A['相邻遮光'][:,0:2],offset]
  nq=len(a['q'])
  for use in (np.arange(nq-w),np.arange(nq-w,nq-w//2),np.arange(nq-w//2,nq)):
   for y,x,g in raster(a,vals,res,use):
    px=profile(k,g[:,0],g[:,1],g[:,2:5],g[:,5:8],*g[:,8:].T)
    assert np.isfinite(px).all()
    tex[y,x]=q8(px);vis[y,x]=1
 write_maps({'O_发内挑染':tex},max(6,round(res*.0039)),vis)
 print('Texels',int(vis.sum()),'written in',round(time.time()-start,2))
if __name__=='__main__':hair(read_m(),int(sys.argv[1]) if len(sys.argv)>1 else 4096)
