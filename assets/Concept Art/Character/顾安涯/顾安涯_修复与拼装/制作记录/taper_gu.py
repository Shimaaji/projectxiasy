"""Sample full transverse rings along the same rails on the tapered locks.
All old rings, both cap loops and the ends of all edge chains are retained.
No change to any of the other meshes, no bridges between strands."""
from simplify_gu import *
from collections import Counter
import copy
def lens(g):return np.linalg.norm(np.roll(g,-1,1)-g,axis=-1)
def ratios(g):
 d=lens(g);u=np.linalg.norm(np.diff(g,axis=0),axis=2)
 v=np.stack([u,np.roll(u,-1,1),d[1:],d[:-1]])
 return v.max(axis=0)/v.min(axis=0)
def fit_pair(r,q,goal):
 # Uniform scale change per interval. Integrating 1 / local width here
 # controls length-to-width near the point without extending the tip.
 pair=np.array([r,q])
 t=lens(pair).min(1)
 b=t[1]/t[0]
 best=np.inf;save=None
 for n in range(2,22):
  p=np.linspace(0.,1.,n+1)
  if abs(1.-b)>1.e-6:p=np.expm1(np.log(b)*p)/(b-1.)
  pts=r+(q-r)*p[:,None,None]
  m=ratios(pts).max()
  if m<best:
   save=(p[1:-1],pts[1:-1])
   best=m
  if m<=goal or m>best*1.01:break
 return save
def contour(m,tag,goal):
 out=Model();summary={};ra=[];rb=[]
 for key,a in m.items():
  if not a.get('guide'):out[key]=a;continue
  w=a['cols'];g=a['v'][:-2].reshape(-1,w,3)
  extent=ratios(g);ra.extend(extent.ravel())
  added=[];rows=[];old=[]
  for i,r in enumerate(g):
   old.append(len(rows));rows.append(r)
   if i==len(g)-1 or extent[i].max()<=goal:continue
   u,seg=fit_pair(r,g[i+1],goal)
   if ratios(np.vstack([r[None],seg,g[i+1:i+2]])).max()>=extent[i].max():continue
   rows.extend(seg)
   added.append(dict(after=i,fractions=np.round(u,7).tolist()))
  if not added:
   out[key]=a
  else:
   saveflow(out,a['high_id'],unplace(np.array(rows),'h'),a['kind'],a['zone'],a['side'],a['stripe'],key)
  b=out[key]['v'][:-2].reshape(-1,w,3)
  assert np.allclose(b[old],g,rtol=0,atol=1e-9)
  after=ratios(b);rb.extend(after.ravel())
  summary[key]=dict(priorRows=len(g),finalRows=len(b),added=added,maxBefore=round(float(extent.max()),3),maxAfter=round(float(after.max()),3))
 print('max',float(max(ra)),float(max(rb)),'new quads',len(rb)-len(ra),'extra loops',sum(rec['finalRows']-rec['priorRows'] for rec in summary.values()))
 print('peak',sorted([(v['maxAfter'],k) for k,v in summary.items()],reverse=True)[:4])
 hits=inspect(out)
 v,q,c=out.flatten();f=tris(np.roll(q,1,1))
 check=mn.meshFromFacesVerts(f.astype('i'),v.astype('f'))
 pairs=mr.findSelfCollidingTriangles(check)
 print('other hits',len(pairs))
 for k,a in out.items():
  if not a.get('guide'):continue
  p=a['v'][a['q']];u=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
  assert not ((u*u.sum(1)[:,None]).sum(2).min(1)<=0).any()
 if hits or pairs:raise ValueError('contact')
 out.dump(tag,False)
 data={'method':__doc__,'ratio':'longest / shortest edge within each side quad, before packing, excluding cap faces','maximumBefore':round(float(max(ra)),4),'maximumAfter':round(float(max(rb)),4),'addedRings':sum(rec['finalRows']-rec['priorRows'] for rec in summary.values()),'addedQuads':len(rb)-len(ra),'finalHairQuads':sum(len(a['q']) for a in out.values() if a.get('guide')),'finalAllQuads':len(q),'retainedRingsUnchanged':True,'locks':summary}
 writej(D/'14_梢端布线.json',data)
 return out
if __name__=='__main__':contour(Model().load('strand'),'taper',float(sys.argv[1]) if len(sys.argv)>1 else 24.)

