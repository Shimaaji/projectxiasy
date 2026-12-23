from bangs import *
from scipy.ndimage import gaussian_filter,maximum_filter,binary_fill_holes
def hairline(m):
 a=m['20 内层与发旋'];v=unplace(a['v'],'h');q=a['q'];l=boundary(q)[0]
 mask=(abs(v[l,2]-863.)<.1)&(v[l,1]<-90.)
 edge=l[mask][2:-2];width=len(edge)
 p=v[edge];x=p[:,0]
 start=p[:,1]-depth_front(x,p[:,2])
 rows=[]
 for j in range(1,10):
  t=j/9.
  # Unequal triangular negative spaces between neighbouring fringe groups.
  end=784.8+2.6*np.sin(.087*x)+2.5*np.cos(.38*x)
  for centre,depth,band in [(-113,16,11),(-93,11,8),(-77,25,9),(-57,18,6),(-27,24,7),(29,17,6),(61,38,7),(80,12,8),(101,21,6),(117,29,7)]:
   end+=depth*np.maximum(0.,1.-abs(x-centre)/band)
  z=863.-t*(863.-end)
  x2=x*(1.+.028*t)
  y=depth_front(x2,z)+start*(1-t)+18.5*t
  rows.append(xyz(x2,y,z))
 u=np.r_[edge,np.arange(len(v),len(v)+9*width)]
 q=np.vstack([q,u[squaretopo(10,width,wrap=False,reverse=True)]])
 v=place(np.vstack([v,*rows]),'h')
 a.update(v=v,q=q,flowfield=np.zeros((len(v),2)),flowUV=np.zeros((len(q),4,2)),tan=np.tile([0,0,-1.],(len(v),1)))
 assert len(boundary(q))==1
def top(m):
 size=3080;span=194
 def proj(v):return project(v,size,size,0.,90.,(0,0,0),span)
 keys=[k for k,a in m.items() if a.get('kind') in ['inner','bang','fall','temple']]
 v,q,c=m.flatten(keys)
 ix,roof,b=zrender(proj(v),tris(q),size,size);del b,ix
 roof=maximum_filter(roof,size=1)
 for k,a in m.items():
  if a.get('kind')!='top':continue
  v,q=a['v'],a['q'];w=a['cols'];h=a['rows']
  pt=proj(v);X,Y=pt[:,:2].round().astype(int).T
  d=v[:,2]-roof[Y,X]
  adj=d[:h*w].reshape(h,w)
  # Work against the supporting swept surface, not the head ellipsoid.
  drop=gaussian_filter1d(np.min(adj,1),1.06,mode='nearest')+.43
  offsets=np.r_[np.repeat(drop,w),np.where(a['flowfield'][h*w:,1]>.5,drop[0],drop[-1])]
  u=pt.copy();u[:,2]*=-1
  x0,y0=(u[:,:2].min(0)-3).astype(int)
  u[:,:2]-=[x0,y0]
  W,H=(u[:,:2].max(0)+3).astype(int)
  ids,zb,bar=zrender(u,tris(q),W,H)
  mask=ids>=0
  gap=-zb[mask]-roof[y0:y0+H,x0:x0+W][mask]
  faces=tris(q)[ids[mask]];weights=bar[mask].astype(float)
  # Smooth constrained clearance per complete loop. No changes of thickness.
  rix=np.r_[np.repeat(np.arange(h),w),np.where(a['flowfield'][h*w:,1]>.5,0,h-1)].astype(int)
  limit=np.full(h,100.);np.minimum.at(limit,rix[faces],gap[:,None]-.041)
  drop=np.minimum(limit,gaussian_filter1d(limit,1.1,mode='nearest'))
  for j in range(3):
   drop=np.minimum(limit,gaussian_filter1d(drop,1.03,mode='nearest')+.053)
  offsets=drop[rix]
  v[:,2]-=offsets
  a['tan'][:h*w]=np.repeat(unit(np.gradient(v[:h*w].reshape(h,w,3).mean(1),axis=0)),w,0)
  p=v[q];c=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
  if (unit(c)*unit(c.sum(1))[:,None]).sum(2).min()<0:print('reflex',k)
def holecheck(m,pic):
 v,q,_=m.flatten();t=tris(q)
 out=[]
 for az in [0,25,43,66,90,123,150,180]:
  p=project(v,1040,490,az,1.,(0,0,1160),92.)
  ix,z,b=zrender(p,t,1040,490);mask=ix>=0
  missing=binary_fill_holes(mask)&(~mask)
  print(az,np.count_nonzero(missing),end=' / ')
  if az in [0,43,90,180]:
   rgb=np.zeros((*mask.shape,3),'u1');rgb[~mask]=247;rgb[missing]=[188,32,26]
   out.append(cv2.resize(rgb,(460,217),interpolation=cv2.INTER_AREA))
 print()
 save(pic,np.vstack([np.hstack(out[:2]),np.hstack(out[2:])]))
def cuffsides(m):
 from trim_gu import button
 coat=m['05 西装与衬衫领']
 for s,key in ((-1,'R'),(1,'L')):
  A=unit(np.array([.877*s,0,.48]));B=np.array([0.,1,0]);N=unit(np.array([.48*s,0,-.877]))
  for j,z in enumerate([-9.9,-22.7]):
   C=np.array([240*s,14,651])+N*z
   n0=unit(A-.044*B)
   name=f'09 袖扣 {j+1}.'+key
   new=Model()
   button(new,name,C+n0*23,4.95,n0,coat,'brass')
   # Rolled edges with a gently domed centre, shared by the front and rear views.
   part=new[name];v=part['v'];base=part['base']
   r=np.linalg.norm((v-base)-((v-base)@n0)[:,None]*n0,axis=1)
   h=np.minimum(np.arange(len(v))//28,13);h[-2:]=[0,13]
   v+=n0[None,:]*ramp(h,3,8)[:,None]*(.28+1.43*np.maximum(0.,1-(r[:,None]/4.95)**2))
   m[name]=part
 ring=m['04 暗银戒 · 左手小指']
 ring['ringCenter']=ring['v'].mean(0).tolist()
def build():
 m=Model().load('native')
 from crownstudy import temper
 from crestline_gu import impulse,side,temple
 hairline(m);temper(m,2.15);top(m)
 impulse(m,.72);side(m,1.23);temple(m,1.12,.48)
 for a in m.values():
  if not a.get('native'):continue
  w,h=a['cols'],a['rows']
  a['tan'][:h*w]=np.repeat(unit(np.gradient(a['v'][:h*w].reshape(h,w,3).mean(1),axis=0)),w,0)
 cuffsides(m)
 assert not test(m);m.dump('fitted',False)
 holecheck(m,'holes_after')
if __name__=='__main__':build()
