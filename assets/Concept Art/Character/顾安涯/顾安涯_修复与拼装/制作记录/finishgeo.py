from testgeo import *
from scipy.optimize import least_squares
def repair(v,q):
 # the only remaining reflex quads are on two folded returns of the jacket.
 p=v[q];c=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
 bad=(unit(c)*unit(c.sum(1))[:,None]).sum(2).min(1)<.045
 ids=np.unique(q[bad])
 if not len(ids):return v
 near=q[np.isin(q,ids).any(1)]
 idx=np.unique(near);idx=np.r_[ids,np.setdiff1d(idx,ids)]
 original=v[idx];n=len(ids);look=np.zeros(len(v),'i');look[idx]=np.arange(len(idx))
 ff=look[near];f=original[ff];tangent=unit(np.cross(f[:,2]-f[:,0],f[:,3]-f[:,1]))
 leng=np.linalg.norm(np.roll(f,-1,1)-f,axis=2)
 def err(x):
  p=original.copy();p[:n]+=x.reshape(n,3);p=p[ff]
  a=np.roll(p,-1,1)-p;b=np.roll(p,1,1)-p
  norm=np.cross(a,b)
  u=unit(norm.sum(1)); dot=(unit(norm)*u[:,None]).sum(2)
  cosine=(unit(a)*unit(b)).sum(2)
  orient=(unit(norm.sum(1))*tangent).sum(1)
  return np.r_[x*.34, np.minimum(orient-.4,0)*.62, np.minimum(dot-.5,0).ravel(), np.maximum(abs(cosine)-.928,0).ravel()*.7, .11*(np.linalg.norm(a,axis=2)-leng).ravel()]
 opt=least_squares(err,np.zeros(n*3),method='lm',max_nfev=230)
 w=v.copy();w[ids]+=opt.x.reshape(n,3)
 print('local jacket edit',len(ids),np.linalg.norm(w-v,axis=1).max()*K*1000,'mm')
 return w
def rectify(m):
 for k,a in m.items():
  v,q=a['v'],a['q']
  if a['mat']=='coat':
   # Trim the folded cell from the *inner* neckline (irregular Tripo return).
   assert q[2392].tolist()==[1333,9336,17628,9331]
   v,q=clean(v,np.delete(q,[2391,2392,2393],axis=0))
   v=a['v']=repair(v,q);a['q']=q
   print('coat border lengths',list(map(len,boundary(q))))
  p=v[q];c=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
  dot=(unit(c)*unit(c.sum(1))[:,None]).sum(2).min(1)
  if dot.min()<0:print(k,(dot<0).sum(),dot.min(),np.where(dot<0)[0])
  if a['mat']=='face':
   tag=np.zeros(len(q),'i')
   for side,s,e in a['eyeids']:tag[s:e]=1
   a['slot']=tag
 return m
if __name__=='__main__':
 m=rectify(Model().load('core','cloth','foot','trim','express','hair'))
 m.dump('shape',False);test(m)
