"""Independent measurements made from the supplied head scans and plates."""
from flow_core import *
from scipy.ndimage import label, binary_opening
from scipy.signal import find_peaks
from scipy.interpolate import UnivariateSpline
@njit(cache=True)
def cut(v,f,groups,step=2.5):
 out=np.zeros((48,402,7),np.float64)
 for i in range(len(f)):
  labelid=groups[i]+6
  if labelid<0 or labelid>=46:continue
  a,b,c=f[i]
  za=v[a,2];zb=v[b,2];zc=v[c,2]
  lo=max(0,int(np.ceil(min(za,zb,zc)/step)))
  hi=min(401,int(np.ceil(max(za,zb,zc)/step)))
  for h in range(lo,hi):
   z=h*step;num=0
   x0=0.;y0=0.;x1=0.;y1=0.
   for j in range(3):
    a=f[i,j];b=f[i,(j+1)%3]
    if (v[a,2]<z)!=(v[b,2]<z):
     u=(z-v[a,2])/(v[b,2]-v[a,2])
     x0=x1;y0=y1
     x1=v[a,0]+u*(v[b,0]-v[a,0])
     y1=v[a,1]+u*(v[b,1]-v[a,1])
     num+=1
   if num==2:
    x=.5*(x0+x1);y=.5*(y0+y1)
    w=sqrt((x1-x0)**2+(y1-y0)**2)
    out[labelid,h,0]+=w
    out[labelid,h,1]+=w*x
    out[labelid,h,2]+=w*y
    out[labelid,h,3]+=w*x*x
    out[labelid,h,4]+=w*x*y
    out[labelid,h,5]+=w*y*y
    out[labelid,h,6]+=1.
 return out
def measure3():
 hi=np.load(TMP/'h_high.npz')
 hv=hi['v'].astype('d');hf=hi['f']
 ids=np.load(TMP/'高模面序分束.npz')['id']
 names={p['index']:p['name'] for p in readj(PN/'10_高模顺发分区.json')['parts'] if p['index']!=40}
 v,f=raw('h0');l=comp(f);f=f[l[f[:,0]]==0]
 # Sample five positions on each quad-derived triangle. The labels are only for correspondence.
 # Coordinates for the new sections come from the actual low-poly surface.
 C=hv[hf].mean(1)
 tree=cKDTree(C)
 near=tree.query(v[f].mean(1),workers=6)[1]
 g=ids[near]
 # Use samples across each triangle to resist noise at band boundaries.
 U=v[f]
 V=np.concatenate([.74*U+.26*U.mean(1,keepdims=True),U.mean(1,keepdims=True)],axis=1)
 w=ids[tree.query(V,workers=6)[1]]
 w=np.c_[w,g]
 import scipy.stats
 g=scipy.stats.mode(w,axis=1,keepdims=False).mode.astype('i')
 print('transfer',len(g),np.unique(g,return_counts=True),flush=True)
 np.savez(TMP/'classified.npz',tag=g,tri=f)
 hi=cut(hv,hf,ids)
 lo=cut(v,f,g)
 station=np.arange(hi.shape[1])*2.5
 result={};info={}
 for labelid,name in names.items():
  key=str(labelid);entry={}
  for label,cuts in [('H',hi),('Q',lo)]:
   row=cuts[labelid+6];ok=(row[:,0]>1.2)&(row[:,6]>=3)
   z=station[ok];width=row[ok,0]
   x,y,xx,xy,yy=(row[ok,1:6]/width[:,None]).T
   spread=np.sqrt(np.maximum(0.,xx-x*x+yy-y*y))
   q=np.c_[x,y,z,width,spread]
   result[label+key]=q
   entry[label]=len(q)
  qa=result['H'+key];qb=result['Q'+key]
  both,i,j=np.intersect1d(qa[:,2],qb[:,2],return_indices=True)
  d=length(qa[i,:2]-qb[j,:2])*.49*K*1000.
  entry.update(name=name,common=len(d),q50_mm=round(float(np.quantile(d,.5)),3),q90_mm=round(float(np.quantile(d,.90)),3))
  info[key]=entry
 writej(D/'01_截面测量.json',dict(notes='H high model and Q original quad surface. Registered to the input quad, one station per 2.5 head units, triangle intersection segments weighted by length. The two scans share group correspondence, not section coordinates. Auxiliary fine locks use a parent assignment.',byRegion=info))
 np.savez_compressed(D/'截面轨迹.npz',**result)
def readim(k,n='正面'):
 return np.array(Image.open(ref(k,n)).convert('RGB')).astype(float)
def threshold(img,limit=53.):
 bg=np.median(img[:6],(0,1))
 l,n=label(length(img-bg)>limit)
 return l==np.argmax(np.bincount(l.ravel())[1:])+1
def edges2(a,c=0.,scale=1.):
 t=np.arange(len(a))+.5;ok=a.sum(1)>0
 x0=a.argmax(1);x1=a.shape[1]-a[:,::-1].argmax(1)
 edge=np.array([x0,x1]).T
 return np.c_[t[ok],(edge[ok]-c)*scale]
def strip(mask,y,x0,x1):
 # Contiguous runs in a nominal hair corridor, endpoints as subpixel midpoints.
 u=mask[y,int(x0):int(x1)]
 return np.flatnonzero(np.diff(np.r_[0,u,0])).reshape(-1,2)+x0
def guide_data(tag='E',side=0):
 m=load(tag,uv=False) if len(tag)==1 else Model().load(tag)
 hair=[k for k,a in m.items() if a['mat']=='hair']
 v,q,ids=m.flatten(hair)
 x,d,y=proj(v).T
 p=xyz(x if side==0 else d if side==90 else -x,y,-d if side==0 else x if side==90 else d)
 p[:,:2]=(p[:,:2]+[350.,0])*2-.5
 f=tris(q);ix,dep,wt=zrender(np.ascontiguousarray(p),f,1400,1800)
 screen=np.where(ix<0,-1,ids[f[np.maximum(ix,0),0]])
 valid=np.any(screen>=0,1)
 edge=edges2(screen>=0,700.,.5);edge[:,0]*=.5
 return edge,screen,hair
def reg():
 dt={}
 for k,view,idn in [(1,'正面','F'),(1,'侧面','S'),(1,'背面','B'),(2,'正面','f'),(2,'侧面','s'),(2,'背面','b')]:
  img=readim(k,view);h,w=img.shape[:2]
  raw2=edges2(threshold(img,56),w/2)
  t=raw2[:,0]
  if k==2:
   left=raw2[:,1].min();right=raw2[:,2].max()
   scale=652./(t[-1]-t[0])
   Y=41+(t-t[0])*scale
   # Leave the head intact, only extend the hair under the nape to the full character plate.
   Y+=147.*R(Y,222.,694.)
   if idn=='s':c=8.
   else:c=0.
   out=np.c_[Y,raw2[:,1:]*scale+c]
  else:
   if view=='正面':out=raw2
   else:
    sc=1.338*1188./(615. if idn=='S' else 612.)
    c=(6. if idn=='S' else 1.5)
    out=np.c_[(t-(14. if idn=='S' else 15.))*sc+41.,(raw2[:,1:]+c)*sc]
  dt[idn]=out
 return dt
def sectiontable(tags=['E']):
 dt=reg()
 for tag in tags:
  dt[tag]=guide_data(tag)[0]
  dt[tag+'s']=guide_data(tag,90)[0]
 y=np.array([50,70,110,135,162,185,210,238,266,286,310,342,371,396,421,453,495,535,578,614,650,683,715,743,770,795,810,825,838])
 print('y | front ref1 /2 | back ref1 /2 | Q E | side ref1 /2 | E d- d+')
 keys=['F','f','B','b']+tags+['S','s']+[k+'s' for k in tags]
 print(keys)
 a=[]
 for k in keys:
  r=dt[k];a.append(np.c_[np.interp(y,r[:,0],r[:,1]),np.interp(y,r[:,0],r[:,2])])
 print(np.rint(np.column_stack([y]+a)).astype(int))
if __name__=='__main__':
 if '3d' in sys.argv:measure3()
 if 'grid' in sys.argv:sectiontable()
