from testgeo import *
from pack_gu import seam

def strips(v,q,second=False):
 e=np.stack([q,np.roll(q,-1,1)],2)
 e,rev=np.unique(np.sort(e,axis=2).reshape(-1,2),axis=0,return_inverse=True)
 rev=rev.reshape(-1,4)
 p=v[e].mean(1);x,y,z=p.T
 l=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
 u=(abs(x)-240)*.48-(z-651)*.877
 t=(abs(x)-240)*.877+(z-651)*.48
 arm=(abs(x)>83)&(u>-311)&(u<-10)&(abs(t+6)<33)&(abs(y-19)<44)
 torso=(abs(x)<102)&(z>=740)&(z<=904)&((y>32)|(abs(x)>28))
 flag=(arm&(l>(7.1 if second else 6.45)))|(torso&(l>8.8))
 return e,rev,flag

def pattern(mask):
 # Local 1:3 transitions terminate inside each old quad without T-junctions.
 edge=[bool(mask&(1<<i)) for i in range(4)]
 corners=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
 def transition(a,b,c,d):
  i=.51*a+.49*d;j=.51*b+.49*c
  x=(2*i+j)/3;y=(i+2*j)/3
  e=(2*a+b)/3;f=(a+2*b)/3
  return [[a,e,x,d],[e,f,y,x],[f,b,c,y],[x,y,c,d]]
 n=sum(edge)
 def grid(k,h):
  return [[(a/k,b/h),((a+1)/k,b/h),((a+1)/k,(b+1)/h),(a/k,(b+1)/h)] for a in range(k) for b in range(h)]
 if n==4: return np.array(grid(3,3))
 if not n:return np.array(grid(1,1))
 if n==2 and edge[0]==edge[2]:return np.array(grid(3,1) if edge[0] else grid(1,3))
 if n==1:return np.array(transition(*np.roll(corners,-edge.index(True),axis=0)))
 if n==2:
  r=next(i for i in range(4) if edge[i] and edge[(i+1)%4])
  a,b,c,d=np.roll(corners,-r,axis=0)
  s=(2*a+b)/3;t=(a+2*b)/3
  p=(2*b+c)/3;q=(b+2*c)/3
  i=s+(d-a)/3;j=t+(d-a)/3;k=t+2*(d-a)/3
  return np.array([[a,s,i,d],[s,t,j,i],[t,b,p,j],[j,p,q,k],[k,q,c,d],[d,i,j,k]])
 # Three refined sides. Put a narrower transition along the short central strip.
 a,b,c,d=np.roll(corners,-(edge.index(False)-3)%4,axis=0)
 s=(2*a+b)/3;t=(a+2*b)/3
 p=(2*b+c)/3;q=(b+2*c)/3
 i=(2*d+c)/3;j=(d+2*c)/3
 # a-b, b-c, c-d divided, d-a is intact.
 return np.array([[a,s,i,d],[s,t,j,i]]+transition(b,c,j,t))

def refine(a,selection):
 v,q=a['v'],a['q'];e,rev,split=selection
 idx=split[rev] @ (1<<np.arange(4));m=np.where(split)[0]
 mid=np.full((len(e),2),-1)
 mid[m]=np.arange(len(v),len(v)+len(m)*2).reshape(-1,2)
 n=len(v)+len(m)*2
 data={k:[a[k],((np.array([[2.,1.],[1.,2.]])/3) @ a[k][e[m]]).reshape(-1,a[k].shape[1])] for k in ['v','ao','paintRest','shadeNormal'] if k in a}
 faces=[];st=[]
 for val in np.unique(idx):
  f=np.where(idx==val)[0]
  h=pattern(val)
  xy,r=np.unique(np.round(h.reshape(-1,2),9),axis=0,return_inverse=True)
  xy=np.where(abs(xy*3-np.rint(xy*3))<1.e-6,np.rint(xy*3)/3,xy);r=r.reshape(-1,4)
  s,t=xy.T
  w=np.array([(1-s)*(1-t),s*(1-t),s*t,(1-s)*t]).T
  j=np.empty((len(f),len(xy)),int)
  for b,y in enumerate(w):
   ids=np.where(y>1.e-8)[0]
   if len(ids)==1:j[:,b]=q[f,ids[0]]
   elif len(ids)==2:
    k=ids[0] if ids[1]!=3 or ids[0]!=0 else 3
    t=rev[f,k]
    j[:,b]=mid[t,(q[f,y.argmax()]==e[t,1]).astype(int)]
    assert min(j[:,b])>=0
   else:
    j[:,b]=np.arange(n,n+len(f));n+=len(f)
    for k in data:data[k].append(np.einsum('k,ikj->ij',y,a[k][q[f]]))
  faces.append(j[:,r].reshape(-1,4))
  st.append((w@a['uv'][f])[:,r].reshape(-1,4,2))
 for k in data:a[k]=np.concatenate(data[k])
 a['uv']=np.concatenate(st)
 a['q']=np.concatenate(faces)
 a['seam']=seam(a['q'],a['uv'])
 a['uvs']={'UVMap':a['uv']}
def quadcheck(a,key='',verbose=True):
 v,q=a['v'],a['q']
 p=v[q];u=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
 bad=(u*u.sum(1)[:,None]).sum(2).min(1)<=0
 if verbose and bad.any():print(key,'非凸面',bad.sum(),p[bad].mean(1).round(2)[:8])
 return np.where(bad)[0]
def inspect_all(m):
 for k,a in m.items():quadcheck(a,k)
 for n in range(2):
  alt=Model({k:{'v':a['v'],'q':np.roll(a['q'],n,1)} for k,a in m.items()})
  hits=test(alt)
  print('Diagonal',n,len(hits))
def update(a):
 a['shadeNormal']=unit(lap(norm(a['v'],tris(a['q'])),a['q'],.46,4)).astype('f')
def adapt(m):
 a=m["05 西装与衬衫领"]
 for i in range(2):refine(a,strips(a['v'],a['q'],i))
 print('校服',len(a['q']))
 update(a)
 return a
if __name__=='__main__':
 m=Model().load('prior')
 a=adapt(m);inspect_all(m)
 m.dump('cut',False)

