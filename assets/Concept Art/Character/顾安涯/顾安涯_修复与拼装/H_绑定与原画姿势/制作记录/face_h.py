"""Sculpted facial strokes and one narrow arc of enamel. The projected brows share their curves with the physical brows."""
from basis_h import *
from scipy.interpolate import CubicSpline, PchipInterpolator, RectBivariateSpline
from scipy.ndimage import gaussian_filter1d
from PIL import Image
import igl
def face_y(face,T,delta=0.):
 # Lowest y on each of the two possible tessellations and Blender's saved loops.
 from scipy.spatial import cKDTree
 v=face['v'];P=v[:,[0,2]]
 lo=T.min(0)-[16,14];hi=T.max(0)+[16,14]
 good=(v[:,1]<-29.)&((P>=lo)&(P<=hi)).all(1)
 out=[]
 for tri in [face['f'],tris(face['q']),tris(np.roll(face['q'],1,axis=1))]:
  f=tri[good[tri].all(1)]
  s=P[f];idx=cKDTree(s.mean(1)).query(T,k=min(184,len(s)))[1]
  a,b,c=(s[:,k][idx] for k in range(3))
  r=b-a;t=c-a;d=T[:,None]-a
  def cross(a,b):return a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
  den=cross(r,t);den[abs(den)<1e-12]=1e-12
  u=cross(d,t)/den;w=cross(r,d)/den
  isok=(u>=-1.e-6)&(w>=-1.e-6)&(u+w<=1.000001)
  a,b,c=(v[f[:,k],1][idx] for k in range(3));y=np.where(isok,a+(b-a)*u+(c-a)*w,999.)
  assert isok.any(1).all(),T[~isok.any(1)][:5]
  out.append(y.min(1))
 return np.min(out,axis=0)-delta
def lips(a,full,sly):
 W,D=112,13
 x,h=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,D));x=x*(1.+.26*(1-x*x))
 X=np.abs(x)
 # Tilt comes from an upward hook towards the outside, never from a slanted axis through the philtrum.
 bow=1421.02+(.96+sly*1.57)*x*x+(.85+.67*sly)*x**4+(.054+.547*sly)*x**3
 cheek=ga(X-.903,.089)*(.33+.06*x)
 arch=R(X,1.,.913)**.51
 hwidth=(.604-.219*X**2+.047*x+cheek+full*(1.176+.082*x)*np.maximum(0,1.-(X/.867)**2)**1.77)*(.064+.936*arch)
 xp=x*(16.06+1.7*sly-.075*h*h*R(X,.88,.992))-.157*h*x**3
 z=bow+h*hwidth-.270*full*ga(x,.69)
 T=np.c_[xp.ravel(),z.ravel()]
 base=face_y(a,T).reshape(D,W)
 y=np.minimum(gaussian_filter1d(base,2.37,axis=1,mode='nearest'),base+.062)-.177
 y-=.11*full*(1-h*h)*R(X,.85,.56)+.025*ga(h-.4,.42)
 V=np.stack([xp,y,z],-1).reshape(-1,3)
 I=np.arange(len(V)).reshape(D,W)[:-1,:-1].ravel()
 q=I[:,None]+[0,1,W+1,W]
 uv=(np.stack([1155+281.5*(x+1),240+21*(h+1)],-1).reshape(-1,2)/2048.)[q]
 return dict(v=V,q=q,f=tris(q),UVMap=uv,x=x.ravel(),h=h.ravel())
def toothpaint():
 # Ordered upper ink, ivory upper teeth, warm narrow separation and lower edge. Kept as a single graphic arc in the small mouth.
 x,h=np.meshgrid((np.arange(-8,563+8)+.5)/281.5-1,(np.arange(-8,42+8)+.5)/21-1)
 x=np.clip(x,-1,1);h=np.clip(h,-1,1);u=abs(x)
 base=mix(np.array([172,85,60.]),np.array([112,47,39.]),R(u,.35,.95)*.8+.095*R(h,-1.,.22))
 base=mix(base,[103.,39.,37.],R(h,.09,.83)*R(u,.872,.29)*.71)
 base=mix(base,[223.,139.,112.],R(h,-.64,-1.)*R(u,.9,.31)*.96)
 rim=R(u,.834,.68)
 white=R(u,.824,.596)
 hi=.665-.335*u*u-.085*ga(x-.08,.29)
 lo=-.652+.31*(u**3)+.079*ga(x-.062,.071)-.106*ga(x-.43,.061)+.073*ga(x+.376,.065)
 lo+=.57*(1-white)
 enamel=mix(np.array([255.,244.,218.]),np.array([237.,190.,158.]),.29*R(h,.14,.6)+.95*R(u,.33,.79))
 enamel=mix(enamel,[255.,252.,235.],.81*ga(x-.179,.402)*ga(h+.051,.391))
 color=mix(base,enamel,R(h,lo-.038,lo+.045)*R(h,hi+.032,hi-.052)*rim)
 name='B_眉眼与表情.png'
 pic=np.array(Image.open(G/'贴图'/name))
 pic[2048-290:2048-232,1147:1726]=np.uint8(np.rint(color[::-1]))
 out=TMP/'染色';out.mkdir(exist_ok=True)
 Image.fromarray(pic).save(out/name)
def brow(a,face,side,sly):
 v=a['v'].copy().reshape(7,51,3);x=np.abs(v[3,:,0]);u=(x-20)/54.
 # Preserved local thickness over the brow bone. Lift outer arch .L while dropping inner third .R.
 c=1508.65+3.33*(4*(u-.504*u*u))-2.82*u**2-1.37*u**3
 c+=sly*((-2.36+4.2*u-.448*u*u)+(1.13+1.27*u-.68*u*u)*side)
 c-=1.67
 w=(.112+.927*R(u,-.015,.211)**.685)*(1.-.953*R(u,.399,1.))*(1.11-.16*u+.125*ga(u-.136,.183))
 h=np.linspace(-1,1,7)[:,None];x=x[None,:]+h*(-.34+.52*u)*w
 z=c+w*h
 t=np.c_[side*x.ravel(),z.ravel()]
 base=face_y(face,t).reshape(x.shape)
 y=np.minimum(gaussian_filter1d(base,.958,axis=1),base+.064)-.388-.081*(1.-h*h)
 return np.stack([side*x,y,z],-1).reshape(-1,3)
def eyes(m,k,side):
 a=m[k]
 v=a['v'].copy()
 x,y,z=v.T;x*=side
 if '上眼线' in k:
  # Thinner outer block with a cut-in edge before the flick. Carry the point past the fringe in projection.
  x,y,z=v.reshape(10,96,3).transpose(2,0,1)
  t=R(x,58,72.3)
  d=R(x,62.,74.)
  h=np.linspace(0.,1.,10)[:,None]
  b=z[0:1].copy()
  h0=z[-1:].copy()-b
  z-=.86*ga(x-39,14)*(.82+.18*h)+.28*ga(x-51.,11.)+.18*(side<0)*ga(x-43.,16.)
  z+=.54*R(x,46.,65.)
  z+=(2.38*d+.779*t)*(1-h*.003)
  z+=(-.137-.12*ga(x-66.8,4.0))*h0*h
  z+=.49*ga(x-56.,6.7)*h
  y-=.16*ga(x-40.,14.)+.3*R(x,60.,67.)+5.7*R(x,65.,74.)
  x-=2.63*R(x,64.5,74.)
  y-=4.79*R(x,65.7,70.94)**1.8
 elif '上睑褶' in k:
  z+=-.75*ga(x-39.,14.1)+.62*R(x,49.,64.)
 elif '睫羽' in k:
  t=np.tile(np.linspace(0.,1.,20),7)
  z+=.24+1.492*t*t
  y-=1.37*t+.85*t**4
  x-=2.84*t**1.72
 elif '眼尾' in k:
  z+=.268+1.03*R(z,1476.,1481.6)
  x-=(.43*R(z,1475.,1480.))
  y-=.34*R(z,1476.,1481.)
 elif '下睫' in k:
  idx=int(k[6]);t=np.tile(np.linspace(0.,1.,10),4)
  z-=t*[.61,.44,.582,.16][idx-1]
  x+=t*[-.54,.49,.91,.925][idx-1]
  y-=t*.127
 v[:,0]*=side
 return v
def face_data(m):
 save={}
 for i,(key,a) in enumerate(m.items()):
  if i not in (43,44,45,46,47,48,49,50,53,54,55,56,57,58,59,60,61,62):continue
  side=1 if '.L' in key else -1
  if i<61:v=eyes(m,key,side)
  else:
   v=brow(a,m[HEAD],side,1.)
   save['b'+key]=brow(a,m[HEAD],side,0.)
  save['v'+key]=v;a['v']=v
 a=lips(m[HEAD],1.,1.)
 for key in ('q','UVMap','v','x','h'):save['lip'+key]=a[key]
 for u,j in [(1,0),(0,1),(0,0)]: save[f'smile{u}{j}']=lips(m[HEAD],u,j)['v']
 m[LIP]=a
 for sgn in 'LR':
  key='19 眉.'+sgn
  for k,tag in [(save['b'+key],'b'),(save['v'+key],'v')]:
   X,Y,Z=k.reshape(7,51,3)[3].T
   save['coef'+tag+sgn]=np.polyfit((abs(X)-20.)/54.,Z,3)
   save['depth'+tag+sgn]=np.polyfit((abs(X)-20.)/54.,Y,5)
 return save
def check(m,s):
 from intersect_h import inspect
 model={k:a.copy() for k,a in m.items() if k[:2] in ('01','15','16','17','18','19','22','23','24','25')}
 for t in [0.,.5,1.]:
  for k in list(model):
   if 'v'+k not in s:continue
   model[k]['v']=mix(s['b'+k] if 'b'+k in s else m[k]['v'],s['v'+k],t)
  for u in [0.,1.]:
   a=model[LIP]
   a['v']=mix(mix(s['smile00'],s['smile01'],t),mix(s['smile10'],s['lipv'],t),u)
   res=inspect(model,1,False) or inspect(model,2,False)
   if res:
    print('collision',t,u)
    for key,(v,_,_) in res.items():print(key,len(v),brief(v))
    break
if __name__=='__main__':
 m=read()
 data=face_data(m)
 for k in ['v19 眉.L','v19 眉.R','lipv']:print(k,brief(data[k]))
 toothpaint()
 np.savez(TMP/'face.npz',**data)
 check(m,data)
