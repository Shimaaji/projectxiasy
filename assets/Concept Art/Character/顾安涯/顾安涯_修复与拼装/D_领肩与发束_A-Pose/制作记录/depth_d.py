from finish_c import *
from testgeo import test
def rings(a):
 h,w=a['rows'],a['cols']
 return a['v'][:h*w].reshape(h,w,3)
def nearest(v,V,T):
 d2,ix,loc=igl.point_mesh_squared_distance(np.ascontiguousarray(v).astype('d'),np.ascontiguousarray(V).astype('d'),np.ascontiguousarray(T).astype('int64'))
 return np.sqrt(d2),loc
def report(m,filter='L',detail=False):
 body=m.flatten([k for k,a in m.items() if a['mat'] in ['coat','brass','crest','pocket','porcelain']])
 V,T=body[0],tris(body[1])
 keys=[k for k in m if k.startswith(('23 ','26 ','24 ')) and (k.endswith('.'+filter) or filter=='*')]
 for k in keys:
  a=m[k];r=rings(a);h,w=r.shape[:2]
  c=proj(r.mean(axis=1));wide=proj(r.reshape(-1,3)).reshape(h,w,3).ptp(axis=1) if False else np.ptp(proj(r.reshape(-1,3)).reshape(h,w,3),axis=1)
  d,near=nearest(r.reshape(-1,3),V,T)
  d=d.reshape(h,w);j=d.argmin(axis=1);d=d.min(axis=1);vec=proj(near.reshape(h,w,3)[np.arange(h),j])-c
  print(k,h,w,'closest mm',round(d.min()*K*1000,2),'dims at end',c[-1].round(2))
  if not detail: continue
  ix=np.unique(np.r_[np.arange(h)[c[:,2]>225][::5 if k[0:2]=='23' else 8],h-1])
  print('x, depth, y,　 width,thick,　distance mm, delta to nearest cloth xyz')
  print(np.round(np.c_[c,wide[:,:2],d*K*1000,vec][ix],1))
if __name__=='__main__':
 m=Model().load(sys.argv[1] if len(sys.argv)>1 else 'fineline')
 report(m,'L',True);report(m,'R',False)
