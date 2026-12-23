"""Reconstruct the two separate layers defined by the front and profile marks.
Design coordinates in the same fixed ortho frame. Positive d heads towards the back.
"""
from marks_f import *
from anchors_f import *
from hcut_f import cutmesh
from scipy.interpolate import PchipInterpolator
def ramp2(x,a,b,c,d):return R(x,a,b)*R(x,d,c)
def rails(m,key):
 p=proj(m[key]['v'])
 f=tris(m[key]['q'])
 rows=np.arange(58.,437.,1.25);out=[]
 for y in rows:
  u=slice3(p,f,y,axis=2,segments=True)[:,0,1]
  out.append([u.min(),u.max()])
 return CubicSpline(rows,gaussian_filter1d(np.array(out),1.85,axis=0,mode='nearest'),extrapolate=True)
def sideedge(y,sg):
 # Fair profile through the traced foreground and rear boundaries.
 G=np.array([
 [54.,-72.,-55.], [63.,-77.7,-54.8], [72.,-80.,-54.3], [84.,-79.47,-54.2],[98.,-78.25,-54.2],
 [112.,-76.8,-53.75],[128.,-73.9,-52.3],[144.,-70.95,-50.95],[160.,-67.85,-48.75],[175.,-64.72,-46.3],
 [189.,-61.3,-42.85],[202.,-56.94,-35.98],[216.,-51.3,-30.31],[231.,-43.15,-24.8],[247.,-34.83,-18.3],
 [264.,-28.5,-11.5],[281.,-23.98,-6.14],[298.,-21.1,-3.4],[314.,-21.6,-4.2],
 [334.,-30.35,-12.62],[356.,-44.8,-25.1],[390.,-68.,-48.]])
 f,b=np.moveaxis(cs(G[:,0],G[:,1:],y),-1,0)
 if sg<0:
  delta=cs([56,82,118,147,184,208,245,264,304,349,408],[.3,.74,.66,-.24,-1.2,-1.25,1.26,1.08,.6,-.1,0.],y)
  f+=delta;b+=delta*.69
 return f,b
def mainlayer(m,sg):
 sd='L'if sg>0 else 'R'
 k='23 耳前长束.'+sd
 base=rails(m,k)
 def warp(p,k):
  x,d,t=np.moveaxis(p,-1,0)
  a=abs(x)
  old=base(np.clip(t,59.,420.))
  lo,hi=old[...,0],old[...,1]
  u=np.clip((d-lo)/(hi-lo),0.,1.)
  goal1,goal2=sideedge(t,sg)
  fw=R(t,55.,82.)*R(t,369.,300.)
  bw=R(t,162.,217.)*R(t,369.,300.)
  rd=(goal1-lo)*fw
  # A gradual reduction of overhang, keeping the underside of the arch clear.
  z=rd*(1.-u)+(goal2-hi)*bw*u
  z*=1.-R(a,42.,8.)*R(t,101.,70.)*.30
  z-=2.15*np.exp(-((t-83.5)/11.8)**2)*(1.-u)**2.
  z+=.18*ramp2(t,78.,104.,145.,183.)*(1.-u)
  dx=cs([59.,78.,92.,108.,126.,143.,162.,180.,196.,213.,240.,286.],[0.,.24,1.6,3.65,5.3,5.87,3.9,.01,-2.24,-2.3,-.89,.0] if sg>0 else [0.,.37,1.89,3.68,5.48,5.89,4.83,2.36,1.0,1.02,.3,0.],t)
  dx+=cs([68,89,110,125,135,150,173,204],[0.,.2,2.6,4.8,5.5,4.,.75,0.]if sg>0 else [0.,1.17,3.51,5.6,6.61,4.53,1.24,.0],t)
  dx*=(1.-u)**1.07
  z+=ramp2(t,78.,118.,144.,172.)*(1.-u)**1.64*(.92 if sg>0 else 1.35)
  if k.startswith('23 '):z-=.36*ramp2(t,104.,126.,143.,168.)*R(u,.7,.96)
  dx-=cs([128.,155.,173.,195.,215.,235.,264.,300.,353.,430.],[0.,.25,1.42,3.61,4.54,4.31,3.47,1.59,.0,.0] if sg>0 else [0.,.13,.31,.32,.35,.4,.15,.0,.0,.0],t)
  if k.startswith('26 耳'):dx-=.61*ramp2(t,290.,319.,346.,385.)
  if k.startswith(('25 ','21 ','28 ')):
   # The supporting temple sweeps back with the trailing part of the lock.
   z=(goal2-hi)*bw*R(d,58.,hi-3.)*R(a,51.,77.)
   dx*=0.
  g=p.copy();g[:,:,1]+=z;g[:,:,0]+=sg*dx
  return g
 targets={}
 for name in paths(m):
  if not name.endswith(sd) or not name.startswith(('23 ','26 ')):continue
  g=proj(rings(m[name]))
  new=warp(g,name)
  if name.startswith('23 '):
   s=arc(g.mean(1));delta=new-g
   w=2.9+3.5*R(s,37.,75.)+3.5*R(s,135.,215.)
   new=g+solve_curve(delta,s,w,1.,.49,.88)
  targets[name]=new
 # Find one flowing centreline from the ear to the lapel. All of its wisps
 # follow the same shift, so their spacing cannot change with the phase of a loop.
 c=targets[k].mean(1)
 t,d=c[22:,2],c[22:,1]
 gt=[151,173,189,207,224,242,258,275,291,305,322,347,369,398,424,456,486]
 gd=[-57.5,-55.23,-52.24,-45.74,-37.66,-29.22,-22.77,-17.79,-15.89,-16.67,-20.35,-30.61,-42.56,-61.64,-78.03,-96.5,-104.2]
 target=cs(gt,gd,t)
 if sg<0:target+=cs([151,177,193,211,247,278,307,370,420],[.05,-.72,-.8,-.31,1.13,.94,.47,-.58,.0],t)
 bias=target-d
 S=CubicSpline(t,bias)
 for name,g in targets.items():
  y=g[:,:,2]
  g[:,:,1]+=S(np.clip(y,153.,476.))*ramp2(y,198.,234.,375.,443.)
 return targets
def cheekarc(m,sg,temple):
 sd='L'if sg>0 else 'R'
 key=('24 鬓角.'if temple else '22 贴脸弧.')+sd
 g=proj(rings(m[key]));n,w=g.shape[:2];s=np.linspace(0.,1.,n)
 # t, min and max screen x, d at leading and trailing edge, transverse depth, phase
 # Form a continuous fan at the brow, with two related ends in front of the ear.
 if not temple:
  a=np.array([
   [83.5,27.26,28.36,-81.79,-81.02,.48,.0],
   [91.5,37.51,44.8,-84.62,-79.4,1.49,.0],
   [99.,43.34,52.77,-85.17,-79.92,1.97,.0],
   [111.,49.4,60.7,-85.14,-78.41,2.45,.0],
   [123.,55.9,66.9,-86.11,-76.15,2.43,.0],
   [137.,60.84,73.55,-85.93,-73.1,3.07,.0],
   [150.,63.16,78.27,-84.38,-71.22,3.23,.0],
   [164.,64.84,80.3,-82.1,-69.91,3.75,.05],
   [179.,66.1,80.64,-79.33,-68.5,4.23,.12],
   [194.,67.45,79.67,-76.48,-66.74,4.97,.22],
   [208.,67.4,77.74,-75.0,-65.88,5.42,.49],
   [220.,65.77,74.88,-74.56,-67.55,5.18,.74],
   [231.,62.43,69.27,-74.62,-69.68,4.02,.95],
   [241.,57.58,61.02,-74.1,-71.67,2.22,1.28],
   [248.4,52.5,52.77,-73.61,-73.49,.158,1.55]])
  if sg<0:
   a[:,1]+=np.array([-.36,.26,.89,1.79,2.11,1.52,2.81,4.7,4.,3.81,2.2,.07,-2.,-2.,-2.0])
   a[:,2]+=np.array([-.87,1.39,1.7,1.81,1.26,.9,.55,.56,-.2,.05,-.15,-.36,-1.,-1.9,-2.])
   a[:,3:5]+=np.array([.4,.27,.16,.65,.92,.53,.38,.54,-.14,-.5,-.68,-.56,-.38,-.43,-.24])[:,None]
   a[:,0]-=4.1*R(a[:,0],166.,248.)
  station=s+.17*s**3*(1.-s)
 else:
  a=np.array([
   [124.0,59.38,60.47,-77.83,-77.15,.34,.0],
   [130.,60.82,67.13,-77.44,-72.36,1.02,.0],
   [140.,64.6,74.5,-76.95,-68.61,1.51,.0],
   [151.,67.58,79.3,-75.2,-65.0,1.73,.0],
   [164.,70.2,82.97,-73.17,-62.08,2.17,.0],
   [178.,71.8,84.72,-70.18,-58.78,2.49,.0],
   [191.,72.63,84.49,-66.5,-56.72,2.52,.0],
   [204.,73.02,82.68,-62.26,-55.13,2.72,.15],
   [218.,72.89,80.33,-59.16,-53.64,3.11,.34],
   [234.,71.25,77.18,-56.86,-52.17,3.72,.49],
   [249.,67.38,70.98,-55.65,-52.2,2.95,.78],
   [260.1,64.02,64.34,-54.73,-54.56,.18,1.1]])
  if sg<0:
   a[:,1:3]+=np.array([1.8,1.92,2.02,1.85,1.21,-.72,-.56,.34,.9,.85,-.24,-3.26])[:,None]
   a[:,3:5]+=.66*R(a[:,0],188.,143.)[:,None]
   a[:,0]+=3.44*R(a[:,0],169.,260.)
  a[:,0]+=6.3*R(a[:,0],214.,267.)
  station=s+.13*s*(1.-s)
 t=a[0,0]+station*(a[-1,0]-a[0,0])
 lo,hi,d1,d2,depth,phase=cs(a[:,0],a[:,1:],t).T[:,:,None]
 u=np.arange(w)[None,:]*(2.*np.pi/w)+(np.pi if sg<0 and not temple else .0)
 u+=np.pi*0.
 if temple:
  u=u+(.30+phase*.21)
 else:
  u=u+sg*(.10+phase*.27)
 q=.5-.5*np.cos(u)
 x=sg*(lo+(hi-lo)*q)
 d=d1+(d2-d1)*q-depth*np.sin(u)
 p=np.stack([x,d,np.broadcast_to(t[:,None],d.shape)],axis=2)
 if sg<0 and not temple:p=np.roll(p[:,::-1,:],1,axis=1)
 return key,p
def shape_fringe(m):
 ret={}
 for k in paths(m):
  if not k.startswith(('22 刘海','22 眉')):continue
  g=proj(rings(m[k]));x,d,t=np.moveaxis(g,-1,0)
  a=abs(x);goal=g.copy()
  # Screen-space spline constraints. All adjacent locks move as a common fan
  # until they reach their separate points. Allow a short front layer at the left eye.
  dx1=cs([-83.,-67.,-54.,-43.,-31.,-22.,-15.,-4.,5.,17.,25.,36.,46.,57.,65.,82.],
         [0.,.13,.94,2.27,3.58,1.43,.06,.03,-.57,-1.39,-1.56,-.57,-1.15,-1.33,-.14,.0],x)
  dx2=cs([-83.,-63.,-56.,-40.,-31.,-23.,-13.,-4.,2.,8.,17.,26.,38.,49.,57.,65.,80.],
         [0.,-.52,.46,1.12,-.77,1.4,1.03,.22,1.61,2.77,1.55,.31,.0,-.24,-2.26,.79,.0],x)
  r=R(t,161.,209.)
  dx=R(t,85.,151.)*(dx1*(1.-r)+dx2*r)
  dt1=cs([-79.,-60.,-45.,-36.,-28.,-10.,.0,13.,26.,38.,50.,58.,67.,85.],
         [0.,.18,.05,1.88,3.91,5.67,6.34,7.2,6.44,4.67,1.8,.89,.06,0.],x)
  dt=dt1*R(t,123.,208.)
  dd=-.48*dt
  if k=='22 刘海 07':
   # Maintain enough overlap with the adjacent outboard lock in profile.
   u=(d-d.min(1)[:,None])/np.ptp(d,axis=1)[:,None]
   dd-=.98*ramp2(t,91.,111.,131.,155.)*(1.-u)**1.62
  goal[:,:,0]+=dx;goal[:,:,1]+=dd;goal[:,:,2]+=dt
  ret[k]=goal
 return apply(m,ret)
def wraploupe(m):
 targets={}
 for sg,sd in [(1,'L'),(-1,'R')]:
  k='22 贴脸弧.'+sd
  g=proj(rings(m[k]));t=g[:,:,2];a=abs(g[:,:,0]);u=(a-a.min(1)[:,None])/np.ptp(a,axis=1)[:,None]
  ran=ramp2(t,116.,153.,174.,217.)
  g[:,:,0]-=sg*ran*(2.8 if sg>0 else 3.98)*(1.-u)**1.08
  g[:,:,1]-=ran*cs([100.,133.,159.,179.,190.,213.],[1.3,2.76,3.01,4.96,4.41,.0]if sg>0 else[1.8,2.89,2.76,3.01,3.27,.0],t)*(1.-u)**.94
  targets[k]=g
  k='22 刘海 07' if sg>0 else '22 刘海 01 · 分梢A'
  g=proj(rings(m[k]));t=g[:,:,2];a=abs(g[:,:,0]);u=(a-a.min(1)[:,None])/np.ptp(a,axis=1)[:,None]
  ran=ramp2(t,110.,152.,178.,202.)
  g[:,:,0]+=sg*ran*u**1.58*(.44 if sg>0 else 1.7)
  g[:,:,1]+=ran*u**1.51*(2.92 if sg>0 else .25)
  if sg>0:g[:,:,1]+=3.43*ramp2(t,131.,170.,184.,201.)*u**1.28
  targets[k]=g
  k='24 鬓角.'+sd
  g=proj(rings(m[k]));t=g[:,:,2];a=abs(g[:,:,0]);u=(a-a.min(1)[:,None])/np.ptp(a,axis=1)[:,None]
  ran=ramp2(t,125.,157.,173.,209.)
  g[:,:,0]+=sg*ran*(2.21 if sg>0 else 2.48)*u**1.22
  g[:,:,1]+=ran*(5.82 if sg>0 else 6.87)*u**1.55
  targets[k]=g
  k='23 耳前长束.'+sd
  g=proj(rings(m[k]));t=g[:,:,2];a=abs(g[:,:,0]);d=g[:,:,1];u=(a-a.min(1)[:,None])/np.ptp(a,axis=1)[:,None]
  ran=ramp2(t,117.,153.,175.,215.)
  g[:,:,0]-=sg*ran*1.74*(1.-u)**1.33
  g[:,:,1]-=ran*1.39*(1.-u)**1.06
  targets[k]=g
 return apply(m,targets)
def wisp_set(m):
 shifts={}
 from sat_f import matrix,coords,outerloop
 for sg,sd in [(1,'L'),(-1,'R')]:
  key='23 耳前长束.'+sd
  fine='26 拂肩外丝.'+sd
  aux='26 掠肩短梢.'+sd
  for k in [fine,aux]:
   if k not in m:continue
   g=proj(rings(m[k]));t=g[:,:,2].mean(1)
   start=np.interp((207.24 if sg>0 else 198.14)if k==fine else 224.5,t,np.arange(len(t)))
   h=len(g);r=np.linspace(0.,1.,h)
   param=start+(h-1.-start)*(r+start/(h-1.-start)*r*r*(r-1.))
   v=CubicSpline(np.arange(h),g)(param)
   c=v.mean(1);s=arc(c);z=c[:,2]
   # The secondary sweep only emerges below the ear. 
   shrink=.12+.88*R(s,-2.,28.)
   v=c[:,None,:]+(v-c[:,None,:])*shrink[:,None,None]
   # Reduce the daylight slit along the upper portion, release the split over the lapel.
   dst=cs([192.,207.,222.,245.,272.,293.,304.,323.,352.,368.,400.],
           [2.5,2.34,1.63,1.83,3.21,2.9,2.21,2.18,1.72,.89,.0]if k==fine else [2.0,2.,1.6,1.81,2.55,2.74,2.67,2.99,3.19,1.86,.0],z)
   dst+=.62*R(s,15.,0.)
   v[:,:,1]+=dst[:,None]
   v[:,:,0]+=sg*(.65*ramp2(z,177.,237.,306.,369.))[:,None]
   vec=pull(m,k,v,[key]);v+=vec[0]*R(s[:,None,None],24.,-.4)*.71
   # Signed clearance will be imposed after constructing the full-length curve.
   shifts[k]=v
  k='26 耳前细束.'+sd
  g=proj(rings(m[k]));t=g[:,:,2];x=abs(g[:,:,0])
  g[:,:,0]-=sg*1.64*ramp2(t,128.,153.,175.,215.)
  g[:,:,1]-=1.18*ramp2(t,128.,153.,175.,215.)
  shifts[k]=g
 return apply(m,shifts)
def finishwisp(m,sg,debug=False):
 from sat_f import matrix
 sd='L'if sg>0 else 'R'
 main='23 耳前长束.'+sd
 wis='26 拂肩外丝.'+sd
 aux='26 掠肩短梢.'+sd
 inner='26 耳前细束.'+sd
 items={wis:(16.7,1.,.75)}
 targets={wis:{main:(.218,None,True)}}
 if sg<0:
  items[aux]=(17.,.82,.71)
  targets[aux]={main:(.20,None,True),wis:(.23,None,False)}
 return apply(m,matrix(m,sg,items,targets,1.46,6.,debug))
def polish(m):
 ret={}
 for sg,sd in [(1,'L'),(-1,'R')]:
  for kn in (['22 刘海 07']if sg>0 else ['22 刘海 01','22 刘海 01 · 分梢A'])+['22 贴脸弧.'+sd]:
   g=proj(rings(m[kn]));x,d,t=np.moveaxis(g,-1,0);a=x*sg
   w=cs([100.,122.,141.,156.,172.,188.,202.,219.],[0.,.07,.59,.92,.91,.74,.28,0.],t)
   w*=R(a,47.,64.)*R(a,81.,70.)
   g[:,:,0]+=sg*w*(1.11 if sg>0 else 1.66)
   ds=cs([95.,117.,133.,153.,170.,183.,193.,210.,227.],[.0,.18,1.,2.47,3.5,3.72,2.31,.43,.0],t)
   if sg<0:ds*=.75
   g[:,:,1]+=ds*R(a,48.,64.)*R(d,-74.21,-85.21)
   ret[kn]=g
  k='25 外弧细束.'+sd
  g=proj(rings(m[k]));d=g[:,:,1];t=g[:,:,2]
  u=(d-d.min(1)[:,None])/np.ptp(d,axis=1)[:,None]
  warp=cs([95.,125.,138.,150.,161.,173.,185.,197.,211.,233.,257.,282.],
   [0.,.03,.25,.56,.84,1.56,2.21,2.09,1.58,.87,.12,0.]if sg>0 else
   [0.,.03,.23,.55,.79,1.4,1.89,1.61,1.15,.64,.12,0.],t)
  g[:,:,1]-=warp*(1.-u)**1.33
  g[:,:,0]+=sg*.18*warp*(1.-u)**1.51
  ret[k]=g
  k='23 耳前长束.'+sd
  g=proj(rings(m[k]));a=abs(g[:,:,0]);d=g[:,:,1];t=g[:,:,2]
  u=(d-d.min(1)[:,None])/np.ptp(d,axis=1)[:,None]
  w=ramp2(t,124.,153.,174.,202.)
  g[:,:,1]+=w*(.91-1.22*u)
  ret[k]=g
 return apply(m,ret)
def shape(m):
 targets={}
 for sg in (1,-1):
  targets.update(mainlayer(m,sg))
  for z in (False,True):
   k,p=cheekarc(m,sg,z);targets[k]=p
 return wraploupe(shape_fringe(apply(m,targets)))
def run(tag,vis=True):
 m=wisp_set(shape(Model().load('fit3')))
 from sat_f import solvefan
 for sg in [1,-1]:solvefan(m,sg,'debug'in sys.argv)
 for sg in [1,-1]:finishwisp(m,sg,'debug'in sys.argv)
 polish(m)
 quality(m,True);stress(m,False)
 m.dump(tag,False)
 root_stats(m,.53)
 if vis and 'skip' not in sys.argv:
  exam(m,tag,1);exam(m,tag,0);reveal(m,tag)
 return m
if __name__=='__main__':run(sys.argv[1])
