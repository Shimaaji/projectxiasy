"""Source motion and surface data. Lengths in mm, heading 0 = -Y, .L = +X."""
from pathlib import Path
import os,sys
W_I=Path(__file__).resolve().parent
H_SRC=Path(os.environ.get('GU_H',W_I.parent.parent/'H_绑定与原画姿势'))
sys.path.insert(0,str(H_SRC/'制作记录'))
from acting_h import *
from inertia_h import solve,AREAS
from scipy.interpolate import PchipInterpolator as Pchip,CubicHermiteSpline
from functools import lru_cache
from types import SimpleNamespace
from collections import defaultdict
def payload():
 z=readj(TMP/'rig.json')
 b=Skeleton()
 for k,h in z['bones'].items():
  b.n[k]=len(b.names);b.names.append(k);b.cat[k]=h['group'];b.P[k]=h['parent']
  b.a[k]=np.array(h['head'])*1000.;b.tip[k]=np.array(h['tip'])*1000.;b.B[k]=np.array(h['basis'])
 return z,b
def space(P):
 return np.array(P,dtype=float)
def vec(x=0.,y=0.,z=0.):return np.array([x,y,z],dtype=float)
def tr(P,k):return P.M[k],P.T[k]
def wave(t,phase=0):return math.sin(math.tau*(t-phase))
def crest(t,phase=0):return math.cos(math.tau*(t-phase))
def soft(x,edge=.02):
 return .5*(math.sqrt(x*x+edge*edge)+x)
@lru_cache(None)
def controls_knots(pts,method='clamp'):
 x,y=np.array(pts,float).T
 if method=='pchip':return Pchip(x,y)
 if method=='periodic':return CubicSpline(x,y,bc_type='periodic')
 return CubicSpline(x,y,bc_type='clamped')
def smooth(t,*p):
 if t<=p[0][0]:return p[0][1]
 if t>=p[-1][0]:return p[-1][1]
 return float(controls_knots(p)(t))
def mono(t,*p):
 if t<=p[0][0]:return p[0][1]
 if t>=p[-1][0]:return p[-1][1]
 return float(controls_knots(p,'pchip')(t))
def loop(t,*p):
 return float(controls_knots(p,'periodic')(t%1.))
def edge0(t):return t*t*(3.-2.*t) if 0.<t<1. else 1. if t>=1. else 0.
def ease(t,a,b):return edge0((t-a)/(b-a))
@lru_cache(None)
def soledata():
 return dict(np.load(TMP/'soles.npz'))
def flexion(x):
 return 0. if x<=0 else 12.5*(1.-math.exp(-.00096*x*x))
def solecurve():
 z,b=payload();d=dict(np.load(TMP/'weights.npz'));output={}
 for s in SIDE:
  foot=b.a['foot.'+s];toe=b.a['toe.'+s]
  I=np.concatenate([np.arange(i,j)for k,(i,j)in z['weights'].items() if k.startswith('12') and k.endswith('.'+s)])
  dv=d['base'][I]*1000.-foot;relative=toe-foot
  wt=(d['weight'][I]*(d['idx'][I]==b.n['toe.'+s])).sum(1).astype(float)
  # For a rigid foot and toe sharing an axis, DQ blend has the same pivot and the normalized quaternion angle.
  def surf(a):
   p=math.radians(a);q=math.radians(-flexion(a))*.5
   r=2*np.arctan2(wt*math.sin(q),1.+wt*(math.cos(q)-1))+p
   c,sn=np.cos(r),np.sin(r)
   shift=rot(X,a)@relative
   y,z=(dv-relative)[:,1:].T
   return np.column_stack([shift[1]+c*y-sn*z,shift[2]+sn*y+c*z])
  # Advance the ankle while keeping whichever vertex touches the floor still. Integrate out from the flat stance.
  record={0:(0.,95.,0)}
  for sign,extent in [(1,86),(-1,40)]:
   prev=surf(0);dy=0.
   for i in range(1,extent*10+1):
    a=sign*i*.1
    V=surf(a);j=int(np.argmin(prev[:,1]+V[:,1]))
    dy+=prev[j,0]-V[j,0]
    record[a]=(dy,-V[:,1].min(),j);prev=V
  output[s]=np.array([(a,*record[a])for a in sorted(record)])
 np.savez(TMP/'soles.npz',**output);return output
def roll(s,pitch):
 t=soledata()[s];u=min(max((pitch+40.)*10.,0),len(t)-1.001);j=int(u);f=u-j
 return t[j,1:3]*(1.-f)+t[j+1,1:3]*f
def basefoot(s,x,y,yaw,pitch,rise=0.,flex=None):
 dy,z=roll(s,pitch)
 M=rot(Z,yaw)
 a=M@vec(0,dy,z+rise)+vec(x,y,0)
 return a,M@rot(X,pitch),flexion(pitch) if flex is None else flex
def hipreach(b,s):return length(b.d('thigh.'+s))+length(b.d('shin.'+s))
def anchor(p,s,foot,heading,pole=0):
 a,F,flex=foot
 sg=1 if s=='L' else -1
 tf='thigh.'+s
 p.set(tf);hh=p.at(tf)
 d=rot(Z,heading)@vec(sg*pole,-480.,-310.)
 p.leg_ik(s,a,hh+d,F)
 p.set('toe.'+s,rot(X,-flex))
 return length(hh-a)-hipreach(p.b,s)
def put(p,footpair,heading,twist,hipQ,hipD,lean=0.,maxc=8.):
 # Softly cap hip height by the reachable locus of both feet. No scaling, no IK stretch.
 b=p.b
 p.set('hips',hipQ,hipD)
 diff=0.
 for s,foot in zip(SIDE,footpair):
  p.set('thigh.'+s)
  h=p.at('thigh.'+s)
  r=h-foot[0];ml=hipreach(b,s)-2.35
  dz=(r[2]-math.sqrt(max(0.,ml*ml-r[:2]@r[:2])))
  diff+=soft(dz-diff,maxc)
 p.set('hips',hipQ,hipD-Z*diff)
 p.steps=[]
 for s,foot in zip(SIDE,footpair):
  err=anchor(p,s,foot,heading+twist[s],lean)
  p.steps.append([s,foot[0],err])
 p.sink=diff
 return p
def world(poses):
 M={}
 for k in ['hips','upper_chest','head','root']:
  a=np.broadcast_to(np.eye(4),(len(poses),4,4)).copy()
  for i,p in enumerate(poses):a[i,:3,:3]=p.M[k];a[i,:3,3]=p.T[k]*.001
  M[k]=a
 return M
def old_motion(z,poses,cyc):
 return solve(z['controls'],world(poses),30.,cyc)
def with_delta(z,p,u):
 t=p.copy()
 for (k,d),v in zip(z['controls'].items(),u):
  t.set(k,D=p.D.get(k,0.)+1000.*p.M[d['base']].T@v)
 return t
def dump_p(poses,name):
 b=poses[0].b;qs=[k for k in b.names if b.cat[k] not in ['locks','pleat','cascade','jacket']];ts=['root','hips']+[k for k in b.names if k not in qs]
 Q=[p.angles()for p in poses];T=[p.locations()for p in poses]
 q=np.array([[pack.get(k,(1.,0.,0.,0.)) for k in qs]for pack in Q])
 for j in range(1,len(q)):
  f=np.sum(q[j]*q[j-1],axis=1)<0;q[j,f]*=-1.
 t=np.array([[pack.get(k,(0.,0.,0.)) for k in ts]for pack in T])
 rec=dict(q=q,t=t,qkeys=qs,lkeys=ts)
 if name:np.savez(TMP/(name+'.npz'),**rec)
 return rec
def tolocal(p,root=False):
 M=p.M['root'].T
 p0=p.copy()
 if root:p0.set('root',E,np.zeros(3)).sets()
 return p0
if __name__=='__main__':
 print(solecurve()['L'][200::100])
