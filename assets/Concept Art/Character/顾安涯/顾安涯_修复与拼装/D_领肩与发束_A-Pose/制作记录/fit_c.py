"""Fit authored geometry in the orthographic design coordinate frame. Units are local to the registered character."""
from folds_b import *
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from collections import defaultdict
KX=1.338
XC=470.5
YZ=1629.35
HNAME='01 头型与颈部'
CNAME='05 西装与衬衫领'
SNAME='06 百褶裙 · 18 道'
RING='04 暗银戒 · 左手小指'
BAND='04 暗银戒 · 左手无名指'
def proj(v):return xyz(v[:,0]*KX,v[:,1]*KX,YZ-v[:,2]*KX)
def fromproj(p):return xyz(p[:,0]/KX,p[:,1]/KX,(YZ-p[:,2])/KX)
def coord(y):return (YZ-y)/KX
def segs(m,sel,z):
 for k,a in m.items():
  if sel(k,a):
   v=a['v'];q=a['q']
   if z>v[:,2].max() or z<v[:,2].min():continue
   e=np.stack([q,np.roll(q,-1,1)],2).reshape(-1,2);p=v[e]
   p0,p1=p[:,0],p[:,1]
   ix=(p0[:,2]<z)&(p1[:,2]>=z)
   p0=p0[ix];p1=p1[ix]
   t=((z-p0[:,2])/(p1[:,2]-p0[:,2]))[:,None]
   yield k,p0+(p1-p0)*t
def profile(m,sel,ys,limit=lambda x,y,z: x>-1e9):
 if isinstance(sel,str):sel=lambda k,a,j=sel:k.startswith(j)
 for row in ys:
  pts=[p for k,p in segs(m,sel,coord(row)) if len(p)]
  if not pts:continue
  p=proj(np.concatenate(pts))
  p=p[limit(*p.T)]
  if not len(p):continue
  x,y,_=p.T
  print(row,round(x.max(),1),round(x.min(),1),round(y.min(),1),round(y.max(),1))
def mesh_report(m):
 try:inspect_all(m)
 except Exception as e:print('Mesh check',e);raise
def locally_fair(a,sel,gain=.1):
 p=a['v'];q=a['q']
 mask=np.zeros(len(p))
 mask[sel]=gain
 a['v']=lap(p,q,mask,1)
def crisp(a):
 update(a)
 if a['mat']=='coat':tailor_normal(a)
def source():
 return Model().load("final")
if __name__=='__main__':
 m=source()
 profile(m,HNAME,[178,198,210,220,231,238,246,250,258,262,270,275,280,285,289,294,300,313,324,333,342,352])

