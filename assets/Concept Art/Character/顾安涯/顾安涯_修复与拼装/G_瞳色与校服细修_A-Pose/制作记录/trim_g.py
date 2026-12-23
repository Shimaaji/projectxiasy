"""Fitted leather saddle with a true cut-out and separately raised apron seam."""
from sole_g import *
from trimesh.ray.ray_pyembree import RayMeshIntersector
class Last:
 def __init__(self):
  g,ts=shellgrid()
  self.p=g.reshape(-1,3)
  self.q=squaretopo(*g.shape[:2])
  self.f=tris(self.q)
  self.n=norm(self.p,self.f)
  self.index=RayMeshIntersector(trimesh.Trimesh(self.p,self.f,process=False))
 def sample(self,o,d):
  dim=o.shape
  o=o.reshape(-1,3);d=np.broadcast_to(d,dim).reshape(-1,3)
  loc,id,tri=self.index.intersects_location(o,d,multiple_hits=False)
  assert len(id)==len(o),o[np.setdiff1d(np.arange(len(o)),id)][:6]
  ix=np.argsort(id)
  loc=loc[ix];f=self.f[tri[ix]]
  weights=trimesh.triangles.points_to_barycentric(self.p[f],loc)
  normals=unit(np.einsum('ijk,ij->ik',self.n[f],weights))
  return loc.reshape(dim),normals.reshape(dim)
def rawstrap(last):
 # Polar sampling from the interior avoids a seam where the vamp turns towards the sides.
 end=1.425
 body=np.linspace(.229,end-.083,22)
 angle=np.r_[np.linspace(0.,.218,7),body[1:],end-.052,end-.029,end-.014,end]
 a=np.r_[-angle[:0:-1],angle][None,:]
 d=np.array([0.,.023,.06,.091,.137,.197,.285,.35,.401,.429,.469,.503,.542,.58,.617,.693,.797,.867,.913,.946,.979,1.])[:,None]
 p=np.arange(a.size)-a.size//2;t=np.arange(d.size)
 i0,i1,j0,j1=9,13,6,0
 edge=R(abs(a),0.,end)
 long=np.maximum(0.,abs(a)/end)**1.37
 y=-77.98+2.7*edge+16.19*long**2+(29.8-5.1*long)*d
 # small widening at either rounded corner of a penny slot
 gap=R(abs(a),.102,.221)*R(abs(a),.394,.231)
 dy=(d-.505)*R(abs(d-.505),.326,.065)*gap*13.75
 y+=dy
 ctr=xyz(-2.+.104*(y+57.)*edge,y,deck(y)+21.81)
 ray=xyz(np.sin(a)+0.*y,0.,np.cos(a)+0.*y)
 g,n=last.sample(ctr,ray)
 h,w=g.shape[:2]
 # A lightly burnished, turned edge at each long side.
 brim=ga(d-.063,.035)+ga(d-.94,.032)
 bulge=.36*R(abs(d-.512),.52,.14)
 f=.256+.171*R(abs(a),.36,1.1)+.048*np.sin(a*5.)
 f=f+.16*R(abs(a),.56,.95)*R(abs(a),1.49,1.18)
 f+=0.
 g0=g+n*(f+np.zeros_like(y))[:,:,None]
 g1=g+n*(f+2.56+brim*.236+bulge)[:,:,None]
 return g0,g1,i0,i1,j0,d,a
def cutstrap(m,last,s=1):
 g0,g1,i0,i1,j0,dr,ar=rawstrap(last)
 h,w=g0.shape[:2]
 qa=squaretopo(h,w,wrap=False)
 row=np.arange(h-1)[:,None];col=np.arange(w-1)[None,:]
 half=w//2
 slot=(row>=i0)&(row<i1)&(abs(col-half+.5)<j0)
 qa=qa[~slot.ravel()]
 # Upper faces point out. Join upper and lining at both edges, bevel toward rim.
 if qa[0,0]!=0:raise ValueError
 vc=np.arange(h*w).reshape(h,w);v0=g0.reshape(-1,3);v1=g1.reshape(-1,3)
 q=np.vstack([qa,qa[:,::-1]+h*w]);v=np.vstack([v1,v0])
 for j,ring in enumerate(boundary(qa)):
  p=v1[ring];b=v0[ring]
  tal=unit(unit(np.roll(p,-1,0)-p)+unit(p-np.roll(p,1,0)))
  right=unit(np.cross(tal,p-b))
  sweep=[p-.226*unit(p-b)+.264*right,p-.585*unit(p-b)+.42*right,b+.437*unit(p-b)+.39*right,b+.094*unit(p-b)+.18*right]
  v,q,newloop=tail(v,q,ring,sweep)
  q=np.vstack([q,bridge(newloop,ring+h*w,True)])
 ii,iq=np.unique(q,return_inverse=True)
 v=v[ii];q=iq.reshape((-1,4))
 return new(m,'13 一片式便士横带.'+sockside(s),'saddle',locate(v,s),q,p=v,grid=(h,w),face0=len(qa),ringlen=[len(l) for l in boundary(qa)],vids=ii)
def seamline(m,last,s=1):
 # The U-shape follows the leather crown and ends beneath the saddle.
 ctrl=[[-31.54,-71.31],[-32.76,-91.22],[-33.23,-109.72],[-32.59,-121.92],[-29.3,-129.45],[-23.53,-133.14],
 [-13.62,-135.49],[-4.82,-135.99],[6.91,-135.78],[16.85,-134.16],[25.01,-130.12],[29.48,-123.93],
 [31.37,-115.05],[32.31,-105.71],[33.07,-93.21],[33.34,-70.78]]
 p=lift(103,ctrl);st=arc(p)
 o=xyz(*p.T,148.);p,n=last.sample(o,np.array([0.,0.,-1.]))
 p=gaussian_filter1d(p,.63,0,mode='nearest');n=unit(gaussian_filter1d(n,.92,0,mode='nearest'))
 t=unit(np.gradient(p,axis=0));r=unit(np.cross(t,n));n=unit(np.cross(r,t))
 dist=np.minimum(st,st[-1]-st)
 factor=.064+.936*R(dist,5.34,10.9)
 a=np.arange(12)*TWOPI/12.
 w=1.74*(.5+factor*.5)
 h=1.056*factor
 g=p[:,None]+n[:,None]*(.107+h[:,None,None]*(1.+np.sin(a)[None,:,None]))+r[:,None]*np.cos(a)[None,:,None]*w[:,None,None]
 v,q=squaremesh(g,caps=(True,True))
 return new(m,'13 围缝 · 鞋头滚边.'+sockside(s),'moc',locate(v,s),q,p=v,grid=g.shape[:2],center=p,span=st)
def backstay(m,last,s):
 # A pressed reinforcement on the back seam. Stitch lines are authored on the leather atlas.
 height=np.r_[0.,.025,.058,np.linspace(.1,.91,18),.945,.975,1.][:,None]
 width=np.array([-1.,-.94,-.84,-.71,-.47,0.,.47,.71,.84,.94,1.])[None,:]
 half=6.08+2.26*R(height,.49,.026)+1.37*R(height,.71,.985)
 z=32.65+57.9*height-1.15*width**2*R(height,.81,.979)
 o=xyz(width*half,139.,z)
 p,n=last.sample(o,np.array([0.,-1.,0.]))
 h,w=p.shape[:2]
 falloff=(1.19-.45*R(abs(width),.87,1.))*R(height,-.023,.087)
 face=p+n*(.226+falloff[:,:,None]);inner=p+.173*n
 v=np.vstack([face.reshape(-1,3),inner.reshape(-1,3)])
 qp=squaretopo(h,w,False,False,True);q=np.vstack([qp,qp[:,::-1]+h*w])
 b=boundary(qp)[0]
 q=np.vstack([q,bridge(b,b+h*w,True)])
 return new(m,'13 后跟 · 合缝压片.'+sockside(s),'stay',locate(v,s),q,p=v,grid=(h,w))
def trim(m,s):
 hood=Last();cutstrap(m,hood,s);seamline(m,hood,s);backstay(m,hood,s)
if __name__=='__main__':
 m=lastset();trim(m,1);examine(m,True)
 m.dump('trim',False);flatshade(m,'trim')
