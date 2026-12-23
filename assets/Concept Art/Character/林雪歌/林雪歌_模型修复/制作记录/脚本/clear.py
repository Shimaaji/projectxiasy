from heal import *
import trimesh
class Surface:
    def __init__(self,p,allow=None):
        self.v=p.v
        self.f=tris(p.q if allow is None else p.q[allow])
        self.tv=self.v[self.f]
        self.tree=cKDTree(self.tv.mean(1))
        self.fn=unit(np.cross(self.tv[:,1]-self.tv[:,0],self.tv[:,2]-self.tv[:,0]))
        self.vn=norm(self.v,self.f)
    def near(self,X,k=30):
        d,i=self.tree.query(X,k=k)
        m=self.tv[i.ravel()]
        pts=trimesh.triangles.closest_point(m,X.repeat(k,axis=0)).reshape(len(X),k,3)
        diff=X[:,None]-pts
        j=np.argmin((diff*diff).sum(-1),axis=1)
        ix=(np.arange(len(X)),j);nf=i[ix]
        pn=pts[ix];V=self.tv[nf]
        bary=trimesh.triangles.points_to_barycentric(V,pn)
        N=unit((self.vn[self.f[nf]]*bary[:,:,None]).sum(1))
        fn=self.fn[nf]
        N=unit(N*.74+fn*.26)
        dist=lens(X-pn)*np.sign(((X-pn)*N).sum(-1))
        return pn,N,dist,nf
def smoothfield(m,d,N=4,mix_w=.70,stay=0.):
    x=d.copy()
    for j in range(N):x=np.array(mix(x,m@x,mix_w))*(1.-stay)+d*stay
    return x
def as_group(m):
    return {p.params.get('tag',p.name):p for p in m.parts}
def detail(p,q):
    h=collisions(p,q,either=True)
    if not len(h):return
    v=p.v[p.q[h[:,0]]].mean(1)
    print(p.name,q.name,len(h),'limits',np.r_[v.min(0),v.max(0)].round(1))
if __name__=='__main__':
    m=Model.read('curl');head=m.parts[0];p=as_group(m)['Cap'];v=p.v;x,y,z=v.T
    obj=Surface(head);pn,n,d,fi=obj.near(v)
    for z0 in np.arange(200,691,55):
        w=(d<0)&(z<z0+55)&(z>=z0)
        if w.any():
            idx=np.argmin(np.where(w,d,np.inf))
            print(z0,w.sum(),np.percentile(d[w],[0,20,50,90]).round(1),v[idx].round(1),n[idx].round(2))
    detail(p,head)

def capfit(p,face,verbose=False):
    # Move the roots into the small clearance around the nape, temples and ear helix.
    # A smooth displacement field preserves the line of every neighboring lock.
    from scipy.interpolate import RBFInterpolator
    ctl=np.array([
    [0,98,235,0,9,-4],[49,82,245,3.8,9.6,-5.8],[80,35,247,7,5,-4.5],[85,73,257,5.7,5,-4],
    [108,19,269,8,7,-6],[138,5,293,9.7,14,-9],[155,4,306,8.,18.,-7.],[184,5,320,4,19,-5],
    [199,3,344,3,20.5,0],[211,-1,357,5,18,4],[232,12,352,2,9,2],[244,-7,378,1,8,9],
    [215,-67,379,11,-1,7],[228,-46,383,3,-1,9],[240,-33,388,1,2,9],[210,-60,400,16.,-1,8],
    [213,-34,396,14,0,7],[207,-99,421,19,-4,6],[205,-115,449,21,-6,2],[223,-125,483,21,-6,2],
    [199,-129,491,26.2,-7,1.5],[198,-137,501,25.8,-7,2],[188,-163,535,20.5,-10,4],
    [174,-190,570,12,-8,2],[164,-208,594,5,-3,1],
    [72,136,265,1,1,-.2],[133,142,292,0,0,0],[220,94,381,0,0,0],[258,1,425,0,0,0],
    [284,-89,449,1,0,0],[272,-134,501,3,0,0],[213,-121,608,0,0,0],[114,-180,641,0,0,0],
    [138,-76,416,8,0,0],[200,64,488,0,0,0],[162,-47,523,0,0,0],[42,68,336,0,0,0]])
    s=np.array([61.,58.,67.])
    rbf=RBFInterpolator(ctl[:,:3]/s,ctl[:,3:],kernel='gaussian',degree=-1,smoothing=.045,epsilon=1.)
    v=p.v.copy();v[:,0]=abs(v[:,0]);d=rbf(v/s)
    d[:,0]*=np.sign(p.v[:,0])*ease(0,52,v[:,0])
    fade=ease(326,255,v[:,0])*ease(217,144,v[:,1])*ease(713,616,v[:,2])
    p.v+=d*fade[:,None]
    if verbose:detail(p,face)
    finish(p)
def captest():
    m=Model.read('curl')
    p=as_group(m)['Cap'];face=m.parts[0]
    capfit(p,face,True)
    f=Surface(face);X=p.v;a,b,d,fi=f.near(X)
    print('inside',int((d<0).sum()),'min',float(d.min()))
    hits=collisions(p,face,True);ix=np.unique(hits[:,0])
    print('hits',len(hits),'self',list(map(len,info(p))))
    if len(ix):
        for i in ix[::1+len(ix)//12]:
            v=p.q[i]
            print(i,X[v].mean(0).round(1),d[v].round(2),b[v].mean(0).round(2))
    testmodel(m,'capcut',(380,360),.69,(.09,-.03,.376),angles=[(80,0),(180,0),(38,4),(-105,-20)],red=True,pick=lambda p:p.mat in ('Crown','Face','Sclera','Iris'))
