from parts import *
from wisps import wire
def perim(a,b,r,n=4,nu=5,nv=5):
    # Rounded rectangle in the plane; arcs have an even pitch on every layer.
    r=min(r,a*.998,b*.998)
    assert min(n,nu,nv)>0 and r>0
    vv=[]
    for j in range(4):
        tt=pi*.5*(j+seq(n+1))
        u=(a-r)*np.sign(np.cos(tt[n//2]))
        v=(b-r)*np.sign(np.sin(tt[n//2]))
        corner=np.c_[u+r*np.cos(tt),v+r*np.sin(tt)]
        vv.append(corner)
        s=corner[-1]
        if j%2==0:vv.append(np.c_[np.linspace(s[0],-s[0],nu+1)[1:-1],np.full(nu-1,s[1])])
        else:vv.append(np.c_[np.full(nv-1,s[0]),np.linspace(s[1],-s[1],nv+1)[1:-1]])
    return np.concatenate(vv)
XY=np.eye(3)
XZ=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
YZ=np.array([[0.,1.,0.],[0.,0.,1.],[1.,0.,0.]])
def matrix(axis,angle):
    a=np.deg2rad(angle);v=np.eye(3)
    return rollvec(v,np.eye(3)[axis],a)
def closed_grid(name,g,m,src,P,profile=True,grid=None,**kw):
    p=gridpart(name,g,m,src,P,True,us=lengths(P[len(P)//2,np.r_[np.arange(P.shape[1]),0]]),vs=lengths(P[:,0]),**kw)
    for j,loop in enumerate(rimloops(p.q)):
        width=None
        if grid is not None:
            origin,span=grid;nc=P.shape[1]
            per=np.array(loop[::-1])
            per=np.roll(per,-np.where((per%nc)==origin)[0][0])
            width=span if (per[1]-per[0])%nc==1 else nc//2-span
            loop=per[::-1].tolist()
        capgrid(p,loop,801+j,width=width)
    p.outside()
    if profile:p.val('Local',p.v)
    return p
def slab(name,g,m,src,ctr,half,r=3.,bevel=1.2,n=4,nu=5,nv=5,axes=XY,**kw):
    a,d,h=half;r=min(a*.977,d*.977,r)
    b=min(bevel,.93*r,h*.93)
    assert b>0
    rows=[]
    for dz,bc in [(-h,b),(-h+.295*b,b*.295),(-h+b,0),(h-b,0),(h-.295*b,.295*b),(h,b)]:
        vv=perim(a-bc,d-bc,r-bc,n,nu,nv)
        rows.append(np.c_[vv,np.full(len(vv),dz)])
    p=closed_grid(name,g,m,src,np.stack(rows),grid=(n//2,n+nu),half=half,**kw)
    # Bevel strip and each tabletop are independent UV islands.
    for i in [801,802]:
        idx=p.ids==i
        p.uv[idx]=p.v[p.q[idx]][:,:,[0,1]]/[2*a,2*d]+.5
    p.v=p.v@axes+ctr
    return p
def link(name,g,m,src,ctr,r,zr,wire_r,axes=XZ,n=20,k=6,**kw):
    t=ring_points(n)
    path=xy(r*cos(t),zr*sin(t),0)@axes+ctr
    return tube(name,g,m,src,np.c_[path,np.full(len(t),wire_r)],width=np.array(axes[2]),n=0,m=k,closed=True,**kw)
def rail(name,g,m,src,path,r,d=0.,normal=(0.,-1.,0.),n=8,closed=False,**kw):
    w=np.broadcast_to(normal,(len(path),3))
    return tube(name,g,m,src,np.column_stack([path,np.full(len(path),r),np.full(len(path),d or r)]),width=w,n=0,m=n,closed=closed,**kw)
def surface_sample(p,x,z):
    o=wire(p)
    x,z=np.broadcast_arrays(x,z)
    b=xy(x,-650,z).reshape(-1,3)
    s,j,f=o.intersects_location(b,np.tile([0.,1.,0.],(len(b),1)),multiple_hits=False)
    dep=np.full(len(b),np.nan)
    dep[j]=s[:,1]
    return dep.reshape(x.shape)
def groupqc(m):
    for p in m.parts:
        a,b=info(p)
        if len(a)+len(b):check(p,True)
def rawcopy(m,key,name,g,mat,line=.6):
    p=m.get(key).copy();p.name=name;p.mat=mat;p.group=g;p.params['line']=line
    p.source=key+' · 原分件局部补面'
    return p
if __name__=='__main__':
    for half in [(300,230,43),(15,20,2),(9,98,.35),(10.,13.,11.)]:
        p=slab('Test','T','A','t',[0,0,0],half,14,5,nu=9)
        check(p,True);print(p.report())

