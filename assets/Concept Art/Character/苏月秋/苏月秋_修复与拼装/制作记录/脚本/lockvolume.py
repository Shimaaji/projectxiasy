"""Use more than the width and depth of the high-poly sections to recover diagonal volume."""
from curltail import *
from scipy.interpolate import CubicSpline
from scipy.sparse import diags
from scipy.linalg import solve as dense_solve
from dropcheck import read
def crossing(v,f,H):
    f=f[(v[f,2].min(1)<H[-1]) & (v[f,2].max(1)>H[0])]
    start=v[f];end=np.roll(start,-1,axis=1)
    a,b=start.reshape(-1,3),end.reshape(-1,3)
    order=a[:,2]<b[:,2]
    a=a[order];b=b[order]
    for z in H:
        m=(a[:,2]<=z)&(b[:,2]>z);x,y=a[m],b[m]
        yield x[:,:2]+(y[:,:2]-x[:,:2])*((z-x[:,2:])/(y[:,2:]-x[:,2:]))
def features(q):
    u=(q[...,0]-183.)/62.;v=(q[...,1]+60.)/62.
    return np.stack([np.ones_like(u),u,v,u*v,u*u,v*v,u*u*v,u*v*v,u*u*u,v*v*v],axis=-1)
def proxy(v,f,H,directions):
    out=[]
    for pts in crossing(v,f,H):
        ix=(pts@directions.T).argmax(0)
        out.append(pts[ix])
    return np.asarray(out)
def correction(x,faces,H,desired,normals,stiff):
    # Fit a smooth cubic vector field to extrema in each horizontal cut. Regularize across cuts.
    edge=proxy(x,faces,H,normals)
    phi=features(edge)
    b=desired-np.einsum('ijk,jk->ij',edge,normals)
    err=np.abs(b)
    scale=np.ones(len(normals));scale[::len(normals)//4]=2.5
    A=(phi[...,None]*normals[None,:,None,:]).reshape(len(H),len(normals),-1)
    w=A*scale[:,None]
    decay=np.repeat([.16,.46,.46,.74,.90,.90,2.,2.,2.7,2.7],2)
    P=w.transpose(0,2,1)@w+np.diag(decay*stiff)[None]
    c=w.transpose(0,2,1)@(np.clip(b,-16,16)*scale)[...,None]
    # Block tridiagonal penalized least squares (variation along the length).
    smoothcoef=np.diag(np.repeat([38.,28.,28.,35.,35.,35.,45.,45.,45.,45.],2))
    Q=P.copy()
    Q[1:]+=smoothcoef;Q[:-1]+=smoothcoef
    for j in range(1,len(H)):
        l=np.linalg.solve(Q[j-1],smoothcoef).T
        Q[j]-=l@smoothcoef;c[j]+=l@c[j-1]
    for j in range(len(H)-1,-1,-1):
        c[j]=np.linalg.solve(Q[j],c[j]+(smoothcoef@c[j+1] if j+1<len(H) else 0.))
    h=x[:,2];fade=ease(518.,382.,h)*ease(2.,72.,h)
    phi=features(x[:,:2])
    val=CubicSpline(H,c.reshape(len(H),-1,2))(np.clip(h,H[0],H[-1]))
    delta=np.einsum('ij,ijk->ik',phi,val)*fade[:,None]
    return delta,np.mean(err[:,::len(normals)//4])*.46364,np.mean(err)*.46364
def applyshape(tag='volume',step=.67,reps=3,stiff=1.,save=True,xamp=1.,softer=0.,diffuse=0):
    m=Model.read('curl');dd,gh=read();v,f=gh[0]
    H=dd['H'];angle=np.arange(32)*(np.pi/16)
    normals=np.stack([np.cos(angle),np.sin(angle)],1)
    high=np.asarray([[np.max((x[s*x[:,0]>0]*[s,1.])@normals.T,axis=0) for s in [1.,-1.]] for x in crossing(v,f,H)])
    split=np.load(D/'curl_split.npz')
    for j,p in enumerate(m.parts[18:20]):
        face=p.q.ravel()[split[p.name]]
        sign=[1.,-1.][j]
        x=(p.v-[0.,-12.,848.])/.346*[sign,1.,1.]
        old=x.copy()
        for k in range(reps+1):
            shift,err1,err2=correction(x,face,H,high[:,j],normals,stiff)
            print('directional mean 4 / 32',round(err1,3),round(err2,3),'mm')
            if k<reps:
                delta=shift*step
                delta[:,0]*=xamp
                ramp=ease(30.,110.,x[:,2])
                delta*=((1.-softer)+softer*ramp)[:,None]
                x[:,:2]+=delta
        disp=(x-old)*[sign,1.,1.]
        if diffuse:
            m0=avg(p,1.)
            disp=mix(disp,smooth(disp,m0,diffuse,.48),ease(543,455,old[:,2])[:,None])
        p.v+=disp*.346
        before=p.v.copy()
        bad,hits=info(p)
        if len(bad)+len(hits):finish(p,steps=6)
        print('delta max',np.max(lens(x-old))*.46364,'cleanup',len(bad),len(hits),'smoothed',np.max(lens(p.v-before))*1.34,'after',list(map(len,info(p))))
        p.params['split']=split[p.name];field(p)
    stats(m)
    if save:
        m.save(tag);qcache(m,tag)
        frameset(m,tag+'check',angles=[0,90,180,-90,43,-35],size=(367,400),center=(0,-.012,1.021),scale=.404,shade=.38,cols=3)
    return m
if __name__=='__main__':applyshape()

def seal_selected():
    # Chosen for the gentle change of cross section, retaining the separated wisps.
    # applyshape('silk', .75, 6, 1.1, xamp=.68, softer=.48, diffuse=11)
    m=Model.read('silk');s=np.load(D/'silk_split.npz')
    for p in m.parts[18:20]:
        p.params['split']=s[p.name];field(p)
        assert not any(map(len,info(p)))
    stats(m);m.save('final_head');persist('final_head')
