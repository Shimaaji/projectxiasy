"""Measured volumes for the hair material. Store local vectors and light response only."""
from rays_f import *
def smooth3(a,g,r1=.92,r2=.81):
 return relax(a,g,r1,r2)
def color_data(m):
 a=np.load(TMP/'radiance.npz')
 ids=a['ids'];p=a['p'];F=a['field'];N=a['N'];Nb=a['Nb'];ex=a['extra']
 b=np.load(TMP/'hull.npz');mass=b['normal'];depth=b['depth']
 for i,k in enumerate(a['names'].tolist()):
  ob=m[k];use=ids==i;fg=frontkey(k);bg=backkey(k)
  x,d,q=p[use].T;t=-q
  assert np.max(abs(p[use]-proj(ob['v'])*[1,1,-1]))<.0001
  X=abs(x)
  shell=mass[use].copy();dep=depth[use]
  n=unit(N[use]);bent=unit(Nb[use])
  # Collapse the tube highlight on forelocks to one wide plane around the temples.
  if fg or k.startswith(('24 ','22 贴')):
   ax=ob['tan'].copy()
   v=unit(xyz(.29*np.sign(x),-1.,.06))
   smooth=unit(v-ax*np.sum(v*ax,1,keepdims=True))
   r=R(t,134.,234.)[:,None]
   shell=unit(shell*(1.-r)+r*smooth)
  raw=F[use]
  V=smooth3(ob,raw,.86,.76)*.795+raw*.205
  normal=unit(smooth3(ob,bent,.86,1.2))
  lam=.815 if bg else .756
  form=unit(smooth3(ob,shell,1.08,1.63)*lam+normal*(1.-lam))
  contact=.50*V[:,0]+.38*V[:,1]+.12*V[:,2]+.145*V[:,3]
  sky=np.minimum(1.,.82*V[:,2]+.22*V[:,3])
  # One shade for an exposed outward plane, a deeper one for the occluded neighbour.
  shadow=np.clip(contact,0.,1.)
  outer=R(dep,-9.6,-.6)*R(t,279.,202.)*(.18+.82*R(np.sum(n*shell,1),-.13,.56))
  if fg:outer*=R(t,241.,153.)
  if k.startswith('22 刘海'):outer*=R(t,150.,86.)
  if k.startswith('22 眉'):outer*=0.
  if k.startswith('20 '):outer*=.01
  if k.startswith(('24 ','22 贴')):outer*=.54
  # The green transmitted field is restricted to inner surfaces, not every grazing edge.
  inside=R(t,175.,265.)*R(n[:,1],.18,-.58)*R(d,-11.,39.)*R(X,219.,98.) if bg else np.zeros(len(p[use]))
  if k.startswith('28 '):
   inside=R(t,160.,265.)*R(n[:,1],.46,-.14)*R(d,-8.,39.)*(.49+.51*R(X,188.,98.))
  inward=smooth3(ob,inside,.77,.71)[:,0]
  crease=np.zeros(len(x))
  if k.startswith("23 耳前长束"):
   assert ob['cols']==24
   j=np.arange(len(x))%24
   # The return below the bevel is on the underside of rings 12..18 on both sides.
   crease=R(j,12.,13.)*R(j,19.,16.)*R(t,119.,83.)*R(X,57.,39.)*R(X,.2,6.8)
   crease[-2:]=0.
  front=np.full_like(x,float(fg))
  side=np.full_like(x,float(bg))
  if k.startswith('25 风'):side*=.51
  if k.startswith('28 '):side*=.86
  tang=ob['tan'].copy()
  screen=np.c_[x,d,t]
  # Geometry grouping is fixed to the rest pose, all view and light vectors remain dynamic.
  ob['F']={'发幕法向':form,'发束切线':tang,
    '相邻遮光':np.c_[shadow,sky,crease],
    '左侧入光':np.c_[V[:,5],V[:,7],np.clip(outer,0.,1.)],
    '右侧入光':np.c_[V[:,4],V[:,6],np.clip(inward,0.,1.)],
    '光色参考位置':screen,'分层区域':np.c_[front,side,R(dep,-27.,-2.)*R(t,837.,758.)]}
  ob['N']=n
 return m
def export(m):
 arrays={};names=[]
 for k,a in m.items():
  if a["mat"]!='hair':continue
  ix=str(len(names))+'_';names.append(k)
  vals=dict(v=a['v']*K,q=a['q'],flow=a['flowUV'],uv=a['uv'],seam=a['seam'],**a['F'])
  for tag,p in vals.items():
   arrays[ix+tag]=np.ascontiguousarray(p,dtype='i' if tag in ('q','seam') else 'f')
 np.savez_compressed(TMP/'hair_F.npz',names=names,attrs=list(vals)[5:],**arrays)
def face_shadow(m):
 # Reproject bangs onto the existing I channel calibration.
 size=1536;Z=589.+(1.-(np.arange(size)+.5)/size)*310.
 keys=[k for k,a in m.items() if a.get('kind') in ['bang','temple','sidelock','accent','sidefine']]
 v,q,_=m.flatten(keys);v=unplace(v,'h')
 def fringe(s):
  pos=v.copy();pos[:,0]-=6.18*s;pos[:,2]-=7.24
  p=np.c_[pos[:,0]/298.+.5,1.-(pos[:,2]-589.)/310.,-pos[:,1]]*[size,size,1]-.5
  si,z,b=zrender(np.ascontiguousarray(p),tris(q),size,size)
  return gaussian_filter(((si>=0)&(z>47.)).astype('f'),4.6)*R(Z,667.,756.)[:,None]
 # Keep the original signed distance field exactly. Only replace the projected shadow channels.
 source=PE/'贴图'/'I_面部光影.png'
 data=np.asarray(Image.open(source).convert('RGBA'))
 mask=np.stack([fringe(1.),fringe(-1.)],axis=-1)
 assert data.shape[:2]==mask.shape[:2]
 change=np.rint(255.*mask).astype('u1')
 print('new fringe samples',np.count_nonzero(data[:,:,2:]!=change),flush=True)
 Image.fromarray(np.concatenate([data[:,:,:2],change],axis=-1)).save(TX/source.name,compress_level=6)
if __name__=='__main__':
 m=Model().load('charted')
 color_data(m)
 export(m)
 face_shadow(m)
 m.dump('relit',False)
