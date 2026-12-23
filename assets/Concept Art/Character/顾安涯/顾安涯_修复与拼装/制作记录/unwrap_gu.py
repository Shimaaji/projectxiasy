from uv_model import *
@njit(cache=True)
def intersecting(p,ii,jj,eps=1.e-11):
 # SAT for strictly convex CCW charts. Boundary contacts have zero area.
 res=np.empty(len(ii),np.bool_)
 for h in range(len(ii)):
  i,j=ii[h],jj[h]
  if i>=j:res[h]=False;continue
  collide=True
  for flip in range(2):
   for t in range(4):
    x0=p[i,t,0];y0=p[i,t,1];dx=p[i,(t+1)%4,0]-x0;dy=p[i,(t+1)%4,1]-y0
    for s in range(4):
     if dx*(p[j,s,1]-y0)-dy*(p[j,s,0]-x0)>eps:break
    else:collide=False;break
   if not collide:break
   i,j=j,i
  res[h]=collide
 return res
def strict(p,eps=1.e-10):
 polys=shp.polygons(p);ii,jj=shp.STRtree(polys).query(polys)
 hit=intersecting(p,ii,jj,eps)
 return ii[hit],jj[hit]
def errors(uv):
 bad=(corners(uv).min(1)<=np.maximum(.0008*length(np.roll(uv,1,1)-uv).max(1),1.e-9))
 ok=np.flatnonzero(~bad);i,j=strict(uv[ok])
 bad[ok[i]]=True;bad[ok[j]]=True
 return bad
def orient(uv):
 if area2(uv).sum()<0:uv[:,:,0]*=-1
 return uv
def island(v,q,ids,rate=1.,depth=0):
 if len(ids)==1:
  p=v[q[ids[0]]];x=unit(p[2]-p[0]);y=unit(np.cross(np.cross(x,p[3]-p[1]),x))
  uv=(p@np.stack([x,y]).T)[None,:,:]
  if (corners(uv)<1.e-10).any():
   u=length(p[1]-p[0]);h=length(p[3]-p[0]);uv=np.array([[[0,0],[u,0],[u,h],[0,h]]])
  return [(ids,uv)]
 g=q[ids]
 try:uv=flat(v,g,rate if depth==0 else .74)
 except (ValueError,RuntimeError):uv=None
 if uv is not None:
  bad=errors(uv)
  if not bad.any():
   frac=area2(uv)/area3(v[g])
   if len(ids)>120 and np.percentile(frac,5)<.28 and depth<2:
    bad=frac<.45
   else:return [(ids,uv)]
  if (depth==0 or len(g)>20) and bad.any():
   alt=flat(v,g,0.)
   inc=errors(alt)
   if np.sum(inc)<bad.sum() and np.percentile(area2(alt)/area3(v[g]),5)>.34:
    uv=alt;bad=inc
    if not bad.any():return [(ids,uv)]
 if depth>=8:
  return [island(v,q,ids[j:j+1])[0] for j in range(len(ids))]
 if uv is None or bad.sum()>.35*len(g):
  p=v[g].mean(1);axis=np.linalg.eigh(np.cov(p.T))[1][:,-1]
  t=p@axis;lab=np.zeros(len(t),int);lab[np.argsort(t)[len(t)//2:]]=1
 else:
  l,r=topo(g);left=l//4;right=r//4
  for _ in range(1 if len(g)<40 else 2):
   extended=bad.copy();extended[left[bad[right]]]=True;extended[right[bad[left]]]=True
   bad=extended if extended.sum()<len(g)*.52 else bad
  lab=bad.astype('i')
 result=[]
 for idx in segs(g,lab):
  if lab[idx[0]]==0 and uv is not None and len(idx)<len(ids) and not bad[idx].any():
   result.append((ids[idx],uv[idx]))
  else:result+=island(v,q,ids[idx],rate,depth+1)
 return result
def generic(a):
 v,q=a['v'],a['q'];tag=parts(a);charts=[]
 for group in segs(q,tag):
  rate=1.
  if a['mat']=='face' and tag[group[0]] in [2,3]:rate=.55
  if a['mat']=='hands':rate=.45
  out=island(v,q,group,rate=rate)
  if a['mat']=='face':
   for i,uv in out:uv*={0:1.75,8:1.65,7:.75,1:.8,9:.8}.get(int(tag[group[0]]),1.)
  charts.extend(out)
 return charts
def unwrap_grid(v,q,h,w,loop=False,wrap=True):
 P=v[:h*w].reshape(h,w,3)
 if loop:P=np.vstack([P,P[:1]])
 if wrap:P=np.concatenate([P,P[:,:1]],1)
 lengths=np.maximum(np.mean(length(np.diff(P,axis=0)),1),.0001)
 widths=np.maximum(np.mean(length(np.diff(P,axis=1)),0),.0001)
 ix=q%w;iy=q//w
 if wrap:ix[(ix==0)&((ix.max(1)-ix.min(1))>1)[:,None]]=w
 if loop:iy[(iy==0)&((iy.max(1)-iy.min(1))>1)[:,None]]=h
 return orient(np.stack([np.r_[0,widths.cumsum()][ix],np.r_[0,lengths.cumsum()][iy]],-1))
def scalp(a):
 # A true pair of azimuthal charts and one ordered border band for the thin
 # cap. The cap is derived from a closed scalp loop, independent of xatlas.
 v,q=a['v'],a['q']
 n=len(v)//2;f=int(np.sum(q.max(1)<n))
 vn=unplace(v,'h')-[0.,-12.,808.]
 R=unit(vn)
 polar=np.arccos(np.clip(R[:,2],-1.,1.))
 st=unit(R[:,:2])*polar[:,None]*78.
 charts=[]
 for j in range(2):
  ix=np.arange(j*f,(j+1)*f)
  uv=orient(st[q[ix]])
  if corners(uv).min()<=0:
   uv=orient(flat(v,q[ix],.1))
  assert corners(uv).min()>0
  charts.append((ix,uv))
 E=q[2*f:,:2];nxt={int(i):j for j,(i,k) in enumerate(E)}
 order=[int(np.argmax(v[E[:,0],1]))]
 while len(order)<len(E):order.append(nxt[int(E[order[-1],1])])
 i0=np.array(order)+2*f
 w=length(v[q[i0,1]]-v[q[i0,0]])
 s=np.r_[0.,np.cumsum(w)]*.52
 uv=np.stack([np.c_[s[:-1],w*0.],np.c_[s[1:],w*0.],np.c_[s[1:],w*0.+1.8],np.c_[s[:-1],w*0.+1.8]],1)
 charts.append((i0,orient(uv)))
 return charts

def locks(a):
 v,q=a['v'],a['q'];w=a['cols'];h=a['rows']
 rings=v[:h*w].reshape(h,w,3)
 nf=(h-1)*w;r=q[:nf];l0=unwrap_grid(v,r,h,w)
 width=np.sum(length(np.roll(rings,-1,1)-rings),1)
 actual=(.27+.73*width/width.mean())
 actual=np.maximum(actual,.085)
 u=l0[:,:,0];u=(u-.5*(u.max()+u.min()))*actual[r//w]
 v0=l0[:,:,1]
 uv=orient(np.stack([u,v0.max()-v0],-1))
 out=[(np.arange(len(r)),uv)]
 # Secondary UV points up the hair shaft regardless of packing orientation.
 ids=r%w;ids[(ids==0)&(ids.max(1)>1)[:,None]]=w
 a['flowUV'][:nf]=np.stack([ids/w,a['flowfield'][r][:,:,1]],-1)
 for k in range(2):
  i=nf+np.flatnonzero((a['flowfield'][q[nf:],1].mean(1)<.5)==bool(k))
  x=q[i]
  angle=np.arange(len(v))%w*(2*pi/w)
  pos=np.stack([np.cos(angle),np.sin(angle)],-1);pos[h*w:]=0
  edges0=edges(x)[0]
  for _ in range(30):
   for u in np.unique(x[x>=h*w]):
    pair=edges0[(edges0==u).any(1)];pos[u]=pos[pair[pair!=u]].mean(0)
  circ=orient(pos[x])
  assert corners(circ).min()>0
  cap=circ*max(.9,np.sqrt(area3(v[x]).sum()/pi))
  out.append((i,cap))
  a['flowUV'][i]=circ*[.24,.004]+[.25,(.995 if k==0 else .005)]
 return out
def skirt(a):
 v,q=a['v'],a['q'];w=a['per']*a['count'];h=23
 row=np.arange(len(v))//w;col=np.arange(len(v))%w
 outer=q[22*w];first=outer[0];second=outer[1]
 # The new rows are appended in the oriented order of the original hem.
 for fac in q[22*w:]:
  old=fac[(fac//w)==(fac//w).min()];new=fac[(fac//w)==(fac//w).max()]
  col[new]=col[old[::-1]]
 for i in range(h,h+3):
  assert np.unique(col[i*w:(i+1)*w]).size==w
 row[row>=h]=-1-(row[row>=h]-h)
 p=np.empty((26,w,3));p[row+3,col]=v
 faces=(row[q]+3)*w+col[q]
 uv=unwrap_grid(p.reshape(-1,3),faces,26,w)
 # Two panels, cut on the inside edge of two opposing pleats.
 return [(idx,uv[idx]) for idx in [np.flatnonzero((np.arange(len(q))%w)<w//2),np.flatnonzero((np.arange(len(q))%w)>=w//2)]] if np.all(col[h*w:]==np.tile(np.arange(w),3)) else [(idx,uv[idx]) for idx in [np.flatnonzero(uv[:,:,0].mean(1)<0.5*(uv[:,:,0].min()+uv[:,:,0].max())),np.flatnonzero(uv[:,:,0].mean(1)>=0.5*(uv[:,:,0].min()+uv[:,:,0].max()))]]
def structured(a):
 v,q,t=a['v'],a['q'],a['mat'];idx=np.arange(len(q))
 if t=='skirt':return skirt(a)
 if t=='ivory':return [(idx,unwrap_grid(v,q,19,48,True))]
 if t=='silver':return [(idx,unwrap_grid(v,q,17,44,True)*3.2)]
 if t=='strap':return [(idx,unwrap_grid(v,q,17,43,False,False))]
 if t in ['pocket','crest','iris']:
  uv=a['art'][q]*dict(pocket=[32.,46.],crest=[54.,73.],iris=[50.,54.])[t]
  return [(idx,orient(uv))]
 if t in ['heel','brass','porcelain']:
  w=48 if t=='heel' else 28
  out=[(idx[:-w],unwrap_grid(v,q[:-w],14,w))]
  for sel in [idx[-w:-w//2],idx[-w//2:]]:
   ang=q[sel]%w*2*pi/w
   circ=np.stack([np.cos(ang),np.sin(ang)],-1)
   circ[q[sel]>=14*w]=0
   out.append((sel,orient(circ)*np.sqrt(area3(v[q[sel]]).sum()/pi)))
  if t!='heel':
   for i,uv in out:uv*=2.4
  return out
 if t=='loafer':
  out=[]
  for b,e in [(0,13),(13,21),(21,42)]:
   i=idx[b*96:e*96];uv=unwrap_grid(v[b*96:(e+1)*96],q[i]-b*96,e-b+1,96)
   if b==21:
    lo=(q[i]%96).min(1);hi=(q[i]%96).max(1)
    mid=(lo<=24)|(hi>=72)
    for sel in [mid,~mid]:
     out.append((i[sel],uv[sel]))
   else:out.append((i,uv))
  bottom=idx[42*96:]
  uv=orient(v[q[bottom]][:,:,:2].copy())
  if errors(uv).any():out+=island(v,q,bottom)
  else:out.append((bottom,uv))
  return out
 # Short strokes. The normalised length and cross-section each run in one direction.
 count= {'lash':(96 if len(v)==960 else (33 if len(v)==231 else 20)),'lid':42,'tear':57,'smalllash':10,'brow':51,'smile':92,'nose':19}[t]
 assert len(v)%count==0
 uv=unwrap_grid(v,q,len(v)//count,count,False,False)
 uv[:,:,1]*=max(1.,1.9/np.ptp(uv[:,:,1]))
 return [(idx,uv)]
groups={'A_面部与颈部':(2048,['face']),'B_眉眼与表情':(2048,['brow','iris','lash','lid','tear','smalllash','smile','nose']),'C_发色':(4096,['hair']),'D_制服上装':(4096,['coat']),'E_百褶裙':(2048,['skirt']),'F_手足与短袜':(4096,['hands','legs']),'G_皮鞋':(2048,['loafer','heel','strap']),'H_校徽与配件':(2048,['crest','pocket','brass','porcelain','ivory','silver'])}
def generate(m,parts_filter='ABCDEFGH'):
 for name,a in m.items():
  mat=a['mat'];atlas=next(k for k,(_,s) in groups.items() if mat in s)
  if atlas[0] not in parts_filter:continue
  a['atlas']=atlas
  if mat in ['hands','legs','coat','face']:cs=generic(a)
  elif a.get('kind')=='inner':cs=scalp(a)
  elif mat=='hair':cs=locks(a)
  else:cs=structured(a)
  assert np.array_equal(np.sort(np.concatenate([i for i,_ in cs])),np.arange(len(a['q']))),name
  for idx,uv in cs:
   if not np.isfinite(uv).all() or corners(uv).min()<1.e-10:
    print('invalid',name,len(idx),corners(uv).min());raise ValueError(name)
  if len(cs)>5:
   print(name,len(cs),'islands',sorted([len(i) for i,_ in cs],reverse=True)[:10],flush=True)
  a['charts']=cs
 return m
if __name__=='__main__':
 m=Model().load('fitted')
 if len(sys.argv)>1:generate(m,sys.argv[1])
 else:generate(m);m.dump('charts',False)
