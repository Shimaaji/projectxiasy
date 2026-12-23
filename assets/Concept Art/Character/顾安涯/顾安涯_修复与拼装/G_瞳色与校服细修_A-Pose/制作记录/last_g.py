"""Continuous school-loafer upper. Fit with the stocking on the character's own last."""
from stocking_g import *
# Columns run around the opening, from toe centre, outer forefoot, heel and medial side.
# The waist of the last is narrower on the medial wall. All controls are in millimetres.
def shoe_curves():
 xy=[
  [0,-5.2,-154.8], [2,15.4,-153.35],[4,32.8,-146.05],[6,41.8,-130.8],
  [8,46.4,-111.3],[10,48.1,-90.2],[12,48.1,-69.4],[14,46.7,-47.5],
  [16,44.2,-26.5],[18,42.1,-5.9],[20,40.9,14.7],[22,40.25,34.9],
  [24,39.48,54.7],[26,37.57,71.5],[28,30.13,85.58],[30,16.74,93.13],[32,-.1,95.12],
  [-2,-25.32,-152.7],[-4,-40.02,-143.42],[-6,-45.91,-127.56],
  [-8,-47.21,-108.75],[-10,-46.86,-89.23],[-12,-44.11,-67.69],
  [-14,-39.85,-46.5],[-16,-36.17,-26.21],[-18,-35.3,-5.4],[-20,-36.51,15.19],
  [-22,-38.72,35.3],[-24,-39.11,55.21],[-26,-36.68,72.41],
  [-28,-29.37,86.12],[-30,-16.27,93.29]]
 throat=[
  [0,-1.83,-20.68,111.69],[2,8.16,-20.4,111.28],[4,16.28,-19.4,108.65],[6,23.,-18.1,103.06],[8,28.04,-16.8,96.18],
  [10,31.67,-14.8,88.83],[12,34.85,-12.37,81.05],[14,37.02,-8.82,76.54],
  [16,38.35,-3.11,74.68],[18,38.38,4.65,74.5],[20,37.88,16.71,77.4],
  [22,36.99,34.28,81.61],[24,36.27,52.57,86.34],[26,33.24,69.21,91.2],
  [28,26.53,82.76,95.42],[30,14.39,89.21,97.17],[32,.0,91.57,97.86],
  [-2,-11.59,-20.39,111.05],[-4,-19.88,-19.24,107.87],[-6,-25.4,-17.41,101.61],[-8,-29.25,-15.6,94.97],
  [-10,-31.36,-13.82,88.98],[-12,-32.55,-11.29,82.32],[-14,-33.52,-7.67,78.84],
  [-16,-34.14,-2.63,76.88],[-18,-34.47,5.1,76.41],[-20,-34.69,17.5,78.84],
  [-22,-35.43,34.63,82.44],[-24,-35.91,52.94,86.97],
  [-26,-33.59,69.35,91.54],[-28,-26.79,82.36,95.22],[-30,-14.57,89.11,97.15]]
 apron=[
  [0,-5.6,-134.7,51.3],[2,10.44,-133.96,51.43],[4,24.62,-127.72,52.65],[6,32.39,-115.15,54.52],
  [8,35.21,-99.28,57.38],[10,36.41,-82.1,61.98],[12,36.81,-63.98,67.83],
  [14,37.21,-44.86,72.38],[16,38.44,-25.57,70.19],[18,39.57,-5.75,65.95],[20,39.68,13.23,65.96],
  [22,39.18,33.7,69.28],[24,38.15,53.91,73.18],[26,35.29,71.59,76.53],
  [28,27.96,85.69,79.51],[30,15.6,93.02,81.13],[32,0.,94.9,81.81],
  [-2,-21.67,-133.54,51.81],[-4,-33.19,-126.94,53.39],[-6,-36.47,-114.08,55.47],
  [-8,-37.14,-98.23,58.15],[-10,-36.07,-81.4,62.68],[-12,-34.43,-63.26,68.1],[-14,-32.8,-44.56,72.85],
  [-16,-32.31,-25.31,71.24],[-18,-33.53,-5.77,67.78],[-20,-35.44,13.66,67.73],[-22,-37.17,34.05,70.78],
  [-24,-37.77,54.04,74.31],[-26,-35.09,71.77,77.42],[-28,-27.7,85.54,79.8],[-30,-15.51,93.08,81.25]]
 middle=[
  [0,-3.2,-84.0,66.52],[2,10.74,-83.4,66.49],[4,22.5,-78.39,67.45],[6,28.55,-71.34,69.51],
  [8,32.28,-62.,72.83],[10,34.14,-52.35,75.34],[12,35.56,-41.57,77.26],
  [14,36.68,-30.67,76.43],[16,38.44,-16.35,72.33],[18,39.08,-1.4,70.04],[20,38.78,14.94,71.85],
  [22,38.05,34.22,75.66],[24,37.32,53.47,80.04],[26,34.35,70.66,83.81],[28,27.34,84.6,87.78],[30,15.09,91.66,89.22],[32,0.,93.58,89.91],
  [-2,-16.89,-83.5,66.9],[-4,-26.74,-78.51,68.87],[-6,-30.75,-71.72,71.67],[-8,-32.43,-62.51,74.61],
  [-10,-32.32,-52.42,77.17],[-12,-32.1,-41.39,78.81],[-14,-32.18,-30.15,77.61],[-16,-32.87,-16.27,74.3],
  [-18,-34.02,-1.11,72.28],[-20,-35.12,15.1,73.67],[-22,-36.49,34.35,76.91],[-24,-36.98,53.78,80.89],
  [-26,-34.31,70.81,84.7],[-28,-27.21,84.45,87.92],[-30,-14.94,91.71,89.33]]
 return xy,apron,middle,throat
def loopfit(ctrl,k):
 vals=np.array(ctrl,float);vals[:,0]%=64.
 vals=vals[np.argsort(vals[:,0])]
 v=np.vstack([vals[1:],vals[:1]])
 return CubicSpline(np.r_[vals[:,0],64.],np.r_[vals[:,1:],vals[:1,1:]],bc_type='periodic')(k)
def pivot(p):
 d=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
 return np.c_[d[:,1],-d[:,0]]
def roll(y):return R(y,-68.,26.)
def baseplate(y):return 19.1*roll(y)+5.23*R(y,-103.,-158.)
def deck(y):return 12.28+baseplate(y)
def width(n=128):return np.arange(n)*(64./n)
def shellgrid(n=128):
 ctrl=shoe_curves()
 j=width(n)
 f=np.minimum(j,64.-j)
 sole,apron,middle,throat=[loopfit(q,j) for q in ctrl]
 norm2=pivot(sole)
 # Narrow the heel opening around the ankle and lower the fold above the instep.
 pinch=R(f,13.,21.)*R(f,31.,26.)+.27*R(f,29.,32.)
 pinch*=np.where(j<32.,1.,.53)
 throat[:,:2]-=(pivot(throat)*(pinch*3.3)[:,None])
 throat[:,2]-=2.1*R(f,18.,9.)
 middle[:,:2]-=pivot(middle)*(pinch*1.31)[:,None]
 middle[:,0]-=np.sign(middle[:,0])*R(f,1.,8.)*R(f,17.,10.)*np.where(j<32.,3.8,5.)
 middle[:,2]+=R(f,1.,8.)*R(f,17.,11.)*4.6
 middle[:,2]-=R(f,4.,0.)*1.29
 # A subtle pinch at the last; fuller over the ball, then roll onto the apron.
 base=xyz(*sole.T,deck(sole[:,1])+.128)
 shift=.41+.74*R(f,5.,12.)-.76*R(f,15.,22.)
 toe=R(f,16.,2.)
 side=R(f,1.4,7.)*R(f,19.,12.)
 middlewall=sole+norm2*shift[:,None]
 rim=xyz(*middlewall.T,base[:,2]+(apron[:,2]-base[:,2])*(.49-.081*toe))
 pen=.64-.49*R(f,13.,21.)
 mid=apron.copy();mid[:,:2]+=pen[:,None]*(middlewall-apron[:,:2])
 mid[:,2]=apron[:,2]-(apron[:,2]-base[:,2])*(.194+.055*side)
 # The tongue has one broad crown, concave at its base and rolled at the throat.
 shoulder=blend(middle,throat,.655)
 shoulder[:,2]+=(.53-1.83*R(f,11.,3.))*R(f,17.5,12.)
 shoulder[:,1]-=1.51*R(f,14.,4.)
 shoulder[:,0]+=np.sign(shoulder[:,0]+.5)*(.71*R(f,2.,5.)*R(f,15.,10.))
 pts=np.stack([base,rim,mid,apron,middle,shoulder,throat])
 # Non-uniform shape interpolation, concentrated edge flow around tongue, heel and toe seam.
 t=np.array([0.,.174,.288,.41,.677,.863,1.])
 spline=CubicSpline(t,pts,bc_type='natural')
 ts=np.array([0,.012,.033,.064,.112,.174,.216,.256,.288,.332,.365,.393,.41,.428,.452,.496,.544,.599,.64,.677,.718,.756,.792,.831,.863,.895,.924,.949,.968,.984,.994,1.])
 t=arcrows(pts);t=t/t[-1]
 # A local cumulative arc-length knot sequence avoids local rail reversals.
 g=[]
 for i in range(n):
  u=arc(pts[:,i]);u/=u[-1]
  spline=CubicSpline(u,pts[:,i],bc_type='natural')
  g.append(spline(ts))
 g=np.stack(g,axis=1)
 # Settle the leather between the pinned last outline and collar edge. Spread the parametric singularity under the strap.
 r=R(f,18.,10.)
 g[-1,:,:2]-=pivot(throat)*((.68+2.95*R(f,2.,10.))*R(f,21.,15.)+.43*R(f,27.,31.))[:,None]
 g[-2]=.23*g[-3]+.77*g[-1]
 raw=g.copy()
 res=np.linspace(0.,1.,len(g))
 g=CubicSpline(ts,g,bc_type='natural')(res)
 raw=g.copy()
 for j in range(96):
  sides=(np.roll(g,-1,axis=1)+np.roll(g,1,axis=1))*.5
  vertical=(g[2:]+g[:-2])*.5
  z=(.57*vertical+.43*sides[1:-1])-g[1:-1]
  k=R(res[1:-1],.068,.26)*R(res[1:-1],1.,.78)
  g[1:-1]+=(.59*z+(.020+.033*(1.-r)+.074*R(f,10.,4.))[None,:,None]*(raw[1:-1]-g[1:-1]))*(.61+.39*k)[:,None,None]
 # Use a rounded leather cross-section for the forefoot. The crown follows one curve under the strap.
 s=[-152.,-145.,-138.,-130.,-123.,-112.,-100.,-90.,-80.,-70.,-60.,-50.,-40.,-30.,-24.,-20.]
 section=np.array([[-27.3,21.,34.8],[-38.5,33.8,44.5],[-43.1,38.8,48.2],[-45.4,42.,51.2],[-46.5,44.1,53.3],[-47.1,46.3,55.84],[-47.3,47.6,58.81],[-46.9,48.1,62.82],[-45.9,48.4,67.86],[-44.7,48.4,73.5],[-43.2,48.2,79.73],[-41.4,47.6,86.78],[-39.7,46.8,94.07],[-38.1,45.7,101.78],[-37.4,45.1,106.79],[-37.,44.6,109.61]])
 x,y,z=g.transpose(2,0,1)
 xi,xo,zh=CubicSpline(s,section,bc_type='natural')(np.clip(y,s[0],s[-1])).transpose(2,0,1)
 cx=-2.8+.75*R(y,-124.,-56.)
 xa=np.where(x>cx,xo-cx,cx-xi)
 base=deck(y)+.128;zc=base+.173*(zh-base)
 u0=abs((x-cx)/xa);u1=np.maximum(0.,(z-zc)/(zh-zc))
 power=3.73-1.43*R(y,-107.,-35.)
 r=np.maximum(.64,(u0**power+u1**power)**(1./power))
 force=R(y,-147.,-126.)*R(y,-24.,-48.)*R(z,base,zc+.8)
 ratio=force*(1./r-1.)
 g[:,:,0]+=(x-cx)*ratio
 g[:,:,2]+=(z-zc)*ratio
 return g,res
def upper(m,s=1):
 k=sockside(s);g,ts=shellgrid()
 n,w=g.shape[:2];B=-basis(g)
 # Rounded collar edge and continuous leather lining, with more thickness at the heel.
 thick=1.57+R(ts,.47,.97)[:,None]*.74
 B=unit(gaussian_filter(B,(1.23,1.72,0.),mode=('nearest','wrap','nearest')))
 inner=g-B*thick[:,:,None]
 inner[0,:,2]=deck(inner[0,:,1])+.166
 # tangent along the surface, perpendicular to the rim edge
 down=unit(np.roll(g[-1],1,0)-np.roll(g[-1],-1,0))
 up=unit(np.cross(B[-1],-down))
 assert np.min(np.sum(up*(g[-1]-g[-2]),axis=1))>0
 lip=[]
 for ph in np.linspace(0.,pi,9)[1:-1]:
  lip.append(g[-1]+((np.cos(ph)-1.)*B[-1]+np.sin(ph)*up)*.5*thick[-1])
 # A rolled collar, inset sewn channel and burnished edge. Sample by surface distance.
 low=g[:25]
 a0=np.cumsum(length(np.diff(g,axis=0))[::-1],axis=0)[::-1]
 a0=np.vstack([a0,np.zeros((1,w))])
 cuts=np.array([6.94,6.,5.44,5.12,4.87,4.38,3.17,1.71,.83,.26,0.])[:,None]
 d=np.vstack([a0[24]*.721+cuts[0]*.279,a0[24]*.361+cuts[0]*.639,np.broadcast_to(cuts,(len(cuts),w))])
 assert np.all(np.diff(d,axis=0)<0)
 def redistribute(data):
  out=np.stack([CubicSpline(a0[::-1,i],data[::-1,i],bc_type='natural')(d[:,i])for i in range(w)],axis=1)
  return out
 raiseBy=.425*R(d,5.31,4.39)*R(d,0.,1.28)-.112*ga(d-5.29,.362)
 gg=redistribute(g)+unit(redistribute(B))*raiseBy[:,:,None]
 g=np.concatenate([low,gg])
 n=len(g)
 layers=np.concatenate([g,lip,inner[::-1]])
 v,q=squaremesh(layers,loop=True)
 return new(m,'11 牛皮鞋面与内衬.'+k,'leather',locate(v,s),q,grid=layers.shape[:2],ts=ts,p=v,outer=n,inside=n+len(lip))
def trial():
 m=Model();emit_sock(m,1);upper(m)
 examine(m,True);m.dump('last',False)
 flatshade(m,'last')
if __name__=='__main__':trial()
