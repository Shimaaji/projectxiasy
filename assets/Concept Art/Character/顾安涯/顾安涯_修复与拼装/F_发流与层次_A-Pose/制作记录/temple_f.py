"""Loft the continuous temple locks in radial slices of the authored head frame.
x right on sheet, d behind, y down. Station records are controls set against
aligned high/quad cuts. Forehead hair flows BEHIND this ledge.
"""
from polar_f import *
from fit_f import *
def fitlip(P,sg):
 data=np.load(D/'分缝截面.npz')
 x,d,t=P[:,12,:].T;x=x*sg
 sd='L' if sg>0 else 'R'
 q,h=[data[r+sd] for r in 'QH']
 def take(a,i):
  b=make_smoothing_spline(a[:,0],a[:,i],lam=5.)
  return b(np.clip(x,0.,50.))
 w=R(x,4.,14.)
 k=.34*w
 tnew=take(q,1)*(1.-k)+take(h,1)*k
 dnew=take(q,2)*(1.-k*.54)+take(h,2)*k*.54
 fraction=R(np.arange(len(P)),14.,6.5)*R(np.arange(len(P)),-.25,1.2)
 dr=(tnew-t)*fraction
 dx=(dnew-d)*fraction
 P[:,:,2]+=dr[:,None]*np.array([0.,0.,0.,0.,.022,.073,.161,.258,.36,.48,.65,.826,1.,.776,.494,.216,.071,.01,0.,0.,0.,0.,0.,0.])*.94
 P[:,:,1]+=dx[:,None]*np.array([0.,0.,0.,0.,0.,0.,.014,.047,.13,.31,.6,.85,1.,.84,.59,.34,.15,.04,0.,0.,0.,0.,0.,0.])*.86
 return P
def tuckinside(g,sg):
 # Return plane of the ledge. It narrows towards the outer brow and joins the fringe.
 x,d,t=np.moveaxis(g,-1,0)
 a=np.abs(x);s=np.arange(g.shape[1])[None,:]
 y=cs([0.,12.,19.,25.,32.,38.,42.,46.,51.,62.],[0.,.0,.45,3.,5.45,7.4,8.3,7.25,3.36,0.],a)*R(t,120.,97.)
 b=cs([0.,12.,21.,29.,35.,41.,45.,50.,60.],[0.,.0,.6,1.67,2.94,3.83,3.8,2.5,0.],a)*R(t,121.,95.)
 T=np.array([0,0,0,0,0,0,0,0,0,0,0,0,0,.48,.73,.94,1.,.96,.83,.62,.40,.21,.09,.01])
 B=np.array([0,0,0,0,0,0,0,0,0,0,0,0,0,.69,.97,1.,.93,.77,.58,.41,.25,.11,.028,0])
 u=g.copy();u[:,:,2]-=T*y;u[:,:,1]+=B*b
 # A narrow elevated peak broadens into the temple. Preserve the edge's projected tangent.
 delta=cs([0.,5.,11.,15.,20.,27.,33.,38.,42.,47.,54.,62.],[0.,-.47,-1.61,-1.74,-1.06,.63,1.98,2.46,1.91,.73,.18,.0],a)*R(t,120.,93.)
 u[:,:,2]+=delta*np.array([0.,0.,0.,0.,.024,.069,.132,.21,.32,.48,.68,.86,1.,.67,.28,.036,-.087,-.09,-.05,-.01,0.,0.,0.,0.])
 return u
def fan(g):
 p=g.copy();x,d,t=np.moveaxis(g,-1,0)
 # Spread the roots into a continuous dome following the lower line of both saddles.
 X=np.abs(x)
 offset=cs([0.,9.,17.,23.,29.,34.,39.,44.,49.,55.,67.],[0.,-.58,.05,1.35,3.47,5.63,7.81,8.44,6.22,2.1,0.],X)
 e=R(t,146.,98.)*R(d,-111.,-86.)
 p[:,:,2]-=(1.048+.055*R(x,0.,-25.))*e*offset
 p[:,:,1]-=.19*e*offset
 return p
def loft(m,sg):
 side='L'if sg>0 else 'R'
 k='23 耳前长束.'+side
 base=proj(rings(m[k]));h,w=base.shape[:2]
 a0=polar(base,sg)[:,:,0].mean(1)
 # angle, foremost d, r of edge, back d, r of back, outward bow, undercut, phase
 A=np.array([
 [0,-76.8,94.0,-54.7,105.3,1.35,3.85,0],
 [3,-80.8,99.5,-54.7,106.3,2.4,5.8,0],
 [8,-84.5,104.5,-54.7,108.55,4.9,10.1,0],
 [13,-85.6,105.9,-54.55,110.4,7.2,13.4,0],
 [20,-86.2,101.7,-54.15,111.8,8.4,13.3,0],
 [26,-87.5,95.2,-53.99,110.5,8.2,11.35,0],
 [33,-90.1,86.1,-53.85,107.6,7.35,8.7,0],
 [43,-94.7,77.9,-53.85,103.8,6.2,5.0,0],
 [54,-93.75,74.35,-53.05,100.6,6.55,3.4,0],
 [63,-91.9,73.25,-52.4,98.7,7.05,3.65,.0],
 [72,-89.1,74.6,-50.4,96.8,7.6,4.2,.1],
 [80,-85.3,77.65,-47.75,95.7,7.9,4.65,.25],
 [87,-80.5,81.55,-45.1,95.8,8.05,4.95,.55],
 [94,-73.35,85.45,-42.7,96.7,8.35,5.15,.95],
 [102,-62.4,90.3,-39.6,99.8,8.05,5.8,1.55],
 [110,-54.25,95.7,-34.8,104.2,8.25,6.8,2.45],
 [118,-48.3,102.8,-29.5,110.2,8.1,7.2,3.2],
 [126,-42,110,-24,116,7.4,7.1,4.0]])
 if sg<0:
  A[:,1]+=.54*np.sin(np.radians(2.*A[:,0]))
  A[:,2]+=cs([0,7,16,42,66,80,94,104,126],[0.,.5,.65,.8,.71,.94,-.84,-3.8,-5.8],A[:,0])
  A[:,3]+=cs([0,15,34,54,77,94,108,126],[0.,.64,1.32,1.5,.5,-.06,-.06,-.2],A[:,0])
  A[:,4]+=cs([0,7,17,28,54,79,96,110,126],[0.,1.35,-.2,-1.,-.9,.1,-2.06,-4.45,-6.],A[:,0])
  A[:,5]+=-.72*R(A[:,0],0.,13.)*R(A[:,0],61.,25.)
 n=next(i for i,a in enumerate(a0) if a>120)
 # blend sampling near bridge, clustered round parting
 sref=arc(base.mean(1))
 sa=np.arange(n+1,dtype=float)/n
 av=.075+(a0[n]-.075)*(.53*sa+.47*sa**1.76)
 vals=av*(1.-R(av,55.,111.))+a0[:n+1]*R(av,55.,111.)
 def loftcurve(th):
  rec=cs(A[:,0],A[:,1:],th)
  f,r,b,rb,ot,it,tw=rec.T
  ph=(np.arange(w)[None,:]+tw[:,None])*(2.*np.pi/w)
  u=.5+.5*np.cos(ph);s=np.sin(ph)
  t0=np.broadcast_to(th[:,None],s.shape)
  # high side launches from a narrow crease; return side flares inwards
  rid=R(th,44.,29.)[:,None]*np.maximum(0.,-s)
  u+=rid*(1.-u)*.079
  d=f[:,None]*(1.-u)+b[:,None]*u
  ro=r[:,None]*(1.-u)+rb[:,None]*u
  rr=ro+np.where(s>=0,ot[:,None]*s,it[:,None]*s)
  # concave return: shadows are cast by actual overhangs
  dip=cs([0,3,8,13,20,26,33,40,48],[1.72,4.95,4.4,5.4,8.05,7.5,5.2,1.4,0.],th)
  rr-=np.maximum(-s,0.)*(1.-u)**1.6*dip[:,None]
  rr+=2.28*R(d,-77.,-57.)*R(t0,9.,21.)*R(t0,40.,25.)*np.maximum(-s,0.)*(1 if sg<0 else .71)
  d-=cs([0.,11.,23.,34.,43.,54.,64.,74.,85.,94.],[0.,0.,.6,3.3,3.99,5.32,3.95,1.5,.48,0.],th)[:,None]*(1-u)
  # stylised break between top and underneath. Continuous along the sweep,
  # the last uphill loop and first underside loop sit behind the rolled front edge.
  section=R(t0,42.,23.)*R(t0,.1,7.5)
  dx=np.array([0.,0.,0.,0.,0.,.12,.3,.57,.74,.81,.72,.25,-1.65,1.26,1.1,.42,.07,0.,0.,0.,0.,0.,0.,0.])
  dy=np.array([0.,0.,0.,0.,0.,0.,0.,0.,-.05,-.14,-.09,.12,1.52,.21,-.11,-.12,-.03,0.,0.,0.,0.,0.,0.,0.])
  d+=section*dx
  rr+=section*dy
  return unpolar(xyz(t0,d,rr),sg)
 P=fitlip(loftcurve(vals),sg)
 old=base[:n+1]
 w0=R(vals[:,None,None],92.,119.)
 out=base.copy()
 out[:n+1]=P*(1-w0)+old*w0
 c=out.mean(1);s=arc(c)
 band=5.7+4.*R(s,24.,61.)+1.5*R(s,66.,169.)
 wt=1.+8000.*R(s,1.,0.)
 clean=solve_curve(out,s,band,wt,k2=.43,k3=.97)
 dv=clean-out
 out+=dv*R(c[:,2],208.,129.)[:,None,None]
 return tuckinside(out,sg)
def trim(g,start,hold,fade,sg):
 h=len(g);c=g.mean(1);s=arc(c)
 knots=np.array([0.,hold,h-1.])
 x=np.arange(h)
 t0=start+(hold-start)*x/hold
 # redistribute loops at the shorter root; all paths remain ordered
 if hold<h-2:
  a=hold
  u=x[:a+1]/hold
  phi=(hold/(hold-start)-1.)
  phi=min(1.92,phi)
  t0[:a+1]=start+(hold-start)*(u+phi*(u**3-u**2))
  t0[a:]=x[a:]
 else:t0=start+(h-1.-start)*x/(h-1.)
 return CubicSpline(np.arange(h),g)(t0)
def roundcap(g):
 # Preserve phase and depth of each cap while normalizing its first ring.
 u=np.linspace(0.,2.*np.pi,len(g[0]),endpoint=False)
 A=np.stack([np.ones_like(u),np.cos(u),np.sin(u)],1)
 coeff=np.linalg.pinv(A)
 x=g.copy()
 for j in range(6):
  t=R(j,0.,6.);x[j]=g[j]*t+(1.-t)*(A@(coeff@g[j]))
 return x
def short(m,sg):
 k='22 贴脸弧.'+('L' if sg>0 else 'R')
 g=proj(rings(m[k]))
 g=trim(g,18.,len(g)-1,0.,sg)
 c=g.mean(1);p=polar(c,sg);a=p[:,0]
 t=c[:,2]
 shrink=cs([104,117,133,151,171,185,202,214,238],[.16,.24,.35,.405,.485,.58,.74,.81,.92],t)
 shrink*=R(arc(c),-7.,18.)*.64+.36
 offset=cs([104,117,135,152,172,193,207,222,240],[3.8,2.61,1.01,2.2,3.5,3.3,2.,.16,0.],t)
 slide=cs([104,117,136,153,171,193,207,220],[2.1,2.23,1.54,.84,0.,-.24,-.6,0.],t)
 f1=g[:,0 if sg>0 else 10]*(1.-shrink[:,None])+shrink[:,None]*c
 return roundcap(f1[:,None,:]+shrink[:,None,None]*(g-c[:,None,:])+xyz(sg*slide,offset,np.zeros_like(t))[:,None,:])
def thin(m,sg):
 k='26 耳前细束.'+('L' if sg>0 else 'R')
 g=proj(rings(m[k]))
 g=trim(g,32 if sg>0 else 28,66,0.,sg)
 c=g.mean(1);s=arc(c);t=c[:,2]
 dr=cs([199,205,214,232],[-1.0,-.7,-.45,0.],t)
 shift=cs([199,205,216,232],[.2,.25,.15,.0],t)
 return c[:,None,:]+(g-c[:,None,:])*(.09+.91*R(s[:,None,None],-5.,35.))+xyz(sg*dr,shift,np.zeros_like(t))[:,None,:]
def room(U,V,dir):
 # Convex-hull separation in the sectioning plane, along a chosen motion.
 # The separating axis with the highest travel limit is the last one to close.
 n=np.linspace(-np.pi,np.pi,241)
 N=np.c_[np.cos(n),np.sin(n)]
 N=N[N@dir>.117]
 sep=(V@N.T).min(0)-(U@N.T).max(0)
 return np.max((sep-.245)/(N@dir))
def clearance(m,g,dir):
 keys=[k for k in paths(m) if k.startswith('22 刘海')]
 surf={k:(proj(m[k]['v']),tris(m[k]['q']))for k in keys}
 lim=[]
 for i,ring in enumerate(g):
  t=ring[0,2]
  vals=[]
  for k,(p,f) in surf.items():
   if t>p[:,2].max() or t<p[:,2].min():continue
   x=slice3(p,f,t,axis=2,segments=True)
   if x.size:vals.append((room(ring[:,:2],x.reshape(-1,x.shape[-1])[:,:2],dir[i]),k))
  lim.append(min(vals,default=(9.,'-'))[0])
 return np.array(lim)
def accent(m,sg,debug=False):
 k='22 眉梢细缕.'+('L' if sg>0 else 'R')
 g=proj(rings(m[k]));t=g[:,0,2];s=arc(g.mean(1))
 if sg>0:
  angle=cs([86.,108.,133.,157.,174.,199.],[-16.,-7.,0.,13.,-18.,-20.],t)
 else:
  angle=cs([94.,116.,136.,155.,179.,200.],[45.,42.,38.,34.,31.,36.],t)
 a=np.radians(angle);dir=np.stack([np.sin(a),np.cos(a)],1)
 lim=clearance(m,g,dir)
 # smooth displacement bounded by the supporting planes. Leave the tip free.
 from scipy.optimize import minimize
 H=np.diff(np.eye(len(s)),n=2,axis=0)
 J=np.diff(np.eye(len(s)),n=3,axis=0)
 offset=np.clip(lim,.0,2.3 if sg>0 else 4.55)
 end=R(s[-1]-s,1.,34.)
 z=(.89*offset if sg>0 else .93*offset)*end
 z[0]=lim[0];z[1]=lim[1]
 w=1.+5.*R(s,7.,0.)+6.*(1.-end)
 M=np.diag(w)+3.1*H.T@H+12.*J.T@J
 M+=(np.diag(.3*R(s,8.,25.)) if sg>0 else np.diag(.07*R(s,78.,100.)))
 b=z*w
 res=minimize(lambda x:(.5*x@(M@x)-b@x, M@x-b),z,jac=True,method='L-BFGS-B',bounds=list(zip(np.zeros(len(s))-.14,lim)))
 assert res.success
 if debug:print(k,np.round(np.c_[lim,res.x],2))
 g[:,:,:2]+=res.x[:,None,None]*dir[:,None,:]
 return g
def sideburn(g,sg):
 # A diagonal, tapered secondary plane below the temple. Keep an opening over the ear.
 h,w=g.shape[:2]
 c=g.mean(1);t=c[:,2]
 x=sg*g[:,:,0];d=g[:,:,1]
 lo=x.min(1);hi=x.max(1)
 u=(x-lo[:,None])/(hi-lo)[:,None]
 v=u-u.mean(1)[:,None]
 slope=((v*d).sum(1)/(v*v).sum(1))
 r=d-d.mean(1)[:,None]-slope[:,None]*v
 # Small plane at the upper pole sits beneath 23. The low end returns to the original point.
 A=np.array([
 [139.,66.85,68.85,-78.0,-75.9,.50],
 [145.,65.1,75.48,-78.,-68.3,1.66],
 [154.,65.9,79.82,-77.6,-65.1,2.18],
 [162.,67.1,82.25,-76.3,-63.24,2.56],
 [170.,68.7,84.92,-74.7,-60.85,2.68],
 [179.,69.9,85.8,-72.6,-58.5,2.81],
 [187.,70.6,85.05,-70.3,-57.2,2.79],
 [198.,71.2,82.9,-67.2,-56.1,2.62],
 [210.,71.1,80.8,-62.8,-54.2,2.41],
 [225.,69.,77.,-59.,-53.,2.12]])
 a,b,f,z,wid=cs(A[:,0],A[:,1:],t).T
 if sg<0:b-=1.05*R(t,149.,169.)*R(t,208.,186.)
 xt=a[:,None]+(b-a)[:,None]*u
 dt=f[:,None]+(z-f)[:,None]*u+r*(2.*wid/np.ptp(r,axis=1))[:,None]
 p=g.copy()
 p[:,:,0]=sg*xt
 p[:,:,1]=dt
 p[:,:,2]-=5.77*R(t,164.,136.)[:,None]
 return roundcap(g+(p-g)*R(t,218.,183.)[:,None,None])
def revise(m):
 ret={}
 for sg,sd in [(1,'L'),(-1,'R')]:
  for name,fn in [('23 耳前长束.',loft),('22 贴脸弧.',short),('26 耳前细束.',thin)]:
   ret[name+sd]=fn(m,sg)
  ret["22 眉梢细缕."+sd]=accent(m,sg)
  for nm in ['24 鬓角.','26 拂肩外丝.','26 掠肩短梢.']:
   k=nm+sd
   if k not in m:continue
   g=proj(rings(m[k]));q=polar(g,sg);a=q[:,:,0].mean(1)
   if nm.startswith('24'):
    q[:,:,2]-=2.1*R(a,113.,89.)[:,None]
    q[:,:,1]-=2.65*R(a,115.,91.)[:,None]
   elif '拂肩' in nm:
    q[:,:,2]+=cs([50,72,89,101,112,118,126],[1.8,3.55,5.85,4.65,1.9,.35,0.],a)[:,None]
    q[:,:,1]+=cs([50,65,83,101,111,126],[4.4,3.8,.51,-.77,-.5,.0],a)[:,None]
   else:q[:,:,2]+=6.52*R(a[:,None],123.,89.)
   q1=unpolar(q,sg)
   ret[k]=sideburn(q1,sg) if nm.startswith("24 ") else q1
  for k,g in ret.items():
   if k.endswith(sd) and k.startswith(('23 ','26 ')):
    t=g[...,2];dx=(5.95 if sg>0 else 3.6)*np.exp(-((t-225.)/67.)**2)*R(t,125.,196.)*R(t,361.,297.)
    g[:,:,0]+=sg*dx
    g[:,:,1]-=.44*dx
 for k in paths(m):
  if k.startswith(('22 刘海','22 眉梢')):
   ret[k]=fan(ret.get(k,proj(rings(m[k]))))
 return apply(m,ret)
def run(tag):
 m=revise(Model().load('test2'))
 quality(m,True)
 stress(m,True)
 m.dump(tag,False)
 return m
if __name__=='__main__':
 tag=sys.argv[1];m=run(tag)
 if 'slice' in sys.argv:plotpolar(m,1,tag+'_slice','Q')
 for md in (1,0):savekey(tag,md)
