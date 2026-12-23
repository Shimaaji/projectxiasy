"""Pose-driven contact envelopes, and a slow drag field independent of the faster H spring response."""
from stride_i import *
from scipy.ndimage import gaussian_filter1d as smooth_axis
# H local assist remains available. The fast motion layer shares its work with the slower supports.
SCALE=(.20,.035)
from cloth_i import fit,soften
LEG='02 腰腿与足弓'
def knee_weights(b,V):
 x,y,z=V.T;sg=np.where(x>=0.,1.,-1.)
 g=R(y,-16.,48.)
 h=72.+52.*g
 shin=R((523.-z)/h,-1.,1.)
 valid=(abs(z-523.)<127)
 return valid,shin
def hipblend(st,a=.62,b0=82.,s0=75.,low=748.,z0=880.):
 # Smooth rotations at the common pelvis instead of driving a fold with two steep opposing gradients.
 sl=st.s[LEG];V=st.v[sl];b=st.b
 m=(V[:,2]>724.)&(V[:,2]<943.)
 W=st.w[sl];I=st.I[sl]
 x,y,z=V[m].T;t=R(x,-s0,s0)
 s=t+((x>-.7)-t)*R(z,866.,729.)
 h=R(z,960.,808.)*(1.-a*R(abs(x),b0,0.)*R(z,low,z0))
 g=np.stack([1.-h,h*s,h*(1.-s)],axis=1)
 order=np.argsort(-g,axis=1)
 I[m,:3]=np.array([b.n[k]for k in ['hips','thigh.L','thigh.R']])[order]
 W[m,:3]=np.take_along_axis(g,order,axis=1);W[m,3:]=0.
def outer_arc(v):
 return np.exp(-((v[:,2:3]-1336.)/36.)**2)*np.array([.54,-.16,0.])
def fixknees(st):
 for side in SIDE:
  key='28 枕下内层.'+side
  if key in st.s:
   g=st.v[st.s[key]]
   g[:,1]-=.68*np.exp(-((g[:,2]-1095.)/78.)**2)
 key='25 外弧细束.L'
 if key in st.s:
  g=st.v[st.s[key]]
  g+=outer_arc(g)
 if LEG not in st.s:return
 hipblend(st)
 sl=st.s[LEG];b=st.b;v=st.v[sl]
 valid,g=knee_weights(b,v)
 for k,sg in zip(SIDE,[1,-1]):
  s=valid&(v[:,0]*sg>0.)
  st.w[sl][s,:]=0.
  st.I[sl][s,:2]=[b.n['thigh.'+k],b.n['shin.'+k]]
  st.w[sl][s,:2]=np.column_stack([1.-g[s],g[s]])
  rev=s&(g>.5)
  for u in [st.w,st.I]:u[sl][rev,:2]=u[sl][rev,:2][:,::-1]
def lowpass(values,width,cyc):
 if width<.01:return values
 if cyc:
  v=smooth_axis(values[:-1],width,axis=0,mode='wrap')
  return np.concatenate([v,v[:1]],axis=0)
 return smooth_axis(values,width,axis=0,mode='nearest')
def lowfeatures(seq,cyc):
 # Effector positions in the torso and pelvis frames. Positive arm reach means rearward.
 arms=[];legs=[];neck=[];yaw=[];hip=[]
 for p in seq:
  C=p.M['upper_chest'].T;B=p.M['hips'].T;K=p.T['upper_chest']
  row=[];feet=[];angles=[]
  for s,sg in zip(SIDE,[1.,-1.]):
   e=C@(p.at('forearm.'+s)-K)
   w=C@(p.at('hand.'+s)-K)
   A=B@(p.at('shin.'+s)-p.at('thigh.'+s))
   row.append([e[1],w[1],e[2],e[0]*sg])
   feet.append([math.atan2(-A[1],-A[2]),math.atan2(A[0]*sg,-A[2])])
  arms.append(row);legs.append(feet);neck.append(p.at('neck'))
  hip.append(p.at('hips'));yaw.append(C)
 X0=np.array([p.D.get('root',np.zeros(3)) for p in seq])
 # Average drift in a very short window, measured in world space and expressed in current local coordinates.
 root=lowpass(np.gradient(X0,axis=0)*.030,1.22,cyc)
 A=np.array(arms);L=np.array(legs);M=np.array(yaw)
 flow=-(M@root[...,None])[...,0]
 return A,L,flow
def sweep_motion(seq,cyc):
 # Relaxation from torso yaw and lateral acceleration. Local angular lag bends the hair around the moving back.
 frame=np.asarray([p.M['upper_chest'] for p in seq])
 yaw=np.unwrap(np.arctan2(frame[:,1,0],frame[:,0,0]))
 pos=np.array([p.at('neck')for p in seq])
 def advance(a):
  if not cyc:return np.gradient(a,axis=0)
  d=(a[-1]-a[0])/(len(a)-1)
  y=a[:-1]-np.arange(len(a)-1).reshape((-1,)+(1,)*(a.ndim-1))*d
  v=(np.roll(y,-1,axis=0)-np.roll(y,1,axis=0))*.5+d
  return np.concatenate((v,v[:1]),axis=0)
 acc=advance(advance(pos))
 local=(frame.transpose(0,2,1)@acc[...,None])[...,0]
 return np.column_stack([advance(yaw),local[:,0],local[:,1]])
def delay(d,lag,cyc):
 a=np.arange(len(d))-lag
 if cyc:a%=len(d)-1
 i=np.maximum(0,a).astype(int)
 return d[i]+(d[np.minimum(i+1,len(d)-1)]-d[i])*np.clip(a-i,0,1)[:,None]
def torsion(values,cyc,k=76.,damping=9.):
 # Integrate an underdamped angular return at a fixed rate. Pre-roll a cycle if necessary.
 u=np.asarray(values);dt=1./30.
 if cyc:
  u=np.tile(values[:-1],int(np.ceil(92./(len(values)-1)))+1)
  u=np.r_[u,values[-1]]
 x=u[0];v=0.;history=[]
 for target in u:
  w=(v+.5*dt*k*(target-x))/(1.+.5*dt*damping+.25*dt*dt*k)
  x+=dt*w;v=2*w-v;history.append(x)
 ans=np.array(history[-len(values):])
 if cyc:ans[-1]=ans[0]
 return ans
def apply_follow(z,seq,cyc):
 A,L,flow=lowfeatures(seq,cyc)
 # A weighted soft envelope around each arm extends over the projected elbow and cuff.
 speed=length(flow);g=np.clip(speed/3.1,0.,1.15)
 ff=np.maximum(0,flow[:,1]);Z0=np.arange(len(A))
 pa=np.clip((A[...,0]-26.)/144.,0.,1.1)
 dx=lowpass(pa,1.12,cyc);up=lowpass(np.maximum(0,(A[...,0]-74.)/94.),2.08,cyc)
 forward=lowpass(np.maximum(L[...,0]-.185,0.),.61,cyc)
 rear=lowpass(np.maximum(-L[...,0]-.116,0.),.76,cyc)
 side=lowpass(np.maximum(L[...,1]-.115,0.),.82,cyc)
 drag=sweep_motion(seq,cyc)
 # Momentum in the turn acts on the ends even while the arms have already changed direction.
 turn=torsion(lowpass(drag[:,0],1.90,cyc),cyc,89.,9.7)
 snap=torsion(lowpass(np.abs(drag[:,0]),1.45,cyc),cyc,72.,9.6)
 turn_level=R(snap,.043,.13)
 bend=torsion(lowpass(np.unwrap(np.arctan2(np.array([p.M['hips'][1,0]for p in seq]),np.array([p.M['hips'][0,0]for p in seq]))),.93,cyc),cyc,152.,14.1)
 hem_spin=lowpass(np.gradient(bend),.92,cyc)
 if cyc:
  hem_spin[0]=hem_spin[-1]=(hem_spin[1]+hem_spin[-2])*.5
 C=np.zeros((len(seq),4,18,3))
 for key,block in z['controls'].items():
  zone=key.split('.')[0];r=space(block['rad']);y,z0=r[1],block['p'][2]*1000.
  d=np.zeros((len(seq),3));x=r[0];i=int(x<0);q=abs(x)
  if zone=='locks':
   h=np.clip((1340.-z0)/520.,0.,1.)
   # A small cushion over the padded shoulders plus a lagged pressure component.
   c=1.25+7.8*g+4.4*(1.-np.minimum(1.,g))
   s0=R(q,.245,1.01)
   spread=(4.+16.*g+6.4*dx[:,i])*R(h,.045,.93)
   k=(.22*pa[:,i]+.54*dx[:,i]+.24*up[:,i])
   y0=c*(.29+.81*s0)*(1.-.48*h)
   y1=(108.*k)*s0*R(h,-.022,.549)
   ywind=(15.3*ff+4.35*ff*ff)*(h**1.43)
   d[:,0]=x*spread+flow[:,0]*18.*h**1.5
   pad=3.7*R(h,.075,.16)*R(h,.49,.24)*(1.+3.45*R(k,.50,.88))
   d[:,1]=(y0+y1+ywind+13.4*h**.8)*(.228+.772*R(h,.06,.226))+s0*pad
   d[:,2]=(.71*(ywind+y1)**2/1040.+ywind*.086)*h**.8
   # Longer pieces catch up after the turn. A common rotation keeps the neighbours from scissoring.
   lag=delay(lowpass(drag,1.25+1.60*h,cyc),.48+2.59*h,cyc)
   angle=(.52*np.tanh(3.06*lag[:,0]/.52)+.39*np.tanh(2.42*turn/.39))*h**1.62
   lat=-62.*np.tanh(lag[:,1]*.234)*h**1.89
   dx0,dy0=space(block['p'][:2])*1000.
   arc=dx0*(np.cos(angle)-1.)+dy0*np.sin(angle)
   pull=-dx0*np.sin(angle)+dy0*(np.cos(angle)-1.)
   d[:,0]+=arc+lat-192.*turn*h**1.79+x*17.*turn_level*h*h
   d[:,1]+=pull+abs(angle)*76.+65.*turn_level*h**1.8+(19.*np.tanh(-lag[:,2]*.21))*h**2
   d[:,2]+=(lat+arc-192.*turn*h**1.79)**2/1060.+np.abs(angle)*15.+19.*turn_level*h*h
  elif zone.startswith('cascade'):
   j=int(key[-2:]);d[:,1]=-[0.,2.6,4.,4.5][j]*(.6+g*.65)
  elif zone=='pleat':
   front=-y
   h=(924.-z0)/255.;n=1-i
   def press(a,y0):
    f=(.5+.5*(.795*y0+.607*x))**3.04
    g0=(.5+.5*(.795*y0-.607*x))**3.04
    return np.sqrt((f*a[:,0])**2+(g0*a[:,1])**2+.000001)
   k=press(forward,front);o=press(rear,-front)
   lateral=side[:,i]
   alpha=np.minimum(k*1.09,1.0)
   beta=np.minimum(o*.84,.64)
   d[:,0]=x*(h*(3.+g*6.+12.*k+135.*lateral))
   d[:,1]=249.*h*(np.sin(beta)-np.sin(alpha))+(6.+4.*g)*h*h*y
   d[:,2]=h*(235.*(2.-np.cos(alpha)-np.cos(beta))+16.*lateral+2.*g)
   turn0=-.225*np.tanh(hem_spin*7.6)*h**1.7
   flare=(turn_level*18.+6.*g)*h**1.83
   d[:,0]+=-y*169.*turn0+x*flare
   d[:,1]+=x*119.*turn0+y*flare
   d[:,2]+=flare*(.50-.18*x*np.sign(turn0))
   C[:,int(key[-2:])-1,int(key[6:8])]=d
   continue
  elif zone=='jacket':
   h=max(0.,(997.-z0)/94.)
   u=(.5-.395*y+.305*x)**2.4*forward[:,0]+(.5-.395*y-.305*x)**2.4*forward[:,1]
   a=(.5+.395*y+.305*x)**2.4*rear[:,0]+(.5+.395*y-.305*x)**2.4*rear[:,1]
   pressure=11.4*R(u,.22,.76)+11.*R(a,.065,.48)+5.*R(side[:,i],.05,.28)*q
   d[:,0]=x*h*(1.55+pressure)
   d[:,1]=y*h*(1.64+pressure)
   d[:,2]=h*pressure*.17
  if zone=='locks':
   d=lowpass(d,.51+1.08*R(h,.19,.94),cyc)
  for p,t in zip(seq,d):p.set(key,D=t)
 S=soften(z,fit(z,seq,L,C),L,lowpass,cyc)
 for j,p in enumerate(seq):
  for row in range(4):
   for col in range(18):
    p.set(f'pleat.{col:02}.{row+1:02}',D=S[j,row,col])
 return seq
def adjusted(z,seq,cyc=True):
 return apply_follow(z,[p.copy()for p in seq],cyc)
if __name__=='__main__':
 from lab_i import *
 z,b=payload();st=st_init(z,b);fixknees(st)
 for k in sys.argv[1:]or GAIT:
  seq=cycle(k,b)
  P=adjusted(z,seq,True);a=old_motion(z,seq,True)
  print(k,flush=True)
  stats([report(st,predict(st,with_delta(z,p,u),scales=SCALE))for p,u in zip(P,a)])
