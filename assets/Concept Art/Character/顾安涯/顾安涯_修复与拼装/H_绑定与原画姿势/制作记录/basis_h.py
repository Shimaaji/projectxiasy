"""Numerical/Blender shared file layout for Gu Anya. Positions in mm unless passed into Blender."""
import os,sys,json,hashlib,math,time
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parent
H=W.parent
G=Path(os.environ.get('GU_PREV',H.parent/'G_瞳色与校服细修_A-Pose'))
sys.path.insert(0,str(G/'制作记录'))
GU=Path(os.environ.get('GU_SOURCE',G.parent.parent))
os.environ['GU_SOURCE']=str(GU)
os.environ.setdefault('GUA_WORK',str(H/'work'))
TMP=Path(os.environ['GUA_WORK'])/'scan';TMP.mkdir(exist_ok=True,parents=True)
FIG=H/'对照'
PREV=G/'顾安涯_G_校服_A-Pose.blend'
SHA='3baf4337278ce446b2375fa4e986f186a99d7c13c6c0fe178b24ba65afebba67'
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def readj(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def writej(p,js):
 def f(v):
  if isinstance(v,Path):return str(v)
  return np.asarray(v).tolist()
 Path(p).write_text(json.dumps(js,ensure_ascii=False,indent=1,default=f,allow_nan=False),encoding="utf-8")
def read(tag='G',detail=False):
 data=readj(TMP/('read'+tag+'.json'))
 if tag=='G':assert data['sha256']==SHA
 m=data["objects"]
 with np.load(TMP/('read'+tag+'.npz')) as u:
  for k,a in m.items():
   j=a['id']
   a['v']=u['v'+j].astype('d')*1000
   for key in ['q','f']:a[key]=u[key+j]
   if detail:
    for i,key in enumerate(a['uvs']):a[key]=u['u'+str(i)+'_'+j]
    key='a'+j+'_'
    a['attrs']={n[len(key):]:u[n] for n in u if n.startswith(key)}
 return m
def R(x,a=0,b=1):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def length(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(1e-15,length(v)[...,None])
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def ga(x,s=1.):return np.exp(-np.square(x/s))
def tris(q):return np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
def bounds(v):return np.array([v.min(0),v.max(0)])
def brief(v):return ' '.join(str(np.round(c,1)) for c in bounds(v).ravel().tolist())
def matlit(v):return np.round(v,3).tolist()
def qnorm(v,q):
 f=v[q]
 n=np.cross(f[:,2]-f[:,0],f[:,3]-f[:,1])
 return unit(np.column_stack([np.bincount(q.ravel(),x.repeat(4),minlength=len(v)) for x in n.T]))
HEAD='01 头型与颈部';LIP='15 微笑'
