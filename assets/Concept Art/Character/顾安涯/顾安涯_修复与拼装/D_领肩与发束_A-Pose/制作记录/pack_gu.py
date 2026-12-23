from unwrap_gu import *
import rectpack as rp
def pack_rect(d,dim,pad,rot):
 # Include a dedicated gutter and lower bound for very small cuff/collar pieces.
 def size(k):
  return np.ceil(np.maximum(d*k,10.)).astype(int)+2*pad
 def run(k,method):
  boxes=size(k)
  if boxes.max()>dim or np.prod(boxes,1).sum()>dim*dim:return None
  alg=rp.newPacker(rotation=rot,pack_algo=rp.MaxRectsBssf,sort_algo=method)
  alg.add_bin(dim,dim)
  for j,(w,h) in enumerate(boxes):alg.add_rect(int(w),int(h),rid=j)
  alg.pack();res=alg.rect_list()
  if len(res)==len(d):return sorted(res,key=lambda r:r[-1])
 ml=0;best=None
 for method in ([rp.SORT_LSIDE,rp.SORT_AREA] if len(d)<110 else [rp.SORT_LSIDE]):
  lo=ml;hi=min(dim/d.max(),dim/np.sqrt(np.prod(d,1).sum()))
  for _ in range(10):
   mid=(lo+hi)*.5;res=run(mid,method)
   if res is None:hi=mid
   else:lo=mid;best=res;ml=mid
 return best,size(ml)
def pack(m,name):
 dim=groups[name][0];mode=name[0]
 boxes=[]
 for k,a in m.items():
  if a['atlas']!=name:continue
  a['uv']=np.zeros((len(a['q']),4,2))
  for j,(ii,uv) in enumerate(a['charts']):
   if mode in 'FD' and len(ii)>50:
    pt=uv.reshape(-1,2)
    r=cv2.minAreaRect(pt.astype('f'))
    if np.prod(r[1])<np.ptp(pt,0).prod()*.87:
     theta=radians(r[2]-90*(r[2]>45))
     uv=uv@np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
   boxes.append((k,j,ii,uv-uv.min((0,1))))
 dims=np.array([uv.max((0,1)) for k,j,i,uv in boxes])
 pad=11 if dim==4096 else 8
 placed,sizes=pack_rect(dims,dim,pad,mode not in 'ABCE')
 for (k,n,i,uv),(_,x,y,w,h,j),d,(mw,mh) in zip(boxes,placed,dims,sizes):
  uv=uv/d
  if mw!=w:
   uv=uv[:,:,[1,0]]*[1,-1]+[0,1]
  m[k]['uv'][i]=(uv*([w-2*pad,h-2*pad])+[x+pad,y+pad])/dim
 charts=np.vstack([a['uv'] for a in m.values() if a['atlas']==name]).astype('f').astype(float)
 hit,oth=strict(charts*dim,eps=1.e-11)
 zero=(corners(charts).min(1)<=0).sum()
 stats=dict(texture=name,size=dim,islands=len(boxes),quads=len(charts),texelCoverage=round(float(area2(charts).sum()),4),overlaps=len(hit),folds=int(zero),gutter_each_px=pad)
 print(stats,flush=True)
 if len(hit) or zero:raise ValueError('uv failure')
 return stats
def seam(q,uv):
 a,b=topo(q);u=uv.reshape(-1,2)
 def other(l):return 4*(l//4)+(l+1)%4
 bad=(length(u[a]-u[other(b)])+length(u[b]-u[other(a)]))>1.e-8
 return np.c_[q.ravel()[a[bad]],q.ravel()[b[bad]]]
def decorate(a):
 v,q,uv,t=a['v'],a['q'],a['uv'],a['mat']
 a['seam']=seam(q,uv)
 a['uvs']={'UVMap':uv}
 if t=='hair':
  if a['kind']=='inner':
   # Continuous drape from its hem to the hair part, with a separate crown map
   # over the short forward-facing scalp.
   field=np.zeros_like(uv)
   for i,c in a['charts']:
    field[i]=(c-c.min((0,1)))/np.ptp(c,(0,1))
   a['flowUV']=field
  a['uvs']['矩形']=a['flowUV']
 if t=='face':
  p=unplace(v,'h')
  a['uvs']['Face_SDF']=np.clip(p[:,[0,2]]/[298,310]+[.5,-589/310],.001,.999)[q]
 if t=='iris':a['uvs']={'UV0':uv,'draw':a['art'][q]}
 if t in ['crest','pocket']:a['uvs']['纹样']=(a['art'][q]+.03)/1.06
 a.pop('charts')
def main():
 m=Model().load('charts')
 rpt=[pack(m,k) for k in groups]
 for a in m.values():decorate(a)
 m.dump('maps',False)
 writej(D/'03_UV检查.json',rpt)
if __name__=='__main__':main()

