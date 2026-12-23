"""Chart construction for the new footwear, plus the two new continuations of the calf."""
from trim_g import *
from uv_model import overlap,corners,segs
import rectpack as rp
def pack_rect(d,dim,pad,rot):
 def size(k):return np.ceil(np.maximum(d*k,8.)).astype(int)+2*pad
 def run(k,method):
  boxes=size(k)
  if boxes.max()>dim or np.prod(boxes,1).sum()>dim*dim:return None
  alg=rp.newPacker(rotation=rot,pack_algo=rp.MaxRectsBssf,sort_algo=method)
  alg.add_bin(dim,dim)
  for j,(w,h) in enumerate(boxes):alg.add_rect(int(w),int(h),rid=j)
  alg.pack();res=alg.rect_list()
  if len(res)==len(d):return sorted(res,key=lambda r:r[-1])
 ml=0;best=None
 for method in [rp.SORT_LSIDE,rp.SORT_AREA,rp.SORT_PERI]:
  lo=ml;hi=min(dim/d.max(),dim/np.sqrt(np.prod(d,1).sum()))
  for _ in range(13):
   mid=(lo+hi)*.5;res=run(mid,method)
   if res is None:hi=mid
   else:lo=mid;best=res;ml=mid
 return best,size(ml)
def recap(m):
 a=m[NEWLEG];N=a['q0'];sizes={}
 # Leave the entire exposed calibration and wrist textures fixed. New charts are placed in free spaces.
 for s,d in a['seams'].items():
  start,end,_,_,_=d
  n=end-start
  assert (n-32)%64==0
  sizes[s]=n
 return sizes
def orient(u):
 if area2(u).sum()<0:u=u*np.array([1.,-1.])
 r=cv2.minAreaRect(u.reshape(-1,2).astype('f'))
 if np.prod(r[1])<np.ptp(u,(0,1)).prod()*.981:
  th=radians(r[2]-90*(r[2]>45))
  u=u@np.array([[cos(th),-sin(th)],[sin(th),cos(th)]])
 return u-u.min((0,1))
def baduv(uv):
 bad=corners(uv).min(1)<=1.e-9
 x,y=overlap(uv[~bad])
 return int(bad.sum()),len(x)
def mapx(m,verbose=False):
 alluv=[]
 for k,a in m.items():
  q=a['q'];v=a['v'];mat=a['mat'];h,w=a.get('grid',(0,0))
  a['uv']=np.full((len(q),4,2),np.nan)
  def keep(index,uv,gain=1.):
   u=orient(uv)
   bad=baduv(u)
   ratio=area2(u)/area3(v[q[index]])
   if bad!=(0,0) or verbose and not k.endswith('.R'):
    print(k,len(index),index[0],np.round(np.ptp(u,(0,1)),1),bad,np.round(np.quantile(ratio,[.01,.99]),2))
   alluv.append((k,index,u*gain))
  def solve(index,gain=1.,rel=1.):
   assert len(index)
   keep(index,flat(v,q[index],rel),gain)
  def bands(start,stop,n,segments=1,gain=1.):
   # Lay a column of rolled edges or a welt in a strip at its real arc length.
   assert (stop-start)%n==0
   rings=(stop-start)//n
   z=np.arange(start,stop).reshape(rings,n)
   for arr in np.array_split(z,segments,axis=1):
    index=arr.ravel()
    per=v[q[index]].reshape(*arr.shape,4,3)
    uq=np.mean(.5*(length(per[:,:,0]-per[:,:,1])+length(per[:,:,2]-per[:,:,3])),axis=0)
    vq=np.mean(.5*(length(per[:,:,1]-per[:,:,2])+length(per[:,:,3]-per[:,:,0])),axis=1)
    u=np.r_[0.,uq.cumsum()];d=np.r_[0.,vq.cumsum()]
    uc,dc=np.meshgrid(u,d)
    # Use face indices to distinguish outward and inward traversal of the strip.
    U=np.stack([uc,dc],-1).reshape(-1,2)[squaretopo(len(d),len(u),False)]
    qq=q[index].reshape(*arr.shape,4)
    if qq[0,0,1]!=qq[0,1,0] and qq[0,0,0]==qq[0,1,1]:U=U[:,:,[0,1]]*[-1.,1.]
    if rings>1 and qq[0,0,0] in qq[1,0]:U[:,:,1]=U[:,:,1]*-1.
    keep(index,U,gain)
  def cape(start,n,gain=1.):
   seg=np.arange(start,start+n)
   solve(seg,gain,0.)
  if mat=='legs':
   for s,d in a['seams'].items():
    start,end,_,_,_=d
    z=np.arange(start,end-32).reshape(-1,64)
    # shift to split dorsum and heel
    p=v[q[z]].mean(2);p=locate(p,int(s),True)
    pivot=np.argmax(p[7,:,0]);z=np.roll(z,-pivot,axis=1)
    for ids in [z[:,:32],z[:,32:]]:solve(ids.ravel(),.5)
    cape(end-32,32)
  if mat=='sock':
   n=a['half']
   z=np.arange((h-1)*w).reshape(-1,w)
   for j,seg in enumerate([z[:n-1],z[n:]]):
    for side in [seg[:,:w//2],seg[:,w//2:]]:
     solve(side.ravel(),1. if j==0 else .432)
   bands((n-1)*w,n*w,w,1,.62)
   cape((h-1)*w,w//2)
   cape((h-1)*w+w//2,w//2,.75)
  if mat=='rib':bands(0,h*w,w)
  if mat=='leather':
   n=a['outer'];z=np.arange(h*w).reshape(h,w)
   for A,B,gain in [(0,n-1,1.),(a['inside'],h-1,.55)]:
    for side in [np.arange(-31,32)%w,np.arange(32,w-31)]:
     solve(z[A:B,side].ravel(),gain)
   bands((n-1)*w,a['inside']*w,w,2)
   bands((h-1)*w,h*w,w,2,.71)
  if mat in ['rubber','lowheel']:
   bands(0,a['startBottom'],w,2 if mat=='rubber' else 1,.96)
   for ix,iy,gain in [(a['startBottom'],a['startTop'],.74),(a['startTop'],len(q),.58)]:
    indices=np.arange(ix,iy);keep(indices,v[q[indices],:2],gain)
  if mat=='moc':
   bands(0,(h-1)*w,w)
   cape((h-1)*w,w//2)
   cape((h-1)*w+w//2,w//2)
  if mat=='saddle':
   f=a['face0'];a0=2*f
   solve(np.arange(f),1.17)
   solve(np.arange(f,a0),.77)
   for n in a['ringlen']:
    bands(a0,a0+5*n,n,1)
    a0+=5*n
  if mat=='stay':
   f=(h-1)*(w-1)
   solve(np.arange(f),1.22);solve(np.arange(f,2*f),.76)
   bands(2*f,len(q),len(q)-2*f)
 return alluv
def make():
 m=Model()
 for s in (1,-1):
  m.update(lastset(s));emit_cuff(m,s);trim(m,s)
 footjoin(m,read_m())
 return m
def fixed_skin(m,data,base):
 a=m[NEWLEG];src=base[SHIN];q=a['q'];v=a['v']
 a['uv'][:a['q0']]=src['uv'][a['keep']]
 existing=np.vstack([a['uv'][:a['q0']]]+[b['uv'] for k,b in base.items() if b['mat']=='hands'])
 dim=4096;block=4;n=dim//block;pad=5
 occupied=np.zeros((n,n),'u1')
 for p in np.rint(existing*n).astype('i'):cv2.fillConvexPoly(occupied,p,1)
 occupied=cv2.dilate(occupied,np.ones((7,7),'u1'))
 ref=[(i,u) for k,i,u in data if k==NEWLEG]
 def allocate(sc):
  occ=occupied.copy()
  result=[]
  for ids,uv in sorted(ref,key=lambda pair:-np.ptp(pair[1],(0,1)).max()):
   dims=np.ptp(uv,(0,1));wh=np.ceil(np.maximum(13,dims*sc)/block).astype(int)
   choices=[]
   for rot,(w,h) in enumerate([wh,wh[::-1]]):
    ineg=cv2.integral(occ)
    xw=w+2*pad;yh=h+2*pad
    cnt=ineg[yh:,xw:]-ineg[yh:,:-xw]-ineg[:-yh,xw:]+ineg[:-yh,:-xw]
    y,x=np.nonzero(cnt==0)
    if len(x):
     cost=y+x*.03;ix=cost.argmin();choices.append((cost[ix],x[ix],y[ix],rot,w,h))
   if not choices:return None
   _,x,y,rot,w,h=min(choices)
   occ[y:y+h+2*pad,x:x+w+2*pad]=1
   p=uv/dims
   if rot:p=p[:,:,::-1]*[1.,-1.]+[0.,1.]
   result.append((ids,(p*[w,h]+[x+pad,y+pad])/n))
  return result
 scale=5.2
 while scale>=1.2:
  res=allocate(scale)
  if res:break
  scale-=.16
 assert res
 for ids,f in res:a['uv'][ids]=f
 print('Foot continuation texels per mm',round(scale*.5,2))
def packmaps(m,data,base):
 out={}
 for letter,dim in [('G',4096),('P',4096)]:
  charts=[item for item in data if item[0]!=NEWLEG and (item[0].startswith('14 ')==(letter=='P'))]
  dims=np.array([uv.max((0,1)) for k,i,uv in charts])
  pad=12;placed,sizes=pack_rect(dims,dim,pad,True)
  for (k,i,uv),(_,x,y,w,h,j),d,(mw,mh) in zip(charts,placed,dims,sizes):
   assert charts[j][0]==k
   pt=uv/d
   if mw!=w:pt=pt[:,:,::-1]*[1.,-1.]+[0.,1.]
   p=(pt*([w-2*pad,h-2*pad])+[x+pad,y+pad])/dim
   m[k]['uv'][i]=p
   m[k].setdefault('charts',[]).append(i)
   m[k]['atlas']=letter
  out[letter]=len(charts)
 fixed_skin(m,data,base)
 m[NEWLEG]['atlas']='F'
 for letter in ['F','G','P']:
  charts=[a['uv'] for a in m.values() if a['atlas']==letter]
  if letter=='F':charts.extend([a['uv'] for k,a in base.items() if a['mat']=='hands'])
  p=np.vstack(charts).astype('f').astype(float)
  assert np.all(np.isfinite(p)) and p.min()>0 and p.max()<1
  bad=baduv(p*4096)
  print(letter,out.get(letter),round(area2(p).sum(),4),bad)
  assert bad==(0,0)
def assemble():
 m=make()
 data=mapx(m)
 packmaps(m,data,read_m())
 m.dump('footuv',False)
if __name__=='__main__':assemble()
