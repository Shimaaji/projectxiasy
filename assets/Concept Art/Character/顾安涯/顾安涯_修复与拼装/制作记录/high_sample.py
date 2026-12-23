"""Sample the supplied registered high poly head. All section coordinates use the
head scan's original 1000 units. No colours or texture inputs are read here."""
from parts import *
from scale_gu import *
from scipy.ndimage import gaussian_filter,maximum_filter,minimum_filter,map_coordinates,gaussian_filter1d
from functools import lru_cache
@lru_cache(1)
def fields():
 return dict(np.load(TMP/'sections.npz'))
def sample(a,x,z):
 x,z=np.broadcast_arrays(x,z); return map_coordinates(a,np.vstack([z.ravel(),x.ravel()]),mode='nearest',order=1).reshape(x.shape).astype(float)
def R(x,a,b):return ramp(x,a,b)
def G(t,r=1):return np.exp(-np.square(t/r))
def fill(d,fallback=0):
 from scipy.ndimage import distance_transform_edt
 invalid=d<-1e6
 if invalid.all():return d*0.+fallback
 im=distance_transform_edt(invalid,return_distances=False,return_indices=True)
 return d[tuple(im)]
def cyl(v,f):
 x,y,z=v.T
 y=y+15
 t=np.arctan2(x,y)*180/pi
 d=np.sqrt(x*x+y*y)
 # Work across the branch cut with two rotated charts.
 w,h=1440,2081
 rad=[]
 for shift in [0,180]:
  u=(t+shift+180)%360-180;u=(u+180)*4
  low=u[f];sel=low.max(1)-low.min(1)<720
  p=np.ascontiguousarray(np.c_[u,z*2+48,d])
  I,dep,B=zrender(p,f[sel],w,h)
  rad.append(np.roll(dep,-shift*4,1))
 a=rad[0];a[:,0:306]=rad[1][:,0:306];a[:,-306:]=rad[1][:,-306:]
 return a
def plane(v,f,axis,side=1):
 if axis==1:
  x,z,d=v[:,0],v[:,2],v[:,1]*side
  p=np.ascontiguousarray(np.c_[x*2+690,z*2+48,d])
  return zrender(p,f,1380,2081)[1]
 if axis==0:
  y,z,d=v[:,1],v[:,2],v[:,0]*side
  p=np.ascontiguousarray(np.c_[y*2+600,z*2+48,d])
  return zrender(p,f,1200,2081)[1]
 x,y,d=v[:,0],v[:,1],v[:,2]
 p=np.ascontiguousarray(np.c_[x*2+690,y*2+600,d])
 return zrender(p,f,1380,1200)[1]
def scans():
 a=np.load(TMP/'h_high.npz')
 v,f=a['v'].astype(float),a['f']
 new=dict(high=cyl(v,f),crown=plane(v,f,2),face=plane(v,f,1,-1),back=plane(v,f,1,1),side=plane(v,f,0,1))
 del v,f,a
 m=Model().load('base')
 for name,keys in [('head',[k for k,a in m.items() if a['atlas'][0] in 'AB']),('coat',[k for k,a in m.items() if a['atlas'][0] in 'DEH'])]:
  v,q,c=m.flatten(keys);v=unplace(v,'h');f=tris(q)
  new[name+'_f']=maximum_filter(plane(v,f,1,-1),size=4)
  new[name+'_b']=maximum_filter(plane(v,f,1,1),size=4)
  if name=='head':
   new['skull']=cyl(v,f);new['roof']=plane(v,f,2)
 a=new['high'];new['radius']=gaussian_filter(fill(a),(4.4,2.8),mode=['nearest','wrap'])
 new['cap']=gaussian_filter(fill(new['crown']),1.93)
 new['front']=gaussian_filter(fill(new['face']),2.5)
 np.savez(TMP/'sections.npz',**new)
def radial(z,theta,name='radius'):
 a=fields()[name]
 return sample(a,(theta+180)*4,z*2+48)
def topz(x,y,name='cap'):
 return sample(fields()[name],x*2+690,y*2+600)
def face(x,z,name='front'):
 return sample(fields()[name],x*2+690,z*2+48)
def xyzr(t,d,z):
 a=t*pi/180;return xyz(d*np.sin(a),d*np.cos(a)-15.,z)
def data():
 for z in [967,957,951,942,925,904,874,849,823,794,766,746,723,689,657,625,590,550,512,481,450,400]:
  th=np.arange(180,69,-10);d=radial(z,th);q=xyzr(th,d,z)
  print(z,' '.join('%d/%d'%(r[0],-r[1]) for r in np.round(q)))
if __name__=='__main__':
 if not (TMP/'sections.npz').exists():scans()
 data()

