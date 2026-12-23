"""Rest skeleton, coordinate frames, pose algebra. All authored in mm. Axes +X left, -Y forward, Z up."""
from basis_h import *
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import CubicSpline
import scipy.sparse as sp
E=np.eye(3);X,Y,Z=E
SIDE=['L','R']
FNAMES='thumb index middle ring pinky'.split()
CNAMES='拇指 食指 中指 无名指 小指'.split()
def rot(axis,deg):
 return Rot.from_rotvec(unit(np.array(axis,dtype=float))*math.radians(deg)).as_matrix()
def axis_frame(a,normal):
 y=unit(a);x=unit(np.cross(y,normal));z=unit(np.cross(x,y))
 return np.stack([x,y,z],1)
def xy(a,b):return axis_frame(b,np.cross(a,b))
def aim(a,b):
 a=unit(a);b=unit(b);ax=np.cross(a,b);c=a@b
 if c<-.999999:return rot(np.cross(a,X if abs(a[0])<.7 else Y),180.)
 return rot(ax,math.degrees(math.atan2(length(ax),c)))
def rs(R,g):
 return Rot.from_rotvec(Rot.from_matrix(R).as_rotvec()*g).as_matrix()
def euler(x=0,y=0,z=0):return Rot.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def steps(s):return np.array([s,1.,1.])
def angle(a,b,axis):
 a=unit(a-axis*(a@axis));b=unit(b-axis*(b@axis))
 return math.degrees(math.atan2(np.cross(a,b)@axis,a@b))
def skew(v):
 x,y,z=v;return np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
class Skeleton:
 def __init__(self):
  self.names=[];self.B={};self.tip={};self.P={};self.a={};self.cat={};self.curl={};self.n={}
 def bone(self,k,pos,tip,parent=None,target=Y,group='spine'):
  assert k not in self.P and (not parent or parent in self.P),k
  self.P[k]=parent
  self.a[k]=p=np.array(pos,dtype='d');self.tip[k]=t=np.array(tip,dtype='d')
  self.B[k]=axis_frame(t-p,target)
  assert np.linalg.det(self.B[k])>.999999 and length(t-p)>.15,k
  self.cat[k]=group;self.n[k]=len(self.names);self.names.append(k)
  return k
 def d(self,k):return self.tip[k]-self.a[k]
 def addhands(self,m,sides):
  sel=dict(np.load(TMP/'masks.npz'))
  for ss in sides:
   sg=1 if ss=='L' else -1
   suf='.'+ss;name='03 手'+suf;v=m[name]['v'];wrist=self.a['hand'+suf]
   for i,(key,cn) in enumerate(zip(FNAMES,CNAMES)):
    use=sel[name+'|'+cn]>.05;data=v[use];d=np.linalg.eigh(np.cov(data.T))[1][:,-1];d*=-np.sign(d[2])
    cen=data.mean(0);T=-(data-cen)@d;T-=T.min()
    point=cen+d*((data-cen)@d).max()
    hand=steps(sg);nail=unit(np.array([.523,-.822,.264])*hand)
    if i==0:nail=unit(np.array([-.63,-.762,.081])*hand)
    nail=unit(nail-(d@nail)*d)
    width=np.cross(d,nail)
    def section(t):
     u=data[abs(T-t)<2.77]
     pos=point-t*d
     if len(u)>5:
      pos+=width*np.mean(bounds((u-pos)@width))+nail*np.mean(bounds((u-pos)@nail))
     return pos
    tip=section(2.)+d*1.85
    dis,mid=[(19.6,40.3),(19.55,41.74),(20.95,45.79),(19.68,41.52),(16.81,34.32)][i]
    extent=[75.2,72.7,78.42,73.96,59.8][i]
    top=section(dis);prox=section(mid)
    kn=section(T.max()-7.)-d*(extent-T.max()+7.)
    if i==0:
     kn=np.array([345 if sg>0 else -346.5,2.7,870.])
    if i==3 and sg==1:
     ring=m['04 暗银戒 · 左手无名指']['v']
     c=ring.mean(0);a=np.linalg.eigh(np.cov(ring.T))[1][:,0]
     a*=np.sign(a@d)
     kn=c-a*((c-kn)@a);prox=c+a*((prox-c)@a)
    joints=[kn,prox,top,tip]
    prior='hand'+suf
    for j,(a,b) in enumerate(zip(joints,joints[1:])):
     prior=self.bone(f'{key}.0{1+j}'+suf,a,b,prior,nail,'digits')
    self.curl[key+suf]=(point,d,nail,width,extent,mid,dis)
 def core(self,m):
  self.bone('root',[0,0,0],[0,-181,0],None,Z,'root')
  P=[[0,10,877],[0,6,969],[0,-3,1102],[0,2,1220],[0,20,1355],[0,17,1420],[0,14,1597]]
  k='root'
  for a,b,key in zip(P,P[1:],'hips spine chest upper_chest neck head'.split()):
   k=self.bone(key,a,b,k,Y,'root' if key=='hips' else 'spine')
  for ss,sg in zip(SIDE,[1,-1]):
   suf='.'+ss
   def side(x,y,z):return np.array([x*sg-(.85 if sg>0 else 1.5),y,z])
   H,Eb,Wr,Kn=side(129,24.,1285),side(222.5,32.,1096),side(341.7,.6,900),side(376.,-13.,832.)
   c=self.bone('clavicle'+suf,side(34,16,1306),H,'upper_chest',Z,'arms')
   c=self.bone('upper_arm'+suf,H,Eb,c,Y,'arms')
   c=self.bone('forearm'+suf,Eb,Wr,c,Y,'arms')
   c=self.bone('forearm.roll'+suf,Eb*.62+Wr*.38,Wr,c,Y,'arms')
   self.bone('hand'+suf,Wr+unit(Wr-Eb)*13.6,Kn,c,steps(sg)*[.51,-.814,.291],'arms')
   hip,kne,ank,ball,toe=side(77.6,10.,877.),side(86.,1.,523.),side(116.4,36.,95.),side(121.5,-82.,39.),side(124.,-153.,32.)
   c=self.bone('thigh'+suf,hip,kne,'hips',Y,'legs')
   c=self.bone('shin'+suf,kne,ank,c,Y,'legs')
   c=self.bone('foot'+suf,ank,ball,c,Z,'legs')
   self.bone('toe'+suf,ball,toe,c,Z,'legs')
  self.addhands(m,SIDE)
  return self
class Pose:
 """L is a local angular difference expressed in rest world axes, D in rest mm. M and T are rest->pose skinning transforms."""
 def __init__(self,b,l=None,d=None):
  self.b=b;self.L={} if l is None else dict(l);self.D={} if d is None else dict(d);self.M={};self.T={};self.sets()
 def copy(self):return Pose(self.b,self.L,self.D)
 def set(self,k,L=None,D=None,world=False):
  b=self.b;p=b.P[k];M=self.M[p] if p else E;t=self.T[p] if p else np.zeros(3)
  if L is not None:self.L[k]=M.T@L if world else L
  if D is not None:self.D[k]=D
  self.M[k]=A=M@self.L[k] if k in self.L else M
  r=b.a[k];self.T[k]=t+(M-A)@r
  if k in self.D:self.T[k]+=M@self.D[k]
  return self
 def sets(self):
  for k in self.b.names:self.set(k)
  return self
 def global_set(self,k,R):return self.set(k,R,world=True)
 def at(self,k,where=None):
  return (self.b.a[k] if where is None else np.asarray(where))@self.M[k].T+self.T[k]
 def end(self,k):return self.at(k,self.b.tip[k])
 def pose_at(self,k,p,R=None):
  self.set(k,R,world=True)
  p0=self.b.P[k];par=self.M[p0] if p0 else E
  return self.set(k,D=self.D.get(k,0.)+par.T@(p-self.at(k)))
 def angles(self):
  return {k:Rot.from_matrix(self.b.B[k].T@m@self.b.B[k]).as_quat(scalar_first=True,canonical=True) for k,m in self.L.items()}
 def locations(self):return {k:self.b.B[k].T@x*.001 for k,x in self.D.items()}
 def mix(self,other,f):
  L={};D={}
  for k in set(other.L)|set(self.L):
   a=self.L.get(k,E);b=other.L.get(k,E);L[k]=a@rs(a.T@b,f)
  for k in set(other.D)|set(self.D):D[k]=self.D.get(k,np.zeros(3))*(1-f)+other.D.get(k,np.zeros(3))*f
  return Pose(self.b,L,D)
 def arm_ik(self,ss,wrist,pole,goal,twist=0.,wrist_split=1.,upperRoll=0.):
  suf='.'+ss;b=self.b
  u='upper_arm'+suf;f='forearm'+suf;r='forearm.roll'+suf;h='hand'+suf
  par=self.M[b.P[u]];self.set(u);src=self.at(u)
  elbow,wr=two_link(src,wrist,pole,length(b.d(u)),length(b.a[h]-b.a[f]))
  U=rot(elbow-src,upperRoll)@aim(par@b.d(u),elbow-src)@par
  self.global_set(u,U)
  F=aim(U@b.d(f),wr-elbow)@U;self.global_set(f,F)
  if goal is not None:
   wn=unit(wr-elbow)
   opt=aim(goal@b.d(h),wn)@goal
   ref=aim(F@b.d(h),wn)@F
   spin=angle(ref@b.B[h][:,2],opt@b.B[h][:,2],wn)
   twist+=wrist_split*spin
  self.global_set(r,rot(wr-elbow,twist)@F)
  self.global_set(h,goal if goal is not None else self.M[r])
  return self
 def leg_ik(self,ss,pos,pole,ori=E):
  u='thigh.'+ss;f='shin.'+ss;k='foot.'+ss;b=self.b
  self.set(u);hip=self.at(u);knee,foot=two_link(hip,pos,pole,length(b.d(u)),length(b.d(f)))
  self.global_set(u,aim(ori@b.d(u),knee-hip)@ori)
  self.global_set(f,aim(ori@b.d(f),foot-knee)@ori)
  self.global_set(k,ori);self.set('toe.'+ss);return self
 def write(self,path):
  writej(path,dict(L=self.L,D=self.D))
 @classmethod
 def read(cls,b,path):
  v=readj(path)
  return cls(b,*[{k:np.array(r)for k,r in v[t].items()}for t in ['L','D']])
def two_link(a,c,pole,u,v):
 length0=length(c-a);dist=np.clip(length0,abs(u-v)+.0001,u+v-.0001)
 axis=(c-a)/length0;ap=pole-a;h=(u*u+dist**2-v*v)/(2*dist)
 return a+h*axis+math.sqrt(max(0.,u*u-h*h))*unit(ap-(axis@ap)*axis),a+dist*axis
if __name__=='__main__':
 b=Skeleton().core(read('H'))
 for k in b.names:
  if not k.endswith('.R'):print(k,b.a[k].round(1),b.tip[k].round(1),round(length(b.d(k)),2))
