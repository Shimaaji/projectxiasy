"""Vertex-to-opposite-surface clearances and on/off deltas measured directly in Blender world coordinates."""
from delivery_h import *
import igl
def loaded(tag,n):
 with np.load(TMP/f'{tag}_view{n}.npz')as inp:v=inp['v'].astype(float)*1000.;t=inp['f'].astype(int)
 return v,t,readj(TMP/(tag+'.cfg'))['ranges']
def distances(tag,n):
 v,t,d=loaded(tag,n)
 def gap(a,b):
  q=v[slice(*d[a])];i,j=d[b];f=t[(t[:,0]>=i)&(t[:,0]<j)]-i
  r,id,p=igl.point_mesh_squared_distance(q,v[i:j],f)
  m=np.argmin(r)
  return dict(vertex_from=a,triangle_from=b,gap_mm=round(float(np.sqrt(r[m])),6),position_mm=q[m].round(5))
 return [gap('03 手.L',HEAD),gap(HEAD,'03 手.L')]
def onoff(n):
 v,t,d=loaded('finalT',n)
 u,_,_=loaded('dry2',n)
 a={}
 for name,grp in [('后发',['21','25','27','28']),('耳前发',['23','26']),('百褶裙',['06']),('西装',['05']),('头脸',['01']),('鞋底',['12'])]:
  pieces=np.concatenate([length(v[i:j]-u[i:j]) for k,(i,j)in d.items()if k[:2]in grp])
  a[name]=dict(max_mm=float(pieces.max()),v=int(len(pieces)),moreThan1mm=int((pieces>1.).sum()))
 return a
if __name__=='__main__':
 out=dict(gap={'pose':distances('finalP',1),**{f'clip01_{n}':distances('finalG',n)for n in [82,94,116,137]}},clip02={str(n):onoff(n) for n in [1,19,43,56,76,82,94,116,145]})
 writej(EVIDENCE/'指尖距离与网格摆幅.json',out)
 print(out['gap']['pose'],out['clip02']['76'])
