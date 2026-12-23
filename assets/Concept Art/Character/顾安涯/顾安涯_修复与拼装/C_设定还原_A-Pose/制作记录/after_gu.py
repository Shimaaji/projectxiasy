"""Second pass on the actual vertices and UV loops re-read by Blender."""
from pack_gu import *
from testgeo import test
from meshlib import mrmeshpy as mr,mrmeshnumpy as mn
from hashlib import sha256
def load_saved():
 j=readj(TMP/'saved.json')
 m=Model()
 with np.load(TMP/'saved.npz') as a:
  for i,(k,r) in enumerate(j['objects'].items()):
   m[k]=dict(v=a['P'+str(i)].astype(float),q=a['Q'+str(i)],f=a['F'+str(i)],mat=r['kind'],uv=a['U'+str(i)].astype(float),atlas=r['base'][:-4])
 return j,m
def run():
 j,m=load_saved()
 for i,(k,a) in enumerate(m.items()):
  v,q,f=a['v'],a['q'],a['f']
  r=j['objects'][k]
  b=boundary(q)
  r['boundaries']=[len(l) for l in b]
  assert sum(r['boundaries'])==r['openEdges']
  assert len(b)==dict(coat=4,skirt=2).get(r['kind'],int(r['kind'] in ['pocket','crest','strap','loafer'] or a['atlas'][0]=='B')),k
  r['connected']=int(comp(f).max())+1
  area=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
  if not len(b):r['volume_ml']=round(float((area*v[f[:,0]]).sum()/6.*(100*K)**3),7)
  E=np.linalg.norm(v[q]-v[np.roll(q,1,1)],axis=2)
  r['edge_lengths_mm']=np.quantile(E*K*1000.,[0,.5,1]).round(6).tolist()
  r['maxShapeRatio']=round(float((E.max(1)/E.min(1)).max()),1)
  if r.get('volume_ml',.1)<=0 or r['connected']>1:print('winding or pieces',k,r.get('volume_ml'),r['connected'])
 for t,(res,kinds) in groups.items():
  uv=np.vstack([a['uv'] for a in m.values() if a['atlas']==t])
  bad=0
  for testuv in [uv,np.roll(uv,1,axis=1)]:
   uvpx=testuv*res;hit,oth=strict(uvpx,eps=1.e-11)
   bad+=len(hit)
  j['uv'][t]=dict(quads=len(uv),overlapPairs=bad,folded=int((corners(uv).min(1)<=0).sum()),min=float(uv.min()),max=float(uv.max()),coverage=float(area2(uv).sum()))
  assert not bad and not j['uv'][t]['folded'] and uv.min()>=0 and uv.max()<=1
 j['total']['boundaries']=sum(len(r['boundaries']) for r in j['objects'].values())
 j['total']['objectsWithBoundaries']=sum(bool(r['boundaries']) for r in j['objects'].values())
 j['total']['nativeHair']=sum(k.startswith(('21 ','22 ','23 ','24 ','25 ','26 ','27 ','28 ')) for k in m)
 d=np.load(TMP/'saved_collisions.npz')
 check=mn.meshFromFacesVerts(d['f'].astype('i'),d['v'].astype('f'))
 assert check.topology.numValidFaces()==len(d['f'])
 j['meshlibContactsActual']=len(mr.findSelfCollidingTriangles(check))
 j['meshlibContactsAlternative']=sum(len(val) for val in test(m).values())
 alt=Model({k:{'v':a['v'],'q':np.roll(a['q'],1,axis=1)} for k,a in m.items()})
 j['meshlibContactsOtherDiagonal']=sum(len(val) for val in test(alt).values())
 assert not j['meshlibContactsOtherDiagonal']
 original=readj(D/'00_输入指纹.json')
 j['tripoUnchanged']={a['file']:sha256((GU/'顾安涯_Tripo直出'/a['file']).read_bytes()).hexdigest()==a['sha256'] for a in original.values() if isinstance(a,dict) and a.get('file','').endswith('.zip')}
 print(j['total'],'nonadjacent hits',len(j['blenderContacts']),j['meshlibContactsActual'],j['meshlibContactsAlternative'])
 assert all(j['tripoUnchanged'].values()) and len(j['tripoUnchanged'])==4
 assert not any(j[k] for k in ['duplicateCoordinates','duplicateTriangles','zeroAreaTriangles','blenderContacts','meshlibContactsActual','meshlibContactsAlternative'])
 assert not any(j['total'][k] for k in ['multiEdges','pinches','wireEdges','reversedEdges','nonconvex'])
 assert len(j['textures'])==12 and j['total']['nativeHair']==readj(D/'11_发束布线.json')['locks']
 assert all(r['connected']==1 for r in j['objects'].values())
 assert all(r.get('volume_ml',1.)>0. for r in j['objects'].values())
 writej((D/'05_保存复验.json') if j['file']!='draft.blend' else (TMP/'audit.json'),j)
if __name__=='__main__':run()
