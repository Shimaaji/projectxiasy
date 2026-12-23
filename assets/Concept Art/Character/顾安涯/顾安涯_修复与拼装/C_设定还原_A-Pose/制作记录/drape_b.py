from folds_b import *
from paint_gu import tessel,padding
import time
def drapemap(a,dim=2048):
 t=time.time()
 q=a['q'];uv=a['uv'];v=a['v']
 coords=tessel(uv).reshape(-1,2)*[dim,-dim]+[-.5,dim-.5]
 p=np.c_[coords,np.zeros(len(coords))]
 ix=np.arange(len(p),dtype='i').reshape(-1,3)
 idx,_,wt=zrender(p,ix,dim,dim);del _
 pix=np.full((dim,dim,3),128,dtype='u1')
 tri=tris(q)
 x,y,z=v.T
 valid=(np.abs(x)>77)&(z>636)&(z<972)
 ys,xs=np.nonzero((idx>=0)&valid[tri].any(1)[idx])
 for i in range(0,len(ys),125000):
  py=ys[i:i+125000];px=xs[i:i+125000]
  p=(v[tri[idx[py,px]]]*wt[py,px,:,None]).sum(1)
  u,r,H,B,S,w=armsection(p)
  w*=1.-R(B,.44,.87)*R(u,-96,-61)
  w*=1.-R(B,.34,.87)*R(u,-275,-238)*R(u,-97,-166)*R(H,.84,-.21)
  w*=R(r,15,23)
  k=w>.001
  N=unit(np.stack([ideal(p[k]+d)-ideal(p[k]-d) for d in np.eye(3)*1.23],1))
  pix[py[k],px[k]]=np.clip(128+N*w[k,None]*127.5,0,255).astype('u1')
 pix=padding(pix,idx>=0,7)
 Image.fromarray(pix).save(TX/'L_袖山与肘褶.png',compress_level=4)
 print('L',len(ys),round(time.time()-t,2))
if __name__=='__main__':drapemap(Model().load('suit')['05 西装与衬衫领'])
