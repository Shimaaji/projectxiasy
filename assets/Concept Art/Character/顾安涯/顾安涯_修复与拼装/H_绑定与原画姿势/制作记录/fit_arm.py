"""Fit an original standing study to the illustration, keeping the wrist and index contact in 3-D."""
from draft_h import *
from scipy.optimize import least_squares
def arm(p,U):
 # clavicle yaw and drop, elbow azimuth, wrist, hand local forward and azimuth, index motion
 yaw,drop,t,x,y,z,fx,fy,nx,a,b0,c,spread,twist=U
 p.set('clavicle.L',euler(0,drop,yaw))
 p.set('upper_arm.L')
 shoulder=p.at('upper_arm.L')
 wr=np.array([x,y,z]); pole=shoulder+np.array([math.sin(math.radians(t)),-math.cos(math.radians(t)),-2])*160.
 goal=axis_frame(np.array([fx,fy,1.]),unit(np.array([math.sin(math.radians(nx)),-math.cos(math.radians(nx)),0.])))@p.b.B['hand.L'].T
 p.arm_ik('L',wr,pole,goal,upperRoll=twist)
 fingers(p,'L',[(10,4,11,0),(a,b0,c,spread),(34,60,30,2),(38,62,33,-3),(43,61,33,-8)])
 return p
U0=np.array([-18,7,0,7,-166,1290,.03,.37,46,3,32,18,-4,-8.])
def fit(p,init=U0,info=False,contact=[4.2,-7.8,7.6],delta=0.,W=1.,secondary=0.):
 b=p.b
 chin=p.at('head',[0,-70.69,1391.29])
 C=chin+contact
 def err(U):
  arm(p,U);z=[]
  yaw,drop,t,x,y,h,fx,fy,nx,a,b0,c,spread,twist=U
  def push(u):z.extend(np.asarray(u).reshape(-1).tolist())
  def at(k,where=None):return p.at(k+'.L',where)
  def orient(k):return deg1(k+'.L')
  def deg1(k):return Rot.from_matrix(b.B[k].T@p.L[k]@b.B[k]).as_rotvec(degrees=True)
  shoulder=at('upper_arm');elb=at('forearm');wrist=at('hand')
  p1=at('index.01');p2=at('index.02');p3=at('index.03');end=p.end('index.03.L')
  push((end-C)/[.52,.25,.35])
  push((p3-C-[14.,-5.,-1.5])/[4.,9.,4.])
  push((p2-C-[23.,-14.,-12.])/[5.,12.,8.])
  push((p1-C-[26.,-35.,-40.])/[7.,13.,8.])
  push((wrist-C-[-2.,-81.,-114.])/[10.,16.,10.])
  if secondary:
   push((wrist-C-[-8.,-61.,-106.])/[6.,7.,6.]*secondary)
   push((p2-C-[21.,-15.,-16.])/[3.,4.,5.]*secondary)
   push((p1-C-[30.,-30.,-45.])/[3.,7.,5.]*secondary)
   push(np.array([(nx-61.)/10.,(fx-.19)/.096,(fy-.16)/.093])*secondary)
  push((elb-[106.,-127.,1100.])/[14.,19.,15.])
  if secondary:push((elb-[122.,-157.,1082.])/[22.,9.,14.]*secondary)
  push((shoulder-[128.,-13.,1275.])/[12.,20.,14.])
  push((U-U0)/[16,10,60,45,36,22,.24,.45,26,21,37,34,10,7])
  push(np.maximum(0,[143.+delta+elb[1],154.+delta+.7*elb[1]+.3*wrist[1],165.+delta+.5*elb[1]+.5*wrist[1],156.+delta+.27*elb[1]+.73*wrist[1]])/[11.,3.,1.85,3.])
  hand=orient('hand')
  push(hand/[41,18,20]*W);push(np.maximum(abs(hand)-[48.,16.,31.],0.)/4.4*W)
  push(np.maximum(abs(orient('forearm.roll')[1])-85.,0.)/7.)
  push(np.maximum(abs(orient('forearm'))-[128.,5.,116.],0.)/17.)
  return np.array(z)
 res=least_squares(err,init,bounds=([-34.,-4.,-90.,-40.,-211,1250.,-.59,-.14,18.,-18,0,-2,-15,-25.],[-6.,14.,90.,49.,-110.,1320.,.4,1,84.,35.,77.,52.,15.,12.]),max_nfev=120,ftol=1.e-6)
 U=res.x;arm(p,U);p.sets()
 if info:print(round(res.cost,3),U.round(2));summary(p);print('wrist',deg(b.B['hand.L'].T@p.L['hand.L']@b.B['hand.L']))
 return U
def targets(st,p,sl):
 v=st.model(sl)
 import igl
 for k,a in [('03 手.L',HEAD),('03 手.L','07 衬衣袖口.L'),(COAT,'26 耳前细束.L'),(COAT,'23 耳前长束.L'),('12 皮沿条与鞋底.L','12 皮沿条与鞋底.R')]:
  d,f,c=igl.point_mesh_squared_distance(v[k]['v'],v[a]['v'],v[a]['f']);i=np.argmin(d)
  print(k,a,np.round(d[i]**.5,2),v[k]['v'][i].round(2),c[i].round(2))
if __name__=='__main__':
 m,b,d,_=sample();p=scene0(b);st=setup(m,b,d)
 U=fit(p,info=True)
 T=apply(st,p,24,23)
 save_v(st,T,'d2')
 view(T,p,st,6)
 targets(st,p,T)
 np.save(TMP/'U2.npy',U)
