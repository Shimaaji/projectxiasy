from tipcut import *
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
def candidates(m):
    extra=[h for h in options() if h[0]==0 and h[1]=='Visage']
    extra+=[h for h in get('tipcut') if h[1]=='Path2_0.0']
    for i,(p,us) in enumerate(uvsources(m)):
        if not p.params.get('native'):continue
        for idx in islands(p):
            if (i==0 and p.ids[idx[0]]==2) or (i in [47,85] and p.ids[idx[0]]==1):
                for a,me,jj,srcs in extra:
                    if a==i:yield i,p,jj,srcs
            else:yield i,p,idx,[u[idx] for u in us]
def solve():
    m=projects(); keep=[]
    for i,p,idx,srcs in candidates(m):
        x=p.v[p.q[idx]];a=quadarea(x).sum()
        valid=[]
        for u in srcs:
            z=canon(u,a)
            if (qa(z).min(1)<1e-8).sum()>=max(15,.012*len(x)):continue
            e=score(x,z)
            if e>1.1:continue
            nb=len(conflicts(*tid(z))[1]);bc=sum(qa(z).min(1)<1.e-8)
            valid.append((e+.015*np.sqrt(nb)+.02*bc,z,nb,bc,e))
        for _,z,nb,bc,e in sorted(valid,key=lambda t:t[0]):
            h=optimize(x,z) if nb+bc else z
            left=len(conflicts(*tid(h))[1]);bad=sum(qa(h).min(1)<1e-10)
            if not (left+bad):break
        if not valid:print('invalid',p.name,i,len(idx));continue
        if nb+bc or left+bad or len(x)>1500:print(i,p.mat,int(p.ids[idx[0]]),len(idx),round(e,3),nb,bc,'->',left,bad,round(score(x,h),3))
        keep.append((i,idx,h))
    (D/'solution.pkl').write_bytes(pickle.dumps(keep))
if __name__=='__main__':solve()