"""Quantify how much the additional transverse subdivisions moved the
surface. Compare both triangle meshes at vertices & face barycentres.
The reference mesh is the high-accuracy fit before grading the end spacing."""
from after_gu import load_saved
from parts import *
import igl
def distances(v,f,w,g):
 center=v[f].mean(1)
 points=np.vstack([v,center])
 d=igl.point_mesh_squared_distance(points,w.astype(float),g.astype(np.int64))[0]
 return np.sqrt(d)*1000*K
def verify():
 j,out=load_saved();pre=Model().load('strand')
 v=[];w=[];ratio=[];maxv=[]
 for k,a in pre.items():
  if not a.get('guide'):continue
  b=out[k]
  src=a['v'].astype(float);tgt=b['v'].astype(float)
  f0=tris(a['q']);f1=b['f']
  v.extend(distances(src,f0,tgt,f1));w.extend(distances(tgt,f1,src,f0))
  p=tgt[b['q']]; d=np.linalg.norm(p-np.roll(p,1,axis=1),axis=-1)
  r=d.max(1)/d.min(1);ratio.extend(r)
  maxv.append([float(r.max()),k])
 def quant(s):return dict(n=len(s),max=round(float(max(s)),6),p95=round(float(np.percentile(s,95)),6),median=round(float(np.median(s)),6))
 result={'model':j['sha256'],'method':__doc__,'toSaved_mm':quant(v),'toPrior_mm':quant(w),'edgeRatioWithCaps':quant(ratio)}
 print(result)
 print(sorted(maxv,reverse=True)[:3])
 r=readj(D/'14_梢端布线.json');assert r['finalAllQuads']==j['total']['quads']
 r['savedVerification']=result;writej(D/'14_梢端布线.json',r)
if __name__=='__main__':verify()
