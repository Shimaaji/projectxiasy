"""Topology, shell and contact helpers. All dimensions in mm, +X character left, -Y front."""
from work_g import *
from testgeo import test
from uv_model import flat,topo
def shapeq(v,q):
 p=v[q];cr=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
 return (unit(cr)*unit(cr.sum(1))[:,None,:]).sum(2).min(1)
def new(m,name,kind,v,q,openmesh=False,**options):
 if not openmesh:
  v,q=formfix(v,q)
 m.add(name,kind,v,q,**options)
 return m[name]
def examine(m,verbose=False,dual=True):
 for k,a in m.items():
  v,q=a['v'],a['q']
  s=shapeq(v,q);bad=s<.025;e=length(v[q]-v[np.roll(q,1,axis=1)])
  if verbose or np.any(bad):
   print(k,len(v),len(q),'open',[len(x) for x in boundary(q)],'bad',bad.sum(),round(s.min(),3),'min edge',round(e.min(),3),'center',v[q[s.argmin()]].mean(0).round(2))
  if np.any(bad):print('bad ids',np.flatnonzero(bad)[:15])
 print('Quads',sum(len(a['q']) for a in m.values()))
 out=test(m)
 if dual:
  c=Model({k:dict(v=a['v'],q=np.roll(a['q'],1,1)) for k,a in m.items()})
  r=test(c,False)
  if r:
   for k,v in r.items():
    if k not in out:print('2nd cut',k,len(v),v.mean(0).round(1))
  if not (out or r):print('Both diagonals clear')
 return out
def chart(a,index,pair,tri=False):
 if 'uv' not in a:a['uv']=np.full((*a['q'].shape,2),np.nan)
 a['uv'][index]=pair
def lift(p,ctrl,assume='cubic'):
 t=arc(np.asarray(ctrl));u=np.linspace(0.,t[-1],p)
 if assume=='shape':return PchipInterpolator(t,ctrl)(u)
 return CubicSpline(t,ctrl,bc_type='natural')(u)
def signal(t):return np.sin(t)
def signedpow(x,g):return np.sign(x)*np.maximum(abs(x),0.)**g
def regular(x):
 a=np.array(x)
 return (a-a[0])/(a[-1]-a[0])
def basis(g):
 row=np.gradient(g,axis=0,edge_order=2)
 col=np.roll(g,-1,1)-np.roll(g,1,1)
 return unit(np.cross(row,col))
def arcrows(g):
 s=length(np.diff(g,axis=0)).mean(1)
 return np.r_[0.,np.cumsum(s)]
def uvrow(g,cap=0,loop=False):
 pass
def sockside(s):return 'L' if s==1 else 'R'
TWOPI=2.*np.pi
def sx(s):return 115.38 if s>0 else -118.02
def sy(s):return 39.51 if s>0 else 39.26
def angle(s):return np.radians(2.21 if s>0 else 2.21)
def locate(p,s=1,invert=False):
 a=angle(s);m=np.array([[s*np.cos(a),np.sin(a),0.],[-s*np.sin(a),np.cos(a),0.],[0.,0.,1.]])
 shift=np.array([sx(s)+s*40.*np.sin(a),sy(s)-40.*np.cos(a),0.])
 if invert:return (p-shift)@m.T
 return p@m+shift
def normal_distance(a,b):
 d,i,p=igl.point_mesh_squared_distance(a['v'],b['v'],tris(b['q']).astype(np.int64))
 return np.sqrt(d),p,i
def flatshade(m,tag,wa='shoe'):
 v,q,c=m.flatten()
 for names,ang,el,p,h,W,H in [('is',39,15,(111,-26,124),318,850,810),('sd',90,0,(108,-30,115),263,1034,860),('top',9,72,(112,-33,80),337,664,964),('fr',0,0,(112,-33,123),273,590,1000)]:
  img=show(v,tris(q),W,H,ang,el,center=p,height=h)
  save('render/'+tag+'_'+names,img)
