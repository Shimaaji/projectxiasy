from parts import *
from uv_model import length,area2,area3,corners
from scipy.ndimage import gaussian_filter1d, gaussian_filter, median_filter
from scipy.interpolate import make_smoothing_spline,BSpline,make_interp_spline
from scipy import linalg
from hashlib import sha256
from collections import defaultdict
from scipy.spatial.transform import Rotation
X0=470.5
KX=1.338
YZ=1629.35
MM=K*1000/KX
BASE_HASH="29c86d5bda8916e66e32743d5d3dcb0a0b51d90d50d2d0649d168ec8ad1e5b00"
PA=GU/'顾安涯_修复与拼装'
PE=PA/'E_原画光色_A-Pose'
PN=PA/'制作记录'
R=ramp
def proj(v):return v*[KX,KX,-KX]+[0.,0.,YZ]
def inv(v):return (v-[0.,0.,YZ])/[KX,KX,-KX]
def rings(a):
 w,h=a['cols'],a['rows']
 return a['v'][:h*w].reshape(h,w,3)
def paths(m):
 return [k for k,a in m.items() if a['mat']=='hair' and a.get('cols')]
def arc(p):
 return np.r_[0.,np.cumsum(length(np.diff(p,axis=0)))]
def tang(p,s=None):
 if s is None:s=arc(p)
 return unit(np.gradient(p,s,axis=0,edge_order=2))
def prep():
 # Recover metadata from the already mapped E/D edit record, confirm assignments against readback.
 m=Model().load('e')
 z=readj(TMP/'readE.json')
 a={k:{b:v for b,v in m[k].items() if b in ['kind','high_id','guide','native','stripe','zone','side','atlas','length']} for k in paths(m)}
 assert z['sha256']==BASE_HASH
 with np.load(TMP/'readE.npz') as f:
  for k,u in m.items():
   r=z['objects'][k];i=r['id']
   assert np.allclose(u['v']*K,f['v'+i],rtol=0,atol=1e-7)
   assert np.array_equal(u['q'],f['q'+i])
   if k in a:
    for j,n in enumerate(r['uvs']):assert np.array_equal(u['uvs'][n].astype('f'),f[f'u{j}_{i}'])
    assert r['cols']==u['cols'] and r['rows']==u['rows']
 writej(D/'E_发束索引.json',a)
def load(tag='E',uv=True):
 z=readj(TMP/('read'+tag+'.json'))
 if tag=='E':assert z['sha256']==BASE_HASH
 meta=readj(D/'E_发束索引.json')
 m=Model()
 with np.load(TMP/('read'+tag+'.npz')) as f:
  for k,r in z['objects'].items():
   i=r['id']
   a=m[k]=dict(v=f['v'+i].astype('d')/K,q=f['q'+i],mat=r['mat'])
   if uv:
    d={n:f[f'u{j}_{i}'].astype(float) for j,n in enumerate(r['uvs'])}
    a.update(uvs=d,uv=next(iter(d.values())))
   if a['mat']=='hair':
    a.update(cols=r['cols'],rows=r['rows'])
    a.update(meta.get(k,dict(kind='inner',atlas='C_发色',zone=r['zone'])))
    if tag!='E':a['zone']=r['zone']
    if uv:
     a['flowUV']=a['uvs']['矩形']
     a['tan']=f['a'+i+'_发束切线'].astype(float)
    if r['cols']:a['flowfield']=np.zeros((len(a['v']),2))
   if k=='01 头型与颈部' or a['mat']=='hair':
    a['v']=a['v'].copy()
 return m
def bend(c):
 d=unit(np.diff(c,axis=0))
 return np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(-1),-1,1)))
def stats(m):
 for k in paths(m):
  a=m[k];p=proj(rings(a));h,w=p.shape[:2];c=p.mean(1);s=arc(c);d=np.diff(s);a0=tang(c)
  i0=bend(c);i1=bend(p)
  v0=a['flowUV'][:w*(h-1)]
  sc=1.-s/s[-1]
  tan=a['tan'][:h*w].reshape(h,w,3)*[1,1,-1]
  an=np.degrees(np.arccos(np.clip(np.sum(tan*a0[:,None,:],-1),-1.,1.)))
  err=np.max(abs(v0[:,:,1]-sc[a['q'][:len(v0)]//w]))
  mw=(corners(v0)<=0).all()
  print(f"{k:15} {s[-1]:5.1f} {d.min():.2f}/{d.max():.2f} {c[i0.argmax()+1,2]:5.1f} {i0.max():5.1f}/{i0.sum():5.0f} {np.percentile(i1,98):5.1f}/{i1.max():5.1f} {an.mean():4.1f}/{an.max():4.1f} {err*100:.3f} {int(mw)}")
def sample(m,which):
 for k in which:
  g=proj(rings(m[k]));c=g.mean(1);s=arc(c)
  x,d,t=c.T
  t0=np.unique(np.clip(np.r_[np.arange(0,len(t),4),len(t)-1],0,len(t)-1))
  print(k, 'x d y V width(d,x)')
  print(np.round(np.c_[c,1-s/s[-1],np.ptp(g,1)[:,:2]][t0],1))
if __name__=='__main__':
 if 'init' in sys.argv:prep()
 m=load();stats(m)
