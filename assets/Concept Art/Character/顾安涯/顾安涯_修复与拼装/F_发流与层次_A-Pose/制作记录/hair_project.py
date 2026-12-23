"""Gu Anya strand guides and HairMesh interchange.
Uses the public File > Import interchange layout. Independent data writer.
Optional round-trip test requires external HairMesh (see docs)."""
from testgeo import *
from collections import Counter
from scipy.interpolate import CubicSpline
def helix(rings,t):
 h,w=rings.shape[:2]
 return CubicSpline(np.linspace(0,1,w+1),np.concatenate([rings,rings[:,:1]],1),axis=1,bc_type='periodic')(t)
def cvt(v):return np.round(v[..., [0,2,1]]*(K*1000)*[1,1,-1],6)
def anchors(g,maxerr,span):
 n=len(g);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g.mean(1),axis=0),axis=1))]
 ids={0,n-1}
 def part(i,j):
  if j<=i+1:return
  w=(arc[i+1:j]-arc[i])/(arc[j]-arc[i])
  interp=g[i]+(g[j]-g[i])*w[:,None,None]
  err=np.linalg.norm(interp-g[i+1:j],axis=-1).max(1)
  if err.max()>maxerr:k=i+1+err.argmax()
  elif arc[j]-arc[i]>span:k=i+1+abs(w-.5).argmin()
  else:return
  ids.add(int(k));part(i,k);part(k,j)
 part(0,n-1)
 return sorted(ids)
def make(m,selected=None):
 uid=1
 def ident():
  nonlocal uid
  uid+=1
  return uid
 head=m['01 头型与颈部'];obj=[]
 for p in cvt(head['v']):obj.append('v %.6f %.6f %.6f'%tuple(p))
 for f in head['q']:obj.append('f %d %d %d %d'%tuple(f+1))
 settings=dict(step=11.,dev=.24,straighten=.88,loopOrient=.8,tipMode='point',mergeTrunks=False,relax=0,proxy=False,convChecked=[])
 pr=dict(app='anime-hair-modeler',version=1,head=dict(id=1,name='顾安涯 · 参考头',visible=True,src=dict(ext='obj',text='\n'.join(obj)+'\n')),items=[],anchors=[],roots=[],settings=settings)
 def push(t,pa=None,**kw):
  i=ident();d=dict(id=i,type=t,parent=pa['id'] if pa else None,visible=True,**kw)
  pr['items'].append(d)
  if pa:pa['children'].append(i)
  else:pr['roots'].append(i)
  return d
 layers={}
 for k,a in m.items():
  if a.get('mat')!='hair' or a['kind']=='inner':continue
  if selected and k not in selected:continue
  z=a['zone'];kind=a['kind']
  if z not in layers:
   layers[z]=push('group',name='顾安涯 · '+z,children=[],expanded=False,color={'前脸刘海':'#dfaf68','中分长束':'#399e99','耳下细发':'#9379b4','后发':'#7896b1'}.get(z,'#6d8993'))
  h,w=a['rows'],a['cols'];G=a['v'][:h*w].reshape(h,w,3)
  fine=("分梢" in k) or kind in ['sidefine','accent','thread','wisp','tip']
  count=12 if k.startswith('23 耳前') else (6 if fine else 8)
  order=np.arange(count)/count
  if a['q'][0,0]!=0:order=(-order)%1
  g=cvt(helix(G,order));links=[]
  step=dict(fall=4.4,bang=2.12,wisp=3.7,sidelock=3.6).get(kind,2.9)
  # The native cap tool skips loops smaller than 1/20 of the broadest span.
  # Keep the last reliable cross-section at both ends in this exchange file.
  # All samples on the actual character, including the needle tip, stay intact.
  mid=g.mean(1,keepdims=True)
  r=np.linalg.norm(g-mid,axis=2).max(1)
  side=np.linalg.norm(g-np.roll(g,1,1),axis=2).min(1)
  legal=(side>.063*step)&(r>r.max()*.056)
  lo,hi=np.where(legal)[0][[0,-1]]
  g=g[lo:hi+1]
  mid=g.mean(1,keepdims=True)
  g=mid+.973*(g-mid)
  keep=anchors(g,.16 if k.startswith(('23 ','24 ')) else .225 if fine else .31,step*4.5)
  group=push('group',layers[z],name=k,children=[],expanded=False,conv={**{s:v for s,v in settings.items() if s!='convChecked'},'step':step,**(dict(dev=.28,straighten=.42,loopOrient=.08) if k.startswith('22 贴脸弧') else {})})
  settings['convChecked'].append(group['id'])
  for j in range(count):
   f=[]
   for p in g[keep,j]:
    anchor=ident();pr['anchors'].append(dict(id=anchor,p=p.tolist(),s=1.));f.append(anchor)
   links.append(push('curve',group,name=f'{k} · {j+1:02}',anchors=f)['id'])
  for j in range(count):
   push('surface',group,name=f'片 {j+1:02}',a=links[j],b=links[(j+1)%count],p=dict(segs=1,bulge=0.,flip=False,clean=True))
  push('cap',group,name='两端封口',p=dict(mode='quad',start=True,end=True,size=0))
 return pr
def run(path,save=True):
 sys.path.insert(0,os.environ['HAIRMESH_SRC'])
 from hairmesh.core import hairmesh_io as io,scene,rows,convert
 P=io.read_project(str(path));scene.settle(P)
 ctx=rows.buildRowTables(P)
 print('P',len(P.anchors),len(list(P.curves())),len(P.settings.convChecked),P.S.headH,flush=True)
 meshes=convert.convert_groups(P,ctx.T)
 m=Model();failed=[]
 for mesh in meshes:
  a=mesh.data;v=np.array([[p.x,-p.z,p.y] for p in a.pos])/(K*1000)
  counts=Counter(map(len,a.faces))
  if len(meshes)<12:print(mesh.name,len(v),counts)
  if set(counts)!={4}:
   if len(meshes)<12:print('bad centroid',np.round(np.mean([v[f].mean(0) for f in a.faces if len(f)!=4],0),2))
   failed.append([mesh.name,str(counts)]);continue
  q=np.array(a.faces)
  v,q=clean(v,q)
  m.add(P.items[mesh.parent].name,'hair',v,q)
 print('rebuilt',len(meshes),'non-quads',len(failed),failed[:12],flush=True)
 if save:m.dump('hm_baked',False)
 return m
if __name__=='__main__':
 from flow_core import load
 m=load('F') if len(sys.argv)==1 else Model().load(sys.argv[1])
 project=make(m)
 path=DEST/'顾安涯_F_发束引导.hairmesh'
 path.write_text(json.dumps(project,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 groups=[k for k,a in m.items() if a['mat']=='hair' and a['kind']!='inner']
 writej(D/'11_发束布线.json',dict(locks=len(groups),meshes=groups,quads=sum(len(m[k]['q']) for k in groups),note='每束一件，贴头发底另计。HairMesh 使用控制截面插值，实际网格以保存的 Blender 工程为准。'))
 print(path,len(groups),len(project['anchors']))