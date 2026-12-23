from tresses_gu import *
from endshots import getshot,fullshot
# Curved endpoints are drawn from the rear branches of Kanzashi's Tripo-only split.
# X,Z are in full figure working units. Keep the upper fringe and crown unchanged.
def ref_tips():
 data=np.load(TMP/'kz.npz')
 p=data['v'][data['t']].mean(1);l=data['lab']
 groups={}
 for j in np.unique(l):
  d=p[l==j];lo=d[:,2].min()
  if lo>180:continue
  groups[int(j)]=d[d[:,2]<lo+8.].mean(0)
 return groups
def centerx(z):return 1.15*np.sin((z-672.)/35.)+.56*np.cos((z-645.)/18.)
def design(m,ids):
 rootsh=[0.,1.,4.,6.,9.,10.]
 toward={
 -1:[1,2,4,7,8,11],
  1:[1,0,3,5,6,9]}
 for k in list(m):
  a=m[k]
  if a.get('kind')!='fall':continue
  i=a['stripe'];side=a['side'];s=side or 1
  g=a['v'][:-2].reshape(a['rows'],a['cols'],3)
  orig=g.copy()
  z=g[:,:,2].mean(1)
  # Preserve the bounding width, but leave the ends free to stagger.
  id0=toward[s][i]
  p=ids[id0]
  end=([623.8,627.,639.3,633.6,650.1,663.] if s>0 else [623.8,635.8,629.65,643.,646.4,658.9])[i]
  Z=z+(end-z[-1])*ramp(z,775,z[-1])
  # Below the waist, broad convex sections give way to an unequal point.
  t=(Z-end)
  delta=[0.,.7,-1.2,.8,1.8,3.4][i]*s
  L=[92.,103.,92.,114.,125.,136.][i]
  wt=ramp(z,815.,692.)
  T=curve(t/L,[0.,.1,.25,.46,.65,.85,1.,1.27],[.009,.30,.56,.777,.897,.97,.998,1.0])
  sx=curve(z,[623,656,685,735,805,897],[.90,.962,.985,1.,.965,.86])
  W=[21.13,12.8,12.17,10.60,6.48,7.05][i]*T*sx
  # Reference divisions are at x~0,18,67,111,166,224 in head scan units.
  target=abs(p[0])*.49+delta
  x=orig[:,:,0]*s;mid=(x.min(1)+x.max(1))*.5;radii=(x.max(1)-x.min(1))*.5
  U=(x-mid[:,None])/np.maximum(radii[:,None],1.e-5)
  Xbase=curve(Z,[620,683,747,811,900],[.94,.992,1.,.961,.89])*[0.,35.7,62.18,86.14,105.35,127.57][i]
  Xbase+=s*.37*np.sin(Z/29+i*2.61)
  rate=curve(t/L,[0,.075,.17,.34,.62,.89,1.17],[0,.237,.441,.693,.883,.973,1.])
  if i==0:targ=centerx(Z)+1.3*ramp(Z,682,624)
  else:
   targ=target*(1.-rate)+Xbase*rate
   targ+=.52*np.sin(Z/29.+i*5.75)*s*ramp(Z,841,731)
  dx=targ[:,None]+W[:,None]*U-x
  # Decouple the tips in the sagittal plane too, without separating their roots.
  d=orig[:,:,1];dc=d.mean(1)
  off=([-.8,2.3,-1.9,2.75,-1.76,1.5] if s==1 else [-.8,-3.35,1.7,-3.1,2.92,-1.2])[i]
  dy=-dx*(.07+.16*i)*.65+off*ramp(z,835,680)[:,None]
  dy+=np.array([2.3,-1.15,1.4,-2.2,1.25,-.74])[i]*ramp(z,723,642)[:,None]
  G=orig.copy();G[:,:,0]+=dx*s*wt[:,None];G[:,:,1]+=dy*wt[:,None]
  G[:,:,2]+=(Z-z)[:,None]
  del m[k];make_lock(m,k,G,'fall',side,'后发',stripe=i)
def underedge(m):
 # Branch the back sheet after the nape. Each section keeps all the original upper edges.
 # Open points sit inside the thickness of the main fall, distributed at different heights.
 a=m['20 内层与发旋'];v=a['v'];q=a['q']
 rowcount=len(root_z(920,117)[root_z(920,117)>166])+6+17
 at=46
 g=v[:rowcount*110].reshape(rowcount,110,3);row=g[at].copy()
 z0=np.interp(row[:,2].mean(),shiftZ(np.arange(1000.)),np.arange(1000.))
 cut=np.arange((at+1)*110,rowcount*110)
 v,q,ix=split(v,q[~np.isin(q,cut).any(1)])
 v=[v];q=[q];n=len(v[0]);U0=np.linspace(-.996,.996,110)
 ends=np.array([0,10,22,33,46,63,76,87,99,109])
 tip=[261.,186.,143.,171.,112.,143.,202.,158.,252.]
 for j,(lo,hi) in enumerate(zip(ends[:-1],ends[1:])):
  w=hi-lo+1;t=np.linspace(0,1,27)[:,None]
  T=1-(1-t)**1.26
  z=z0*(1.-T)+T*tip[j]
  u0=U0[lo:hi+1]
  half=(u0[-1]-u0[0])*.5;centre=(u0[-1]+u0[0])*.5
  vtip=[-.710,-.509,-.337,-.135,.016,.158,.391,.498,.721][j]
  vtip=np.clip(vtip,centre-.83*half,centre+.83*half)
  shrink=.183*T+.803*T**(3.5+.61*sin(j))
  u=centre+(vtip-centre)*shrink**1.3+(u0-centre)*(1.-shrink)
  th=table(z)[4]
  h=-th-3.55-4.31*ramp(z,317.,179.)-.91*np.sin(t*pi)*np.cos((u-centre)*pi/(2.*half))
  G=surf(u,z,h)
  G[0]=row[lo:hi+1]
  indices=np.r_[np.arange(at*110+lo,at*110+hi+1),np.arange(n,n+w*(len(G)-1))]
  n+=w*(len(G)-1)
  v.append(G[1:].reshape(-1,3))
  q.append(indices[squaretopo(len(G),w,wrap=False)])
 v=np.vstack(v);q=np.vstack(q)
 a['v']=v;a['q']=q
 fc=np.stack([.5+.5*np.sin((v[:,0]+.4*v[:,1])*.035),np.clip((v[:,2]-648)/539.,0,1)],1)
 a['flowfield']=fc;a['flowUV']=fc[q];a['tan']=np.tile([0.,0.,-1.],(len(v),1))
 assert len(boundary(q))==1
def cascade(m,ids):
 # New narrow tips live on top of existing broad locks. Width and depth die off separately.
 strands=[
  # side, root-to-tip samples (z,x), width, depth offset
  (1,[(833,9),(783,10),(736,16),(690,21),(659,19),(642,13.8),(631.2,6.2)],1.81,3.2),
  (-1,[(792,43),(757,46),(712,48),(682,45),(662,39),(648,32),(638,22.2)],2.13,1.7),
  (1,[(780,78),(738,80),(704,77),(682,71),(666,64),(649,53),(638,46.3)],2.02,3.6),
  (-1,[(827,97),(783,100),(739,99),(698,95),(678,90),(664,83),(653.2,73.7)],1.44,3.8),
  (1,[(876,108),(821,116),(772,121),(731,122),(693,117),(675,110.8),(663,102.5),(651.7,92.5)],1.78,2.34),
  (-1,[(820,123),(782,129),(738,133),(704,130),(683,123),(666,113),(657.3,103.1)],1.31,3.6),
 ]
 for j,(side,points,w,off) in enumerate(strands):
  z0,x0=np.array(points).T
  t=np.linspace(0.,1.,45)
  z=z0[0]+(z0[-1]-z0[0])*(.5-.5*np.cos(pi*t))
  x=CubicSpline(-z0,x0,bc_type='natural')(-z)
  h=np.interp(z,shiftZ(np.arange(1000.)),np.arange(1000.))
  W,C,E,arc,H,SW=table(h)
  a0=np.arcsin(np.clip(x/(.49*W)*np.sin(np.deg2rad(arc)),0,1))
  Y=10+.49*(C+SW-(C-E)*(1-np.cos(a0))/(1-np.cos(np.deg2rad(arc))))
  Y+=off+.75*np.sin(t*pi+j*2.6)+2.7*ramp(t,.52,.81)
  Y-=6.3*ramp(t,.78,1.)
  Y=gaussian_filter1d(Y,1.7,mode='nearest')
  r=np.maximum(.153,w*curve(t,[0,.08,.21,.38,.58,.74,.9,1],[.083,.4,.72,1,.97,.74,.28,.067]))
  angle=np.arange(10)*2*pi/10
  dx=-np.cos(angle)*r[:,None];dep=np.sin(angle)*(r[:,None]*.46+.067)
  g=xyz((x[:,None]+dx)*side,Y[:,None]+dep-dx*(.17+.001*x)[:,None],z[:,None])
  make_lock(m,'28 发尾细缕 %02d.'%(j+1)+('L' if side>0 else 'R'),g,'tip',side,'发尾细缕',stripe=j)
def build():
 m=Model().load('shape');ids=ref_tips()
 underedge(m);design(m,ids);cascade(m,ids)
 m.dump('tails',False)
 return m
if __name__=='__main__':
 m=build();test(m)
 getshot(m,'tweaked');getshot(m,'tweaked_groups',colorize=True);fullshot(m,'tweaked_all')
