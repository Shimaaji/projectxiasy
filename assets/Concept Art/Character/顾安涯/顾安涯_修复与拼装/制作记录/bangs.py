from tresses_gu import *
# front depth sections, in the original normalized space
FZ=[662,700,727,742,748,755,765,777,792,810,830,852,880,904,924,944,958,970,980,989,994,998,1000]
FD=[132,144,151,165,173,179,186,195,201,204,206,204,197,187,173,150,138,121,108,81,61,39,24]
CF=PchipInterpolator(FZ,FD)
def topSpan(z):
 W,B,ed,arc,h,sw=table(z)
 return W*np.sin(np.deg2rad(arc)),ed
def depth_front(x,z):
 X,E=topSpan(np.maximum(774,z));C=CF(np.maximum(z,705))
 beta=2.2-.31*ramp(z,953,987)
 dip=12.85*ramp(z,914,968)*ramp(z,995,980)*np.exp(-(x/21)**2)
 return -C+(C+E)*np.abs(x/X)**beta+dip
def under(m):
 # Continue the underlayer to the crown. Its triangular forehead line stays under the bangs.
 a=m.pop('20 后发内层')
 G=a['v'].reshape(a['rows'],a['cols'],3)
 z=np.array([998.02,997.04,995.86,994.14,992.25,990,987,984,980,975,969.5,964,957,949,940,931,923])
 U=np.linspace(-.996,.996,G.shape[1])
 ar=table(z)[4]
 extra=surf(U[None,:],z[:,None],-ar[:,None]-3.75)
 G=np.concatenate((extra,G),0)
 v,q=squaremesh(G,wrap=False)
 kk=np.arange(G.shape[0])*G.shape[1]
 n=53;rows=[]
 for i in range(len(z)+5):
  z0=(G[i,-1,2]-695)/.49
  x0=G[i,-1,0]/.49;y0=(G[i,-1,1]-10)/.49
  x=np.linspace(x0,-x0,n+1)
  h=15*ramp(z0,1004,997)+6
  # Adjust the crown cap below each root.
  cent=depth_front(0.,z0)+h
  y=cent+(y0-cent)*np.abs(x/x0)**2.17
  zz=z0-2.0*ramp(z0,961,996)*np.exp(-(x/17.)**2)*(1-abs(x/x0))
  # partial retreat at the hairline
  rows.append(place(xyz(x,y,zz),'h'))
 A=np.stack(rows)
 first=np.arange(len(A))*G.shape[1]
 fidx=len(v)+np.arange(len(A)*(n-1)).reshape(len(A),-1)
 ids=np.column_stack((first+G.shape[1]-1,fidx,first))
 v=np.vstack([v,A[:,1:-1].reshape(-1,3)])
 q=np.vstack([q,ids.ravel()[squaretopo(len(A),n+1,False)]])
 b=boundary(q);l=min(b,key=lambda x:v[x,2].std())
 # close top with a regular annulus and one last polar fan
 p=v[l];o=p.mean(0)
 rows=[o+(p-o)*r+[0,0,h] for r,h in [(.80,.37),(.55,.41),(.32,.39),(.14,.35)]]
 v,q,b=tail(v,q,l,rows);v,q=close_center(v,q,b)
 v=fair(v,q)
 fc=np.stack([.5+.5*np.sin((v[:,0]+.4*v[:,1])*.035),np.clip((v[:,2]-648)/539.,0,1)],1)
 m.add('20 内层与发旋','hair',v,q,kind='inner',zone='内层',flowfield=fc,flowUV=fc[q],tan=np.tile([0,0,-1.],(len(v),1)))
def fringe(m):
 # segment boundaries from the full resolution head and Tripo projection
 upper=np.array([[-.947,-.856],[-.849,-.709],[-.703,-.526],[-.52,-.381],[-.375,-.181],[-.174,.206],[.213,.401],[.407,.518],[.524,.718],[.724,.853],[.859,.947]])
 # at z=803 / z=771 / tip / tip z
 keys=[
 [-139,-122,-145,-127,-139,723],[-121,-103,-125,-109,-121,747],
 [-102,-81,-106,-91,-102,748],[-80,-62,-81,-72,-75,756.3],
 [-60,-31,-54,-33,-23,749],[-26,29,-18,24,3.5,751.8],
 [34,59,31,48,22.8,747.6],[62,75,63,68,59,768],
 [77,101,88,104,99.2,754],[103,120,106,124,128,742],[122,139,125,145,140,728]]
 for j,(bounds,tip) in enumerate(zip(upper,keys)):
  side=int(np.sign(j-5));ii=abs(j-5)
  t0=tip[-1];r0=998.25-(j==5)*.45
  z0=np.array([r0,997.1,996,994.5,992.5,990,987,984,980,976,971,966,960,953,946,938,930,921,912,903,894,885,876,867,858,849,840,831,822,813,804,795])
  z=np.r_[z0,np.linspace(794,t0,18)[1:-2],np.linspace(794,t0,18)[-2],t0+.49,t0+.17,t0]
  if ii==5:z=z[z<995.4]
  X,E=topSpan(z)
  xl=X*bounds[0];xr=X*bounds[1]
  wt=ramp(z,856,798)
  target1=tip[0]+(tip[2]-tip[0])*ramp(z,804,768)
  target2=tip[1]+(tip[3]-tip[1])*ramp(z,804,768)
  xl=xl*(1-wt)+target1*wt;xr=xr*(1-wt)+target2*wt
  e=np.clip((z-t0)/(56 if j!=7 else 41),0,1)
  k=np.maximum(.012,1-(1-e)**2.03)
  mid=.5*(xl+xr)
  mid=mid+(tip[-2]-mid)*(1-e)**2.23
  w=.5*(xr-xl)*k
  th=np.arange(18 if j==5 else 14)*(2*pi/(18 if j==5 else 14))
  x=mid[:,None]-np.cos(th)*w[:,None]
  T=np.sign(np.sin(th))*abs(np.sin(th))**.76
  H=np.interp(z,[745,805,873,931,989,999],[9.5,13.5,14,11,6,3])
  g0=depth_front(x,z[:,None])
  g0+=(ii*.51+1.4*np.sin(ii*3.75))*ramp(z,954,855)[:,None]
  y=g0+H[:,None]*(.5-.5*T[None,:]*np.maximum(.045,k[:,None]**.46))
  zh=z[:,None]-2.7*ramp(z,967,997)[:,None]*np.exp(-((x-2)/16)**2)
  G=place(xyz(x,y,zh),'h')
  G[6:-5]=gaussian_filter1d(G,.88,axis=0)[6:-5]
  make_lock(m,'22 刘海 '+str(j+1).zfill(2),G,'bang',side,'刘海',stripe=ii)
def prehair():
 m=backset();under(m);fringe(m)
 return m
def closeup(m,tag='allbang'):
 v,q,cc=m.flatten()
 save(tag,np.hstack([show(v,tris(q),565,695,a,center=(0,0,1088),height=246) for a in [0,51,100]]))
def main():
 m=prehair()
 m.dump('hair1',False)
 m.load('core','cloth','trim','express');test(m);closeup(m)
if __name__=='__main__':main()
