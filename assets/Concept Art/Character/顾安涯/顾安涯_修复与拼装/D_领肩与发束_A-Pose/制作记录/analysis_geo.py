from geo import *
def slice3(v,f,z,axis=2,segments=False):
 d=v[:,axis]-z
 k=(d[f]<0)
 r=np.count_nonzero(k,axis=1)%3!=0
 ix=f[r];m=k[r]
 a,b=np.where(m!=np.roll(m,-1,1))
 i=ix[a,b];j=ix[a,(b+1)%3]
 p=v[i]+(v[j]-v[i])*(d[i]/(d[i]-d[j]))[:,None]
 return p.reshape(-1,2,3) if segments else p[::2]
def borders(q):
 e,k=edges(q)
 e=e[k==1]
 import networkx as nx
 G=nx.Graph()
 G.add_edges_from(e)
 return sorted([list(x) for x in nx.connected_components(G)],key=len,reverse=True)
def getpart(code,id):
 v,f=raw(code);c=comp(f);return split(v,f[c[f[:,0]]==id])[:2]
def gridview(v,f,w,h,center,height,az=0,el=0,ee=None,tags=None):
 pix,id,z,b=show(v,f,w,h,az,el,center,height,extra=True)
 p=project(v,w,h,az,el,center,height)
 if ee is None:ee=edges(f)[0]
 k=p[ee].mean(1);x,y=k[:,:2].astype(int).T
 q=(x>=0)&(x<w)&(y>=0)&(y<h)
 q[q]=z[y[q],x[q]]<k[q,2]+height*2/h
 for i,j in ee[q]:cv2.line(pix,tuple(np.round(p[i,:2]).astype(int)),tuple(np.round(p[j,:2]).astype(int)),(75,71,63),1,cv2.LINE_AA)
 return pix
def profile():
 v,f=raw('b0');c=comp(f);a=np.load(TMP/'b0_0.npz');n=a['n'];ix=a['ix']
 pos=np.cumsum(n)-n;nx=np.arange(len(ix))+1;nx[pos+n-1]=pos
 e=np.unique(np.sort(np.c_[ix,ix[nx]],axis=1),axis=0)
 for id in [3,1,0,2]:
  ff=f[c[f[:,0]]==id];bd=borders(ff)
  print(id,'boundaries',len(bd))
  for l in bd[:14]:
   print(len(l),v[l].min(0).round(2),v[l].max(0).round(2))
 ee=lambda id:e[c[e[:,0]]==id]
 for id,w,h,center,sz,views in [(3,580,790,(-270,12,602),126,[0,175,90]),(1,470,1250,(0,10,387),704,[0,90]),(2,740,1120,(0,0,793),380,[0,65]),(0,750,550,(-86,-12,55),137,[50,95])]:
  save('w'+str(id),np.hstack([gridview(v,f[c[f[:,0]]==id],w,h,center,sz,az,0,ee(id)) for az in views]))
def register(code):
 import time
 v,f=raw(code+'0'); b,g=raw(code+'1')
 # Robust isotropic fit to surface samples, trimming out non-matching internal pieces.
 tree=cKDTree(b)
 q=v[np.random.default_rng(7).choice(len(v),14000,replace=False)]
 normal=norm(b,g)
 x=np.array([1.,0,0,0])
 for j in range(25):
  p=q*x[0]+x[1:]
  d,i=tree.query(p,workers=6)
  delta=p-b[i];n=np.nan_to_num(normal[i]);w=(1+(d/max(1.5,8-j*.5))**2)**-1
  A=np.c_[(q*n).sum(1),n]*w[:,None];Y=(delta*n).sum(1)*w
  update=np.linalg.lstsq(A,Y,rcond=None)[0];x-=update
  if np.linalg.norm(update)<1e-5:break
 print(code,x,np.quantile(d,[.25,.5,.75,.9,.95,.99]))
 high=(b-x[1:])/x[0]
 np.savez(TMP/(code+'_high.npz'),v=high.astype('f'),f=g)
 return dict(scale=1/x[0],offset=(-x[1:]/x[0]).tolist(),fit_sample_error=np.quantile(d,[.25,.5,.75,.9,.95,.99]).tolist())
if __name__=='__main__':
 profile()
 writej(D/'02_高模配准.json',{k:register(k) for k in 'bh'})
