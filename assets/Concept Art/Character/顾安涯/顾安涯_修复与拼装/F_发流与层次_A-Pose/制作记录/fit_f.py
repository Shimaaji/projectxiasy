"""Variational edit on all longitudinal rails in the registered design frame."""
from flow_core import *
from functools import lru_cache
from testgeo import test
@lru_cache(None)
def tables():
 return ({k:v for k,v in np.load(D/'设定投影.npz').items()},{k:v for k,v in np.load(D/'截面轨迹.npz').items()})
def cs(x,y,t):
 return CubicSpline(x,y,bc_type='natural')(np.clip(t,x[0],x[-1]))
def at(c,y):
 use=np.r_[True,np.maximum.accumulate(c[:,2])[1:]>np.maximum.accumulate(c[:,2])[:-1]]
 return np.column_stack([np.interp(y,c[use,2],c[use,j])for j in (0,1)]) if np.ndim(y)>0 else np.array([np.interp(y,c[use,2],c[use,j])for j in (0,1)])
def frontkey(k):
 return k.startswith(('23 ','26 '))
def backkey(k):
 return k.startswith(('21 ','27 ','28 ','25 外'))
def weightlen(t,s,k,mode=1):
 # Characteristic smoothing lengths in design pixels. Third divided differences are taken with
 # arc length as parameter. The crown and the last authored turn get their own local bandwidth.
 left=s[-1]-s
 if backkey(k):
  a=9.6+39.*R(t,87.,253.)*R(t,731.,569.)+14.6*R(t,492.,700.)
  a*=.62+.38*R(left,0.,45.)
 elif frontkey(k):
  a=(9.+17.*R(t,70.,214.))*(1.-.57*R(left,98.,0.))
 elif k.startswith('25 风'):a=np.full_like(s,17.5)
 else:a=5.65+4.53*R(s,0.,46.)*R(left,0.,49.)
 a*=.55+.45*R(s,1.,25.)
 return a*mode
def fair_matrix(s,h,k2=.52,k3=1.,d1=0.,zero=0.):
 n=len(s);h=np.broadcast_to(h,s.shape)
 I=np.eye(n)
 sm=np.diff(s)
 m0=np.convolve(sm,[.5,.5])
 m0[[0,-1]]=np.maximum(m0[[0,-1]],.61*np.median(m0))
 energy=np.diag(m0*zero)
 for i,c in enumerate([d1,k2,k3],1):
  ds=s[i:]-s[:-i]
  I=i*np.diff(I,axis=0)/ds[:,None]
  if not c:continue
  lm=np.interp((s[i:]+s[:-i])*.5,s,h)
  term=I*(((lm*c)**i)*np.sqrt(ds/i))[:,None]
  energy+=term.T@term
 return energy,m0
def solve_curve(p,s,h,wt=1.,k2=.43,k3=1.,d1=0.):
 E,r=fair_matrix(s,h,k2,k3,d1)
 r*=wt
 return np.linalg.solve(E+np.diag(r),r[:,None]*p.reshape(len(p),-1)).reshape(p.shape)
def record_path(a,idx,tag,t):
 data=tables()[1][tag+str(idx)]
 pt=proj(place(data[:,:3],'h'))[::-1]
 u=pt[:,2]
 if idx in (-6,8):
  u=41.+(u-41.)*(1.-.088*R(u,210,526))
 elif -5<=idx<=7:
  u+=143.*R(u,226,704)
 # Preserve an envelope of support from a visible head section where it is reliable.
 p=pt[:,:2].copy()
 z=np.empty((len(t),2))
 for i in range(2):
  a0=median_filter(p[:,i],size=9,mode='nearest')
  z[:,i]=np.interp(t,u,gaussian_filter1d(a0,6.5 if idx<20 else 3.,mode='nearest'))
 return z,R(t,u[0],u[0]+18.)*R(t,u[-1],u[-1]-14.)
def targets(m):
 plates=tables()[0];refd={}
 for k in paths(m):
  a=m[k];g=proj(rings(a));c=g.mean(1);x,d,t=c.T;A=abs(x)
  sg=-1. if k.endswith('R') or np.median(x)<0. else 1.
  parent=a['high_id'];S='L' if sg>0 else 'R'
  p=c.copy()
  H,wh=record_path(a,parent,'H',t)
  Q,wq=record_path(a,parent,'Q',t)
  diff=H-Q
  confidence=wh*wq/(1.+(diff/np.array([11.,20.]))**2).T if False else wh[:,None]*wq[:,None]/(1.+(diff/np.array([11.,20.]))**2)
  mid=.62*H+.38*Q
  residual=(mid-c[:,:2])
  s=arc(c);end=s[-1]-s
  if backkey(k):
   outer=R(A,42.,121.)
   p[:,0]+=np.clip(residual[:,0],-6.,6.)*.29*confidence[:,0]*R(t,64.,140.)*R(t,707.,445.)
   if k.startswith(('21 后发 06','25 外弧')):
    near=plates['edge'+S]
    x0=np.interp(t,near[:,0],near[:,1])
    # Measured curve governs the envelope, not the centreline of the strand below.
    goal=x0-sg*(5.4 if k.startswith('25') else 13.6)
    p[:,0]+=np.clip(goal-x,-4.1,4.1)*R(t,169.,304.)*R(end,35.,120.)*.55
   # Let the curtain turn gradually over the shoulder. Neither isolated head scan includes cloth.
   d0=at(c,178.)[1];d1=at(c,706.)[1]
   r=np.clip((t-178.)/528.,0.,1.)
   q=R(d0,103.,-24.)
   ideal=d0+(d1-d0)*r
   ideal+=cs([164.,229.,300.,366.,447.,533.,636.,706.],np.array([0.,-3.2,.4,5.4,5.8,5.6,4.4,0.])+q*np.array([0.,2.,5.,16.2,17.,10.,.9,0.]),t)
   ideal+=R(d0,40.,112.)*R(t,183.,356.)*R(t,752.,599.)*5.7
   # Blend the low frequency spatial trajectory and use scan z only above the nape.
   p[:,1]+=np.clip(ideal-d,-17.4,18.)*.85*R(t,145.,239.)*R(t,753.,642.)
   p[:,1]+=np.clip(residual[:,1],-5.,5.)*.26*confidence[:,1]*R(t,111.,170.)*R(t,255.,195.)
   # Broad minor divergence of the three longest tapered tips.
   delta={'21 后发 00':[-5.,1.,-4.],'21 后发 01.R':[-4.,-1.,-3.],
    '21 后发 01.L':[8.,1.,4.],'21 后发 02.L':[4.,0.,2.8],
    '21 后发 04.L':[5.,.6,1.5],'21 后发 05.R':[-1.,2.,-1.8],
    '27 中束偏右':[-3.,2.7,2.8],'25 外弧细束.R':[-7.2,.9,-4.2],
    '25 外弧细束.L':[5.,-1.4,1.3]}.get(k,[0.,0.,0.])
   p+=np.array(delta)*R(end[:,None],135.,0.)
   # A coherent, sweeping path across the scapula. Phase varies over depth.
   p[:,1]+=q**.94*cs([158.,221.,278.,315.,363.,406.,476.,535.,613.,724.,817.],
                          [0.,5.2,8.1,4.2,2.5,5.1,11.5,13.,8.7,2.2,0.],t)*R(t,139.,219.)
   # Gentle sideways motion; avoid a hard corner turning inwards at exactly the same height.
   lower={
    '21 后发 00':(6.,2.1,-4.4,0.,-1.7),'21 后发 01.R':(-11.,5.,4.,2.7,-4.3),
    '21 后发 02.R':(-8.5,-1.,2.8,1.,2.8),'21 后发 01.L':(3.,-1.,.8,2.,1.1),
    '21 后发 02.L':(6.,4.,3.5,-3.2,3.4),'21 后发 03.L':(-3.4,0.,2.9,-1.,1.1),
    '21 后发 03.R':(-7.,2.,1.3,-3.3,3.1),'21 后发 04.L':(15.,6.,-1.,-5.,2.3),
    '21 后发 04.R':(-6.,4.,9.,2.7,4.),'21 后发 05.L':(4.,9.,9.,-5.4,7.3),
    '21 后发 05.R':(-10.,6.,7.8,5.,5.3),'21 后发 06.L':(5.,0.,4.,-1.7,3.4),
    '21 后发 06.R':(-1.,1.,-3.,1.,2.7),'27 中束偏右':(2.,1.7,-12.,0.,-2.),
    '27 右侧分梢':(1.6,2.,7.,-2.,1.),'27 右侧小束':(-1.5,-1.,-2.,-3.,1.),
    '27 左侧内梢':(4.,-3.,7.,2.,-2.),'27 左侧外梢':(11.7,.4,-4.5,-5.8,6.2),
    '25 外弧细束.L':(0.,0.,-4.6,-1.,0.),'25 外弧细束.R':(-2.,2.,.5,.2,0.)}
   if k in lower:
    sx,sd,sy,slide,drop=lower[k]
    p+=np.array([sx,sd,sy])*R(end[:,None],154.,0.)
    p+=np.array([slide,0.,-drop])*np.exp(-((end-71.)/43.)**2)[:,None]
   p[:,1]+=1.92*R(t,144.,266.)*R(t,453.,346.)*R(d0,59.,-18.)
  elif frontkey(k):
   key='23 耳前长束.'+S
   main=proj(rings(m[key])).mean(1)
   model_x=at(main,t)[:,0]
   gx=.0
   for u,mix in [('1',.75),('2',.25)]:
    hh=plates[u+S];gx=gx+mix*np.interp(t,hh[:,0],hh[:,1])
   p[:,0]+=.91*np.clip(gx-model_x,-8.,8.)*R(t,187.,272.)*R(t,497.,444.)
   p[:,0]+=.27*np.clip(residual[:,0],-3.,3.)*confidence[:,0]*R(t,78.,140.)*R(t,240.,177.)
   # Limiting acceleration near the clavicle needs a little motion towards the viewer.
   dgoal=cs([154,197,230,265,294,322,350,376,404,436,466,495],
         [-59.,-46.,-35.,-29.,-27.,-27.,-32.,-42.3,-61.5,-84.,-99.5,-104.7],t)
   p[:,1]+=.79*np.clip(dgoal-at(main,t)[:,1],-15.,8.)*R(t,144.,230.)*R(t,527.,450.)
   p[:,1]+=.19*np.clip(residual[:,1],-5.,5.)*confidence[:,1]*R(t,79.,130.)*R(t,279.,172.)
  elif k.startswith('25 风'):
   im=plates['edge'+S]
   goal=np.interp(t,im[:,0],im[:,1])
   p[:,0]+=.41*np.clip(goal-x-sg*1.2,-4.,4.)*R(t,120.,194.)*R(end,0.,30.)
  else:
   p[:,:2]+=.21*np.clip(residual,-3.8,3.8)*confidence*R(s,8.,46.)[:,None]*R(end,6.,33.)[:,None]
  refd[k]=(p,s)
 return refd
def design(m,stage=1.,rail=1.):
 tg=targets(m);pack={}
 for k in paths(m):
  a=m[k];g=proj(rings(a));c=g.mean(1);p,s=tg[k]
  t=c[:,2];end=s[-1]-s
  band=weightlen(t,s,k,stage)
  wt=1.+11.*R(s,21.,.0)+7.*R(end,19.,.0)
  q=solve_curve(p,s,band,wt)
  # Smooth the residual rail shape, retaining designed turns and thickness at stops.
  r=g-c[:,None,:]
  radial=length(r);size=radial.max(1)
  w=.65*band*rail
  delta=solve_curve(r,s,w,wt,k2=.24)-r
  f=np.minimum(1.,(.16*size+.021)/np.maximum(1.e-8,length(delta).max(1)))*R(s,0.,9.)*R(end,0.,9.)
  f=1./np.maximum(1.,gaussian_filter1d(1./np.maximum(f,.01),1.))
  r1=r+f[:,None,None]*delta
  shrink=(.009*R(s,0.,35.)*R(end,0.,31.))[:,None,None]
  new=q[:,None,:]+(1.-shrink)*r1
  pack[k]=(new,g,p,s)
 return pack
def apply(m,groups):
 for k,g in groups.items():
  v=m[k]['v'];r=inv(g);v[:-2]=r.reshape(-1,3)
  v[-2:]=r[[0,-1]].mean(1)
 return m
def quality(m,detail=False):
 bad=[]
 for k in paths(m):
  a=m[k]
  p=a['v'][a['q']];e=np.roll(p,-1,1)-p
  cr=np.cross(e,-np.roll(e,1,1))
  n=unit(cr.sum(1))
  score=(n[:,None]*unit(cr)).sum(-1)
  if score.min()<=0.:
   bad.append((k,int(np.sum(score.min(1)<=0.))))
   if detail:print(k,score.min().round(2),np.unique(np.where(score.min(1)<=0.)[0]//a['cols']))
 print('nonconvex',bad,flush=True)
 return bad
def stress(m,alt=False):
 for other in (False,True) if alt else (False,):
  O=Model({k:{'v':a['v'],'q':np.roll(a['q'],1,1)} for k,a in m.items()}) if other else m
  err=test(O,False)
  print('collisions',len(err),sum(len(a) for a in err.values()))
  if err:print(', '.join('%s/%s:%d [%d..%d]'%(i,j,len(a),proj(a)[:,2].min(),proj(a)[:,2].max())for (i,j),a in list(err.items())[:24]))
 return err
def draft():
 m=load();data=design(m)
 for k,(g,b,p,s) in data.items():
  c=g.mean(1);x=b.mean(1)
  if k.endswith('.R') or '分梢' in k:continue
  print(k,'delta95',round(np.quantile(length(c-x),.95),2),'bend',round(sum(bend(x))),round(sum(bend(c))),round(bend(g).max(),1))
 apply(m,{k:x[0]for k,x in data.items()});m.dump('draft',False)
 quality(m,True)
 stress(m)
if __name__=='__main__':draft()
