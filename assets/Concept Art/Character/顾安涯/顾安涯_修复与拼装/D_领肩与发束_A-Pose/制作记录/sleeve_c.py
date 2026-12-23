from figure_c import *
from digits_b import JOINTS,DORSAL,TIPS,knuckles
WR=np.array([241.3,4.45,636.4])
AX=unit(np.array([.492,-.147,-.865]))
def wrist(p,a,kind='coat',turn=56.,artic=22.):
 x,y,z=p.T;sign=np.sign(x)
 v=xyz(abs(x),y,z)
 s=(v-WR)@AX
 if kind=='coat':
  amount=turn*R(s,-178.,-83.)*R(abs(x),104.,133.)
 elif kind=='hands':
  amount=turn+(artic-turn)*R(s,-4.2,39.)
 else:
  amount=np.full(len(p),turn)
 vec=np.radians(amount)[:,None]*AX
 rotation=Rotation.from_rotvec(vec)
 # A broad shoulder-to-wrist motion opens the hand in the reference A-pose.
 pos=rotation.apply(v-WR)+WR
 S=R(s,-156.,-44.)*R(abs(x),106.,144.)
 pos[:,0]+=S*2.84
 pos[:,2]+=S*4.76
 if kind=='coat':
  a['coatAngle']=vec*xyz(sign*0+1.,sign,sign)
 return pos*xyz(sign,x*0+1,x*0+1)
def handmodel(m,turn=59.,artic=17.):
 for k,a in m.items():
  t=a['mat']
  if t in ('hands','ivory','coat') or k.startswith('09 袖扣'):
   a['v']=wrist(a['v'],a,t,turn,artic)
   update(a)
 return m
def fingertips(a,side):
 # Open the fan of the fingers to match the A-pose. Use a geodesic mask at each palm crease.
 mask=knuckles(a);p=a['v'];ref=a['paintRest']*[side,1.,1.]
 tips=cKDTree(ref).query(TIPS)[1]
 target=np.array([[319.9,857.2],[374.3,893.7],[398.7,892.4],[410.25,873.2],[412.91,844.2]])
 if side<0:target+=np.array([[.32,1.8],[1.7,.3],[1.2,.3],[1.1,.9],[1.71,.34]])
 dv=np.zeros_like(p)
 for i,(j,w) in enumerate(zip(tips,mask)):
  x,d,t=proj(p[[j]])[0]
  wt=R(np.linalg.norm(p-p[j],axis=1),[52,55,63,57,45][i],4.)**.964
  f=np.array([(side*target[i,0]-x)/KX,0.,(t-target[i,1])/KX])
  dv+=f*(w*wt)[:,None]
 a['v']=p+lap(dv,a['q'],.24,2)
 update(a)
def slice_data(a,center,axis,radius=9.6):
 v=a['v'];q=a['q']
 e=np.stack([q,np.roll(q,-1,1)],2).reshape(-1,2)
 h=(v-center)@axis
 j=e[(h[e[:,0]]<0)&(h[e[:,1]]>=0)]
 r=(h[j[:,0]]/(h[j[:,0]]-h[j[:,1]]))[:,None]
 p=v[j[:,0]]*(1-r)+v[j[:,1]]*r
 p=p[np.linalg.norm(p-center,axis=1)<radius]
 return p
def fingerscan(m,s=839.):
 a=m['03 手.L']
 # Four passes refine the ring frame around the proximal phalanx.
 ini=fromproj(np.array([[386.+.63*(s-833.),-3.2+.433*(s-833.),s]]))[0]
 axis=unit(np.array([.508,.33,-.794]))
 def fit(c,u):
  p=slice_data(a,c,u,7.21)
  if len(p)<5:raise ValueError(('section',len(p)))
  x=unit(np.cross(u,[0,1,0]));y=np.cross(u,x)
  a2,b=((p-c)@np.stack([x,y]).T).T
  t=np.linalg.lstsq(np.stack([a2,b,a2*0+1.],1),a2*a2+b*b,rcond=None)[0]
  return c+.5*t[0]*x+.5*t[1]*y
 for i in range(5):
  ini=fit(ini,axis)
  delta=fit(ini+2.39*axis,axis)-fit(ini-2.39*axis,axis)
  axis=unit(axis+.45*unit(delta))
 return ini,axis
def band(m,s=835.24,pad=.134):
 # Rounded dark silver band, with a concentric groove and filleted inner lips.
 a=m['03 手.L'];r=m.pop(RING) if RING in m else m.pop(BAND)
 cen,u=fingerscan(m,s)
 n=unit(np.cross(u,[0,1,0]));b=np.cross(u,n)
 pts=np.concatenate([slice_data(a,cen+h*u,u,6.98) for h in np.linspace(-1.56,1.56,9)])
 x,y=((pts-cen)@np.stack([n,b]).T).T
 rad=np.hypot(x,y);phi=np.arctan2(y,x)
 # Fit a slightly oval metal band. All rings of the bevel share exactly the same offset.
 fit=np.c_[np.ones(len(x)),np.sin(2.*phi),np.cos(2.*phi),np.sin(phi),np.cos(phi)]
 param=np.linalg.lstsq(fit,rad,rcond=None)[0]
 residual=rad-fit@param
 param[0]+=np.max(residual)+pad
 t=(np.arange(44)*2.*np.pi/44.)
 R0=param[0]+param[1]*np.sin(2.*t)+param[2]*np.cos(2.*t)+param[3]*np.sin(t)+param[4]*np.cos(t)
 radial=np.cos(t)[:,None]*n+np.sin(t)[:,None]*b
 profile=[(-1.46,.18),(-1.42,.58),(-1.3,.79),(-1.12,.87),(-.83,.87),(-.74,.807),(-.61,.807),(-.535,.87),(.31,.897),(1.11,.865),(1.32,.79),(1.43,.58),(1.46,.18),(1.34,.063),(1.18,0.),(-1.19,0.),(-1.345,.062)]
 r['v']=np.concatenate([cen+h*u+(R0+d)[:,None]*radial for h,d in profile])
 r['moveCenter']=cen
 r['axis']=u.tolist()
 r['paintRest']=r['v'].copy()
 r['ringCenter']=cen.tolist()
 update(r)
 m[BAND]=r
 return r
def printband(m):
 import igl
 r=m[BAND];p=r['v'];c=p.mean(0);axis=r['axis']
 print('seat',proj(c[None])[0].round(2),'axis',np.round(axis,2))
 for k in ('03 手.L',):
  a=m[k];d=igl.point_mesh_squared_distance(p,a['v'],tris(a['q']))[0]
  print('band distance mm',np.sqrt(np.percentile(d,[0,1,50,99]))*K*1000)
def design():
 src=source()
 for a in src.values():
  if a['mat'] in ('brass','porcelain'):a['pigment']=a['v'].copy()
 m=figure(handmodel(src))
 for lab,sign in [('L',1),('R',-1)]:fingertips(m['03 手.'+lab],sign)
 band(m)
 return m
def glove_report(m):
 for k,a in m.items():
  if k in ('09 袖扣 1.L','09 袖扣 2.L','07 衬衣袖口.L',BAND):
   print(k,proj(a['v']).mean(0).round(2))
  if k=='03 手.L':
   x,d,t=proj(a['v']).T;i=cKDTree(a['paintRest']).query(TIPS)[1]
   print('tips',np.round(xyz(x,d,t)[i],2))
def hands_only(m):
 return Model({k:a for k,a in m.items() if k in ('03 手.L','07 衬衣袖口.L','03 手.R','07 衬衣袖口.R',BAND,CNAME) or k.startswith('09 ')})
def glance(m,s='w'):
 v,q,i=hands_only(m).flatten()
 for a in (0,60,-70):
  save(s+str(a),show(v,tris(q),580,603,a,0,(263,-6,613),190))
if __name__=='__main__':
 m=design();printband(m)
 glove_report(m)
 inspect_all(hands_only(m))
 m.dump('wrist',False)
 glance(m)

