from depth_d import *
from scipy.ndimage import label,binary_erosion
from compare_c import score
def clearance(m):
 selector=[k for k,a in m.items() if a['mat'] in ['coat','crest','pocket','porcelain','brass']]
 v,q,_=m.flatten(selector)
 parts={}
 for k,a in m.items():
  if not k.startswith(('23 ','26 ')):continue
  dist,_=nearest(a['v'],v,tris(q))
  d=dist*K*1.e3
  t=proj(a['v'])[:,2]
  parts[k]={'nearest_vertex_mm':round(float(d.min()),3),'lower_quartile_mm_below_neck':round(float(np.quantile(d[t>342.],.25)),3)}
 return parts
def trace(m,back=False):
 # Apply the shared scale of the full body comparison, anchored at skull and sole.
 name='背面' if back else '侧面'
 img=np.asarray(Image.open(PIC/'原画参考'/('顾安涯_全身A-Pose_'+name+'.png')).convert('RGB'),dtype='d')
 lab,n=label(np.linalg.norm(img-255.,axis=2)>32)
 ref=lab==np.argmax(np.bincount(lab.ravel())[1:])+1
 V,Q,_=m.flatten();W=352;H=640
 u=project(V,1456,2526,180 if back else 90,0,(0.,0. if back else 48.,592.),1263.)
 factor=(612. if back else 615.)/2376.
 u[:,0]=(u[:,0]+.5-(728. if back else 631.))*factor+(174.5 if back else 170.)-.5
 u[:,1]=(u[:,1]+.5-72.)*factor+(15. if back else 14.)-.5
 f=tris(Q)
 i,d,b=zrender(u,f,W,H);mask=i>=0
 return score(mask,ref)
def depth(m):
 return dict(frontLocksToUniform=clearance(m),sideSilhouette=trace(m),backSilhouette=trace(m,True))
