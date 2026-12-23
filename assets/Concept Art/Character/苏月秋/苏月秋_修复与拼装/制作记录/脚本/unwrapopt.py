from charts import *
from scipy.optimize import minimize
def tid(u):
    # Coordinates are bit-identical on both sides of a non-seam.
    v,i=np.unique(u.reshape(-1,2),axis=0,return_inverse=True)
    return v,i.reshape(-1,4)
def conflicts(t,q,margin=.0):
    u=t[q]
    poly=sh.polygons(u)
    i,j=sh.STRtree(poly).query(poly)
    i,j=i[i<j],j[i<j]
    a=q[i];b=q[j]
    same=(a[:,:,None]==b[:,None,:]).sum((1,2))
    i=i[same<2];j=j[same<2]
    if not len(i):return np.empty((0,3),int),np.empty((0,2),int)
    a,b=q[i],q[j]
    def test(a,b):
        x=t[a];y=t[b]
        l=np.roll(x,-1,axis=1)-x
        s=orient(unit(l)[:,:,None,:],y[:,None,:,:]-x[:,:,None,:])
        same=(a[:,:,None]==b[:,None,:])|(np.roll(a,-1,axis=1)[:,:,None]==b[:,None,:])
        s[same]=-1.e5
        return s.max(2)
    c=np.c_[test(a,b),test(b,a)]
    select=np.where(c.min(1)>-margin+1.e-11)[0]
    e=np.argmin(c[select],axis=1)
    a=a[select];b=b[select]
    side=e[:,None]<4;Q=np.where(side,a,b);P=np.where(side,b,a)
    z=np.arange(len(Q))
    x=Q[z,e%4];y=Q[z,(e+1)%4]
    trip=np.c_[np.repeat(y,4),np.repeat(x,4),P.ravel()]
    trip=trip[(trip[:,0]!=trip[:,2])&(trip[:,1]!=trip[:,2])]
    return trip,np.c_[i[select],j[select]]
def optimize(x,o,modest=False,diagnose=False):
    t,q=tid(o); V=t.copy()
    tri=np.concatenate([q[:,[i,(i+1)%4,(i+2)%4]] for i in range(4)])
    areas=np.concatenate([lens(np.cross(x[:,(i+1)%4]-x[:,i],x[:,(i+2)%4]-x[:,i])) for i in range(4)])
    # Use all four corners so either diagonal is safe in Blender.
    eps=areas*.055
    e=np.unique(np.sort(np.c_[q.ravel(),np.roll(q,-1,axis=1).ravel()],1),axis=0)
    m=np.mean(lens(V[e[:,0]]-V[e[:,1]]))
    for it in range(12):
        bad=det(t[tri])<eps*.27
        plus,pair=conflicts(t,q)
        if diagnose:print(' ',it,bad.sum(),len(pair))
        if not bad.any() and not len(plus):break
        if bad.sum()>max(len(tri)*.10,60) or len(pair)>200:return o
        active=np.zeros(len(t),bool)
        active[tri[bad]]=True
        if len(plus):active[plus]=True
        for _ in range(2):
            active[e[active[e].any(1)]]=True
        which=active[tri].any(1)
        trip=np.vstack([tri[which],plus]);i,j,k=trip.T
        l=lens(t[i]-t[j])
        goal=np.r_[eps[which],np.minimum(l[which.sum():]*.095,.08*m)*l[which.sum():]]
        # Soft barriers near cuts, with a Laplacian penalty on displacement.
        weight=(32+it*88)/np.maximum(np.sqrt(np.abs(det(t[trip])))*.35+l,m*.008)**2
        adj=e[active[e].any(1)]
        ai,aj=adj.T
        start=t.copy()
        def f(a):
            t[active,:]=a.reshape(-1,2)
            r=t-V
            dr=t-start
            diff=r[ai]-r[aj]
            val=.002*(r*r).sum()+.006*(dr*dr).sum()+.042*(diff*diff).sum()
            gr=.004*r+.012*dr
            np.add.at(gr,ai,.084*diff);np.add.at(gr,aj,-.084*diff)
            b=t[j]-t[i];c=t[k]-t[i]
            deficit=np.minimum(0.,orient(b,c)-goal)
            d=deficit*weight
            val+=np.sum(d*deficit)
            dj=c[:,::-1]*[2.,-2.]*d[:,None]
            dk=b[:,::-1]*[-2.,2.]*d[:,None]
            np.add.at(gr,j,dj);np.add.at(gr,k,dk);np.add.at(gr,i,-dj-dk)
            return val,gr[active].ravel()
        res=minimize(f,t[active].ravel(),jac=True,method='L-BFGS-B',options=dict(ftol=5.e-13,maxiter=170,gtol=1e-8))
        t[active]=res.x.reshape(-1,2)
    return t[q]

