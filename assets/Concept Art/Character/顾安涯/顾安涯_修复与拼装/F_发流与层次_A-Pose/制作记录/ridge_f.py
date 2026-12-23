from temple_f import *
from functools import lru_cache
@lru_cache(maxsize=6)
def raw_section(tag):
 if tag=='Q':v,f=rawq()
 elif tag=='H':
  z=np.load(TMP/'h_high.npz');v=proj(place(z['v'],'h'));f=z['f']
  f=f[(v[f[:,0],2]<155.)&(v[f[:,0],1]<-2.)]
  v,f,_=split(v,f)
 else:
  m=Model().load(tag)
  v,q,_=m.flatten([k for k in m if k.startswith(('22 ','23 ','20 ','25 外','21 后发 06','26 '))])
  v=proj(v);f=tris(q)
 return v,f
def profile(tag,x):
 v,f=raw_section(tag)
 z=slice3(v,f,x,axis=0,segments=True)[:,:,-2:]
 t=np.arange(48,120,.08)
 Z=z[:,:,1];D=z[:,:,0]
 h=(t[:,None]-Z[:,0])/(Z[:,1]-Z[:,0]+1.e-12)
 d=np.where((h>=0.)&(h<=1.),D[:,0]+(D[:,1]-D[:,0])*h,130.)
 return t,d.min(1)

def measure():
 from scipy.signal import find_peaks
 z={};settings={}
 for k in ('Q','H'):
  for sd,sg in [('L',1.),('R',-1.)]:
   V,F=raw_section(k)
   gt=np.c_[np.arange(1,48,2)]
   seq=[]
   for x in gt.ravel():
    t,dp=profile(k,x*sg)
    d=gaussian_filter1d(dp,4)
    prior=68.85+.0175*(x-13.5)**2+5.87*R(x,12.,0.)
    if k=='H':prior+=2.1*R(x,34.,13.)
    ix,val=find_peaks(-d,prominence=.16)
    ix=ix[abs(t[ix]-prior)<7]
    if not len(ix):continue
    j=ix[np.argmin(abs(t[ix]-prior))]
    stop=np.searchsorted(t,t[j]+17.)
    if t[j]>=stop:continue
    j0=np.argmax(d[j:stop])+j
    if t[j0]-t[j]<.46 or d[j0]-d[j]<.2:continue
    seq.append([x,t[j],d[j],t[j0],d[j0]])
   a=np.array(seq)
   settings[k+sd]=a
   print(k+sd,' '.join('%d=%.1f'%(x,t)for x,t,*r in a))
 np.savez(D/'分缝截面.npz',**settings)
if __name__=='__main__':measure()