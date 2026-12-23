"""Rolled welt, raised arch and a self-contained low heel. The tread and insole are real grid-filled surfaces."""
from last_g import *
def disk(v,q,ring,profile,nx=14,back=False):
 n=len(ring);ny=n//2-nx;assert nx%2==0 and ny%2==0
 # A harmonic grid matches the perimeter exactly and avoids pinching long face fans under the arch.
 grid=np.empty((ny+1,nx+1),int)
 grid[0]=ring[(np.arange(nx+1)-nx//2)%n]
 grid[:,0]=ring[(-nx//2-np.arange(ny+1))%n]
 grid[:,-1]=ring[nx//2+np.arange(ny+1)]
 grid[-1]=ring[nx//2+ny+np.arange(nx,-1,-1)]
 grid[1:-1,1:-1]=np.arange((nx-1)*(ny-1)).reshape(ny-1,nx-1)+len(v)
 xy=np.vstack([v[:,:2],np.zeros((nx-1)*(ny-1)*2).reshape(-1,2)])
 centre=grid[1:-1,1:-1].ravel()
 nb=np.stack([grid[1:-1,:-2],grid[1:-1,2:],grid[:-2,1:-1],grid[2:,1:-1]],2).reshape(-1,4)
 m0=sparse.csr_matrix((np.ones(nb.size),(np.repeat(centre,4),nb.ravel())),shape=(len(xy),)*2)
 mat=(4*sparse.eye(len(xy))-m0).tocsr()[centre][:,centre]
 coords=sparse.linalg.spsolve(mat,(m0@xy)[centre])
 patch=grid.ravel()[squaretopo(ny+1,nx+1,False,False,not back)]
 out=xyz(*coords.T,profile(coords[:,1]))
 return np.vstack([v,out]),np.vstack([q,patch])
def rolled(m,s,kind,h,paths,low,high,nx):
 grid=np.stack(paths);u,n=grid.shape[:2]
 v,q=squaremesh(grid)
 v,q=disk(v,q,np.arange(n),low,nx)
 a=len(q)
 v,q=disk(v,q,np.arange(n)+(u-1)*n,high,nx,True)
 return new(m,h+'.'+sockside(s),kind,locate(v,s),q,p=v,grid=(u,n),startBottom=(u-1)*n,startTop=a)
def outsole(m,s):
 j=width();last=loopfit(shoe_curves()[0],j)
 normal=pivot(last);sides=[]
 # Outsole bevel, flexible band, recessed thread channel, rounded stitched welt, and leather footbed.
 stops=[(1.18,0.),(1.71,.17),(2.13,.73),(2.28,1.46),(2.38,3.96),(2.32,4.38),
  (2.06,4.66),(2.18,5.03),(2.29,5.42),(2.41,7.81),(2.33,8.44),
  (1.96,8.74),(2.17,9.03),(2.93,9.41),(3.29,9.92),(3.36,10.58),(3.13,11.23),
  (2.46,12.17),(1.49,12.76),(.66,12.83),(.41,12.65),(.35,12.28),(-.53,12.28),(-1.95,12.28),(-3.56,12.28)]
 for dx,dz in stops:
  points=last+normal*dx
  sides.append(xyz(*points.T,baseplate(points[:,1])+dz))
 return rolled(m,s,'rubber','12 皮沿条与鞋底',sides,baseplate,deck,16)
def heelshape():
 ctrl=[[0,.25,20.84],[2,16.03,20.64],[4,29.48,19.25],[5,34.47,20.42],[6,37.46,24.21],
 [8,38.61,37.18],[10,38.45,53.18],[12,36.66,69.64],[14,31.25,83.8],[16,19.32,92.31],[18,5.73,94.89],
 [19,0.,95.11],[-2,-15.73,20.64],[-4,-28.63,19.23],[-5,-33.26,20.32],[-6,-35.8,24.67],
 [-8,-37.72,37.58],[-10,-38.21,53.22],[-12,-36.04,69.94],[-14,-30.28,83.81],[-16,-18.91,92.26],[-18,-5.54,94.91]]
 a=np.array(ctrl);a[:,0]%=38;a=a[a[:,0].argsort()]
 return CubicSpline(np.r_[a[:,0],38.],np.r_[a[:,1:],a[:1,1:]],bc_type='periodic')(np.arange(76)*.5)
def heel(m,s):
 p=heelshape();normal=pivot(p)
 profile=[(-3.1,0.),(-2.43,.156),(-1.79,.64),(-1.55,1.25),(-1.34,4.26),
  (-1.51,4.82),(-1.84,5.09),(-1.26,5.34),(-1.09,5.72),(-1.,6.27),(-.97,7.47),(-.81,11.29),(-.34,15.76),
  (-.15,17.75),(-.31,18.49),(-.61,19.0),(-1.81,19.)]
 paths=[]
 for dx,dz in profile:
  curve=p+dx*normal
  paths.append(xyz(*curve.T,dz+(baseplate(curve[:,1])-19.1)*R(dz,14.,18.)))
 return rolled(m,s,'lowheel','12 低跟与跟掌',paths,lambda y:y*0.,lambda y:baseplate(y)-.1,16)
def lastset(s=1):
 m=Model();emit_sock(m,s)
 upper(m,s);outsole(m,s);heel(m,s)
 return m
if __name__=='__main__':
 m=lastset()
 examine(m,True)
 m.dump('base',False);flatshade(m,'sole')
