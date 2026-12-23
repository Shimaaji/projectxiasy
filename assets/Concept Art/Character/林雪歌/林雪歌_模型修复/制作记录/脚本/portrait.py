from heal import *
import face,previewhead
from face import F,E
from scipy.ndimage import gaussian_filter1d
def change_band(p,r,delta,rings=4,spread=.82):
    # Harmonic extension, anchored at the unmodified outer loops.
    M=adjmat(p.v,p.q)
    src=np.zeros_like(p.v);src[r]=delta
    mass=np.zeros(len(p.v));mass[r]=1.
    fixed=mass>0
    for i in range(rings):
        q=M@src;w=M@mass;nxt=(~fixed)&(w>1.e-10)
        src[nxt]=q[nxt]/w[nxt,None]*spread
        mass[nxt]=1.;fixed|=nxt
    return src
def eye_y(x,z):
    q=np.abs(x)-128.
    return -227.4+.307*q+.00235*q*q-.076*(z-377)
def eye_theta(a):
    # A shallow almond, with a rounder lower lid and a lifted outer corner.
    t=cos(a);b=sin(a)
    return 128+65.8*t,378.4+3.2*t+np.where(b>0,41.7-2.5*t,45.5+.86*t)*spow(b,1.07)
def eye_uv(x,z):
    s=(np.abs(x)-128)/65.8
    return np.stack([s,(z-378.4-3.2*s)/np.where(z>=378.4+3.2*s,41.7-2.5*s,45.5+.86*s)],-1)
def cornea(x,z):
    u=eye_uv(x,z);r2=(u*u).sum(-1)
    return eye_y(x,z)+2.15-12.2*np.maximum(-.24,1-r2)
def skin(src):
    p=native_clean(src,cases('j')['Face'],'01 | 头型与双耳',F,'Face',line=1.)
    p.v[:,0]+=85.49
    rings=rimloops(p.q)
    delta=np.zeros_like(p.v)
    for ring in rings:
        x,y,z=p.v[ring].T
        if z.mean()>320:
            sign=np.sign(x.mean())
            a=np.unwrap(np.arctan2((z-375.-(abs(x)-134.)*.05)/43.,(abs(x)-134)/62.7))
            # Respace the Tripo rim without changing its original cyclic order.
            t=(np.arange(len(ring))/len(ring))*np.sign(np.mean(np.diff(a)))*pi*2
            a=t+.34*np.mean(a-t)+.66*gaussian_filter1d(a-t,.68,mode='wrap')
            xx,zz=eye_theta(a)
            target=xy(sign*xx,eye_y(xx,zz),zz)
            delta+=change_band(p,ring,target-p.v[ring],5,.52)
        elif y.mean()<-175:
            xx=x*.801
            zz=219.1+2.23*(1-(x/26.1)**2)
            dz=z-((225.04-.15*abs(x)-.0058*x*x))
            # Upper and lower lip corners remain separate even in the closed expression.
            v=p.v[ring]
            i=np.argmin(v[:,0]);j=np.argmax(v[:,0])
            order=(np.arange(len(ring))-i)%len(ring);end=(j-i)%len(ring)
            upper=order<end
            if z[upper].mean()<z[~upper].mean():upper=~upper
            amp=.83+.45*(1.-(x/26.1)**2)
            zz+=np.where(upper,.6,-.46)*amp
            zz[[i,j]]=219.
            target=xy(xx,-263.4+.006*x*x,zz)
            delta+=change_band(p,ring,target-p.v[ring],4,.59)
    p.v+=delta
    # Blend the inner canthus into the bridge, reducing the dark crevice.
    x,y,z=p.v.T
    influence=ease(-140,-215,y)*ease(152,74,abs(x))*ease(71,27,abs(z-374.))
    y[:]-=np.maximum(0.,y-eye_y(x,z)+1.55)*influence
    # Relax only in a small zone around the nasal tip and eye socket transitions.
    x,y,z=p.v.T
    w=np.exp(-(x/21)**2-((z-293)/28)**2)*ease(-166,-222,y)
    relax(p,w,3,.34,1,.06)
    finish(p,steps=6)
    for ri,r in enumerate(rings):
        if p.v[r,2].mean()>320:
            center=np.array([128*np.sign(np.mean(p.v[r,0])),0,378.4])
            V=p.v[r]
            t=V+[0.,1.1,0.]
            u=(V-center)*[.978,1.,.978]+center+[0.,4.7,0.]
            w=(V-center)*[.946,1.,.946]+center+[0.,10.9,0.]
            append_band(p,r,[t,u,w],872+ri)
    finish(p,steps=3)
    p.val('头部坐标',p.v)
    # Keep the primary chart and use a symmetric front space for the directional shadow.
    p.uv2['Face_SDF']=np.clip((p.v[p.q][...,[0,2]]-[-330.,100.])/[660.,718.],.002,.998)
    p.params['eyelids']=[r for r in rings if p.v[r,2].mean()>320]
    p.params['mouth']=next(r for r in rings if p.v[r,1].mean()<-205 and p.v[r,2].mean()<280)
    return p
def viewer(p):
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    I=RayMeshIntersector(trimesh.Trimesh(p.v,tris(p.q),process=False))
    def ray(x,z):
        x,z=np.broadcast_arrays(x,z)
        pos=xy(x.ravel(),-665.,z.ravel())
        pts,idx,ix=I.intersects_location(pos,np.tile([0.,1.,0.],(len(pos),1)),multiple_hits=False)
        out=np.full(len(pos),np.nan);out[idx]=pts[:,1]
        return out.reshape(x.shape)
    return ray
def eye(m,p):
    # A paired dome meets each original eye opening. The hidden return lies under the skin.
    ray=viewer(p)
    for side,ext in [(1,'.L'),(-1,'.R')]:
        t=ring_points(64)[None,:]
        rs=np.r_[.073,np.linspace(.16,.96,10),1.,1.019,1.047,1.082][:,None]
        xp,zp=eye_theta(t)
        x=side*(128.+rs*(xp-128.))
        z=378.4+rs*(zp-378.4)
        y=cornea(x,z)+23.*ease(.983,1.091,rs)
        o=gridpart('02 | 眼白'+ext,E,'Sclera','j66/67 • 眼窝回折面',xy(x,y,z),True,cap=(True,False),line=0.)
        o.axis((0,-1,0))
        v=o.v[o.q];o.uv=.5+eye_uv(v[...,0],v[...,2])*.379;o.ids[:]=0
        o.uv2['draw']=o.uv.copy()
        m.add(o)
        # Ovoid irises on a distinct surface, in a shared expression space.
        t=ring_points(56)[None,:]
        rs=np.r_[.035,.13,.26,.39,.52,.65,.75,.83,.91,.954,.981,1.][:,None]
        X=119.6+37.7*rs*cos(t)
        Z=376.8+46.5*rs*sin(t)
        Y=cornea(X,Z)-1.15-1.26*(1.-rs**2)
        o=gridpart('02 | 虹膜'+ext,E,'Iris','j27,28,45,46',xy(X*side,Y,Z),True,cap=(True,False),line=0.)
        o.axis((0,-1,0));v=o.v[o.q];o.uv=(v[...,[0,2]]-[119.6*side,376.8])/[76.2,94.2]+.5;o.ids[:]=0
        o.uv2['draw']=np.stack([(side*v[...,0]-62.2)/131.6,(v[...,2]-331.)/92.],-1)
        m.add(o)
        def make(name,ctrl,mat='Ink',n=28,k=.52,bias=1.75,contact=True):
            arr=resample(np.array(ctrl,float),n,dim=2,smooth=False)
            x,z,r=arr.T
            depth=ray(side*x,z);y=eye_y(x,z)-bias
            if contact:
                d=np.minimum(np.nan_to_num(depth,nan=55.),y)
                d=gaussian_filter1d(d,1.,mode='nearest')
                d=np.minimum(d,np.nan_to_num(depth,nan=55.))
                # Prevent the outer wing from turning around the temple.
                d=np.minimum(d,-187.7+.15*(x-198.))
                y=d-bias
            else:y=gaussian_filter1d(np.where(np.isfinite(depth),depth,y),.8)-bias-r*.28
            pts=xy(x*side,y,z)
            o=tube('02 | '+name+ext,E,mat,'j6,7,29,30,34,35 · 眼线',np.c_[pts,r*k,r],(0.,-1.,0.),n=None,m=10,profile=.94,line=0.)
            m.add(o)
        make('上睫线',[[57,378,.33],[63,390,2.2],[73,400,4.45],[89,412.6,6.3],[107,419,7.5],[130,421.4,7.82],[155,417.5,8.7],[173,409.1,8.98],[189,397.8,9.7],[197,390.5,7.7],[209,387.5,4.2],[218,389,.32]],n=44)
        make('外眼角',[[158,338.8,.18],[175,349.7,1.79],[186,361.9,3.15],[192.6,378.,5.14],[195.4,386.,5.98],[196.7,390.,3.2],[197,392.,.87]],n=29)
        make('外睫',[[167.,411.,.3],[181.,404.,2.7],[194,404,1.46],[202,406,.15]],n=16,bias=2.3)
        make('双眼皮',[[58.,398.,.12],[77.,419.,1.3],[98.,430.,1.68],[120.,434.,1.9],[144.,433.,1.2],[163.,427.,.16]],'Lid',25,bias=1.63,contact=False)
        make('平眉',[[45,489,.28],[58,495,3.05],[82,501,5.21],[104,501.7,5.08],[128,497.,4.42],[155,488.,2.92],[184,476,.25]],'Brow',32,bias=2.7,contact=False)
        make('下眼线',[[99,336.4,.17],[117,333.,.72],[134,333.7,.79],[146,335.6,.77],[160,339.,.64],[168,342.,.13]],'Lid',23,bias=1.55)
        for i in range(3):
            x=145.+i*7.
            t=-np.arccos((x-128.)/65.8);xp,z=eye_theta(t)
            make('下睫 %d'%(i+1),[[x-1,z+.3,.35],[x,z-.4,.91],[x+2.25,z-1.85,.76],[x+3.9,z-2.72,.12]],'Lid',9,bias=1.84)
def mouth(m,p):
    r=p.params['mouth']
    # A closed little backing strip at the mouth, with a shallow central line.
    x=np.linspace(-25.7,25.7,34)[None,:];t=seq(7)[:,None]*2.-1.
    z=219.+2.45*(1-(x/21.)**2)+4.5*t
    y=-261.+.0081*x*x+2.*t*t
    P=xy(x,y,z)
    o=gridpart('01 | 唇内侧',F,'Mouth','j46/60',P,line=0.);o.axis((0,-1,0));m.add(o)
    # The fine line has a softened transition into the skin at each corner.
    x=np.linspace(-20.2,20.2,28);r=.26+1.04*(1.-(x/20.2)**4)
    o=tube('01 | 唇线',F,'Lips','j15/16',np.c_[x,-264.12+.009*x**2,219.2+2.26*(1-(x/21.)**2),r*.56,r],(0.,-1.,0.),n=None,m=10,line=0.)
    m.add(o)
def build(src=None):
    if src is None:src=Source('j')
    m=Model();p=skin(src);m.add(p);eye(m,p);mouth(m,p)
    return m
def color(p):
    if p.mat=='Mouth':return (144,77,58)
    return previewhead.color(p)
def render(m):
    testmodel(m,'orb',(529,455),.54,(0,-.12,.366),angles=[(0,0),(46,0),(-75,-10),(15,30)],modes=['color'],color=color,red=True)
if __name__=='__main__':
    m=build();m.save('portrait');qcache(m,'portrait')
    render(m)
