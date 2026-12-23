"""Design frame in millimetres or the 941 x 1672 front sheet. Read only plain arrays exported from Blender."""
from flow_core import *
from zlib import crc32
import time
F_DIR=PA/'F_发流与层次_A-Pose'
F_NAME='顾安涯_F_校服_A-Pose.blend'
G_NAME='顾安涯_G_校服_A-Pose.blend'
F_SHA='057235d4c7f97ee525c3792b33c44e21a6ee4e7becd3ca3439e6379905b345cd'
def world(a):return a['v']*(1000*K)
def ga(x,s=1.):return np.exp(-np.square(x/s))
def rgb(s):return np.asarray(bytes.fromhex(s).hex() and list(bytes.fromhex(s)),float)
def blend(c,t,f):return c+(t-c)*np.asarray(f)[...,None]
def tone(t,stops,colors):
 return np.stack([np.interp(t,stops,u) for u in np.array([rgb(k) if isinstance(k,str) else k for k in colors]).T],-1)
def read_m(tag='F'):
 r=readj(TMP/('read'+tag+'.json'))
 if tag=='F':assert r['sha256']==F_SHA
 m=load(tag)
 with np.load(TMP/('read'+tag+'.npz')) as f:
  for k,a in m.items():
   j=r['objects'][k]['id'];key='a'+j+'_'
   a['attrs']={n[len(key):]:f[n].astype(float).squeeze() for n in f if n.startswith(key)}
   a['f']=f['f'+j]
 return m
def raster(a,vals,res,use=None,channel='uv',chunk=140000):
 q=a['q'];n=len(q);ix=np.arange(n*4).reshape(n,4)
 uv=a[channel].reshape(-1,2)*[res,-res]+[-.5,res-.5]
 tri=tris(ix if use is None else ix[use])
 bounds=uv[tri].reshape(-1,2)
 lo=np.maximum(np.floor(bounds.min(0)-.85).astype(int),0)
 hi=np.minimum(np.ceil(bounds.max(0)+1.5).astype(int),res)
 if np.min(hi-lo)<=0:return
 idx,_,b=zrender(np.c_[uv-lo,np.zeros(len(uv))],tri,*map(int,hi-lo))
 ys,xs=np.where(idx!=-1)
 dat=np.column_stack([v[q.ravel()] if v.shape[0]!=len(q)*4 else v for v in vals])
 for z in range(0,len(xs),chunk):
  u=xs[z:z+chunk];r=ys[z:z+chunk];id=idx[r,u]
  g=np.einsum('ijk,ij->ik',dat[tri[id]],b[r,u])
  yield r+lo[1],u+lo[0],g
def q8(vals):return np.clip(np.rint(vals*255.),0,255).astype('u1')
def write_maps(textures,fill=12,vis=None):
 if vis is not None:
  d,labels=cv2.distanceTransformWithLabels(1-vis,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
  inside=vis.astype(bool);edge=(~inside)&(d<=fill)
  where=labels[edge]-1
 for k,v in textures.items():
  if vis is not None:v[edge]=v[inside][where]
  Image.fromarray(v).save(TX/(k+'.png'),compress_level=5)
def projection(m,keys,az=0,el=0,center=(0,0,468),ss=2,w=500,h=856):
 v,q,ids=m.flatten(keys)
 p=proj(v);p=(p-center)*[1.,1.,-1.]
 f=tris(q)
 ind,z,b=zrender(project(p,int(w*ss),int(h*ss),az,el,(0,0,0),h),f,int(w*ss),int(h*ss))
 oid=np.where(ind>=0,ids[f[ind,0]],-1)
 return oid,f[ind],b
def visual(m,k,basis):
 a=m[k];p=proj(a['v'])
 n=norm(a['v'],a['f'])
 ids=np.arange(len(p))
 o=1 if k[-1]=='L' else -1
 return p,n,ids
