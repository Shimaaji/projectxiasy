"""Pose-dependent supports and inertial response."""
from move_j import *
from follow_i import adjusted,fixknees,lowfeatures,SCALE,lowpass,delay,torsion
from bands_i import cohere
def lapels(z,P,L,amount=1.):
 # Ease the blazer out and up as the thigh carries the front folds onto the lap.
 for key,block in z['controls'].items():
  if block['s']!='jacket':continue
  x,y=space(block['rad'][:2])
  radius=1. if key.endswith('02')else .32
  a=lowpass(L[:,0,0],.62,False);b=lowpass(L[:,1,0],.62,False)
  c=.5+.5*x
  beta=R(c*a+(1.-c)*b,.78,1.25)
  lateral=R(-y,-.23,.61)
  mult=amount*radius*beta*lateral
  for p,u in zip(P,mult):
   p.set(key,D=p.D[key]+vec(x*13.,-13.+y*9.,19.)*u)
 return P
def pendulum(z,P,A,L,profile=1.,breeze=1.):
 # Estimate gravity direction in the shoulder frame. Integrate a damped angular response down the
 # back locks. The collars and jacket carry the first two sections. The ends follow later.
 C=space([p.M['upper_chest']for p in P])
 lean=np.arctan2(C[:,2,1],C[:,2,2])
 bank=np.arcsin(-C[:,2,0])
 Gz=space([p.at('hips')[2]for p in P])
 vz=lowpass(np.gradient(Gz)*.03,.57,False)
 az=lowpass(np.gradient(vz)*30./9.81,.66,False)
 # Dynamic pressure on descent, and loss of downward tension in free fall.
 def air(a):
  return np.tanh(.104*np.minimum(vz,0.)**2+.58*np.maximum(0.,-az-a))
 def cushion(x,tau,damping):
  return torsion(x,False,tau,damping)
 fall=cushion(air(.08),185.,18.)
 relax=cushion(air(.04),312.,23.)
 down=np.maximum(0.,lean-.047)
 turn=.87*cushion(down*(1.-.30*fall),180.,19.)+.13*down
 roll=cushion(bank,166.,15.)
 for side in range(11):
  vec0=None;tot=np.zeros((len(P),3))
  for i in range(1,9):
   key=f'locks.{side:02}.{i:02}'
   b=z['controls'][key]
   base=space(b['p'])*1000.
   x=b['rad'][0];q=abs(x);h=(1306.-base[2])/486.
   if vec0 is not None:
    # Slowly turn each rest edge toward gravity without scaling it.
    D=base-vec0
    mid=(base+vec0)*.5
    span=(1306.-mid[2])/486.
    u=delay(turn[:,None],max(0.,span*2.25-.43),False)[:,0]
    u=u-.5*((u-down-.017)+np.sqrt((u-down-.017)**2+.00075))
    curl=profile*(.98-.086*q**2)*R(span,.125,.50)
    ang=-curl*u
    roll0=-.39*curl*roll
    z_=D[1]*np.sin(ang)+D[2]*np.cos(ang)
    tot[:,0]+=z_*np.sin(roll0)+D[0]*(np.cos(roll0)-1.)
    tot[:,1]+=D[1]*np.cos(ang)-D[2]*np.sin(ang)-D[1]
    tot[:,2]+=z_*np.cos(roll0)-D[0]*np.sin(roll0)-D[2]
   vec0=base
   # A small left / right phase difference follows a staggered landing.
   lag=delay(fall[:,None],.1+h*(1.6+.09*x),False)[:,0]
   air0=breeze*lag*h**1.66
   delta=tot.copy()
   delta[:,0]+=x*17.*air0
   delta[:,1]+=61.*air0
   delta[:,2]+=air0*(8.+air0*13.)
   for p,v in zip(P,delta):p.set(key,D=p.D[key]+v)
 for key,b in z['controls'].items():
  if b['s']!='pleat':continue
  x,y=b['rad'][:2];r=int(key[-2:]);h=r*.25
  gust=delay(relax[:,None],.38+h*.63+x*.16,False)[:,0]*breeze
  fan=gust*h**1.87*(18.4+3.*y-1.8*x)
  u=R(.5*(L[:,0,0]*(1.+x)+L[:,1,0]*(1.-x)),.43,1.25)*R(-y,0.,1.)
  dz=fan*(.59+.23*u+.14*y)
  step=np.stack([x*fan,y*fan*(1.-.64*u),dz],axis=1)
  for p,v in zip(P,step):p.set(key,D=p.D[key]+v)
 return P
def support(z,seq,kind):
 A,L,F=lowfeatures(seq,False)
 P=adjusted(z,seq,False)
 return pendulum(z,lapels(z,P,L,.74),A,L)
def action(z,b,kind):
 seq=blocktrace(kind,b)
 P=support(z,seq,kind)
 Y=cohere(z['controls'],solve(z['controls'],world(seq),30.,False),0)
 from back_j import pressure
 Q=pressure(z,P,Y)
 np.save(TMP/('support_'+kind+'.npy'),Q)
 return seq,P,Y