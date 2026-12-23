"""Fast numerical contact probes used for development. Blender reopens the final files for acceptance."""
from stride_i import *
from reserve_h import amount,shape_weights,reserve
from clearance_h import dress,used,COAT,SKIRT
from mesh_scan import once
from types import SimpleNamespace
import time
def st_init(z,b,ids=None):
 m=read('H')
 if ids is None:ids=range(len(m))
 keys=list(m);ids=list(ids)
 x0=dict(np.load(TMP/'weights.npz'))
 sel=np.concatenate([np.arange(*z['weights'][keys[k]]) for k in ids])
 st=SimpleNamespace(s={},m=m,b=b)
 st.I=x0['idx'][sel];st.w=x0['weight'][sel].astype('d')
 st.c={k:x0[k]*1000 for k in z['keys']}
 st.v=x0['base'][sel]*1000.
 mm={keys[k]:m[keys[k]] for k in ids}
 st.names=list(mm);st.ids=ids;st.f=merge(mm)[1];st.starts=merge(mm)[-1]
 st.s={k:slice(i,i+len(m[k]['v'])) for k,i in zip(st.names,st.starts)}
 st.K=reserve(m,None);st.F=dress(b,st)
 return st
def predict(st,p,details=False,scales=(1.,1.)):
 v=st.v.copy()
 for k,x in shape_weights(p).items():
  if x>0. and COAT in st.s:v[st.s[COAT]]+=x*st.c[k]
 if SKIRT in st.s:
  for k,x in used(st.F,p).items():
   if x>0:v[st.s[SKIRT]]+=scales[1]*x*1000.*st.F[k]['delta']
 w,tram=amount(p,st.K)
 for k,terms in st.K[1].items():
  if k in st.s:
   a=v[st.s[k],1]
   for which,h in terms.items():
    if tram[which]:a+=scales[0]*tram[which]*h
 for k,D in st.K[0].items():
  if k in st.s:v[st.s[k]]+=scales[0]*w*D
 if details:return v
 return warp(v,st.I,st.w,quats(p))
def report(st,v,detail=False):
 t=once(v,st.f,st.starts,st.ids)
 if detail:return t
 return {(k['a'],k['b']):k['n']for k in t}
def stats(J,st=None):
 counts=defaultdict(list);log={}
 for i,t in enumerate(J):
  for k,v in t.items():counts[k].append(i+1)
 for k,frames in counts.items():
  worst=max(frames,key=lambda i:J[i-1][k])
  print(' ',k,'n',len(frames),'first',frames[0],'last',frames[-1],'max',J[worst-1][k],'f',worst,flush=True)
 print(' samples with hits',sum(bool(x)for x in J),'of',len(J),flush=True)
def probe(st,z,b,kind,seq=None,custom=None,step=1,single=False,cyc=True):
 if seq is None:seq=cycle(kind,b)
 a=old_motion(z,seq,cyc)
 issues=[]
 t0=time.time()
 for i,(p,u)in enumerate(zip(seq,a)):
  if i%step:issues.append({});continue
  if custom is not None:p,u=custom(i,p,u)
  q=with_delta(z,p,u)
  v=predict(st,q)
  T=report(st,v)
  if T and single:print(i+1,T)
  issues.append(T)
 print(kind,'duration',round(time.time()-t0,2),'s',flush=True)
 stats(issues)
 return issues
if __name__=='__main__':
 z,b=payload();st=st_init(z,b)
 for name in (sys.argv[1:]or ['walk','run']):probe(st,z,b,name,single='ALL'in os.environ)
