from paths import *
import numpy as np,igl,cv2
from PIL import Image,ImageFont,ImageDraw
from numba import njit
from math import *
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator,CubicSpline
def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-15)
def ramp(x,a=0.,b=1.):
 t=np.clip((x-a)/(b-a),0,1)
 return (3-2*t)*t*t
def curve(t,x,y):
 return PchipInterpolator(x,y)(np.clip(t,x[0],x[-1]))
def comp(f):
 return igl.connected_components(igl.adjacency_matrix(f))[1]
def raw(tag,tex=False):
 a=np.load(TMP/f'{tag}_0.npz')
 v=a['v'][:,[1,0,2]].astype(float)*[1000,-1000,1000]
 v[:,2]-=v[:,2].min()
 f=a['t']
 if not tex:return v,f
 return v,f,a['uv'][a['tl']],np.array(Image.open(TMP/(tag+'.jpg')).convert('RGB'))
def edges(f):
 return np.unique(np.sort(np.stack((f,np.roll(f,-1,axis=1)),axis=2).reshape(-1,2),1),return_counts=True,axis=0)
def split(v,f):
 u,b=np.unique(f.ravel(),return_inverse=True)
 return v[u],b.reshape(f.shape),u
def tris(f):
 return np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]]) if f.shape[1]==4 else f
def norm(v,f):
 return igl.per_vertex_normals(np.asarray(v,float),np.asarray(f,np.int64))
def mat(az,el=0):
 a,e=map(radians,[az,el])
 return np.array([[cos(a),sin(a),0],[sin(a)*sin(e),-cos(a)*sin(e),-cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]]).T
@njit(cache=True)
def zrender(p,f,w,h):
 buf=np.full((h,w),-1e7,np.float32)
 ind=np.full((h,w),-1,np.int32)
 weights=np.zeros((h,w,3),np.float32)
 for i in range(len(f)):
  ia,ib,ic=f[i]
  ax,ay,az=p[ia]
  bx,by,bz=p[ib]
  cx,cy,cz=p[ic]
  x0=max(0,int(ceil(min(ax,bx,cx))))
  y0=max(0,int(ceil(min(ay,by,cy))))
  x1=min(w-1,int(floor(max(ax,bx,cx))))
  y1=min(h-1,int(floor(max(ay,by,cy))))
  if x0>x1 or y0>y1: continue
  bx-=ax;by-=ay;cx-=ax;cy-=ay
  det=bx*cy-by*cx
  if abs(det)<1e-12:continue
  dux=cy/det;dvx=-by/det;duy=-cx/det;dvy=bx/det
  for y in range(y0,y1+1):
   u=dux*(x0-ax)+duy*(y-ay);v=dvx*(x0-ax)+dvy*(y-ay)
   for x in range(x0,x1+1):
    t=1-u-v
    if t>=-1.e-7 and u>=-1.e-7 and v>=-1.e-7:
     depth=az*t+bz*u+cz*v
     if depth>buf[y,x]:
      ind[y,x]=i;buf[y,x]=depth;weights[y,x,0]=t;weights[y,x,1]=u;weights[y,x,2]=v
    u+=dux; v+=dvx
 return ind,buf,weights
def project(v,w,h,az,el,center,height):
 r=mat(az,el)
 return np.ascontiguousarray((v-center)@r*[h/height,h/height,1]+[w*.5-.5,h*.5-.5,0])
def show(v,f,width=640,h=1000,az=0,el=0,center=(0,0,500),height=1050,uv=None,tex=None,color=None,normal=None,bg=(232,235,239),extra=False):
 p=project(v,width,h,az,el,center,height)
 id,z,b=zrender(p,f,width,h)
 m=id>=0; i=id[m]; wt=b[m,:,None]; pix=np.full((h,width,3),bg,np.uint8)
 if tex is not None:
  q=(uv[i]*wt).sum(1)
  t=(q*[tex.shape[1],-tex.shape[0]]+[0,tex.shape[0]]).astype(int)
  val=tex[np.clip(t[:,1],0,tex.shape[0]-1),np.clip(t[:,0],0,tex.shape[1]-1)]
 else:
  n=norm(v,f) if normal is None else normal
  l=mat(az,el)@unit(np.array([-.53,-.76,.69]))
  dot=(n[f[i]]@l*b[m]).sum(1)[:,None]
  c=np.array([199,181,164]) if color is None else (color[f[i]]*wt).sum(1)
  val=(.72+.34*dot+.09*np.maximum(dot,0)**10)*c
 pix[m]=np.clip(val,0,255).astype('u1')
 return (pix,id,z,b) if extra else pix
def save(name,a):
 Image.fromarray(a).save(TEMP/(name+'.png'))
if __name__=='__main__':
 for tag in sys.argv[1:]:
  v,f,u,t=raw(tag,True)
  if tag[1]=='0':
   cc=comp(f);cb=cc[f[:,0]]
   e,k=edges(f)
   for i in range(cc.max()+1):
    vk=v[cc==i];ek=k[cc[e[:,0]]==i];nf=sum(cb==i)
    print(i,len(vk),nf,'boundary',sum(ek==1),'nonmanifold',sum(ek>2),'chi',len(vk)-len(ek)+nf)
   save(tag+'clay',np.hstack([show(v,f,az=a,width=w) for a,w in [(0,660),(90,425),(180,660)]]))
   save(tag+'cmp',np.hstack([show(v,f[cb==i],az=a,width=w) for i,a,w in ([(1,0,420),(0,0,600),(0,90,465)] if tag[0]=='h' else [(2,0,620),(1,0,320),(2,180,640)])]))
  save(tag+'tex',np.hstack([show(v,f,az=a,width=w,uv=u,tex=t) for a,w in [(0,660),(90,425),(180,660)]]))
