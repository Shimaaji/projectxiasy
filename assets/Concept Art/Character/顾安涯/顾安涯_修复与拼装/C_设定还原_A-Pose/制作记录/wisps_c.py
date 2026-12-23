from heel_c import *
from tresses_gu import make_lock
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from pack_gu import pack,locks,scalp,decorate
ORIG='C_发色'
def frontfield(m):
 # Depth of the actual swept hair, face and uniform, evaluated in orthographic design space.
 keys=[k for k,a in m.items() if not k.startswith(('02 ','03 ','04 ','06 ','11 ','12 ','13 '))]
 v,q,_=m.flatten(keys);x,d,t=proj(v).T;scale=2.5
 p=xyz((x+200.)*scale-.5,t*scale-.5,-d)
 i,z,b=zrender(np.ascontiguousarray(p),tris(q),1000,1340)
 dep=np.where(i>=0,-z,500.)
 def field(x,t):
  return dep[np.clip(np.rint(t*scale-.5).astype(int),0,len(z)-1),np.clip(np.rint((x+200.)*scale-.5).astype(int),0,999)]
 return field
def polish_line(ideal,maxd,wt,spacing=1.):
 # Cubic fairness energy with a clearance envelope. Curves remain continuous from root to tip.
 n=len(ideal);I=np.eye(n)
 d2=np.diff(I,n=2,axis=0)/(spacing**2)
 d3=np.diff(I,n=3,axis=0)/(spacing**3)
 F=(10.5**4)*d2.T@d2+(10.4**6)*d3.T@d3
 H=F+np.diag(wt)
 sol=np.linalg.solve(H,wt*ideal)
 for i in range(18):
  active=np.nonzero(sol>maxd-.24)[0]
  if not len(active):break
  add=np.zeros(n);add[active]=min(12.*(1.6**i),9800.)
  last=sol.copy();sol=np.linalg.solve(H+np.diag(add),wt*ideal+add*(maxd-.12))
  if np.linalg.norm(sol-last)<.001:break
 return sol
def glint(m,dep,key,side,des,depth,tag=8,kind='sidefine',width=12,rows=68,verbose=False):
 # Drawing stations give the front arc, the twist and half span. Depth is independently shaped.
 A=np.asarray(des,float);ti=A[:,0];t=np.linspace(ti[0],ti[-1],rows)
 x=CubicSpline(ti,A[:,1],bc_type='natural')(t)*side
 w=PchipInterpolator(ti,A[:,2])(t)
 r=PchipInterpolator(ti,A[:,3])(t)
 ang=np.radians(PchipInterpolator(ti,A[:,4])(t))*side
 phi=np.arange(width)*np.pi*2/width
 tx=w[:,None]*np.cos(phi)
 ty=r[:,None]*np.sin(phi)
 X=x[:,None]+tx*np.cos(ang)[:,None]-ty*np.sin(ang)[:,None]
 dz=tx*np.sin(ang)[:,None]+ty*np.cos(ang)[:,None]
 span=X-x[:,None]
 D=np.array(depth,dtype=float)
 base=CubicSpline(D[:,0],D[:,1],bc_type='natural')(t)
 upper=np.min([dep(X+u,t[:,None]+v)-dz for u in [-.46,0,.46] for v in [-.7,.0,.7]],axis=(0,2))-.46
 upper=np.minimum(upper,base+6.5)
 ideal=np.minimum(base,upper-.75)
 limit=polish_line(ideal,upper,np.full(len(t),.49),t[1]-t[0])
 c=np.minimum(upper-.08,limit)
 if verbose:print(key,'range',np.percentile(c-base,[0,50,100]).round(2),'step',np.abs(np.diff(c,2)).max().round(2),'depth',np.rint(c[::8]).astype(int))
 z=np.broadcast_to(t[:,None],X.shape)
 g=fromproj(xyz(X,c[:,None]+dz,z).reshape(-1,3)).reshape(rows,width,3)
 make_lock(m,key,g,kind,side,'长鬓发' if kind=='sidefine' else '外发',stripe=tag)
 a=m[key];a['guide']=True;a['high_id']=8 if side==1 else -6
 a['atlas']=ORIG;a['flowUV']=a['flowfield'][a['q']]
 a['ao']=np.zeros((len(a['v']),2))
 update(a)
 return a
def drifts(m,verbose=False):
 dep=frontfield(m)
 # Each lifted accent has its own arc. Two on the viewer's left, one on the far side.
 depth=[(104,-77.3),(136,-74),(173,-65),(212,-53.2),(240,-43.9),(272,-40),(307,-46.5),(345,-56),(372,-72.8),(413,-110.),(440,-126.8),(480,-136.)]
 glint(m,dep,'26 拂肩外丝.R',-1,[
   (107.,76.,.27,.21,14.),(146.,89.7,1.52,.79,24.),(188.,96.8,2.37,1.19,34.),(221.,96.7,2.76,1.24,14.),
   (265.,89.6,2.19,1.16,-24.),(316.,82.7,2.35,1.4,-24.),(353.,80.,2.54,1.45,9.),(384.,78.1,2.87,1.71,32.),
   (414.,78.9,2.91,1.37,21.),(440.,81.4,2.18,1.11,-14.),(455.,85.1,1.36,.84,-24.),(466.,92.7,.206,.157,-16.)],
   depth,8,verbose=verbose)
 glint(m,dep,'26 拂肩外丝.L',1,[
   (119.,83.,.23,.18,25.),(149.,93.7,1.89,.85,9.),(185.,97.1,2.14,.91,2.),(213.,94.6,2.28,1.12,-12.),
   (256.,89.2,2.5,1.34,-9.),(292.,83.,2.41,1.37,32.),(340.,76.5,2.79,1.63,38.),(387.,78.7,2.07,1.35,-28.),
   (426.,78.9,2.33,1.41,8.),(446.,80.7,1.43,.91,24.),(458.,85.1,.186,.138,4.)],
   depth,8.4,verbose=verbose)
 dep=frontfield(m)
 glint(m,dep,'26 掠肩短梢.R',-1,[
   (142.,91.5,.266,.196,-16.),(178.,99.2,1.68,.77,22.),(216.,102.9,1.72,1.05,39.),(256.,99.,1.62,.98,7.),
   (283.,94.5,2.11,.9,-7.),(332.,83.3,1.83,1.07,-16.),(368.,80.9,1.6,.87,12.),(403.,81.5,1.54,.87,21.),
   (428.,85.,1.12,.7,-5.),(440.2,94.1,.166,.127,-15.)],
   depth,8.9,rows=63,verbose=verbose)
 # The two brow corners break into individual tapered ribbons in the head sheet.
 dep=frontfield(m)
 key='22 眉梢细缕.L'
 a=glint(m,dep,key,1,[
  (89.,21.3,.238,.16,18.),(114.,31.3,1.92,1.09,24.),(138.,38.,2.78,1.49,8.),(158.,38.9,2.64,1.43,-14.),
  (176.,36.4,2.16,1.42,-32.),(189.,30.4,1.72,.97,-27.),(196.,25.7,1.271,.83,-3.),(202.6,19.7,.16,.124,19.)],
  [(87,-92.1),(113,-101.1),(147,-108.2),(172,-104.3),(185,-99.2),(197,-94.),(205,-88.)],
  10.3,kind='accent',rows=39,verbose=verbose)
 a['zone']='刘海';a['high_id']=25
 key='22 眉梢细缕.R'
 a=glint(m,dep,key,-1,[
  (95.,28.,.23,.14,-15.),(115.,36.6,2.1,1.2,-13.),(143.,44.8,3.22,1.23,23.),(171.,48.,2.4,1.14,26.),
  (182.,47.8,1.68,.94,7.),(192.,45.5,1.19,.74,11.),(200.9,41.3,.147,.126,14.)],
  [(88.,-92.),(119.,-110.8),(146.,-113.),(174.,-112.7),(189.,-111.2),(201.,-96.)],
  9.85,kind='accent',rows=41,verbose=verbose)
 a['zone']='刘海';a['high_id']=22
 return m
def refresh(m):
 # Recompute the longitudinal UV from the final length of each ring stack. Do not scale any head UV.
 for k,a in m.items():
  if a['mat']!='hair':continue
  if a['kind']=='inner':a['charts']=scalp(a);continue
  h,w=a['rows'],a['cols'];v=a['v'][:w*h].reshape(h,w,3)
  c=v.mean(1)
  axis=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
  a['length']=float(axis[-1])
  a['flowfield'][:h*w,1]=np.repeat(1-axis/axis[-1],w)
  a['charts']=locks(a)
 stats=pack(m,ORIG)
 for a in m.values():
  if a['mat']=='hair':decorate(a)
 writej(D/'03_发束重排UV.json',stats)
 return m
def make():
 m=Model().load('line')
 drifts(m,True)
 inspect_all(m)
 m.dump('decor',False)
 refresh(m)
 m.dump('locks',False)
if __name__=='__main__':make()

