from testgeo import *
def native(old,b):
 v,q=b['v'],b['q'];w=int(np.nonzero(q[:,1]==0)[0][0])+1;assert w in (6,8,12)
 h=1
 while (h+1)*w<=len(q) and np.all(q[h*w:(h+1)*w,0]==q[(h-1)*w:h*w,3]):h+=1
 f=q[:h*w];rings=np.vstack([f[:,0].reshape(h,w),f[-w:,3]])
 assert np.array_equal(np.roll(f[:,0].reshape(h,w),-1,1).ravel(),f[:,1])
 assert len(np.unique(rings))==rings.size
 order=np.r_[rings.ravel(),np.setdiff1d(np.arange(len(v)),rings.ravel())]
 ix=np.argsort(order);v=v[order];q=ix[q]
 h+=1;g=v[:h*w].reshape(h,w,3);c=g.mean(1)
 ar=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
 tt=unit(np.gradient(c,axis=0));t=np.empty_like(v);t[:h*w]=np.repeat(tt,w,0)
 field=np.zeros((len(v),2));field[:h*w]=np.c_[np.tile(np.arange(w)/w,h),np.repeat(1-ar/ar[-1],w)]
 for i in range(h*w,len(v)):
  root=np.linalg.norm(v[i]-c[0])<np.linalg.norm(v[i]-c[-1]);t[i]=tt[0 if root else -1]
  field[i]=[.25,1.0 if root else 0.]
 keep={k:old[k] for k in ('mat','kind','side','zone','stripe') if k in old}
 return dict(**keep,v=v,q=q,tan=t,rows=h,cols=w,length=ar[-1],flowfield=field,flowUV=field[q],native=True)
def build():
 m=Model().load('tails');b=Model().load('hm_baked')
 assert set(b)==set(k for k,a in m.items() if a['mat']=='hair' and a['kind']!='inner')
 for k,a in b.items():m[k]=native(m[k],a)
 m.dump('native',False);assert not test(m)
 print('Native',len(m),len(m.flatten()[1]))
 return m
if __name__=='__main__':build()
