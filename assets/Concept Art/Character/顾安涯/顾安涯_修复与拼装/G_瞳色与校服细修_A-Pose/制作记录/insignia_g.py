"""Curved embroidery seated on the original shield, and collar-sized pearl cuff buttons."""
from drape_g import *
from transfer_g import encode
import trimesh
from shoe_uv import orient,baduv,pack_rect
GRAIN='10 麦穗 · 金线'
BORDER='10 盾形包边 · 金线'
def track(points,n,close=False):
 p=np.asarray(points);s=arc(p)
 return CubicSpline(s,p,bc_type='periodic' if close else 'natural')(np.linspace(0.,s[-1],n,endpoint=not close))
class Shield:
 def __init__(self,m):
  a=m[CREST];self.v=a['v'];self.f=tris(a['q'][:440])
  self.a=np.column_stack([a['org']['art']*[22.,29.],np.zeros(len(self.v))])
  self.N=unit(lap(faces_normal(self.v,a['q']),a['q'],.26,2))
 def project(self,uv):
  pts=np.asarray(uv).reshape(-1,2)*[11.,29.]+[11.,0.]
  p=np.column_stack([pts,np.zeros(len(pts))])
  d,ix,pos=igl.point_mesh_squared_distance(p,self.a,self.f.astype('int64'))
  assert max(d)<.00001,max(d)
  f=self.f[ix]
  w=trimesh.triangles.points_to_barycentric(self.a[f],pos)
  v=np.einsum('ij,ijk->ik',w,self.v[f])
  N=unit(np.einsum('ij,ijk->ik',w,self.N[f]))
  return v.reshape(*uv.shape[:-1],3),N.reshape(*uv.shape[:-1],3)
def wire_piece(m,s,name,ctrl,n,thick,height,tip=True,loop=False):
 widths=np.array([11.,29.])
 c=track(np.asarray(ctrl)*widths,n,loop)
 u=np.linspace(0.,1.,n)
 if loop:t=unit(np.roll(c,-1,0)-np.roll(c,1,0))
 else:t=unit(np.gradient(c,axis=0))
 d=t[:,[1,0]]*[1.,-1.]
 circ=12 if loop else 10
 a=TWOPI*np.arange(circ)/circ
 # An embroidered ridge has a flat underface, rounded shoulders and a raised crown.
 r=thick*(.134+.866*np.sin(np.pi*u)**.69) if tip else np.full(n,thick)
 depth=height*(.44+.56*np.sin(np.pi*u)**.64) if tip else np.full(n,height)
 xy=c[:,None,:]+d[:,None,:]*r[:,None,None]*np.sin(a)[None,:,None]
 uv=xy/widths
 v,N=s.project(uv)
 flat=np.cos(a)
 h=.125+depth[:,None]*(.5-.5*flat)
 g=v+h[:,:,None]*np.array([.0,-1.,.0])
 v,q=squaremesh(g,loop=loop,caps=(not loop,not loop))
 st=arc(c)
 ix=np.arange(len(v));j=np.minimum(n-1,ix//circ)
 row=st[j]
 angle=np.cos(a[ix%circ]);side=np.sin(a[ix%circ])
 params=np.stack([row,angle,side],1)
 if not loop:
  params[-2:]=[[0.,0.,0.],[st[-1],0.,0.]]
 b=new(m,name,'embroidery',v,q,grid=(n,circ),loop=loop,pr=params)
 b['art']=np.concatenate([uv.reshape(-1,2),c[[0,-1]]/widths]) if not loop else uv.reshape(-1,2)
 return b
def gold(m):
 s=Shield(m)
 half=np.array([[0.,.937],[.102,.919],[.26,.897],[.47,.877],[.665,.861],[.81,.847],[.85,.829],[.849,.76],[.833,.657],[.815,.536],[.788,.414],[.759,.289],[.735,.217],[.706,.188],[.65,.172],[.41,.146],[.192,.111],[.065,.085],[0.,.074]])
 outer=np.vstack([half,half[-2::-1]*[-1.,1.]])
 b=Model()
 wire_piece(b,s,'金边',outer,224,.474,.346,False,True)
 wire_piece(b,s,'穗茎',[[0.,.186],[.007,.41],[-.003,.51],[.0,.753]],46,.215,.336,False)
 wire_piece(b,s,'顶穗',[[0.,.756],[.011,.824],[.0,.88]],19,.568,.362)
 for sign in [1,-1]:
  for j,(a0,z0,a1,z1,w) in enumerate([(.032,.229,.555,.417,.695),(.029,.446,.415,.581,.609),(.032,.551,.326,.696,.573),(.029,.658,.214,.769,.494)]):
   l=np.array([[a0,z0],[a0+.46*(a1-a0),z0+.388*(z1-z0)],[a1,z1]])*[sign,1.]
   wire_piece(b,s,'谷叶 '+str(j+1)+'.'+sockside(sign),l,[28,25,21,19][j],w,.422)
 return b
def report(b):
 for k,a in b.items():
  v,q=a['v'],a['q'];score=shapeq(v,q)
  print(k,len(v),len(q),round(score.min(),3),round(length(v[q]-v[np.roll(q,1,axis=1)]).min(),3), (score<0.).sum())
def inspect(m,b):
 report(b)
 x=Model({k:a for k,a in m.items() if a['mat'] in ('coat','crest','pocket','hair','ivory','hands','brass')})
 x.update(b)
 testboth(x)
def look(m,b,key='embro'):
 x=Model({k:m[k] for k in [CREST,CHEST,COAT]})
 x.update(b)
 v,q,i=x.flatten()
 colors=np.tile([128.,132.,82.],(len(v),1));colors[i==0]=[66.,78.,40.];colors[i>2]=[222.,179.,92.]
 for az in (0,29,61):
  save('render/'+key+str(az),show(v,tris(q),710,704,az,3,(61.,-61.,869.7),50.,color=colors))
def cuff(m,b,s):
 k='07 衬衣袖口.'+sockside(s)
 a=m[k]
 g=a['v'].reshape(19,48,3);n=faces_normal(a['v'],a['q']).reshape(19,48,3)
 rr=4;cc=13
 # Mother-of-pearl button positioned at the original folded white shirt cuff.
 center=.5*g[rr,cc]+.5*g[rr+1,cc]
 up=unit(n[rr,cc]+n[rr+1,cc]);dx=unit(g[rr,cc+1]-g[rr,cc-1])
 dy=unit(np.cross(up,dx));dx=unit(np.cross(dy,up))
 profile=np.array([[.41,.015],[1.24,.016],[2.14,.031],[2.425,.082],[2.567,.178],[2.64,.259],
 [2.671,.373],[2.691,.638],[2.656,.799],[2.57,.918],[2.462,1.008],[2.335,1.052],[2.241,1.04],
 [2.113,.975],[2.039,.852],[1.997,.737],[1.914,.663],[1.731,.621],[1.337,.595],
 [1.116,.58],[.972,.57],[.841,.564],[.763,.56],[.646,.562],[.505,.569],[.392,.57],[.271,.57],[.178,.57]])
 w=40
 x=profile[:,:1]*np.cos(TWOPI*np.arange(w)/w)
 y=profile[:,:1]*np.sin(TWOPI*np.arange(w)/w)
 z=profile[:,1:]+0.*y
 d=np.hypot(abs(x)-.762,y)
 z-=.266*R(d,.353,.121)*R(z,.18,.47)
 z+=.082*R(abs(y),.181,.042)*R(abs(x),.827,.31)*R(z,.27,.53)
 loc=xyz(x,y,z)
 g=loc@np.stack((dx,dy,up))+center
 v,q=squaremesh(g,caps=(True,True))
 # Match the local tangent, with the underside close to the fabric.
 pos=unit(np.cross(dx,dy));t=tris(a['q']);near=a['v'][length(a['v']-center)<5.]
 dz=np.max((near-center)@pos)
 v+=pos*(dz+.069)
 r,t0=squaremesh(loc,caps=(True,True))
 o=new(b,'07 贝母细扣.'+sockside(s),'pearl',v,q,grid=loc.shape[:2],pr=r)
 return o
def items(m):
 b=gold(m)
 for s in [1,-1]:cuff(m,b,s)
 return b
def stitch_chart(b):
 output=[]
 for name,a in b.items():
  q=a['q'];v=a['v'];h,w=a['grid'];a['uv']=np.full((*q.shape,2),np.nan)
  def retain(ids,uv,k=1.):
   u=orient(uv)
   assert baduv(u)==(0,0),(name,ids[0],baduv(u))
   output.append((name,ids,u*k))
  def ribbon(start,end,n,weight=1.):
   for rows in np.array_split(np.arange(start,end),n):
    ids=(rows[:,None]*w+np.arange(w)).ravel()
    grid=v[:h*w].reshape(h,w,3)[np.r_[rows,(rows[-1]+1)%h]]
    us=arc(np.concatenate([grid[0],grid[0,:1]]))
    # Arc length in both directions. A narrow width taper is preserved toward the tips.
    edges=length(np.diff(np.concatenate([grid,grid[:,:1]],axis=1),axis=1))
    u=np.c_[np.zeros(len(grid)),np.cumsum(edges,1)]
    med=u[:,-1].mean()
    u-=u[:,-1:]*.5
    u=blend(u,u.mean(0,keepdims=True),np.full(len(grid),.43))
    z=np.broadcast_to(arcrows(grid)[:,None],u.shape)
    init=np.stack([u,z],2)
    uv=init.reshape(-1,2)[squaretopo(len(rows)+1,w+1,False)]
    if q[ids[0],0]!=(rows[0]*w):uv=uv[:,::-1].copy()
    retain(ids,uv,weight)
  if a['mat']=='embroidery':
   if a['loop']:
    ribbon(0,h,4)
   else:
    ribbon(0,h-1,1)
    for j in range(2):
     ids=(h-1)*w+j*(w//2)+np.arange(w//2)
     retain(ids,flat(v,q[ids],0))
  else:
   xy=a['pr'][:,:2];l=(h-1)*w
   for seg,cap,gain in [(np.arange(4*w),l,.489),(np.arange(9*w,l),l+w//2,.91)]:
    ids=np.r_[seg,cap+np.arange(w//2)]
    retain(ids,xy[q[ids]],gain)
   ribbon(4,9,1,.84)
 dim=1024
 dims=np.array([uv.max((0,1)) for k,i,uv in output])
 pad=8;placed,sizes=pack_rect(dims,dim,pad,True)
 for (k,i,uv),(_,x,y,w,h,j),d,(mw,mh) in zip(output,placed,dims,sizes):
  pt=uv/d
  if mw!=w:pt=pt[:,:,::-1]*[1.,-1.]+[0.,1.]
  b[k]['uv'][i]=(pt*([w-2*pad,h-2*pad])+[x+pad,y+pad])/dim
 stack=np.vstack([a['uv'] for a in b.values()]).astype('f').astype(float)
 print('Trim UV',len(output),baduv(stack*dim),area2(stack).sum())
 assert np.isfinite(stack).all() and baduv(stack*dim)==(0,0)
def embroider(m):
 b=items(m)
 stitch_chart(b)
 for k,a in b.items():
  q=a['q'];v=a['v']
  a['attrs']={'柔化法线':unit(lap(faces_normal(v,q),q,.32,1)),'光色参考位置':proj(v)}
 for k,pieces in [(GRAIN,[k for k,a in b.items() if a['mat']=='embroidery' and k!='金边']),(BORDER,['金边'])]:
  v,q,index=b.flatten(pieces)
  uv=np.vstack([b[p]['uv'] for p in pieces])
  attrs={z:np.vstack([b[p]['attrs'][z] for p in pieces]) for z in b[pieces[0]]['attrs']}
  sel={name:(index==i) for i,name in enumerate(pieces)}
  m.add(k,'embroidery',v,q,attrs=attrs,uv=uv,sel=sel)
 keys=[GRAIN,BORDER]
 for k,a in b.items():
  if a['mat']=='pearl':
   m[k]=a
   keys.append(k)
 encode(m,keys,'details')
 print('New objects',keys)
 return b
if __name__=='__main__':
 m=Model().load('tailored')
 b=embroider(m)
 b.dump('cords',False)
 testboth(m)
