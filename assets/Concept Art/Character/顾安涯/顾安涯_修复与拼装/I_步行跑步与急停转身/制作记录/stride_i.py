"""Cyclic root travel. The working frame is in mm, time in native 30 fps frames."""
from actor_i import *
GAIT={'walk':(32,1220.,.594,270.,63.),'run':(20,2010.,.34,182.,64.)}
def shape(a):return np.round(a,2).tolist()
def travelling(kind):
 n,d,c,lead,width=GAIT[kind]
 return d/n
@lru_cache(None)
def knots(tab):
 t,y,d=np.asarray(tab).T;return CubicHermiteSpline(t,y,d)
def interp(t,*p):return float(knots(p)(max(p[0][0],min(t,p[-1][0]))))
def stride(kind,s,t):
 n,L,f,lead,width=GAIT[kind];sg=1 if s=='L'else -1
 x=width*sg;y=L*t-lead;clear=0.;yaw=sg*3.3
 if kind=='walk':
  pitch=mono(t,(0,-12.5),(.105,0.),(.305,0.),(.39,6.2),(.5,21.),(.594,42.),(.672,51.),(.757,34.),(.84,6.),(.92,-9.),(.97,-14.),(1.,-12.5))
  if t>f:
   y=interp(t,(f,L*f-lead,L),(.654,508.,-134.),(.755,285.,-3560.),(.863,-136.,-3380.),(.944,-308.,-209.),(1.,-lead,L))
   clear=interp(t,(f,0.,0.),(.661,30.,499.),(.733,50.,-45.),(.829,23.,-168.),(.904,22.,8.),(.965,12.,-313.),(1.,0.,-280.))
   x+=sg*11*wave((t-f)/(1-f)*.5)**2
   yaw+=sg*1.85*wave((t-f)/(1-f)*.5)**2
 else:
  pitch=mono(t,(0,-4.),(.052,0.),(.13,0.),(.20,7.),(.27,24.),(.34,44.),(.43,60.),(.544,68.),(.62,57.),(.74,24.),(.815,6.),(.93,-7.),(1.,-4.))
  if t>f:
   y=interp(t,(f,L*f-lead,L),(.43,654.,790.),(.513,658.,-832.),(.635,402.,-2840.),(.746,53.,-3452.),(.836,-202.,-1897.),(.918,-286.,0.),(1.,-lead,L))
   clear=interp(t,(f,0.,0.),(.43,98.,1449.),(.538,202.,235.),(.638,166.,-636.),(.746,93.,-506.),(.834,63.,-132.),(.914,40.,-459.),(1.,0.,-458.))
   x+=sg*11.*wave((t-f)/(1.-f)*.5)**2
   yaw+=sg*5.*wave((t-f)/(1.-f)*.5)**2
 return dict(x=x,y=y,yaw=yaw,pitch=pitch,clear=clear,support=t<=f)
def atfoot(Q,base=E,offset=0.):
 a,F,x=basefoot(Q['side'],Q['x'],Q['y'],Q['yaw'],Q['pitch'],Q['clear'])
 return (base@a+offset,base@F,x)
def gait_root(kind,t):
 if kind=='walk':
  return dict(dx=30.*wave(t,.052)+1.45*wave(3*t),dy=6.7*wave(2*t,.114),height=864.-11.8*crest(2*t,.11),
      yaw=-6.3*crest(t,.018),bank=-3.3*wave(t,.035),pitch=.1+1.5*wave(2*t,.02))
 h=loop((2*t)%1.,(0.,832.),(.14,803.),(.29,788.),(.41,793.),(.54,812.),(.69,840.),(.824,854.),(1.,832.))
 return dict(dx=24.6*crest(t,.162),dy=-6.25*wave(2*t,.08),height=h,yaw=-8.4*crest(t,-.077),bank=-3.6*wave(t,-.073),pitch=1.3+1.5*wave(2*t,.12))
def topmove(kind,t):
 if kind=='walk':
  return dict(lean=3.3+.93*crest(2*t,.264),tilt=2.37*wave(t,.02),yaw=6.1*crest(t,.052),nod=-1.6-.97*crest(2*t,.03),sway=.82*wave(t,.155)-.83,look=.85*crest(t,-.112))
 return dict(lean=12.35+1.5*crest(2*t,.325),tilt=3.4*crest(t,.161),yaw=9.91*crest(t,-.036),nod=-5.-1.57*crest(2*t,.056),sway=-.84-.97*crest(t,.144),look=1.56*crest(t,.108))
def upper(p,params,globalrot):
 root=p.M['root']
 aim=globalrot@euler(params['lean'],params['tilt'],params['yaw'])
 hip=p.M['hips']
 p.global_set('spine',hip@rs(hip.T@aim,.37))
 p.global_set('chest',hip@rs(hip.T@aim,.762))
 p.global_set('upper_chest',aim)
 gaze=globalrot@euler(params['lean']*.17+params['nod'],params['sway'],params['look'])
 p.global_set('neck',aim@rs(aim.T@gaze,.4))
 p.global_set('head',gaze)
 return p
def armvars(kind,t):
 if kind=='walk':
  return dict(swing=1.+16.*crest(t,.011)+.94*wave(2*t,.091),bend=16.-6.3*crest(t,.047),close=12.-3.75*wave(t),twist=-23.+4.4*crest(t,.047),wrist=-.3-3.6*wave(t,.11),curl=.09+.045*wave(t,.09),sweep=1.85)
 return dict(swing=9.8+29.5*crest(t,-.049)+1.05*wave(2*t,.069),
    bend=82.-6.4*crest(t,-.015)-3.2*wave(2*t,.205),close=14.3+.83*crest(t,-.06),twist=-23.-6.3*wave(t,-.11),wrist=-.5+3.43*wave(t,.051),curl=.55+.027*wave(t),sweep=18.8-7.1*crest(t,-.093))
def arms(p,s,g):
 sg=1 if s=='L'else -1;su='.'+s;u='upper_arm'+su;f='forearm'+su
 sw=g['swing'];be=g['bend']
 p.set('clavicle'+su,euler(.0,sg*(1.4-.079*be),sg*(-.55+.081*sw)))
 p.set(u,rot(Z,-sg*g.get('elbow',1.))@rot(X,sw)@rot(Y,sg*g['close']))
 p.set(f,rot(Z,-sg*g['sweep'])@rot(X,-be)@rot(Y,sg*3.4))
 p.set('forearm.roll'+su,rot(p.b.d(f),sg*g['twist']))
 p.set('hand'+su,euler(g['wrist'],sg*(1.0+.035*be),sg*(.052*be)))
 op=space([(9,9,11,1),(13,16,13,6),(17,22,13,2),(20,25,17,-2),(22,30,17,-6)])
 close=space([(12,14,7,1),(36,57,28,9),(40,57,33,2),(43,58,36,-2),(45,60,36,-7)])
 fingers(p,s,mix(op,close,g['curl']))
 return p
def stepvars(kind,f):
 n,d,*_=GAIT[kind];t=f/n
 root=vec(0.,-f*travelling(kind),0.)
 Q=gait_root(kind,t);up=topmove(kind,t)
 feet=[];arm=[]
 for j,s in enumerate(SIDE):
  u=(t+j*.5)%1.
  F=stride(kind,s,u)
  F['side']=s;F['y']+=root[1];feet.append(F)
  arm.append(armvars(kind,u))
 return SimpleNamespace(frame=f,root=root,az=0.,pel=Q,top=up,feet=feet,arm=arm,kind=kind)
def build(b,v):
 p=Pose(b)
 A=rot(Z,v.az);p.set('root',A,v.root)
 g=v.pel
 feet=[atfoot(F)for F in v.feet]
 yaw={s:v.feet[j]['yaw']-v.az for j,s in enumerate(SIDE)}
 if hasattr(v,'knees'):
  for k,sg in zip(SIDE,[1,-1]):
   a=yaw[k];d=sg*(a-g['yaw']);limit=14.5 if d>0 else 5.4
   softyaw=g['yaw']+sg*(2.+limit*math.tanh(.54*d/limit))
   yaw[k]=a+(softyaw-a)*v.knees
 p=put(p,feet,v.az,yaw,euler(g['pitch'],g['bank'],g['yaw']),vec(g['dx'],g['dy'],g['height']-877.),g.get('pole',10.),5.4)
 upper(p,v.top,A)
 for s,a in zip(SIDE,v.arm):arms(p,s,a)
 p.info=v
 return p.sets()
def cycle(kind,b,n=None):
 return [build(b,stepvars(kind,i))for i in range((n or GAIT[kind][0])+1)]
def summary0(p,s):
 b=p.b;T=p.M['root'].T
 def at(k):return T@(p.at(k)-p.at('root'))
 a,h,i,foot,sh,el,w=[at(k+'.'+s)for k in ('thigh','thigh','shin','foot','upper_arm','forearm','hand')]
 return np.r_[p.sink,p.at('hips')[2],np.rad2deg(np.arctan2(h[1]-i[1],h[2]-i[2])),np.rad2deg(np.arccos(unit(i-h)@unit(foot-i))),i[1:],foot[1:],el[:2],w]
if __name__=='__main__':
 z,b=payload()
 for kind in GAIT:
  seq=cycle(kind,b)
  print(kind,'sink hipZ knee_lift kneebend kneeYZ footYZ elbowXY wristXYZ')
  for i,p in enumerate(seq[:-1]):
   if kind=='run'or not i%2:print(i,np.rint(summary0(p,'L')).astype(int))
