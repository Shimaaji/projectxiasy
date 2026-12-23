"""Test combined poses inside the mouth-control square, including interior points."""
from intersect_h import *
def window(m):
 model={};src=m[HEAD];v=src['v']
 region=(abs(v[:,0])<37.)&(v[:,1]<-57)&(abs(v[:,2]-1421)<22.)
 q=src['q'][region[src['q']].all(1)];f=src['f'][region[src['f']].all(1)]
 ids=np.unique(q);J=np.full(len(v),-1,'i');J[ids]=np.arange(len(ids))
 f=J[f];f=f[(f>=0).all(1)]
 model[HEAD]=dict(v=v[ids],q=J[q],f=f)
 model[LIP]=m[LIP].copy()
 return model
def lip_sweep(n=25):
 m=window(read('H'));a=m[LIP];z=dict(np.load(TMP/'face.npz'))
 x=z['lipv'][:,0];h=z['liph']
 # The lower centre of the mouth follows the lip mound during tooth reveal.
 offset=np.zeros_like(m[LIP]['v']);offset[:,1]=-.036-.292*ga((x/4.35)**2)*R(h,.07,-.921)
 np.save(TMP/'lipguard.npy',offset*.001)
 base=[]
 for j in (0,1,2):
  v,f,*rest=merge(m,j);base.append(f)
 sx=len(m[HEAD]['v'])
 found=[]
 for u in np.linspace(0,1,n):
  for w in np.linspace(0,1,n):
   t=mix(mix(z['smile00'],z['smile01'],w),mix(z['smile10'],z['lipv'],w),u)
   t+=offset*4*u*(1-u)
   v[sx:]=t
   for j,f in enumerate(base):
    p=hits(v,f)
    if len(p):
     pos=v[f[p]].mean((1,2));found.append((round(float(u),3),round(float(w),3),j,len(p),brief(pos)))
 print('mouth tests',n*n*3,'fail',len(found),found[:4],flush=True)
 writej(TMP/'lip_combo.json',dict(expressions=n*n,tests=n*n*3,issues=found))
if __name__=='__main__':lip_sweep(int(sys.argv[-1]))
