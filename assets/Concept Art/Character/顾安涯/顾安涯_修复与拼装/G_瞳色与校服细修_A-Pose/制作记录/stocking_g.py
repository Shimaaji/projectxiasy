"""Continuous leg to foot and a separate, hollow, short stocking."""
from geom_g import *
SHIN='02 腰腿与短袜'
NEWLEG='02 腰腿与足弓'
def footrail(nw=64):
 # Inside the sock. One section crosses the instep and wraps under the heel.
 # anterior y, anterior z, posterior y, posterior z, half breadth, lateral bias
 ctrl=np.array([
 [6.30,234.,73.,234.,26.36,0.],[6.47,219.,73.34,219.,26.,-.04],[7.68,198.,73.17,198.,25.62,-.36],
 [8.89,174.,72.5,174.,25.08,-.55],[9.1,157.,72.92,156.,24.92,-.54],[7.43,140.,74.84,137.,25.62,-.54],
 [3.61,129.,78.67,122.,26.92,-.56],[-1.5,119.,82.41,106.,28.48,-.35],
 [-8.65,110.,85.34,91.,29.22,-.08],[-18.8,101.,86.88,76.,28.18,.17],
 [-26.8,94.6,87.28,64.,27.96,.33],[-33.7,89.32,84.8,51.6,28.49,.63],
 [-38.6,85.78,79.,43.6,28.92,1.01],[-43.7,82.17,69.5,39.5,29.77,1.52],
 [-49.7,78.3,55.5,37.71,30.84,2.02],[-56.6,73.49,38.,37.29,31.23,2.79],
 [-62.2,69.6,18.,37.25,31.85,3.52],[-67.6,66.,.1,34.27,32.04,3.6],
 [-74.1,62.09,-15.,29.79,33.92,3.19],[-80.3,58.6,-30.,25.7,36.29,2.58],
 [-87.4,54.8,-46.,21.08,38.13,1.22],[-95.5,51.4,-61.,18.05,39.55,-.34],
 [-103.9,48.91,-77.,17.65,39.49,-1.27],[-113.,46.81,-94.,17.92,37.95,-2.69],
 [-122.41,45.34,-108.,18.27,34.35,-4.29],[-130.7,44.08,-120.,19.69,29.52,-6.21],
 [-136.14,42.63,-130.9,21.15,22.9,-9.37],[-139.72,40.29,-137.12,24.38,16.12,-12.63],
 [-141.69,37.65,-140.69,27.69,9.59,-14.06],[-142.51,34.44,-142.42,30.96,3.91,-14.32]])
 # Finite toe rim; the navicular and the malleoli stay under the cloth.
 st=np.r_[0.,np.cumsum(np.sqrt(.5*(length(np.diff(ctrl[:,:2],axis=0))**2+length(np.diff(ctrl[:,2:4],axis=0))**2)))]
 stations=np.unique(np.r_[np.linspace(0.,st[5],22),np.linspace(st[5],st[-6],54),np.linspace(st[-6],st[-1],10)])
 p=CubicSpline(st,ctrl,bc_type='natural')(stations)
 yf,zf,yb,zb,w,c=[col[:,None] for col in p.T]
 a=(np.arange(nw)*TWOPI/nw)[None,:]
 sn=np.sin(a);cs=np.cos(a);x=c+w*cs
 shoe=R(yf,-54.,-97.)
 y=(yb+yf)/2.+(yb-yf)*sn*.5;z=.5*(zf+zb)+.5*(zb-zf)*sn
 # A flatter sole, a soft arch on the medial wall and a toe box biased to the big toe.
 bottom=R(sn,.0,.91)*R(zf,97.,44.)*R(yf,-140.,-119.)
 z-=bottom*(1.-sn)*6.3
 z+=R(zf,94.,57.)*R(zf,46.,72.)*R(cs,.03,-.87)*R(sn,.01,.87)*2.29
 slope=shoe*R(yf,-140.,-121.)*(1.-.22*sn)
 z-=1.63*slope*cs
 x-=2.43*R(sn,.12,-.91)*R(zf,114.,77.)*R(zf,49.,73.)
 x+=2.69*R(cs,-.21,-.87)*R(zf,90.,73.)*R(zf,54.,74.)
 x+=1.06*ga(z-102.-3.*cs,12.8)*cs
 x+=1.22*R(sn,-.11,.9)*R(zf,134.,103.)*R(zf,59.,96.)*np.sin(cs*2.)
 return xyz(x,y,z)
def expanded(g):
 N=basis(g)
 normal=gaussian_filter1d(N,1.09,1,mode='wrap')
 return unit(gaussian_filter1d(normal,1.,0))
def foot_shell(s=1,nw=64):
 g=footrail(nw);N=expanded(g)
 x,y,z=g.transpose(2,0,1);h,w=x.shape
 a=np.arange(w)[None,:]*TWOPI/w
 # Slim bias-knit folds die out over the instep and on the sides, with a second offset fold at the ankle.
 side=R(np.sin(a),.73,-.81)
 phase=.64 if s>0 else -.27
 rip=R(z,76.,136.)*R(z,218.,166.)
 folds=3.21*ga(z-127.-10.2*np.sin(a+phase)-3.85*np.sin(3.*a),4.81)
 folds+=2.83*ga(z-147.-13.6*np.cos(a-.26*phase),6.11)*(.21+.79*side)
 folds+=1.65*ga(z-162.+4.68*np.cos(a+.41)-6.2*np.sin(2.*a),5.65)*(.5+.4*np.sin(a+.81))
 folds+=.58*ga(z-182.+10.*np.sin(a-.12),9.08)
 folds+=.89*ga(z-114.+3.2*np.sin(a+.15),5.1)*R(np.cos(a+phase),.4,-.56)
 bump=rip*(folds+1.28+.91*np.sin(a+1.7)+.49*np.sin(3.*a-.4))
 thickness=1.84+.24*R(z,34.,126.)+.52*R(z,127.,211.)
 # Front toe join runs lightly from the medial to the lateral edge.
 toe=ga(y+108.65-.042*x,1.06)*R(z,29.,43.)
 ext=thickness+bump+toe*.52
 outer=g+N*ext[:,:,None]
 inner=g+N*np.maximum(.69,ext-1.12)[:,:,None]
 return g,outer,inner
def emit_sock(m,s):
 k=sockside(s);g,outer,inner=foot_shell(s)
 n,w=outer.shape[:2]
 gr=np.concatenate([outer[::-1],inner])
 v,q=squaremesh(gr,caps=(True,True))
 a=new(m,'14 短袜 · 脚尖至袜筒.'+k,'sock',locate(v,s),q,grid=(2*n,w),p=v,half=n)
 return a
def emit_cuff(m,s):
 # true double-walled rib cuff, hem turned under at its lower lip
 prof=np.array([
  [220.9,30.4,37.53],[220.1,30.97,38.07],[220.1,31.37,38.49],[220.69,31.61,38.74],
  [221.77,31.68,38.81],[222.55,31.34,38.47],[223.39,31.46,38.73],
  [226.,31.32,38.63],[231.,31.13,38.53],[236.9,31.03,38.52],[241.9,31.24,38.65],
  [245.1,31.65,38.94],[246.91,31.68,38.92],[248.26,31.22,38.52],[249.09,30.55,37.97],
  [249.16,29.74,37.14],[248.67,29.03,36.38],[247.84,28.78,35.97],[245.89,28.77,35.96],
  [240.,29.08,36.34],[236.,29.27,36.43],[234.,29.61,36.87],[230.,29.73,37.11],[224.,29.98,37.27],[222.,30.08,37.31]])
 z,rx,ry=[col[:,None] for col in prof.T];nw=128
 a=np.arange(nw)[None,:]*TWOPI/nw
 z=z+.75*np.sin(a-.59)+.43*np.sin(2.*a+.55)
 rib=.145*np.cos(32.*a)*R(rx,30.02,31.14)
 g=xyz((rx+rib)*np.cos(a),39.96+(ry+rib)*np.sin(a),z)
 v,q=squaremesh(g,loop=True)
 return new(m,'14 短袜 · 罗纹折边.'+sockside(s),'rib',locate(v,s),q,grid=g.shape[:2],p=v)
def footjoin(m,base):
 a=base[SHIN];old=world(a);z=old[:,2];tr=a['q'];keep=z[tr].mean(1)>237.
 ids,rq=np.unique(tr[keep].ravel(),return_inverse=True);q=rq.reshape(-1,4)
 v=old[ids].copy();n=len(v);M=len(q)
 edge=boundary(q);assert len(edge)==2
 start={}
 for l in edge:
  s=1 if v[l,0].mean()>0 else -1
  w=len(l);assert w==64
  g=footrail()
  # Match winding and phase. Refit six rows in the cuff, then preserve the lower leg above the seam.
  p=locate(v[l],s,True)
  ang=np.unwrap(np.arctan2((p[:,1]-40)/33.,p[:,0]/26.))
  j=round(np.mean((ang-s*np.arange(w)*(TWOPI/w)))*w/TWOPI)
  order=(j+s*np.arange(w))%w
  grid=locate(g[:,order,:],s)
  rate=R(v[:,2],254.,236.)*R(s*v[:,0],0.,60.)
  center=[sx(s),sy(s),0.]
  v[:,:2]+=((center[:2]-v[:,:2])*.046)*rate[:,None]
  k0=len(q);i0=len(v);ii=l.copy()
  v,q,loop=tail(v,q,l,grid)
  v,q=close_center(v,q,loop)
  start[str(s)]=[int(k0),len(q),int(i0),len(v),ii]
  # Diffuse the irregular quad spacing in the cut only. Extension remains editable up to the calf.
  use=R(v[:,2],255.,238.)*R(v[:,2],222.,233.)*R(v[:,0]*s,25.,79.)
  v=lap(v,q,use*.345,8)
 b=new(m,NEWLEG,'legs',v,q,keep=keep,ids=ids,seams=start,n0=n,q0=M)
 return b
def build(m,base):
 for s in (1,-1):
  emit_sock(m,s);emit_cuff(m,s)
 return footjoin(m,base)
if __name__=='__main__':
 m=Model();build(m,read_m())
 examine(m,True);m.dump('feet',False)
