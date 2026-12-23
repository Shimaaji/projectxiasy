"""Build editable Blender action samples from the measured rest basis and transition choreography."""
from clips_i import *
from pivot_i import heel_point
from link_i import START
EXPRS=['轻眨眼','眉梢','笑意','微露齿']
BODY=['root','hips']+[k+'.'+s for s in SIDE for k in ['thigh','shin','foot','toe']]
RES=4
def eyelids(t,c):
 # Quick closure, a brief contact, slower release.
 return ease(t,c-2.05,c-.12)*(1.-ease(t,c+.16,c+3.38))
def face(kind,i):
 t=float(i)
 walks=space([.0,.94,.88,.80]);runs=space([0.,.73,.69,.42])
 if kind=='walk':return walks+space([0.,.015,.014,.019])*wave(t/32.,.28)
 if kind=='run':return runs+space([0.,.019,-.015,.033])*crest(t/10.,.53)
 if kind=='link':
  t+=START
  if t<30.:
   v=face('walk',t)*(1.-ease(t,-12.,16.))+face('run',t-25.)*ease(t,-12.,16.)
   v[0]=eyelids(t,-38.)
   return v
  t-=65.
 else:t+=WINDOW[kind][0]
 if kind=='cut':
  u=face('run',t if t<11. else t-16.)
  u+=np.array([0.,-.23,-.14,.12])*ease(t,-10.,4.)*(1.-ease(t,10.,24.))
  return u
 x=face('run',t);y=np.array([0.,.55,.62,.25])
 d=x+(y-x)*ease(t,-8.,8.)
 d+=(np.array([0.,.85,.79,.59])-y)*ease(t,12.,29.)
 d+=(np.array([0.,1.,1.,1.])-np.array([0.,.85,.79,.59]))*ease(t,34.,53.)
 d[0]=eyelids(t,6.)
 return d
def pose_vars(kind,f):
 if kind in GAIT:return stepvars(kind,f)
 if kind=='link':return linked(START+f)
 return turn(kind,f+WINDOW[kind][0])
def lower(b,v):
 # Same IK as the source. Upper limbs need no resampling at subframes.
 p=Pose.__new__(Pose);p.b=b;p.M={};p.T={};p.L={};p.D={}
 p.set('root',rot(Z,v.az),v.root)
 g=v.pel
 yaw={s:v.feet[j]['yaw']-v.az for j,s in enumerate(SIDE)}
 if hasattr(v,'knees'):
  for k,sg in zip(SIDE,[1,-1]):
   a=yaw[k];d=sg*(a-g['yaw']);limit=14.5 if d>0 else 5.4
   softyaw=g['yaw']+sg*(2.+limit*math.tanh(.54*d/limit))
   yaw[k]=a+(softyaw-a)*v.knees
 return put(p,[atfoot(f)for f in v.feet],v.az,yaw,euler(g['pitch'],g['bank'],g['yaw']),vec(g['dx'],g['dy'],g['height']-877.),g.get('pole',10.),5.4)
def subframes(b,kind,D,N=RES):
 base=np.arange((len(D['q'])-1)*N+1,dtype=float)/N
 # Place exact keys at touchdown, release and sole flattening, even if an event lies inside a quarter-frame.
 extra=[]
 def flags(t):
  return np.array([(v['support'],v['pitch']>0.,v['pitch']<0.)for v in pose_vars(kind,t).feet])
 flags0=[flags(t)for t in base]
 for i,(o,p)in enumerate(zip(flags0,flags0[1:])):
  for foot,c in zip(*np.nonzero(o!=p)):
   x,y=base[i:i+2]
   for _ in range(22):
    mid=(x+y)*.5
    if flags(mid)[foot,c]==o[foot,c]:x=mid
    else:y=mid
   value=round((x+y)*.5,5)
   if min(value-base[i],base[i+1]-value)>.012:extra.append(value)
 knots=np.unique(np.r_[base,extra])
 keep=np.searchsorted(knots,base)
 times=np.interp(np.arange((len(knots)-1)*3+1)/3.,np.arange(len(knots)),knots)
 Q=[];T=[];sole=[];step=[]
 for f in times:
  v=pose_vars(kind,f)
  p=lower(b,v);q=p.angles();t=p.locations()
  Q.append([q[k] for k in BODY]);T.append([t[k]for k in BODY[:2]])
  sole.append([[g[key]for key in ('support','pitch','clear','x','y','yaw')]for g in v.feet])
  step.append([p.at('foot.'+s)for s in SIDE])
 Q=np.array(Q);T=np.array(T)
 for j in range(1,len(Q)):
  g=np.sum(Q[j]*Q[j-1],axis=1)<0;Q[j,g]*=-1
 def fit_curve(V):
  # Cubic interpolation at 0, 1/3, 2/3 and 1 of each quarter-frame. At impact the two derivatives may differ.
  start,u,v,end=V[:-1:3],V[1::3],V[2::3],V[3::3]
  out=(-11.*start+18.*u-9.*v+2.*end)*.5
  incoming=(11.*end-18.*v+9.*u-2.*start)*.5
  return np.stack([np.concatenate([out[:1],incoming],0),np.concatenate([out,incoming[-1:]],0)])
 dq,dt=fit_curve(Q),fit_curve(T)
 Q,T=Q[::3],T[::3]
 for k,u in enumerate(BODY):
  i=list(D['qkeys']).index(u)
  e=length(Q[keep[::N],k]-D['q'][:,i]);assert e.max()<1e-7,(kind,u,e.max())
 assert np.max(abs(T[keep[::N]]-D['t'][:,:2]))<1e-8
 return dict(subq=Q,subt=T,bkeys=BODY,sole=np.array(sole)[::3][keep],target=np.array(step)[::3][keep],res=N,btime=knots+1.,dq=dq,dt=dt)
def packet(z,b,kind,debug=False):
 seq,P,Y=working(z,b,kind)
 D=dump_p(P,None)
 D.update(name=kind,exp=np.array([face(kind,i)for i in range(len(P))]),expressions=EXPRS,Y=Y,scale=SCALE,warm=warm(kind),loop=kind in GAIT)
 D.update(subframes(b,kind,D))
 if kind in GAIT:
  for k in ['q','exp','Y','subq']:
   assert abs(D[k][-1]-D[k][0]).max()<1e-7,(kind,k)
  assert np.max(abs(D['t'][-1,1:]-D['t'][0,1:]))<1.e-7
 return D
def prepare(items):
 z,b=payload()
 if not (TMP/'knee.npz').exists():
  from lab_i import st_init
  st=st_init(z,b,[1]);fixknees(st)
  np.savez_compressed(TMP/'knee.npz',idx=st.I,w=st.w,keys=b.names)
 for i in items:
  print('prepare',i,flush=True)
  data=packet(z,b,i)
  np.savez_compressed(TMP/('scene_'+i+'.npz'),**data)
  print('  samples',len(data['q']),len(data['subq']),flush=True)
if __name__=='__main__':prepare(sys.argv[1:]or CLIPS)
