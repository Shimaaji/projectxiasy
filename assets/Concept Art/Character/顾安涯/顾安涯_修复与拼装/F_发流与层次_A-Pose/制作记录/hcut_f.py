from parting_eval import *
from analysis_geo import slice3
def cutmesh(m,u,axis=2,ck=lambda x:x):
 for k,a in m.items():
  if not ck(k):continue
  p=proj(a['v']);t=tris(a['q'])
  if u<p[:,axis].min() or u>p[:,axis].max():continue
  q=slice3(p,t,u,axis=axis,segments=True)
  yield k,q
def points(m,rows,side='L',axis=2):
 flist=[s+'.'+side for s in ['22 贴脸弧','23 耳前长束','24 鬓角','26 耳前细束','26 拂肩外丝','21 后发 06','25 外弧细束']]+['22 刘海 07' if side=='L' else '22 刘海 01','20 贴头发底','01 头型与颈部']
 for h in rows:
  out=[]
  for k,seg in cutmesh(m,h,axis,lambda k:k in flist):
   p=seg[:,0]
   if axis==2:
    p=p[(p[:,0]>35)&(p[:,1]<1.)]
    if len(p):out.append((k[:2],*np.rint(np.r_[p.min(0)[:2],p.max(0)[:2]]).astype(int).tolist()))
   else:
    p=p[(p[:,2]<125)&(p[:,1]<-19)]
    if len(p):out.append((k[:2],*np.rint(np.r_[p.min(0)[1:],p.max(0)[1:]]).astype(int).tolist()))
  print(h,' '.join(f'{k}({x} {y} {i} {j})'for k,x,y,i,j in out))
def rawq():
 v,f=raw('h0')
 return proj(place(v,'h')),f[comp(f)[f[:,0]]==0]
def outer(tag,name='sections',sign=1):
 m=Model().load(tag)
 from ridge_f import raw_section
 z=np.load(TMP/'h_high.npz');v=proj(place(z['v'],'h'));f=z['f'];f=f[(v[f[:,0],2]<340.)&(v[f[:,0],1]<45.)];v,f,_=split(v,f)
 # Captured sections in the native design frame. Blue-gray = Tripo, colored curves = working 3D mesh.
 def draw(bbox,axis,rows,scale=3.4,n=3):
  u0,v0,u1,v1=bbox
  w=int(round((u1-u0)*scale));h=int(round((v1-v0)*scale))
  bands=[]
  idx=[0,1] if axis==2 else [1,2]
  for r in rows:
   panel=np.full((h,w,3),[245,245,240],'u1')
   def paths(a,c,bold=1):
    a=a[:,:,idx].copy()
    if axis==2:a[:,:,0]*=sign
    a=np.round((a-[u0,v0])*scale).astype('i')
    for p in a:
     if not (p[:,:,None] if False else ((p.max(0)<[0,0]).any()or(p.min(0)>[w,h]).any())):cv2.line(panel,tuple(p[0]),tuple(p[1]),tuple(map(int,c)),bold,cv2.LINE_AA)
   r0=(r*(sign if axis==0 else 1.))
   paths(slice3(v,f,r0,axis=axis,segments=True),[195,199,205],6)
   for key,edges0 in cutmesh(m,r0,axis,lambda k:k.startswith(('01 ','20 ','21 ','22 ','23 ','24 ','25 ','26 ','27 ','28 '))):
    col=np.array(keyshade(key))*.78
    if key=='01 头型与颈部':col=[167,129,79]
    paths(edges0,col,2)
   cv2.putText(panel,str(int(r)),(9,20),cv2.FONT_HERSHEY_SIMPLEX,.55,(20,49,65),1,cv2.LINE_AA)
   panel[0,:,:]=180;panel[:,0,:]=180
   bands.append(panel)
  return np.vstack([np.hstack(bands[i:i+n]) for i in range(0,len(rows),n)])
 save(name+'face',draw([31,-109,125,28],2,[93.,112.,130.,156.,175.,190.,211.,228.,245.,264.,284.,306.],3.08,4))
if __name__=='__main__':outer(sys.argv[1],sys.argv[2])