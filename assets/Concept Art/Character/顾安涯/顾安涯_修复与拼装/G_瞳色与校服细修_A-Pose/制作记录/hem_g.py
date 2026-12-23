"""The 18 existing knife pleats stay on their original seams, with an extended turn-under."""
from drape_g import *
from fabric_g import dye,tint,sewn,woven
from transfer_g import encode
from shoe_uv import baduv
SKY='裙褶内外'
def gather_grid(a):
 # Bring the small turn-under in front of the cuff row and carry the previous UV field with it.
 ix=np.r_[25,24,23,0:23]
 qr=np.r_[24,23,22,0:22]
 q=a['q'];expect=squaretopo(26,252)
 orig=np.arange(len(a['v'])).reshape(-1,252)[ix].ravel()[expect]
 assert np.array_equal(q.reshape(-1,252,4)[qr].reshape(-1,4),orig)
 data={'v':a['v']}
 for name,j in [('attrs','a:'),('sel','s:'),('org','p:')]:
  for k,n in a[name].items():
   if n.ndim:data[j+k]=n
 return {k:v.reshape(26,252,*v.shape[1:])[ix] for k,v in data.items()},a['uv'].reshape(25,252,4,2)[qr]
def folded(a,ext=12.31,amp=1.):
 data,uv=gather_grid(a)
 v=data['v']
 # Extend the lining by the same distance along each fold, following the up-vector of that fold.
 edge,hem=v[0],v[3]
 offset=v[1]-hem
 diff=np.diff(v[3:11],axis=0)
 first=np.maximum(length(diff),1.e-7)
 ts=np.r_[0.,np.cumsum(first.mean(1))]
 secondary=np.array([1.49,2.4,4.7,7.6,ext-2.14,ext-1.21,ext-.54,ext])[::-1]
 # The flat and the return turn around each lip. Interpolate all edge rows with the same parameters.
 row=np.sort(np.r_[np.arange(26.),np.arange(7.,21.)+.5])
 col=np.sort(np.r_[np.arange(252.),[i+.5 for i in range(252) if i%14 in (1,2,3,4,9,12,13)]])
 h,w=len(row),len(col)
 r=np.minimum(24,row.astype(int));b=col.astype(int)
 sx=(col-b)[None,:];sy=(row-r)[:,None]
 ii=r[:,None];jj=b[None,:]
 def outer(g):
  return (1.-sx)*((1.-sy)*g[ii,jj]+sy*g[ii+1,jj])+sx*((1.-sy)*g[ii,(jj+1)%252]+sy*g[ii+1,(jj+1)%252])
 def interp(g):
  if g.ndim==2:return outer(g)
  return np.stack([outer(t) for t in g.transpose(2,0,1)],2)
 grow={}
 for j,x in data.items():
  prev=interp(x)
  front=np.repeat(prev[:1],len(secondary),axis=0)
  if j=='v':
   initial=x[3:11]
   skin=CubicSpline(ts,initial,axis=0,bc_type='natural')(secondary)
   f=1.02+.23*R(secondary,2.,6.8)-.35*R(secondary,ext-1.2,ext)
   bend=skin+offset[None,:,:]*f[:,None,None]
   front=blend(bend[:,jj[0]],bend[:,(jj[0]+1)%252],sx)
  grow[j]=np.concatenate([front,prev],axis=0)
 g=grow['v'];rows=len(g)
 # Tone and knit across the new hem share one continuous surface.
 q=squaretopo(rows,w)
 old=uv[ii[:-1],jj]
 sx0=np.broadcast_to(sx,(h-1,w));sx1=sx0+np.diff(np.r_[col,252.])[None,:]
 sy0=np.broadcast_to(sy[:-1],(h-1,w));sy1=sy0+np.diff(row)[:,None]
 sxq=np.stack([sx0,sx1,sx1,sx0],2)
 syq=np.stack([sy0,sy0,sy1,sy1],2)
 path=np.stack([(1.-sxq)*(1.-syq),sxq*(1.-syq),sxq*syq,(1.-sxq)*syq],3)
 uvs=np.einsum('abcd,abde->abce',path,old)
 # Two rectangular islands, one for each half. Offset their lower ends to make room for the turned-under fabric.
 zone=np.broadcast_to((jj<126).astype(float)[:,:,None],uvs.shape[:3])
 assert np.all(zone==zone[:1])
 k=uvs[:,:,:,1].min(0,keepdims=True).min(2,keepdims=True)
 hi=uvs[:,:,:,1].max(0,keepdims=True).max(2,keepdims=True)
 lower=.006+zone*.5
 upper=.494+zone*.5
 inner=.0291
 uvs[:,:,:,1]=lower+inner+(upper-lower-inner)*(uvs[:,:,:,1]-k)/(hi-k)
 r0=np.r_[secondary,.51]
 along=(r0[0]-r0)/(r0[0]-r0[-1])
 inside=np.tile(uvs[:1],(len(secondary),1,1,1))
 inside[:,:,:,1]=lower[:1]+inner*np.stack([along[:-1],along[:-1],along[1:],along[1:]],1)[:,None,:]
 UV=np.concatenate([inside,uvs],axis=0).reshape(-1,4,2)
 # Give the lower corners very slight weight, with the longest turns beneath the two front panels.
 arch=grow['p:skirtPanel'];fold=grow['p:flute']
 z=g[:,:,2];x,y=g[:,:,0],g[:,:,1]
 height=R(z,667.,504.);low=R(z,604.,487.)
 path0=arc(np.vstack([g[11],g[11,:1]]))
 theta=(path0[None,:-1]/path0[-1])*np.pi*2.
 phase=np.sin(theta*4.-.28)+.47*np.sin(7.*theta+1.312)
 radial=unit(np.stack([x*.71,y-8.,x*0.],2))
 panel=R(arch,.05,.44)*R(arch,.94,.53)*R(fold,.27,.13)
 # A long bowed stitch line, a pressed corner and a shallow, off-centre break near the hem.
 bow=1.01*ga(z-546.,76.3)*panel*(.53+.61*np.sin(4.*theta+.771))
 bias=.79*R(arch,.46,.92)*R(fold,.229,.051)
 bend=(1.15*phase+.7*np.cos(theta*3.+.081))*height
 bend+=(bias+bow)*height
 bend+=.51*np.sin(18.*theta+.03*z)*height*R(fold,.715,.16)
 hemline=(1.27*np.sin(4.*theta-.493)+.66*np.sin(theta*7.+1.))*.96
 shift=.86*np.cos(5.*theta+1.715)*height+1.17*np.sin(theta*2.-.36)*height
 dv=radial*bend[:,:,None]+xyz(shift*R(z,642.,520.),0.,low*hemline)
 for k in range(18):
  start=k*21
  dv[:,start+10:start+12]=dv[:,start+10:start+12].mean(1,keepdims=True)
 v=(g+dv*amp).reshape(-1,3)
 b=dict(mat=a['mat'],v=v,q=q,uv=UV,uvs={'UVMap':UV},grid=(rows,w))
 for name,prefix in [('attrs','a:'),('org','p:'),('sel','s:')]:
  b[name]={k[2:]:t.reshape(-1,*t.shape[2:]) for k,t in grow.items() if k.startswith(prefix)}
 f=R(fold,.11,.76)
 t0=np.arange(rows)[:,None]
 turned=(t0<len(secondary)+2).astype(float)*np.ones_like(arch)
 boundary=length(np.diff(g[:len(secondary)+4],axis=0))
 h0=np.zeros_like(z)
 zi=len(secondary)+3
 h0[:zi]=np.cumsum(boundary[::-1],axis=0)[::-1]
 h0[zi:]=np.cumsum(np.r_[np.zeros((1,w)),length(np.diff(g[zi:],axis=0))],axis=0)
 b['sel']['裙摆内贴边']=turned.ravel()
 b['sel']['裙摆折边']=(h0<7.47).ravel()
 b['attrs']['接触遮蔽']=np.maximum(b['attrs']['接触遮蔽'],(turned*.41).ravel())
 b['attrs']['光色参考位置']=proj(v)
 raw=faces_normal(v,q)
 b['attrs']['柔化法线']=unit(blend(b['attrs']['柔化法线'],raw,.381+.597*turned.ravel()))
 b['attrs'][SKY]=np.stack([fold,arch,turned],axis=2).reshape(-1,3)
 b['stitch']=h0.ravel()
 b['seq']=np.stack([np.cos(theta)+0.*arch,np.sin(theta)+0.*arch],axis=2).reshape(-1,2)
 return b
def hem(m):
 a=m[SKIRT]
 b=folded(a);summary(b)
 assert shapeq(b['v'],b['q']).min()>.47
 m[SKIRT]=b
 print('Hem UV',baduv(b['uv']*4096.),area2(b['uv']).sum())
 testboth(m)
 return b
if __name__=='__main__':
 m=Model().load('tailored');a=hem(m)
 encode(m,[SKIRT],'pleats')
 m.dump('pleats',False)
