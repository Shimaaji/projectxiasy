"""Prune whole transverse loops of straight runs. Every remaining vertex
of a guide belongs to the full-resolution sweep. Quantify retention and
protect the tighter turns, contact rows and split profiles."""
from layer_gu import *
from hair_project import anchors
from testgeo import mr,mn
def trim(m,tag,threshold=.26,span=14.):
 a0=Model();retained={};full={};stats={}
 for key,a in m.items():
  if not a.get('guide'):a0[key]=a;continue
  w=a['cols'];g=a['v'][:-2].reshape(a['rows'],w,3)
  isface=a['zone'] in ('刘海','鬓发')
  t=threshold*(.36 if isface else .78 if w<=12 else 1.)
  limit=span*(.365 if isface else 1.)
  ids=anchors(g*(1000*K),t,limit)
  retained[key]=set(ids)
  full[key]=g
 def dispatch(key):
  b=sorted(retained[key]);a=m[key]
  a0.pop(key,None)
  saveflow(a0,a['high_id'],unplace(full[key][b],'h'),a['kind'],a['zone'],a['side'],a['stripe'],key)
 for key in retained:dispatch(key)
 def restore(rows,key,added):
  if key not in retained:return
  a=sorted(retained[key])
  for j in rows:
   if j>=len(a)-1:continue
   if a[j+1]-a[j]<=1:continue
   added.setdefault(key,set()).add((a[j]+a[j+1])//2)
 for step in range(12):
  added={}
  v,q,c=a0.flatten();face0=np.r_[0,np.cumsum([len(a['q']) for a in a0.values()])]
  keys=list(a0)
  pairs=0
  for flip in (0,1):
   f=tris(np.roll(q,flip,1))
   testmesh=mn.meshFromFacesVerts(f.astype('i'),v.astype('f'))
   assert testmesh.topology.numValidFaces()==len(f)
   cols=mr.findSelfCollidingTriangles(testmesh)
   pairs+=len(cols)
   if cols:
    idx=np.unique([int(i)%len(q) for p in cols for i in [p.aFace,p.bFace]])
    for id in np.unique(c[q[idx,0]]):
     k=keys[id];a=a0[k]
     if k in retained:
      hit=idx[c[q[idx,0]]==id]-face0[id]
      restore(set(hit//a['cols']),k,added)
  defects=0
  for k in retained:
   a=a0[k];p=a['v'][a['q']];u=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p)
   bad=np.flatnonzero((u*u.sum(1)[:,None]).sum(2).min(1)<=0.)
   if len(bad):restore(set(bad//a['cols']),k,added);defects+=len(bad)
  print('loop pass',step,len(q),pairs,defects,len(added))
  if not added:break
  for k,l in added.items():retained[k].update(l);dispatch(k)
 inspect(a0)
 out=Model()
 for k in m:
  a=a0[k];out[k]=a
  if k not in retained:continue
  g=full[k];ix=sorted(retained[k])
  arc=np.r_[0.,np.linalg.norm(np.diff(g.mean(1),axis=0),axis=-1).cumsum()]
  err=[]
  for i,j in zip(ix,ix[1:]):
   alpha=(arc[i:j+1]-arc[i])/(arc[j]-arc[i])
   err.extend(np.linalg.norm(g[i:j+1]-(g[i]+(g[j]-g[i])*alpha[:,None,None]),axis=2).ravel()*K*1000.)
  stats[k]={'full':len(g),'kept':len(ix),'rails':g.shape[1],'maxSectionDeviation_mm':round(float(max(err)),6),'keptRows':ix}
 summ={'locks':len(retained),'originalLockQuads':sum(len(m[k]['q']) for k in retained),'keptLockQuads':sum(len(out[k]['q']) for k in retained),'maxSectionDeviation_mm':max(o['maxSectionDeviation_mm'] for o in stats.values()),'contactsBothTriangulations':pairs,'badQuads':defects}
 print(summ)
 writej(D/'11_发束布线.json',dict(**summ,locksDetail=stats))
 out.dump(tag,False)
 return out
if __name__=='__main__':trim(Model().load('stack'),'strand',*[float(i) for i in sys.argv[1:]])
