from after_gu import *
from scale_gu import *
def contour(a):
 p=a['v'].copy();side=np.sign(p[0,0]);p[:,0]*=side
 params=[
  ([240.43,-6.91,571.13],[.353,.33,.87],[-.6,-.7,.14],1.2),
  ([284.1-2.48,-13.46,543.81],[-.245,.29,.91],[.55,-.81,.26],.78),
  ([304.7-2.48,4.31,546.21],[-.35,.14,.95],[.55,-.804,.26],.74),
  ([310.6-2.48,26.4,562.86],[-.435,-.056,.89],[.59,-.79,.26],.96),
  ([308.2-2.48,38.1,580.67],[-.44,-.199,.88],[.72,-.67,.3],1.12)]
 for i,(c,axis,n,amt) in enumerate(params):
  axis=unit(np.array(axis));b=unit(np.asarray(n)-axis*np.dot(n,axis));basis=np.array([np.cross(b,axis),b,axis])
  q=(p-c)@basis.T;u,v,z=q.T
  centre=np.array([[.28,-.45,6.],[.3,-.99,6.],[.71,-1.02,6.],[.76,-.87,6.],[.43,-.61,6.]])[i]
  radius=np.array([[4.67,3.76,5.3],[3.96,3.43,5.12],[4.18,3.65,5.63],[4.01,3.53,5.48],[3.43,3.06,5.78]])[i]
  a0=unit(np.array([[.149,.06,1.],[.11,0.,1.],[.186,-.016,1.],[.24,.02,1.],[.31,-.021,1.]])[i])
  a1=unit(np.cross([0,1.,0],a0));orient=np.array([a1,np.cross(a0,a1),a0])
  local=(q-centre)@orient.T
  k=unit(local/radius)
  g=k*radius
  active=ramp(length(local),12.0,8.4)*ramp(local[:,2],2.24,-1.8)
  delta=(g-local)@orient*active[:,None]*.908
  if i==0:
   delta[:,1]-=.9*ramp(z,18.,1.)*ramp(length(q),18.,11.5)
   delta[:,0]-=.36*ramp(z,15.,1.)*ramp(length(q),15.,9.)
  p+=delta@basis
 weight=np.maximum.reduce([ramp(length(p-c),8.4,3.7) for c,_,_,_ in params])
 p=lap(p,a['q'],weight*.38,3)
 p[:,0]*=side
 a['v']=p
def repose(a,fac):
 v=a['v'];x,y,z=v.T
 # Gradual local deformation along the elbow, measured from paired forearm sections.
 axis=(abs(x)-240.)*.48-(z-651.)*.877
 w=ramp(abs(x),137,169)
 reach=curve(axis,[-210,-175,-136,-93,-62,-42,-20,0,21,39,58,74,92,116],
                    [0.,-1.34,-1.78,-.19,1.06,2.86,4.84,6.82,9.14,11.71,13.91,14.25,14.0,13.])
 drift=(2.06*ramp(axis,-178,-55)+.98*ramp(axis,-4,41))
 x-=np.sign(x)*w*drift*.877*fac
 z-=w*drift*.48*fac
 y-=reach*w*fac
def sculpt(m,fac=1.):
 keys=[]
 for name,a in m.items():
  if a['mat'] in ['coat','ivory','silver','hands'] or name.startswith('09 袖扣 '):
   keys.append(name);a['paintRest']=a['v'].copy()
   if a['mat']=='hands':contour(a)
   repose(a,fac)
   a['shadeNormal']=unit(lap(norm(a['v'],tris(a['q'])),a['q'],.46,4)).astype('f')
   if a['mat']=='silver':a['ringCenter']=a['v'].mean(0).tolist()
   v=a['v'];p=v[a['q']]
   u=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
   if ((u*u.sum(1)[:,None]).sum(2).min(1)<=0).any():print(name,'reflex')
 return keys
def masks(a):
 from scipy.sparse.csgraph import dijkstra
 v=a['paintRest'].copy();v[:,0]=abs(v[:,0])
 e=edges(a['q'])[0]
 tips=np.array([[240.43,-6.91,571.13],[281.62,-13.46,543.81],[302.22,4.31,546.21],[308.12,26.4,562.86],[305.72,38.1,580.67]])
 ids=cKDTree(v).query(tips)[1]
 graph=sparse.csr_matrix((length(v[e[:,0]]-v[e[:,1]]),e.T),shape=(len(v),len(v)))
 dist=dijkstra(graph,directed=False,indices=ids)
 a['digitGroups']={}
 for i,d in enumerate(dist):
  key=['拇指','食指','中指','无名指','小指'][i]
  a['digitGroups'][key]=np.flatnonzero((dist.argmin(0)==i)&(d<=[37.,48.,51.,44.,35.][i]))
def lower_leg(a):
 # Gently fit the shared front and side outline through the knee using section
 # centres and radii sampled on the two supplied scans. Fade to zero at both ends.
 v=a['v'];x,y,z=v.T
 levels=[166.,183.,212.,240.,266.,288.,318.,340.,366.,390.,428.,465.]
 def fit(vals):return curve(z,levels,vals)
 weight=.64*ramp(z,159,226)*ramp(z,518,456)
 lateral=fit([2.1,2.1,2.3,2.6,2.8,2.9,2.7,2.2,2.,1.1,1.4,1.1])
 x-=np.sign(x)*weight*lateral
 y0=fit([28.5,29.1,29.5,28.8,27.8,26.2,22.7,17.,7.4,2.5,1.4,3.1])
 depth=fit([.0,1.,2.1,2.7,3.5,4.5,6.6,6.6,5.2,3.8,3.,4.3])
 width=fit([.0,.069,.082,.06,.055,.029,-.01,-.018,0.,.056,.072,.073])
 y+=weight*(width*(y-y0)-depth)
def go():
 from ambient_gu import ao
 m=Model().load('sharpened')
 keys=sculpt(m)
 lower_leg(m['02 腰腿与短袜'])
 for k in keys:
  a=m[k]
  if a['mat']=='hands':masks(a)
 assert not test(m)
 ao(m)
 m.dump('final',False)
if __name__=='__main__':go()
