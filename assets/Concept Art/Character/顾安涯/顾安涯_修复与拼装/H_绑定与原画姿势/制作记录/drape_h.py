"""Continuous skin fields across neighbouring ribbons, folds, facings and jacket tips.
Control nodes are shared by depth neighbours. Root bones pin the high-risk regions.
"""
from elastic_h import *
from collections import OrderedDict
class Field:
 def __init__(self,d):
  self.d=d;self.b=d.b;self.m=d.m;self.springs=OrderedDict();self.cages={}
 def add(self,key,i,j,pos,base,rad,stiff,damp,gain,cap,inset=None,lift=.0,wind=0.,sense=None,group=None,span=28):
  group=group or key;name=f'{key}.{i:02d}.{j:02d}'
  rad=np.array(rad,'d');p=np.asarray(pos,dtype='d')
  self.b.bone(name,p,p+span*np.array([0.,0.,-1.]),base,Y,group)
  sensor=sense if sense is not None else (1. if base=='hips' else 0.,0.)
  rad=unit(rad);side=np.cross(Z,rad)
  self.springs[name]=dict(s=key,base=base,p=p*.001,rad=rad,tan=side,wh=sensor[0],wd=sensor[1],k=stiff,damp=damp,gain=np.asarray(gain),cap=np.asarray(cap)*.001,inside=np.asarray(inset if inset is not None else cap)*.001,lift=lift,wind=wind)
  return name
 def band(self,key,a,z,ring=False):
  a=np.asarray(a);z=np.asarray(z)
  def key_at(u,w,base=None):
   # Bilinear support in intrinsic height and azimuth. The uppermost sample merges into the anchoring bone.
   w=np.clip(np.interp(w,z[::-1],np.arange(len(z))[::-1]),0.,len(z)-1.)
   if ring:v=((u-a[0])%(2*np.pi))/(2*np.pi/len(a))
   else:v=np.interp(u,a,np.arange(len(a)))
   I=np.floor(v).astype(int);J=np.floor(w).astype(int)
   f=v-I;g=w-J
   D={}
   for ii,m in ((I,1.-f),((I+1)%len(a),f)):
    for jj,n in ((J,1.-g),(np.minimum(J+1,len(z)-1),g)):
     mask=m*n
     two=ii*100+jj
     for t in np.unique(two[mask>0]):
      i,j=divmod(t,100);name=base if (j==0 and base) else f'{key}.{i:02d}.{j:02d}'
      if name not in D:D[name]=np.zeros(len(w))
      D[name]+=mask*(two==t)
   return D
  self.cages[key]=key_at
 def hair(self):
  theta=np.deg2rad(np.array([-86,-68,-53,-38,-20,0.,20,38,53,68,86]))
  h=np.array([1340.,1306.,1245.,1170.,1090.,1004.,921.,865.,820.])
  self.band('locks',theta,h)
  for i,t in enumerate(theta):
   side=abs(math.sin(t));rot=np.array([math.sin(t),math.cos(t),0.])
   for j,w in enumerate(h[1:],1):
    u=(h[0]-w)/(h[0]-h[-1])
    r1=np.interp(w,h[::-1],[165,182,201,194,180,166,154,146,133])
    r2=np.interp(w,h[::-1],[215,223,222,203,187,169,150,130,117])
    p=(math.sin(t)*r1,math.cos(t)*r2+5+side**2*(100*u**.66),w)
    # Longer trailing tips have a lower resonant frequency; offset the two sides subtly.
    free=u**1.6;side_limit=1-.46*side**5
    limit=(.1+52*free)*side_limit
    caps=[limit*.76,limit,limit*.32]
    inside=[limit*(.385-.21*side**5),limit,limit*.29]
    f=1.+.041*math.sin(3.1*t+.26)-.018*math.cos(7*t)
    self.add('locks',i,j,p,'upper_chest',rot,
      (259.*(1-u)**2+49.+14.*side**2)*f,6.22+14.*(1-u)**1.6,
      [1.11*free,1.61*free,.237*free],caps,inside,.11*free,0.,(0.,.46+.25*u),span=31)
  for i,side in enumerate(SIDE):
   sg=1 if side=='L' else -1
   key='cascade'+side;z=np.array([1344.,1285.,1233.,1174.])
   self.band(key,[0.],z)
   for j,w in enumerate(z[1:],1):
    u=j/3;point=([sg*76,-68,1285.],[sg*69,-97,1233.],[sg*52,-102,1174.])[j-1]
    self.add(key,0,j,point,'upper_chest',[sg*.1,-1.,0.],360-180*u,23-7*u,[.18*u*u,.49*u*u,.070*u*u],[(1.45 if sg>0 else 3.65)*u*u,5.5*u*u,1.9*u*u],[1.26*u*u,5.5*u*u,1.9*u*u],.07*u,sense=(0.,.69),group='cascade',span=23)
  for k,a in self.m.items():
   if int(k[:2])<20 or a['v'][:,2].min()>=1400:continue
   x,y,z=a['v'].T
   if k[:2] in ('23','26'):
    v=self.cages['cascade'+k[-1]](x*0,z,'upper_chest')
   else:
    phi=np.arctan2(x,y-5.-np.interp(z,[830.,1100.,1360.],[91.,49.,0.])*(np.clip(abs(x)/186.,0.,1.)**2.1))
    v=self.cages['locks'](phi,z,'upper_chest')
   h=R(z,1326.,1443.)
   # Merge head/upper_chest with the first row where necessary.
   for n in v:v[n]*=1-h
   v['head']=h
   self.d.store(k,v)
  return self
 def cloth(self):
  t=np.arange(18)*math.pi/9.
  h=np.array([924.,856.,788.,725.,669.])
  self.band('pleat',t,h,True)
  for i,phi in enumerate(t):
   lin=np.array([math.sin(phi),-math.cos(phi),0.])
   for j,w in enumerate(h[1:],1):
    u=(h[0]-w)/(h[0]-h[-1]);g=u**1.69
    p=[(140+52*u)*lin[0],(94+35*u)*lin[1]+9.,w]
    f=(1.-.075*math.cos(3.*phi+.7)+.035*math.sin(4.*phi))
    self.add('pleat',i,j,p,'hips',lin,(311*(1.-u)**2+88.)*f,(23.-13.87*u),
      [1.4*g,.978*g,.216*g],[18*g+1.55,18*g+1.,6.4*g+1.],[9.5*g+.73,18*g+1.,4.*g+1.],.121*g,.27-.05*math.cos(phi),span=24)
  x,y,z=self.m[SKIRT]['v'].T
  v=self.cages['pleat'](np.arctan2(x/1.47,9.-y),z,'hips')
  self.d.store(SKIRT,v)
  t=np.arange(10)*math.pi/5
  h=np.array([997.,955.,903.])
  self.band('jacket',t,h,True)
  for i,phi in enumerate(t):
   lin=np.array([math.sin(phi),-math.cos(phi),0.])
   for j,w in enumerate(h[1:],1):
    u=j*.5
    self.add('jacket',i,j,[(131+16*u)*lin[0],(100+12*u)*lin[1],w],'hips',lin,525.-150.*u,33.-8.*u,
     [.58*u*u,.41*u*u,.12*u*u],[3.1*u*u,2.15*u*u,1.5*u*u],[1.34*u*u,2.15*u*u,1.5*u*u],.16*u*u,.11,sense=(.81,0.),span=19)
  x,y,z=self.m[COAT]['v'].T
  v=self.cages['jacket'](np.arctan2(x/1.36,-y),z,'hips')
  w=self.d.weights[COAT].copy()
  hip=w['hips']
  for n in v:w[n]=v[n]*hip
  self.d.store(COAT,w)
  return self
def spread(p,grid,mul=1.,right=1.,press=1.):
 for key,g in grid.springs.items():
  rad=g['rad'];w=g['p'][2]*1000.
  if key.startswith('locks.'):
   x,y,z=rad;sg=1. if x>=0 else -1.
   # Wind-swept fan in the illustration. Top row stays behind the padded jacket.
   u=float(R(w,1330.,870.))
   side=abs(x)
   dx=(46.5 if sg>0 else 46.*right)*x*u*(1+.37*side*side)
   dy=(1.82*R(w,1340.,1306.)+4.75*R(w,1306.,1212.))*(1-u)+10.66*u-4.55*side*u
   dz=6.05*x*x*u**2
   p.set(key,D=np.array([dx,dy,dz])*mul)
  if key.startswith('cascade'):
   y=-([0,1.9,1.68,-1.66] if key.startswith("cascadeL") else [0,1.85,3.5,4.2])[int(key.split('.')[-1])]
   p.set(key,D=np.array([0.,y,0.])*mul)
 return p
def make():
 m,b,d,p,u=base_target()
 grid=Field(d).hair().cloth()
 constituents=set(k for block in d.weights.values() for k in block)
 for key in list(grid.springs):
  if key not in constituents:
   del grid.springs[key]
   b.names.remove(key)
   for rec in [b.a,b.B,b.P,b.cat,b.tip]:del rec[key]
 b.n={k:i for i,k in enumerate(b.names)}
 p.sets()
 spread(p,grid)
 return m,b,d,p,grid
def corrections(d,p,regen=False):
 st=Skin(d);b=d.b;v=d.m[COAT]['v']
 shape={}
 for ss in SIDE:
  shape['gather.'+ss]=40.*shoulder(ss,v,d)
  dep,wr=bent(d,ss);shape['depth.'+ss]=11.*dep;shape['fold.'+ss]=wr
 key=TMP/'deltashoulder.npy'
 if regen or not key.is_file():
  T=adjust(st,p,31,25,11,1)
  delta=arap(d.m[COAT],T[st.s[COAT]],shoulder_mask(v),23,46.,.025)
  np.save(key,deltaback(st,p,COAT,delta))
 shape['inner.L']=np.load(key)
 return shape
# Identical driver formulae are embedded in the saved rig.
def expression(k):
 sg='1.' if k.endswith('L') else '(-1.)'
 return {
 'gather':f'min(1.,max(0.,{sg}*4.529*(w*z-x*y),min(-3.112*x*w/0.96015,.466+min(.385,3.66*abs(z)))))',
 'depth':'pow(min(1.,max(0.,(1.-w*w-.223)/.59104)),1.9)',
 'fold':'pow(min(1.,max(0.,(1.-w*w-.031)/.78304)),.85)',
 'inner':'pow(min(1.,max(0.,(-x*w-.104)/.1351)),1.7)*min(1.,max(0.,-12.*z))'}[k.split('.')[0]]
def driver_target(k):return ('forearm' if k.startswith(('depth','fold')) else 'upper_arm')+k[-2:]
def shape_weights(p):
 q=p.angles();vv={}
 for k in ['gather.L','gather.R','depth.L','depth.R','fold.L','fold.R','inner.L']:
  w,x,y,z=q.get(driver_target(k),[1.,0,0,0]);vv[k]=eval(expression(k),{},dict(w=w,x=x,y=y,z=z))
 return vv
def bound(st,p,s):
 v=st.v.copy()
 for k,x in shape_weights(p).items():
  if x>0. and COAT in st.s:v[st.s[COAT]]+=x*s[k]
 return st.warp(p,v)
def status(st,T,split=0):
 r=inspect(st.model(T),split,False);keys=list(st.bd.m)
 return [(keys.index(k),keys.index(j),len(X),X.mean(0).round().astype(int).tolist())for (k,j),(X,_,_)in r.items()]
if __name__=='__main__':
 m,b,d,p,grid=make()
 st=Skin(d)
 print('bones',len(b.names),len(grid.springs))
 s=corrections(d,p,True)
 used=np.bincount(st.I[st.w>0],minlength=len(b.names))
 print('no deform',[(n,int(l))for n,l in zip(b.names,used)if l<3])
 print(shape_weights(p))
 for mul in [.0,.5,.85,1.,1.16]:
  spread(p,grid,mul)
  T=bound(st,p,s)
  print(mul,*[status(st,T,i)for i in range(1)])
  save_v(st,T,'fl'+str(round(mul*100)))
