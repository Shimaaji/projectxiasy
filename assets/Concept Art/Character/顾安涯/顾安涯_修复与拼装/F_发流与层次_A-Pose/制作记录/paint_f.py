"""Bake authored color and luster channels directly on the new chart coordinates."""
from flow_core import *
from fit_f import frontkey,backkey
from zlib import crc32
import time
def ga(x,s):return np.exp(-(x/s)**2)
def rgb(s):return np.array([int(s[k:k+2],16) for k in (0,2,4)])
def tone(t,stops,colors):
 return np.column_stack([np.interp(t,stops,u) for u in np.array([rgb(k) for k in colors]).T])
def modulate(c,s,t):c+=np.asarray(s)*t[:,None]
def paint_lock(k,a,p,U,V,cover):
 x,d,t=p.T;X=abs(x)
 phase=((crc32(k.encode())%30011)/30011.)*2.*pi
 y=V;ft=frontkey(k);bk=backkey(k)
 kind=a['kind']
 base=tone(t,[38.,60.,79.,113.,146.,207.,305.,494.,633.,739.,857.],
 ['494c3a','3e4131','333827','373c2a','353927','313726','303525','2c3222','2c3223','313826','43482e'])
 if kind=='inner':
  return np.tile([43.,47.,32.,0.,0.,0.],(len(t),1))
 # Main chroma is shared across the head, with small variations linked to lock width and phase.
 u=2.*pi*U
 phi=u+phase+.076*np.sin(6.*V+phase)
 noise=np.sin(2.*phi-.53)+.62*np.cos(5.*u+.76+phase)+.39*np.sin(11.*phi+.7)
 flow=.45*np.sin(3.*phi)+.24*np.sin(9.*u-.57*V+phase)+.21*np.cos(19.*u+.77*V+phase)
 front=R(d,45.,-84.)
 crown=R(t,227.,109.)
 chunk=.37*np.cos(phase)+.25*np.cos(phase*3.4)
 modulate(base,[2.6,2.6,2.23],chunk+noise*.51+flow*.83)
 modulate(base,[-7.3,-7.4,-3.9],R(cover,.16,.69)*(.61+.24*np.sin(.007*t+phase)))
 # Shadow at the part, an uneven lift of reflected light along the forward sweep.
 if k.startswith('22 '):
  modulate(base,[5.5,5.6,2.7],ga(t-85.,12.)*R(d,-54.,-82.))
  modulate(base,[-6.8,-6.3,-5.9],ga(t-111.,18.)*R(d,-72.,-111.)*ga(x,47.))
  modulate(base,[28.,19.,12.],R(t,138.,201.)*R(d,-52.,-99.)*R(X,98.,32.))
  modulate(base,[-6.,-5.,-2.],ga(t-145.,9.4)*R(d,-53.,-100.))
 if kind=='temple':
  modulate(base,[18.,15.,6.],R(t,154.,217.)*R(d,-20.,-68.))
 if ft:
  modulate(base,[-1.7,-1.5,-1.5],R(t,125.,238.)*R(t,469.,404.))
  if k.startswith('23 '):
   modulate(base,[6.5,5.9,2.2],ga(t-60.,15.)*R(d,-49.,-76.)*R(X,70.,34.))
   modulate(base,[5.7,6.4,3.5],ga(t-294.,128.)*R(x,-19.,-74.))
  if k.startswith('26 耳前'):modulate(base,[-3.8,-4.2,-1.8],ga(t-337.,153.))
  modulate(base,[1.,3.,6.],ga(t-263.,123.)*R(x,-18.,-79.))
  modulate(base,[12.,9.,6.],R(t,408.,493.))
 if bk:
  # The back is one dark value family. The gloss is on a separate atlas.
  modulate(base,[-3.6,-3.3,-1.5],R(t,155.,328.)*R(t,800.,645.)*R(d,74.,204.))
  modulate(base,[3.,4.,3.],R(X,96.,223.)*R(t,160.,491.)*R(t,822.,708.))
  modulate(base,[5.,4.,2.],ga(t-589.-.104*x,58.)*R(d,78.,154.)*R(np.sin(4.*phi+.005*t),-.77,.27))
  if k.startswith('28 '):modulate(base,[-4.,-5.,-2.],R(t,607.,765.))
  sky=ga(t-566.-.19*x-32.*np.sin(.011*x),166.)
  flit=ga(t-658.-.23*x-16.*np.cos(.014*x),57.)
  modulate(base,[12.4,11.3,7.3],sky*R(d,74.,162.)*(.81+.19*np.cos(2.*phi+.64)))
  modulate(base,[5.6,5.2,2.9],flit*R(d,61.,155.)*(.65+.26*np.cos(3.*phi+.61)))
  modulate(base,[9.,7.8,4.6],R(t,734.,850.))
  modulate(base,[-4.5,-4.8,-3.],R(t,131.,290.)*R(t,515.,345.)*R(X,170.,71.))
 # A continuous arch with a family of deliberate broken brush shapes, no per-loop value ramp.
 top=ga(t-56.,12.)*ga(x-7.,71.)
 modulate(base,[5.,4.,7.],top)
 arcFront=127.5-23.12*R(X,9.,95.)+.037*x+1.35*ga(x-.7,28.)+.96*ga(x-47.,14.)
 arcBack=117.+7.8*ga(x+19.,67.)-.039*x
 center=arcBack+(arcFront-arcBack)*R(d,39.,-77.)
 bias=.38*np.sin(phase)+.33*np.sin(2.*phi)+.21*np.sin(7.*u+phase)+.108*np.cos(13.*u+1.72)
 edge=t-center-bias
 dent=R(np.cos(7.*u+phase*.75),.72,.99)
 rays=.5+.5*np.sin(x*.35+.035*d+phase)
 gap=R(np.sin(.273*x-.058*d+phase+u),-.92,-.61)
 cuts=R(np.cos(4.*u-.79*phase),.91,.995)*(.78+.17*noise)
 half=3.86+.44*np.cos(2.*phi)+.15*noise+.38*rays-.22*dent
 block=R(abs(edge),half+.62,half-.36)
 stripe=block*(1.02-.552*gap-.77*cuts+.047*noise+.051*rays)
 # One crown arc is shared by every fringe mesh. The broad discontinuities
 # follow the colour rhythm measured on the original costume illustration.
 frontlight=R(d,32.,-70.)
 station=x-.0016*x*(edge-1.)+.031*(d+79.)+.13*np.cos(phi+phase)
 swatch=np.interp(station,[-107.,-84.,-74.,-67.,-61.,-54.,-49.,-45.,-42.,-38.,-33.,-26.,-22.,-16.,-13.,-5.,1.,8.,15.,22.,28.,33.,39.,43.,48.,56.,63.,68.,76.,84.,103.],
       [.27,.41,.62,.54,.86,.64,.39,.56,.41,.52,.78,.58,.19,.21,.84,.91,.81,.52,.6,.51,.41,.36,.11,.15,.62,.65,.56,.23,.46,.35,.44])
 for mid,width,mix in [(-62.,1.45,.7),(-49.,.82,.8),(-41.8,.78,.89),(-37.,.49,.66),(-25.,1.65,.9),(-14.7,.89,.85),(-4.73,.58,.88),(16.84,.87,.78),(23.37,.6,.82),(30.5,1.02,.89),(39.,3.45,.87),(47.35,.44,.7),(59.,.65,.61),(66.4,1.93,.84)]:
  swatch*=1.-mix*R(abs(station-mid),width+.47,width*.64)
 # Small pigments stay strand-locked and taper away at the lower edge.
 sharp=R(abs(edge),half+.47,half-.36)*swatch*(1.-.16*gap-.35*cuts+.036*noise+.025*rays)
 stripe=stripe*(1.-frontlight)*.87+sharp*frontlight
 # The same arch, offset by a few brush-widths for isolated flecks.
 sliver=R(abs(edge-6.1-1.2*noise),1.08,.28)*R(np.cos(4.*phi-.81),.86,.997)
 side=R(abs(edge+3.7),6.2,4.3)*R(np.sin(3.*phi+phase*.66),.895,.991)
 grain=R(np.sin(12.*phi+1.22),.885,.995)*R(abs(edge+.52),5.7,3.96)
 strength=np.clip(stripe+sliver*.26+side*.16+grain*.108,0.,1.)
 topLight=ga(t-82.-.08*x,2.4)*R(np.cos(.13*x+.075*d+phase*.2),-.16,.62)*R(d,-66.,-92.)*R(X,82.,16.)
 topLight+=.36*ga(t-63.+.05*x,2.8)*ga(x+6.,46.)*R(np.sin(3.*phi+.63),.24,.91)
 wide=ga(edge-1.,15.)*(.61+.11*noise)
 modulate(base,[4.85,5.11,5.13],wide)
 modulate(base,[-3.5,-3.5,-2.1],ga(edge-11.,4.8)*(.62+.21*np.sin(3.*phi+.44)))
 main=strength*(.78+.22*front)*(.83+.17*R(x,-50.,-9.))+.49*topLight
 if k.startswith("22 刘海"):
  topstreak=ga(t-94.-.059*x+.0021*x*x,2.8)*R(np.cos(3.*phi+.54),-.84,.27)*R(d,-82.,-99.)*ga(X,34.)
  modulate(base,[19.,14.,24.],topstreak)
 if k.startswith("23 "):
  topstreak=ga(t-57.+.24*x-.0035*x*x,3.)*R(np.cos(2.*phi+.56),-.57,.32)*R(d,-47.,-74.)*R(X,58.,44.)
  modulate(base,[19.,11.,24.],topstreak)
  modulate(base,[8.,8.,7.],ga(t-56.+.02*x,7.)*R(np.cos(3.*phi+.65),-.51,.41)*R(X,58.,41.))
 # Irregular small accent ribbons. A locking mark changes hue, not the entire strand.
 if bk:
  tw=ga(t-484.-.115*x-8.6*np.sin(.021*x+.31)+9.*noise,24.)*R(t,566.,415.)
  skirt=ga(t-735.+.097*x-4.*noise,10.)*R(t,620.,744.)
  rear=(tw*.49+skirt*.83)*R(d,34.,144.)*R(np.sin(3.*phi+1.74),-.81,.69)
  rear+=.26*ga(t-422.-.18*x,72.)*R(np.sin(2.*phi+.9),-.51,.41)
  rear+=ga(t-660.-.17*x-17.*np.cos(.013*x)+2.1*noise,5.4)*R(d,135.,203.)*R(np.sin(3.*phi+.61),.34,.96)*.86
 else:rear=ga(t-98.+.12*x,4.)*R(np.cos(4.*u),.45,.96)*.57
 # A few long feathered marks. Use periodic functions so both sides of the seam agree.
 sel=R(np.sin(x*.049+d*.028+.77*phase),-.85,.84)
 hairline=R(np.cos(u+.63*phase+.5*np.sin(V*4.21)),.973,.999)
 hairline+=R(np.sin(2.*u-.12*phase+.64*V),.988,.999)*.49
 f=R(d,-21.,-78.) if ft else .81
 accents=hairline*sel*(.82+.14*noise)*R(V,.08,.26)*R(V,.98,.82)*f
 if ft:accents+=.47*R(np.cos(2.*phi+.6),.77,.96)*ga(t-259.,99.)*R(x,-36.,-72.)
 if k.startswith('23 '):
  # Cool accents above the part, muted warm shaft on the long outside face.
  glint=R(t,82.,60.)*R(t,53.,58.)*R(d,-57.,-73.)*ga(x-29.,16.)
  main+=.52*glint*R(np.sin(u*4.+.19*t-.93),-.33,.65)
  modulate(base,[.4,3.3,7.6],ga(t-157.,73.)*R(x,-19.,-79.)*R(np.sin(u*3.+.83),.82,.98))
  ink=ga(t-239.,165.)*R(d,-20.,-57.)*R(X,41.,77.)
  modulate(base,[-5.4,-5.1,-4.7],ink*R(np.sin(4.*u+V*.92),.72,.94))
  modulate(base,[5.4,5.8,3.7],ga(t-330.,108.)*R(x,15.,67.)*R(np.cos(3.*phi+.67),-.38,.31))
 return np.column_stack([base,np.clip(np.stack([main,rear,accents],1),0.,1.)*255.])
def paint_atlas(m,res=4096):
 start=time.time()
 # Independent atlases are evaluated per triangle from geometry and masks, without a view render.
 base=np.full((res,res,3),[44,50,36],'u1');mask=np.zeros_like(base)
 vis=np.zeros((res,res),'u1')
 for k,a in m.items():
  if a['mat']!='hair':continue
  q=a['q'];v=proj(a['v'])
  n=len(q);ix=np.arange(n*4).reshape(n,4)
  uv=a['uv'].reshape(-1,2)*[res,-res]+[-.5,res-.5]
  flow=a['flowUV'].reshape(-1,2)
  t=tris(ix)
  dat=np.column_stack([v[q.ravel()],flow,a['F']['相邻遮光'][q.ravel(),0]])
  # Caps may have been packed far from their own bodies. Evaluate separately.
  w=a.get('cols') or 0
  for patches in ([np.r_[0:n-w,n:2*n-w],np.r_[n-w:n-w//2,2*n-w:2*n-w//2],np.r_[n-w//2:n,2*n-w//2:2*n]] if w else [np.arange(2*n)]):
   tri=t[patches]
   bounds=uv[tri].reshape(-1,2)
   lo=np.maximum(np.floor(bounds.min(0)-.85).astype(int),0)
   hi=np.minimum(np.ceil(bounds.max(0)+1.5).astype(int),res)
   if np.min(hi-lo)<=0:continue
   idx,_,b=zrender(np.c_[uv-lo,np.zeros(len(uv))],tri,*map(int,hi-lo))
   ys,xs=np.where(idx!=-1)
   for z in range(0,len(xs),182000):
    u=xs[z:z+182000];r=ys[z:z+182000];id=idx[r,u]
    g=np.einsum('ijk,ij->ik',dat[tri[id]],b[r,u])
    px=paint_lock(k,a,g[:,:3],*g[:,3:].T)
    Y=r+lo[1];X=u+lo[0]
    assert np.isfinite(px).all()
    base[Y,X]=np.clip(px[:,:3]+.5,0.,255.).astype('u1')
    mask[Y,X]=np.clip(px[:,3:]+.5,0.,255.).astype('u1')
    vis[Y,X]=1
 # Extend swatches into the gutter independently of every adjacent chart.
 d,labels=cv2.distanceTransformWithLabels(1-vis,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
 inside=vis.astype(bool);edge=(~inside)&(d<=15.)
 for tex,name in [(base,'C_发色'),(mask,'N_发光笔触遮罩')]:
  tex[edge]=tex[inside][labels[edge]-1]
  Image.fromarray(tex).save(TX/(name+'.png'),compress_level=5)
 print('painted',int(inside.sum()),'seconds',round(time.time()-start,2),flush=True)
def detail():
 # Linear data. Low contrast fiber / local sheen variation / root-tip modulation.
 U,T=np.meshgrid((np.arange(1024)+.5)/1024.,1.-(np.arange(1024)+.5)/1024.)
 phi=2.*pi*(U+.0015*np.sin(2.*pi*U+T*3.7)+.0007*np.cos(T*6.77+U*8.*pi))
 grain=.51+.14*np.sin(9.*phi+T*1.05)+.094*np.sin(21.*phi+T*.56+1.61)+.075*np.cos(38.*phi+T*1.92)+.06*np.sin(59.*phi+.16*T)+.061*np.cos(81.*phi+.71*T)
 glaze=.53+.22*np.sin(3.*phi-.42*T)+.104*np.cos(7.*phi+.54)+.12*np.sin(17.*phi+T*1.36)+.05*np.sin(42.*phi)
 mask=R(T,.22,.001)
 Image.fromarray(np.clip(np.stack([grain,glaze,mask],2)*255.+.5,0,255).astype('u1')).save(TX/'J_顺发笔触.png')
if __name__=='__main__':
 m=Model().load('relit')
 paint_atlas(m,int(sys.argv[1]) if len(sys.argv)>1 else 4096)
 detail()
