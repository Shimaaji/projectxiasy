"""Measure intact grooves on the supplied high-resolution mesh. Work in
the same registration coordinates used for the original comparison."""
from high_sample import *
from scipy.ndimage import median_filter
from scipy.signal import find_peaks
def scan():
 a=np.load(TMP/'h_high.npz')
 return a['v'].astype(float),a['f']
def ridges(v,f,N,az,el,w,h,focus,span,mark=None,edges=False):
 V=project(v,w,h,az,el,focus,span);idx,z,b=zrender(V,f,w,h)
 m=idx!=-1;C=np.full((h,w,3),246,'u1')
 n=np.zeros(C.shape,'f')
 n[m]=((N[f[idx[m]]]*b[m,:,None]).sum(1)@mat(az,el)).astype('f')
 n=unit(n)
 # At two physical scales, identify changes of slope along the screen.
 def g(sigma):
  p=gaussian_filter(n[:,:,:2],(sigma,sigma,0.))
  return np.gradient(p[:,:,0],axis=1)+np.gradient(p[:,:,1],axis=0)
 g1=g(1.15*h/span);g2=g(5.*h/span)
 relief=np.clip(1.8*g1+3.9*g2,-.68,.26)
 value=n@unit(np.array([-.53,-.76,.69]))
 cv=.813+.184*value+np.minimum(relief,0.)*.84+np.maximum(relief,0.)*.59-.06*R(np.abs(n[:,:,2]),.15,.015)
 if mark is None:palette=np.array([212,206,191])
 else:palette=mark[idx[m]]
 C[m]=np.clip(cv[m,None]*palette,0.,255.).astype('u1')
 if edges:
  a=mark[idx];border=(np.any(abs(a-np.roll(a,1,axis=0))>1,axis=2)|np.any(abs(a-np.roll(a,1,axis=1))>1,axis=2))&m
  C[border]=(C[border]*.61).astype('u1')
 return C
def plots():
 v,f=scan();n=norm(v,f)
 pics=[ridges(v,f,n,a,0,489,881,(0.,0.,500.),1046.) for a in [0,90,180,-124]]
 save('grooves',np.hstack(pics))
 pics=[ridges(v,f,n,a,e,532,533,(0.,-12.,825.),422.) for a,e in [(0,0),(52,0),(0,90)]]
 save('crestlines',np.hstack(pics))
def signals():
 for z in [992,986,976,963,939,900,843,799,742,701,655,600,550,482,411,331,251,192,148,100,71]:
  t=np.arange(0.,180.,.25)
  a=radial(z,t)
  d=gaussian_filter1d(a,14.)-a
  peaks,p=find_peaks(d,prominence=.71,distance=13)
  print(z,' '.join('%.1f:%d'%(t[ii],min(99,np.ceil(j))) for ii,j in zip(peaks,p['prominences'])))
if __name__=='__main__':
 if 'show' in sys.argv:plots()
 signals()

