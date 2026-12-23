from trimmings import *
from unwrap_gu import groups
import time
def tessel(q):return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]],0)
def color(a,p,normal,faces,vid,tri,b):
 t=a['mat']
 def field(x):
  p=np.asarray(x)
  if p.ndim==1:return (p[vid]*b).sum(1)
  return (p[vid]*b[:,:,None]).sum(1)
 if t=='legs':return legs(p,normal)
 if t=='coat':return uniform(p,normal)
 if t=='hands':return tint(hands(p,normal),[0.,-16.,-7.],field(a['joint']))
 if t=='ivory':return cuffs(p)
 if t=='skirt':return skirt_base(a,p,normal,field(a['flute']),field(a['hem']),field(a['skirtPanel']))
 if t in ['silver','brass','porcelain']:return metal(a,p,normal)
 if t in ['crest','pocket']:return medallion(p,*field(a['art']).T,t)
 if t in ['loafer','strap','heel']:
  rid=np.arange(len(a['v']))//(43 if t=='strap' else 96)
  rid[rid>=43]=0
  return shoes(t,p,normal,field(rid))
 if t=='face':return facepaint(a,p,normal,faces)
 if t=='smile':return lips(p,field(a['lipHeight']))
 if t=='iris':return iris(*field(a['art']).T)
 if t=='hair':
  flow=(tessel(a['flowUV'])[tri]*b[:,:,None]).sum(1)
  return green_hair(a,p,normal,*flow.T)
 return touch(t,p)
def paint(a,tri,b,n):
 v,q=a.get('pigment',a['v']),a['q'];vid=tris(q)[tri]
 p=(v[vid]*b[:,:,None]).sum(1)
 N=unit((n[vid]*b[:,:,None]).sum(1))
 return color(a,p,N,tri%len(q),vid,tri,b)
def padding(tex,mask,pad):
 # nearest-colour dilution outside each painted island
 d,labels=cv2.distanceTransformWithLabels((~mask).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
 edge=(~mask)&(d<=pad)
 tex[edge]=tex[mask][labels[edge]-1]
 return tex
colors=[[215,168,140],[101,69,79],[39,43,31],[79,86,45],[67,76,40],[216,190,154],[39,34,24],[107,107,73]]
def atlas(m,key,dim,tag):
 tic=time.perf_counter()
 subset=[a for a in m.values() if a['atlas']==key]
 coords=np.vstack([tessel(a['uv']) for a in subset]).reshape(-1,2)*[dim,-dim]+[-.5,dim-.5]
 p=np.c_[coords,np.zeros(len(coords))]
 ix=np.arange(len(p),dtype='i').reshape(-1,3)
 idx,_,wt=zrender(p,ix,dim,dim);del _
 pix=np.full((dim,dim,3),colors[ord(key[0])-65],dtype='u1')
 j0=0
 for a in subset:
  v,q=a['v'],a['q'];j1=j0+len(q)*2
  n=norm(a.get('pigment',v),tris(q))
  # Work on a bounding rectangle; avoid scanning an entire large atlas once per wisp.
  p0=coords[3*j0:3*j1]
  x0,y0=np.maximum(0,np.floor(p0.min(0)).astype(int)-1)
  x1,y1=np.minimum(dim,np.ceil(p0.max(0)).astype(int)+2)
  rr=idx[y0:y1,x0:x1];ys,xs=np.nonzero((rr>=j0)&(rr<j1));ys+=y0;xs+=x0
  for i in range(0,len(ys),190000):
   y=ys[i:i+190000];x=xs[i:i+190000]
   result=paint(a,idx[y,x]-j0,wt[y,x],n)
   assert np.isfinite(result).all()
   pix[y,x]=np.clip(result+.5,0,255).astype('u1')
  j0=j1
 del wt
 pix=padding(pix,idx>=0,14 if dim>=4096 else 10)
 Image.fromarray(pix).save(tag,compress_level=4)
 print(key,dim,int((idx>=0).sum()),round(time.perf_counter()-tic,2),flush=True)
if __name__=='__main__':
 TX.mkdir(exist_ok=True)
 import os
 m=Model().load(os.environ.get('GU_BUILD','line'))
 for k,a in m.items():
  if a['mat'] in ('hands','ivory','coat','silver') or k.startswith('09 袖扣'):
   a['pigment']=a['paintRest']
   if a['mat']=='silver':a['ringCenter']=a['paintRest'].mean(0)
  if a['mat'] in ('brass','porcelain'):
   a['v']=a.get('paintRest',a.get('pigment',a['v']))
   a['pigment']=a['v']
 part=sys.argv[1] if len(sys.argv)>1 else 'ABCDEFGH'
 test=int(sys.argv[2]) if len(sys.argv)>2 else 0
 for key,(size,items) in groups.items():
  if key[0] not in part:continue
  atlas(m,key,size//test if test else size,(TEMP if test else TX)/(key+'.png'))
