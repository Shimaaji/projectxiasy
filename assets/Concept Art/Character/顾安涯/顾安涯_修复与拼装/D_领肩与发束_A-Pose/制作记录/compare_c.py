"""Coverage and landmarks in the original 941 x 1672 front A-pose orthographic plate. Computed before shading."""
from fit_c import *
from PIL import Image
from scipy.ndimage import label, maximum_filter, binary_dilation,binary_erosion,binary_fill_holes,distance_transform_edt
REF_FRONT=PIC/'原画参考'/'顾安涯_全身A-Pose_正面.png'
def flat(m,factor=1.,keys=None,clip=1672):
 v,q,idx=m.flatten(keys);x,d,t=proj(v).T
 p=xyz((x+XC)*factor-.5,t*factor-.5,-d)
 ti=tris(q)
 si,z,wt=zrender(np.ascontiguousarray(p),ti,int(941*factor),int(clip*factor))
 mask=si>=0
 key=np.where(mask,idx[ti[np.maximum(si,0),0]],-1)
 return mask,key,-z
def source_mask(thr=32):
 org=np.array(Image.open(REF_FRONT).convert('RGB'),dtype=float)
 bg=np.mean(np.percentile(org[:,:10],60,(0,1)))
 dist=np.linalg.norm(org-bg,axis=2)
 # The page is near white. Include the hair's narrow reflected rim; discard isolated paper flecks.
 use=dist>thr
 lbl,n=label(use)
 m=np.argmax(np.bincount(lbl.ravel())[1:])+1
 a=lbl==m
 void,n=label(~a)
 small=np.flatnonzero(np.bincount(void.ravel())<65)
 return a|np.isin(void,small)
def score(a,b):
 u=a|b;i=a&b
 def rim(p):return p&~binary_erosion(p)
 e1,e2=rim(a),rim(b)
 dist=np.r_[distance_transform_edt(~e1)[e2],distance_transform_edt(~e2)[e1]]
 return dict(IoU=round(float(i.sum()/u.sum()),5),boundary_median_px=round(float(np.median(dist)),2),boundary_p95_px=round(float(np.percentile(dist,95)),2),area=[int(s.sum()) for s in [a,b]])
def holes(a,k,names):
 lbl,n=label(~a)
 for ii in np.argsort(np.bincount(lbl.ravel()))[::-1][1:12]:
  y,x=np.where(lbl==ii)
  if not ii or len(x)<3:continue
  rim=binary_dilation(lbl==ii)&a
  keys,ct=np.unique(k[rim],return_counts=True)
  print(len(x),np.round([x.min()-470,x.max()-470,y.min(),y.max()]),','.join(names[j] for j in keys[np.argsort(ct)[::-1][:5]]))
if __name__=='__main__':
 r=source_mask()
 for n in ['final','turned']:
  m=Model().load(n);a,k,z=flat(m)
  print(n,score(a,r))
  if n!='final':holes(a,k,list(m))
 holes(r,np.zeros_like(r,dtype=int),['原画'])

