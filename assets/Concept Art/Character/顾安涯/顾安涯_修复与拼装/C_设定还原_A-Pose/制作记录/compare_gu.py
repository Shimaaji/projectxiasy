"""Matched, orthographic renders of the registered reference scans and the re-opened file."""
from after_gu import *
from collections import OrderedDict
from scipy.ndimage import binary_erosion
from scipy.spatial import cKDTree
IMG=PIC/'轮廓'
IMG.mkdir(exist_ok=True,parents=True)
MM=K*1.e3
AZS={0:'正面',90:'侧面',180:'背面'}
CEN=(0.,36.,592.)
HEIGHT=1263
W,H=1456,2526
BG=[245,243,237]
def frame(k):
 return IMG/(k+'.png')
def write(k,pix):
 Image.fromarray(pix).save(frame(k),compress_level=5)
def reference(key,high):
 if high:
  h=np.load(TMP/(key+'_high.npz'))
  return place(h['v'].astype(float),key),h['f']
 v,t=raw(key+'0')
 return place(v,key),t
def rep(m,key):
 sel=[k for k,a in m.items() if ((a['atlas'][0] in 'ABC')==(key=='h'))]
 F=[];V=[];pos=0
 for k in sel:
  a=m[k];F.append(a['f']+pos);V.append(a['v']);pos+=len(a['v'])
 return np.vstack(V),np.vstack(F)
def masks(code,v,t):
 r={}
 for az in AZS:
  p=project(v,W,H,az,0,CEN,HEIGHT)
  i,z,b=zrender(p,t,W,H)
  r[az]=i>=0
 return r
def render_clay(key,v,f,N=None,azs=AZS,uv=None,tex=None):
 r={}
 for az,label in azs.items():
  p=project(v,W,H,az,0,CEN,HEIGHT)
  i,z,b=zrender(p,f,W,H)
  s=i>=0
  pix=np.zeros((H,W,3),'u1')
  if uv is not None:
   coords=(uv[i[s]]*b[s,:,None]).sum(1)
   cols=(coords*[tex.shape[1],-tex.shape[0]]+[0,tex.shape[0]]).astype(int)
   pix[s]=tex[np.clip(cols[:,1],0,tex.shape[0]-1),np.clip(cols[:,0],0,tex.shape[1]-1)]
  else:
   l=mat(az)@unit(np.array([-.52,-.76,.69]))
   cv=mat(az)[:,2]
   value=N@l
   facing=N@cv
   u=(value[f[i[s]]]*b[s]).sum(1)
   a=np.abs((facing[f[i[s]]]*b[s]).sum(1))
   rgb=np.array([198,191,183])*(.78+.35*u+.06*np.clip(u,0,1)**18+.06*(1-a))[:,None]
   pix[s]=np.clip(rgb,0,255).astype('u1')
  r[az]=(z,pix)
 return r
def join(chunks,tag):
 for az,name in AZS.items():
  (a,p),(b,q)=chunks[0][az],chunks[1][az]
  out=np.where((a>b)[:,:,None],p,q)
  out[np.maximum(a,b)<-1.e6]=BG
  write(tag+'_'+name,out)
def scans():
 for tag in ['高模','直出']:
  chunks=[]
  for code in ['b','h']:
   if tag=='高模':
    v,f=reference(code,True);N=norm(v,f)
    d=render_clay(code,v,f,N);del N
   else:
    v,f,uv,tex=raw(code+'0',True);v=place(v,code)
    d=render_clay(code,v,f,uv=uv,tex=tex)
    del uv,tex
   chunks.append(d)
   for az,(dep,pix) in d.items():np.save(TMP/(tag+code+str(az)+'.npy'),np.packbits(dep>-1.e6))
   print(tag,code,len(v),len(f),flush=True)
  join(chunks,tag);del chunks,d
def metric(a,b):
 # Include negative spaces and interior edges between locks, not just the hull.
 A=a&~binary_erosion(a);B=b&~binary_erosion(b)
 pa,pb=map(lambda x:np.column_stack(np.nonzero(x)),[A,B])
 d=np.r_[cKDTree(pa).query(pb)[0],cKDTree(pb).query(pa)[0]]*MM*HEIGHT/H
 return dict(iou=round(float(np.count_nonzero(a&b)/np.count_nonzero(a|b)),5),
   median_mm=round(float(np.median(d)),2),p95_mm=round(float(np.quantile(d,.95)),2),max_mm=round(float(d.max()),2))
def compare():
 j,m=load_saved();out={}
 chunks=[]
 for code in ['b','h']:
  v,f=rep(m,code)
  chunks.append(render_clay(code,v,f,norm(v,f)))
 join(chunks,'修后')
 for az,name in AZS.items():
  def get(base,i):
   return np.unpackbits(np.load(TMP/(base+i+str(az)+'.npy'))).reshape(H,W).astype(bool)
  def layers(typ):
   if typ=='修后':b,h=[d[az][0]>-1.e6 for d in chunks]
   else:b,h=get(typ,'b'),get(typ,'h')
   z=(CEN[2]+HEIGHT*.5-(np.arange(H)+.5)*HEIGHT/H)[:,None]
   return {'body_below_collar':b&(z<951),'head_above_chin':h&(z>=996),'head_with_all_hair':h,'entire':h|b}
  high,raw,new=[layers(k) for k in ['高模','直出','修后']]
  out[name]={}
  for key in new:
   out[name][key]={'high_vs_final':metric(high[key],new[key]),'high_vs_tripo':metric(high[key],raw[key])}
  a,b=high['entire'],new['entire'];canvas=np.full((H,W,3),BG,dtype='u1')
  canvas[a&b]=[201,203,185];canvas[a&~b]=[215,110,68];canvas[b&~a]=[45,138,142]
  e1=a&~binary_erosion(a);e2=b&~binary_erosion(b)
  canvas[e1]=[171,78,40];canvas[e2]=[16,93,92];canvas[e1&e2]=[61,74,56]
  write('叠合_'+name,canvas)
  print(name,[(k,round(r['high_vs_final']['iou']*100,2),r['high_vs_final']['p95_mm']) for k,r in out[name].items()])
 writej(D/'06_高模轮廓对照.json',dict(file=j['file'],sha256=j['sha256'],unit_mm=MM,
  scale='Use the fixed scale / offset from 02. Head x 0.49 + [0,10,695]. Body unshifted. No post-fit.',px_per_unit=H/HEIGHT,
  method='Compare binary silhouettes and two-way contours including negative space. Head z>=996, clothed body z<951. Entire is the union of both masks.',views=out))
if __name__=='__main__':
 if '--high' in sys.argv:scans()
 compare()
