"""A continuous performance, retaining the measured rolling anchors through two accelerating strides."""
from pivot_i import *
START=-64
END=25+40+77
def linked(t):
 def move(v,dy):
  v.root[1]+=dy
  for F in v.feet:F['y']+=dy
  v.frame=t-START;v.kind='link'
  return v
 offset=START*travelling('walk')
 if t<=0.:return move(stepvars('walk',t),offset)
 if t>=30.:return move(turn('stop',t-65.),offset-1623.)
 # Center of travel speeds up independently of gait phase. The next planted footprint is decided in world space.
 dist=interp(t,(0.,0.,travelling('walk')),(7.,290.,46.),(14.,682.,67.),(21.,1231.,94.),(25.,1623.,100.5))
 if t>25.:dist=1623.+(t-25.)*100.5
 phase=interp(t,(0.,0.,1./32),(14.,.5,1./25),(25.,1.,1./20)) if t<=25. else 1.+(t-25.)/20.
 s=stepvars('walk',phase*32.)
 r=stepvars('run',phase*20.)
 q=world_run(t-25.,vec(0.,-1623.),0.)
 v=stepvars('walk',t)
 def e(a,b):return ease(t,a,b)
 v.root=vec(0.,-dist)
 v.pel=blend_dict(s.pel,r.pel,e(1.,23.))
 v.pel['height']-=23.*e(0.,7.)*(1.-e(10.,20.))
 v.pel['height']=mix(v.pel['height'],q.pel['height'],e(20.,25.))
 v.top=blend_dict(s.top,r.top,e(0.,23.))
 v.top['lean']+=6.4*e(0.,9.)*(1.-e(11.,24.))
 v.top['nod']+=1.6*e(0.,9.)*(1.-e(11.,24.))
 for j in range(2):v.arm[j]=blend_dict(s.arm[j],r.arm[j],e(.4,22.))
 v.arm[1]['close']-=3.4*e(8.,15.8)*(1.-e(16.,22.))
 a,b=v.feet
 # The outgoing heel on the first step unloads quickly. During flight the recovering foot joins the run.
 a.update(x=63.,y=-270.,pitch=mono(t,(0.,-12.5),(2.8,0.),(6.,0.),(9.,6.),(11.,21.),(13.1,42.),(15.,55.),(17.,51.),(20.,20.),(23.,-5.),(25.,-4.)),
          support=t<=13.1,yaw=3.3,clear=0.)
 if t>13.1:
  a.update(x=63.+10.5*wave((t-13.1)/23.8)**2,
    y=interp(t,(13.1,-270.,0.),(15.,-335.,-54.),(17.,-508.,-134.),(19.,-869.,-212.),(22.,-1513.,-165.),(25.,-1805.,0.)),
    clear=mono(t,(13.1,0.),(14.7,80.),(16.8,131.),(19.,104.),(22.,59.),(24.,20.),(25.,0.)),
    yaw=3.3+3.*wave((t-13.1)/23.8)**2)
  for k in ['x','y','yaw','pitch','clear']:a[k]=mix(a[k],q.feet[0][k],e(17.,22.))
  if t>=22.:v.feet[0]=q.feet[0].copy()
 if t>3.008 and t<14.:
  a0=.594+(t-3.008)*.406/(14.-3.008)
  w=stride('walk','R',a0)
  b.update(w);b['y']+=610.-1220.*a0-45.*e(3.008,14.)
  b['x']-=1.*e(3.,14.);b['pitch']+=4.5*e(7.,14.)
  b['clear']+=24.*wave(.5*(t-3.008)/(14.-3.008))**2
 if 14.<=t<21.8:
  b.update(x=-64.,y=-925.,yaw=-3.3,clear=0.,support=True,
   pitch=mono(t,(14.,-8.),(15.55,0.),(17.,0.),(18.7,7.),(20.4,24.),(21.8,44.)))
 elif t>=21.8:
  v.feet[1]=q.feet[1].copy();b=v.feet[1]
  b['y']-=125.*(1.-e(21.8,29.6));b['clear']*=.80+.20*e(21.8,28.)
 return move(v,offset)
def act(b):return [build(b,linked(t))for t in range(START,END+1)]
if __name__=='__main__':
 z,b=payload()
 print('t height sink L knee Bend R knee Bend, y_l.y_r.z_l.z_r')
 for i in range(-2,31):
  p=build(b,linked(i));print(i,*np.rint(np.r_[p.at('hips')[2],p.sink,summary0(p,'L')[2:4],summary0(p,'R')[2:4],p.at('foot.L')[1:]+[2440,0],p.at('foot.R')[1:]+[2440,0]]).astype(int))
