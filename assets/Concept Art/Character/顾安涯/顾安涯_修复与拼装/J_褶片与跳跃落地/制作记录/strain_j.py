"""Check the three-dimensional lengths and areas on both sides of the pleat, without relying on the render."""
from fold_j import *
from catalog_j import KEYS,stage
from measure_j import percentiles
def grid(u):return bundle(u)[:,11:].reshape(len(u),37,378,3)
def cells(v):
 x=grid(v);y=np.roll(x,-1,axis=2)
 a=x[:,:-1];b=y[:,:-1];c=y[:,1:];d=x[:,1:]
 return np.cross(b-a,c-a)*.5,np.cross(c-a,d-a)*.5
def check(k,ref):
 data=np.load(stage()/('ab_'+k+'.npz'))
 g0=geom(ref);r0,s0=cells(bundle(ref))
 area0=(length(r0)+length(s0)).reshape(-1,36,18,21)[...,:10].sum(-1)
 out={};info={}
 for name,tag in [('original','a'),('corrected','b')]:
  v=bundle(data[tag])
  g=geom(v)
  u=(g['exterior']/g0['exterior'])[:,11:]
  if tag=='a':
   idx=np.unravel_index(np.argmax(u),u.shape)
   info['frame'],info['row'],info['pleat']=int(idx[0])+1,int(idx[1])+11,int(idx[2])+1
   info['rest_mm']=round(float(g0['exterior'][0,info['row'],idx[2]]),5)
  i=(idx[0],idx[1]+11,idx[2])
  info[name]=dict(leaf_mm=round(float(g['exterior'][i]),5),stretch_pct=round(float((u[idx]-1)*100.),5),gap_mm=round(float(g['gap'][i]),5))
  total=0
  areas=[];change=[];last=None;worst=1.;small=1.e10
  for t in range(0,len(v),9):
   R,S=cells(v[t:t+9])
   areas.append((length(R)+length(S)).reshape(-1,36,18,21)[...,:10].sum(-1)/area0)
   total+=int(np.sum(dot(R,S)<=0))
   small=min(small,float(length(R).min()),float(length(S).min()))
   U=unit(R+S)
   if last is not None:U=np.concatenate([last,U])
   if len(U)>1:worst=min(worst,float(dot(U[1:],U[:-1]).min()))
   last=U[-1:]
  out[name]=dict(measured_cells=int(len(v)*36*378),opposed_on_diagonal=total,min_triangle_area_mm2=round(small,6),max_step_normal_degrees=round(float(np.degrees(np.arccos(worst))),4),exposed_strip_area_percent=percentiles(np.concatenate(areas)))
 out['same_sample']=info
 print(k,info,out['corrected'],flush=True)
 return out
if __name__=='__main__':
 report={k:check(k,load0())for k in [*KEYS,'run']}
 (stage()/'sheet_quality.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf-8')
