"""Reopen and test the evaluated result, without turning off modifiers. Blender sends its current
triangulation, per sample. This is important for folded cloth and near-degenerate eye corners.
"""
import os,sys,bpy,subprocess,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animate_h import *
from test_step import base_delta
def data_names(r):
 return sorted([o.name for o in s.objects if o.type=='MESH' and o.parent==r and any(m.type=='ARMATURE' and m.object==r for m in o.modifiers)])
def shapes_of(r):
 names=data_names(r)
 ranges={};nv=nf=0
 for k in names:
  o=ob[k];n=len(o.data.vertices);ranges[k]=[nv,nv+n];nv+=n
  nf+=len(o.data.loop_triangles)
 return dict(ranges=ranges,nv=nv,nf=nf)
def verts(header,dg,V,T):
 off=0
 for k,(i,j)in header['ranges'].items():
  o=ob[k].evaluated_get(dg);m=o.data
  assert len(m.vertices)==j-i and o.visible_camera and not o.hide_render,k
  f=m.loop_triangles;n=len(f)
  m.vertices.foreach_get('co',V[i:j].ravel())
  f.foreach_get('vertices',T[off:off+n].ravel())
  T[off:off+n]+=i
  M=o.matrix_world
  if not M.is_identity:V[i:j]=V[i:j]@np.asarray(M)[:3,:3].T+np.asarray(M)[:3,3]
  off+=n
 assert off==len(T)
def deliver(w,x,v,t):
 w.write(struct.pack('d',x));w.write(memoryview(v));w.write(memoryview(t))
def wait_for(z):
 for worker in z:worker.stdin.close()
 ret=[w.wait()for w in z]
 if not all(i==0 for i in ret):raise RuntimeError('Scan process failed '+str(ret))
def run(testname,rate=2,workers=2,start=1,end=None,force=None,live=False,variant='',probes=None,apply_sample=None):
 # force activates a clip on the temporary build. For publication the saved action is used as-is.
 r=ob[RIG];data=shapes_of(r);P=configuration(s)
 z=readj(archive)
 if force is not None:
  if force==0:rest(r,z)
  elif force==3:rest(r,z,True)
  else:action(r,z,force,live)
 ad=r.animation_data
 a=ad.action if ad else None
 if variant=='rigid':
  for area in set(AREAS.values()):r[area]=0.
  r.update_tag()
 if end is None:end=s.frame_end if a else 1
 frames=np.arange(start*rate,end*rate+1,dtype=int)/float(rate)
 dyn=bool(r[SWITCH[0]])or bool(r[SWITCH[1]])
 if probes:frames=list(map(float,range(1,len(probes)+1)))
 if dyn and end>1:assert rate==1 and start==1
 if live:assert dyn
 writej(TMP/(testname+'.cfg'),data)
 V=np.empty((data['nv'],3),'f');T=np.empty((data['nf'],3),'i')
 assert len(data['ranges'])==115
 shoes=[k for k in data['ranges']if k.startswith('12 ')]
 base=None;stat=[];times=[];logs=[];jobs=[]
 for i in range(workers):
  dest=TMP/f'{testname}_node{i}.jsonl'
  job=subprocess.Popen([os.environ['GU_PY'],'-u',str(W/'mesh_scan.py'),str(dest)],stdin=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  jobs.append(job);logs.append(dest)
 t0=time.perf_counter()
 try:
  for i,x in enumerate(frames):
   if probes:
    active=probes[i]
    if apply_sample:apply_sample(r,active)
    else:pose(r,active)
   else:frame(float(x))
   dg=bpy.context.evaluated_depsgraph_get()
   verts(data,dg,V,T)
   deliver(jobs[i%workers].stdin,x,V,T)
   if base is None:base=V.copy()
   info={}
   floor=1000.;max_delta=0.
   for k in shoes:
    sl=slice(*data['ranges'][k]);floor=min(floor,1000.*float(V[sl,2].min()))
    max_delta=max(max_delta,1000.*float(length(V[sl]-base[sl]).max()))
   if x.is_integer():
    delta=base_delta(r,P)
    for zone in ['locks','cascade','pleat','jacket']:
     pos=delta[[k.startswith(zone)for k in P]]
     info[zone]=float(np.max(length(pos))*1000)
   if i==0 or i%80==79:print(testname,'frame',x,'/'.join(map(str,[i+1,len(frames)])),'elapsed',round(time.perf_counter()-t0,1),flush=True)
   stat.append(dict(frame=float(x),floor=floor,feet=max_delta,detail=info,expr=[round(float(r[k]),5)for k in FACE]))
   if (not probes and (x in [1.,end] or x in [18.,19.,43.,56.,76.,82.,94.,116.])) or (probes and x in [1.,11.,12.,16.,23.,30.,61.]):
    np.savez(TMP/f'{testname}_view{int(x)}.npz',v=V,f=T)
 finally:wait_for(jobs)
 rec=sorted([json.loads(line) for file in logs for line in file.read_text(encoding='utf-8').splitlines()],key=lambda v:v['frame'])
 assert len(stat)==len(rec)
 for u,v in zip(stat,rec):assert abs(u['frame']-v['frame'])<1e-6
 cross=[v for v in rec if v['contacts']]
 summary={'file':Path(bpy.data.filepath).name,'action':a.name if a else None,'live':dyn,'step':1/rate,'samples':len(stat),'start':start,'end':int(frames[-1]),'v':len(V),'f':len(T),'objects':len(data['ranges']),'intersect_count':len(cross),'pairs':sum(n['n'] for j in cross for n in j['contacts']),'intersections':cross,'minsole_mm':min(t['floor']for t in stat),'maxSoleDrift_mm':max(t['feet']for t in stat),'peakPerZone_mm':{key:max(t['detail'].get(key,0.) for t in stat)for key in stat[0]['detail']},'endToStart_mm':float(np.max(length(V-base))*1000.)}
 print(testname,'result',[(k,v)for k,v in summary.items()if k!='intersections'],flush=True)
 if cross:print('intersections',[(v['frame'],[(c['a'],c['b'],c['n'])for c in v['contacts']])for v in cross[:6]])
 if probes:summary['probes']=[v['label'] for v in probes]
 writej(TMP/(testname+'_scan.json'),dict(summary=summary,records=stat))
 return summary
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for arg in args:
  tag,act,rate,*tail=arg.split(':')
  run(tag,int(rate),2,force=None if act=='s'else int(act),live='live'in tail,variant='rigid' if 'rigid'in tail else '')
