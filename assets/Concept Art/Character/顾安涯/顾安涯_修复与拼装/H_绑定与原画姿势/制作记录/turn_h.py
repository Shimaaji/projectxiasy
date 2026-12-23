"""Planted turn. The forearms, eyes and clavicles lead an asymmetric shift and a soft return.
The feet are planted throughout and the secondary motion is a response to measured movement.
"""
from timing_h import *
from scipy.interpolate import CubicHermiteSpline
@lru_cache(None)
def flowing(seq):
 c=np.asarray(seq,float)
 dx=np.diff(c[:,0])[:,None];slope=np.diff(c[:,1:],axis=0)/dx
 d=np.zeros_like(c[:,1:])
 d[1:-1]=.84*(slope[1:]*dx[:-1]+slope[:-1]*dx[1:])/(dx[1:]+dx[:-1])
 # Ease near reversals, keeping shoulders slightly ahead of the hips.
 d[1:-1]*=np.where(slope[1:]*slope[:-1]<0.,.32,1.)
 return CubicHermiteSpline(c[:,0],c[:,1:],d,axis=0)
def turn_ctrl(i):
 # progression, weight in mm, hip orientation, rise; first and last samples at rest.
 keys=((1,0,0,0),(8,0,0,0),(10,0,0,0),(20,-.26,-16.,-1.65),(26,-.22,-13.,-4.4),(37,.94,52.,-1.7),(42,1.,58.,0.),(53,.81,46.,-.61),(60,.57,28.,-4.5),(72,-.92,-58.,-.26),(77,-.96,-64.,1.),(89,-.69,-45.,-.96),(103,.19,15.,-.76),(111,.106,8.,-.25),(124,.0,0.,.0),(131,.0,0.,.0),(145,0.,0.,0.))
 return flowing(keys)(max(1.,min(145.,i)))
def leg_turn(p,s,ank,knee,yaw):
 pos=np.array(ank);hip=p.at('thigh.'+s);X=hip[0]*.52+pos[0]*.48
 pole=hip+np.array([knee,-421.,-353.])
 p.leg_ik(s,pos,pole,rot(Z,yaw))
def turn(i,b,g,strong=1.,spread0=.36):
 a,dx,sink=turn_ctrl(i)
 a0,_,_=turn_ctrl(i+.42)
 lead,_,_=turn_ctrl(i+3.)
 gaze,_,_=turn_ctrl(i+6.)
 trail,_,_=turn_ctrl(i-3.5)
 after,_,_=turn_ctrl(i-6.5)
 p=Pose(b)
 # Slight counterweight in the standing leg. The tilt prevents the planted foot from drifting.
 tilt=.045*dx
 p.set('hips',euler(.5,.0+tilt,19.*a),[dx,3.1*abs(a),-12.5+sink]).sets()
 leg_turn(p,'L',[124.,13.,95.],41.,6.8)
 leg_turn(p,'R',[-126.,64.,95.],-37.,-8.1)
 p.set('spine',euler(.6-.4*a,-tilt*1.37,-1.3*a+1.68*(lead-a0)))
 p.set('chest',euler(-.2,-.32*a,1.12*lead))
 p.set('upper_chest',euler(-.22,.6*lead,4.35*lead))
 p.set('neck',euler(-.42+.37*gaze,.7*gaze,-3.0*lead+2.5*(gaze-lead)))
 p.set('head',euler(.58-1.22*gaze,-2.75*gaze-.77,-4.46*gaze+5.35*(gaze-a)))
 # A forward floor-facing arc and modest delay in the wrists.
 p.sets()
 for s,sg in zip(SIDE,[1.,-1.]):
  suf='.'+s
  a1=trail-a;w=after-trail
  p.set('clavicle'+suf,euler(0.,sg*1.34,-sg*1.1+2.2*a1))
  p.set('upper_arm'+suf,euler(-2.33+sg*(9.1*a1+1.61*a),sg*(12.4+2.1*sg*a-4.*abs(a1)),.4*a1))
  p.set('forearm'+suf,euler(-10.4+3.96*w*sg+1.31*sg*a,sg*1.78,1.*a1))
  p.set('forearm.roll'+suf,rot(b.d('forearm'+suf),sg*(-9.8+4.4*sg*a+5.*w)))
  p.set('hand'+suf,euler(2.4+8.5*w*sg,sg*(2.5+4.*abs(w)),.0))
  fingers(p,s,[(11,9,13,-1),(12+3*w,19,12,6),(16,22,13,2),(19,27+4*w,18,-2),(25,31,18,-6)])
 spread(p,g,spread0)
 return p.sets()
def clip2(b,g):return [turn(i,b,g) for i in range(1,146)]
def contact_test(d,g,c,seq,n=3,save=False,cyc=True,verbose=False):
 states,A=with_motion(g,seq,cyc);stats(seq,g,A)
 st=Skin(d);log={};worst={}
 for i,q in enumerate(states):
  if i%n:continue
  t=bound(st,q,c)
  if save:save_v(st,t,'turn'+str(i+1))
  r=status(st,t)
  if verbose:print(i+1,*[q.at('hand.'+s).round().astype(int) for s in SIDE],r)
  for a,b,h,x in r:
   if (a,b) not in log:log[a,b]=[]
   log[a,b].append(i+1)
   if h>worst.get((a,b),(-1,))[0]:worst[a,b]=(h,i+1,x)
 for k,t in log.items():print(k,'n',len(t),'first',t[0],'last',t[-1],'worst',worst[k])
 return states,A
if __name__=='__main__':
 m,b,d,p,g,c=data();seq=clip2(b,g)
 contact_test(d,g,c,seq,int(sys.argv[1]),'save'in sys.argv,verbose='all'in sys.argv)
