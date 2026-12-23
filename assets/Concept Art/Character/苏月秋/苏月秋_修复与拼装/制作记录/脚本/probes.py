from meshlib import *
from trimesh import Trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
def hit(p,xx,zz,local=True,direction=1):
    x,z=np.broadcast_arrays(xx,zz)
    a=RayMeshIntersector(Trimesh(p.attrs['HeadCoord'] if local else p.v,p.q.ravel()[p.params['split']],process=False))
    R=xy(x,-999.9*direction,z).reshape(-1,3)
    hits,ids,k=a.intersects_location(R,np.broadcast_to([0,direction,0],R.shape),multiple_hits=False)
    result=np.ones(len(R))*np.nan
    result[ids]=hits[:,1]
    return result.reshape(x.shape)
def report(m,xs,zs,l):
    maps=np.array([hit(m.parts[i],np.array(xs)[None,:],np.array(zs)[:,None]) for i in l])
    print('x',' '.join(str(x) for x in xs))
    for i,v in enumerate(zs):
        print(v,' '.join('/'.join('-' if np.isnan(x) else str(round(-x)) for x in g) for g in maps[:,i].T))
if __name__=='__main__':
    m=Model.read('fast4')
    report(m,[0,15,25,31,36,40],range(465,487,2),[0,13,14,15])
    report(m,[59,75,95,120,140,150],range(564,629,4),[0,1,2,3])
