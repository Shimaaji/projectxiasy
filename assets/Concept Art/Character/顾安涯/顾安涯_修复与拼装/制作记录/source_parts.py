from analysis_geo import *
from scipy import sparse
import trimesh
class Scan:
 def __init__(self,code):
  a=np.load(TMP/f'{code}_0.npz')
  self.v,self.t=raw(code)
  self.uv=a['uv'];self.n=a['n'];self.ix=a['ix']
  self.start=self.n.cumsum()-self.n
  self.q=np.stack([self.ix[self.start+i] for i in (0,1,2)]+[self.ix[self.start+self.n-1]],1)
  m=trimesh.Trimesh(self.v,self.t,process=False)
  e=m.face_adjacency
  _,self.groups=sparse.csgraph.connected_components(sparse.coo_matrix((np.ones(len(e)),e.T),shape=(len(self.t),len(self.t))),directed=False)
  self.s=self.groups[(self.n-2).cumsum()-1]
  self.id=self.groups[(self.n-2).cumsum()-(self.n-2)]
  self.label=comp(self.t)
  self.tex=a['uv'][a['tl']]
 def part(self,i):
  return split(self.v,self.t[self.groups==i])[:2]
 def info(self,i):
  v,t=self.part(i);bd=borders(t);e,k=edges(t)
  print('ID',i,'v',len(v),'bnd',sum(k==1),'multi',sum(k>2),'chi',len(v)-len(e)+len(t),'badlink',sum(self.id[self.s==i]!=i),'parts',len(bd))
  for b in bd[:7]: print(len(b),v[b].min(0).round(1),v[b].max(0).round(1))
 def get(self,i):
  sel=(self.s==i)|(self.id==i)
  q=self.q[sel];vid,nq=np.unique(q.ravel(),return_inverse=True);return self.v[vid],nq.reshape(-1,4),vid
 def report(self,i):
  v,q,_=self.get(i)
  x,y,z=v.T
  a,b=edges(to_tri(q))
  print('quad',i,'pts', len(x),'midline',sum(abs(x)<.01),'missing',np.quantile(abs(x),[0,.005,.01,.02,.08]),'bnd',sum(b==1),'multi',sum(b>2))
  if max(b)>2:
   print(v[a[b>2]].mean(1).round(1)[:9])
def to_tri(q):
 return np.vstack([q[:,[0,1,2]],q[q[:,2]!=q[:,3]][:,[0,2,3]]])
if __name__=='__main__':
 for code,ids in [('b0',[6,2,7,8,4,0]),('h0',[2,0,5])]:
  d=Scan(code)
  for i in ids:
   d.info(i);d.report(i)
  if code=='h0':
   p,t=d.part(2)
   save('facesplit',np.hstack([show(p,t,620,780,a,0,(0,-20,755),311) for a in [0,40,90]]))
  else:
   p,t=d.part(8)
   save('coatsplit',np.hstack([show(p,t,640,850,a,0,(0,0,810),381) for a in [0,125]]))

