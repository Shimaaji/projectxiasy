from folds_b import *
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

TIPS=np.array([[240.43,-6.91,571.13],[281.62,-13.46,543.81],[302.22,4.31,546.21],[308.12,26.4,562.86],[305.72,38.1,580.67]])
def knuckles(a):
 p=a['paintRest'].copy();p[:,0]=abs(p[:,0])
 tips=cKDTree(p).query(TIPS)[1]
 e=edges(a['q'])[0]
 graph=sparse.csr_matrix((np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1),e.T),shape=(len(p),len(p)))
 dist=dijkstra(graph,directed=False,indices=tips)
 masks=[]
 for i,d in enumerate(dist):
  near=np.min(np.delete(dist,i,axis=0),axis=0)
  masks.append(R(near-d,-8.,11.)*R(d,[59,63,69,61,50][i],[34,42,47,39,32][i]))
 return np.clip(lap(np.array(masks).T,a['q'],.45,5),0,1).T

JOINTS=np.array([[[243.8,-10.3,602.8],[240.9,-16.3,582.7],[240.1,-18.,576.]],
 [[263.8,-17.1,588.7],[271.3,-22.,565.],[275.9,-24.2,553.1]],
 [[273.6,-8.55,589.4],[286.3,-8.3,566.7],[294.1,-8.4,553.7]],
 [[280.9,2.2,593.8],[292.4,7.5,578.8],[300.3,11.3,568.5]],
 [[283.31,11.9,602.4],[294.97,19.56,589.74],[299.8,22.44,583.99]]])
DORSAL=np.array([[-.64,-.72,.27],[.55,-.81,.26],[.55,-.804,.26],[.59,-.79,.26],[.72,-.67,.3]])
def digit(v,i,side,degree,shape=True):
 piv=JOINTS[i]
 u=unit(piv[-1]-piv[0])
 n=unit(DORSAL[i]-u*(DORSAL[i]@u));toLittle=unit(np.cross(n,u))
 pos=v.copy()
 # For the little finger the proximal ring remains rigid at the base of the second joint.
 angles=np.array([[4.5,5.7,0],[4.1,6.83,4.1],[6.9,9.1,5.],[9.6,12.8,5.8],[11.2,9.1,4.7]])[i]
 spread=[-.5,4.8,-.73,-4.72,-8.3][i]
 if side<0:
  angles=angles*np.array([1.105,1.079,1.043])
  spread*=1.035
 relief=np.zeros(len(v))
 for j in (2,1,0):
  o=piv[j];l=(v-o)@u
  if i==4 and j==1:l=l-.61
  # Proximal to distal roll moves each fingertip into the palm.
  F=angles[j]*-n
  if not j:F=F+spread*toLittle
  rot=Rotation.from_rotvec(np.cross(u,F)*pi/180*degree).as_matrix()
  extent=9.7 if j==0 else (3.2 if i==4 else 5.4)
  w=R(l,-extent,extent)
  if shape:
   b=(v-o)@n;h=(v-o)@toLittle
   if j==1 or (j==2 and i not in [0,4]):
    width=4.3 if j==1 else 2.74
    r=np.hypot(b,h)
    val=G(l,width)*(.395 if j==1 else .185)-G(l-4.23,3.)*.103
    if i==4:val*=.03
    pos+=((v-o)-l[:,None]*u)*(val/np.maximum(r,2.7))[:,None]
    relief+=G(l-1,2.94)*R(b,.4,3.2)
   if not j:
    pos+=n*(G(l,6.65)*G(h,5.1)*R(b,1.,4.5)*.56)[:,None]
  pos+=((pos-o)@rot.T-(pos-o))*w[:,None]
 return pos,relief
def hands(m,degree=.734):
 ring=m['04 暗银戒 · 左手小指']
 for side,key in [(1,'03 手.L'),(-1,'03 手.R')]:
  a=m[key];v=a['v']*[side,1,1]
  masks=knuckles(a);diff=np.zeros_like(v);hot=np.zeros(len(v))
  for i,w in enumerate(masks):
   k=w>.0001
   p,g=digit(v[k],i,side,degree)
   diff[k]+=(p-v[k])*w[k,None];hot[k]+=g*w[k]
  smooth=R(v[:,2],550,591)*.36
  diff=lap(diff,a['q'],smooth,3)
  a['joint']=hot
  nv=v+diff
  # Gentle cupping below the thenar eminence
  def cup(v):
   x,y,z=v.T
   u=(x-244.)*.455-(z-636)*.89
   w=R(u,4,60)
   ax=unit(np.array([.487,-.205,-.850]))
   pivot=np.array([242.67,3.94,634.57])
   rot=Rotation.from_rotvec(ax*(.125 if side==1 else .088))
   return v+xyz(-.84*w,.71*w,.21*w)+(rot.apply(v-pivot)-(v-pivot))*R(u,1,39)[:,None]
  if side==1:
   r0=ring['v'];r,_=digit(r0,4,side,degree,False)
   # Fit a pure rotation to the band to preserve its section.
   c=r0.mean(0);y=r.mean(0)
   d,_=Rotation.align_vectors(r-y,r0-c)
   ring['v']=cup(d.apply(r0-c)+y)
   ring['moveCenter']=ring['v'].mean(0)
   update(ring)
  a['v']=cup(nv)*[side,1,1]
  update(a)
  print(key,'偏移 mm',np.round(np.percentile(np.linalg.norm(a['v']*[side,1,1]-v,axis=1),[50,95,100])*K*1000,2))
def check(m):
 for a in [m['03 手.L'],m['03 手.R']]:
  quadcheck(a)
 inspect_all(m)
 a=m['03 手.L'];b=m['04 暗银戒 · 左手小指'];v=a['v']
 d=igl.point_mesh_squared_distance(b['v'],v,tris(a['q']))[0]
 print('戒指 · 到皮肤表面 mm',np.sqrt(np.percentile(d,[0,1,50]))*K*1000)
 for name,az in [('dn',0),('dit',-41),('side',88),('pp',42)]:
  v,q,_=m.flatten(['03 手.L','04 暗银戒 · 左手小指','07 衬衣袖口.L'])
  save('b'+name,show(v,tris(q),520,562,az,0,(268,0,591),142))
if __name__=='__main__':
 m=Model().load('pleats')
 hands(m);check(m)
 m.dump('palms',False)
