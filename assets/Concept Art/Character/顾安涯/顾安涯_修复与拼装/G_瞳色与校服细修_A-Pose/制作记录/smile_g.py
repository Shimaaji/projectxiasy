"""Fit the mouth to the local lip surface on both editable diagonals and the evaluated face."""
from transfer_g import *
from contact_g import shade_local,faces_normal
from scipy.ndimage import gaussian_filter1d
import igl
HEAD='01 头型与颈部'
MOUTH='15 微笑'
def lookup(a):
 v=world(a)
 near=(abs(v[:,0])<42.)&(v[:,1]<-33.)&(abs(v[:,2]-1422.)<27.)
 P=v[:,[0,2]]
 def sample(t,tri):
  f=tri[np.all(near[tri],1)]
  A,B,C=P[f].transpose(1,0,2)
  inv=np.linalg.inv(np.stack([B-A,C-A],axis=2))
  b,c=np.einsum('ijk,nik->jni',inv,t[:,None]-A,optimize=True)
  inside=(b>=-1.e-6)&(c>=-1.e-6)&(b+c<=1.+1.e-6)
  depth=v[f,1]
  y=depth[:,0][None,:]+b*(depth[:,1]-depth[:,0])+c*(depth[:,2]-depth[:,0])
  assert inside.any(1).all()
  return np.min(np.where(inside,y,1.e3),axis=1)
 def bundle(t):
  return np.stack([sample(t,tri) for tri in [a['f'],tris(a['q']),tris(a['q'][:,[1,2,3,0]])]],1)
 return bundle
def surface(a):
 # Relax the depth of the upper lip only. Preserve the frontal projection, chin and nose.
 V=world(a)
 x,y,z=V.T
 w=R(abs(x),27.,13.)*R(y,-61.,-78.)*R(z,1406.,1417.)*R(z,1435.,1426.)
 use=w>0.
 x0=x[use];z0=z[use]
 s=lookup(a)
 # Fit a symmetric, continuously differentiable displacement, then carry the
 # original dense corner loops through it. Do not re-sample the lip vertices independently.
 from scipy.ndimage import gaussian_filter
 from scipy.interpolate import RectBivariateSpline
 g=np.linspace(-28.,28.,81);h=np.linspace(1405.,1436.,46)
 grid=np.stack(np.meshgrid(g,h),2).reshape(-1,2)
 depth=np.vstack([s(batch) for batch in np.array_split(grid,10)]).mean(1).reshape(len(h),len(g))
 correction=gaussian_filter(.5*(depth[:,::-1]-depth),[1.53,1.83])
 fit=RectBivariateSpline(h,g,correction)
 shift=fit.ev(z0,x0)
 dy=.59*np.tanh(shift*1.48)*w[use]
 y[use]+=dy
 print('relaxed depth mm',len(shift),np.round([dy.min(),dy.max()],4))
 a['v']=V/(1000.*K)
 a['attrs']['柔化法线']=unit(blend(a['attrs']['柔化法线'],unit(lap(faces_normal(V,a['q']),a['q'],.47,3)),w*.76))
 a['attrs']['光色参考位置']=proj(a['v'])
 return w
def curve(a,b,variant):
 # A very shallow bow in front, slightly more lifted on her left in the last third.
 W,H=92,5
 x,h=np.meshgrid(np.linspace(-1.,1.,W),np.linspace(-1.,1.,H))
 x*=1.+.323*(1.-x*x)
 dx=np.abs(x)
 k,L,lift,flair,asym,half=variant
 bow=1420.46+lift*x**2+flair*x**4+asym*x**3
 # Last samples round the ends of a pen stroke; the two sides have different pressure.
 wid=(half*(1.-.63*dx**2)+(.238+.067*x)*ga(dx-.895,.109))*np.sqrt(1.-.983*R(dx,.914,1.)**2)
 tp=x*(L-.028*h*h*R(dx,.914,.99))-.073*h*x**3
 z=bow+h*wid
 t=np.c_[tp.ravel(),z.ravel()]
 D=lookup(a)(t)
 y=gaussian_filter1d(D.min(1).reshape(-1,W),2.45,axis=1,mode='reflect')
 y=np.minimum(y,D.min(1).reshape(-1,W)+.049)-.181-.055*(1.-h*h)*(1.-.64*dx)
 V=np.stack([tp,y,z],2).reshape(-1,3)
 b['v']=V/(1000.*K)
 b['attrs']['柔化法线']=unit(lap(faces_normal(V,b['q']),b['q'],.26,3))
 for f in [a['f'],tris(a['q']),tris(np.roll(a['q'],1,1))]:
  testp=np.concatenate([V,V[b['q']].mean(1),V[tris(b['q'])].mean(1),V[tris(np.roll(b['q'],1,1))].mean(1)])
  d=np.sqrt(igl.point_mesh_squared_distance(np.ascontiguousarray(testp),world(a),f)[0])
  print('lip distance mm',np.percentile(d,[0,50,100]).round(4))
  assert d.min()>.047
 b['sel']={'唇心':dx.ravel()<.249,'嘴角.L':x.ravel()>.711,'嘴角.R':x.ravel()<-.711}
 return np.c_[x.ravel(),h.ravel()]
def lipstick(uv):
 x,h=uv.T
 a=abs(x)
 # Warm inner crescent. Lower edge softens towards the middle, with ink at each end.
 c=tone(a,[0.,.28,.55,.69,.765,.878,.96,1.],['d79771','d2916d','c07e60','b66b52','a25c40','8d4632','883f2e','a1553c'])
 c+=np.array([22.,25.,14.])*((1.-a)*R(h,.2,-.87))[:,None]
 limit=1.-.52*a**2
 cres=R(a,.857,.52)*R(h,-.941,-.501)*R(h,.553,.12)*limit
 c=blend(c,[247.,201.,161.],cres)
 c+=np.array([7.,10.,7.])*(ga(x-.139,.341)*ga(h+.228,.27))[:,None]
 return np.clip(c,0.,255.)
def paint(b,uv):
 name='B_眉眼与表情'
 tex=np.asarray(Image.open(TX/(name+'.png'))).copy()
 mask=np.zeros(tex.shape[:2],'u1')
 for y,x,data in raster(b,[uv],len(tex)):
  mask[y,x]=1;tex[y,x]=np.rint(lipstick(data)).astype('u1')
 write_maps({name:tex},7.,mask)
def smile(variant):
 m=rigged()
 a=m[HEAD];b=m[MOUTH]
 w=surface(a)
 uv=curve(a,b,variant)
 shade_local(m,{HEAD:w*.64,MOUTH:1.},nray=384)
 paint(b,uv)
 from drape_g import testboth
 assert not examine(Model({HEAD:a,MOUTH:b}),True)
 assert min(shapeq(a["v"],a["q"]))>.18 and min(shapeq(b["v"],b["q"]))>.18
 encode(m,[HEAD,MOUTH],'lips')
if __name__=='__main__':
 variations=[('bow',16.89,2.55,.99,.31,1.017),('curve',16.67,2.91,.48,.23,1.175),('wry',16.62,2.07,1.65,.392,1.112)]
 smile(variations[int(sys.argv[1]) if len(sys.argv)>1 else 0])