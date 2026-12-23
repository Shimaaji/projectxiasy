"""Numerical cross-sections for checking overlap in depth. Only in the static pose.
The percentage is the length of x covered in front view by at least two distinct
closed locks, divided by the union of all covered x intervals. Projection along
Y on the same family of hair only. A physical intersection is tested separately."""
from bands_compare import geometry
from analysis_geo import slice3
from parts import *
import shapely as sh
def groupsel(family,k,a):
 if not a.get('guide'):return False
 if family=='fringe':return k.startswith('22 ')
 if family=='rear':return k.startswith(('21 ','25 ','27 ','28 '))
 if family=='main':return k.startswith('21 ')
def make_table(m,family):
 a={}
 for k,b in m.items():
  if groupsel(family,k,b):
   v=unplace(b['v'],'h')
   f=b['f'] if 'f' in b else tris(b['q'])
   a[k]=(v,f,v[f,2].min(1),v[f,2].max(1),b['high_id'])
 return a
def at_height(data,z):
 occ={};lines={};ids={}
 for k,(v,f,z0,z1,g) in data.items():
  r=(z0<z)&(z1>=z)
  if not r.any():continue
  seg=slice3(v,f[r],z,2,True)[:,:,:2]
  if len(seg)<2:continue
  lines[k]=sh.multilinestrings(seg)
  ids[k]=g
  a=sh.get_parts(sh.line_merge(sh.multilinestrings(seg.round(6))))
  occ[k]=[[p.bounds[0],p.bounds[2]] for p in a]
 coords=sorted(set(x for ranges in occ.values() for lohi in ranges for x in lohi))
 total=overlap=triple=sep=0.;pairs=set()
 for l,r in zip(coords,coords[1:]):
  keys=[k for k,ranges in occ.items() if any(l>=p and r<=q for p,q in ranges)]
  if len(keys):total+=r-l
  if len(keys)>=2:overlap+=r-l
  if len(keys)>=3:triple+=r-l
  if len(set(ids[k] for k in keys))>=2:sep+=r-l
 if not total:return None
 ds=sh.distance(np.array(list(lines.values()))[:,None],np.array(list(lines.values()))[None,:])*(K*1000*.49)
 np.fill_diagonal(ds,1.e8)
 nearest=ds.min(1)
 return dict(height_cm=round(float((695+z*.49)*K*100),2),locks=len(lines),
  doubleOrMore_pct=round(overlap*100/total,2),multiGroup_pct=round(sep*100/total,2),tripleOrMore_pct=round(triple*100/total,2),
  closest_mm=round(float(nearest.min()),5),medianNearest_mm=round(float(np.median(nearest)),4),pairsWithin1mm=int((ds<=1.).sum())//2)
def report(tag='saved',save=True):
 m=geometry(tag)
 if tag=='saved':
  from after_gu import load_saved
  j,m1=load_saved()
  for k,a in m1.items():m[k]['f']=a['f']
  assert j['sha256']==readj(D/'05_保存复验.json')['sha256']
  data=dict(file=j['file'],sha256=j['sha256'])
 else:data={}
 data['method']=__doc__.strip()
 results={}
 for family,levels in [('fringe',[847,827,795,771]),('rear',[684,575,429,330,211,118,59]),('main',[684,575,429,330,211,118,59])]:
  table=make_table(m,family);records=[]
  for z in levels:
   rec=at_height(table,z)
   if rec:records.append(dict(z=z,**rec))
  print(tag,family,len(table),'stacked',[(r['z'],r['doubleOrMore_pct'],r['multiGroup_pct'],r['medianNearest_mm']) for r in records])
  results[family]=dict(objects=list(table),sections=records)
 if save and tag=='saved':writej(D/'13_横切面层次.json',dict(**data,**results))
 return results
if __name__=='__main__':
 for t in sys.argv[1:] or ['saved']:report(t)
