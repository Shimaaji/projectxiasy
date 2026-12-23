from base import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree
from dataclasses import dataclass, field
import pickle, functools
pi=np.pi
sin=np.sin;cos=np.cos
def seq(n):return np.linspace(0,1,n)
def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def mix(a,b,w):return a+(b-a)*w
def lens(x):return np.linalg.norm(x,axis=-1)
def lengths(x):
    d=np.r_[0,lens(np.diff(x,axis=0)).cumsum()]
    return d/d[-1]
def resample(ctrl,n,dim=3,smooth=True):
    p=np.asarray(ctrl,float)
    t=lengths(p[:,:dim])
    fn=CubicSpline(t,p,axis=0,bc_type='natural') if smooth else PchipInterpolator(t,p)
    return fn(np.linspace(0,1,n))
def xy(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
def flip(q):return q[:,::-1].copy()
def spow(x,p):return np.sign(x)*np.abs(x)**p
@dataclass
class Part:
    name:str
    group:str
    mat:str
    source:str
    v:np.ndarray
    q:np.ndarray
    uv:np.ndarray
    ids:np.ndarray
    uv2:dict=field(default_factory=dict)
    attrs:dict=field(default_factory=dict)
    params:dict=field(default_factory=dict)
    def reverse(self):
        self.q=flip(self.q);self.uv=flip(self.uv);self.uv2={k:flip(v) for k,v in self.uv2.items()}
    def axis(self,vector):
        v=self.v[self.q]
        if np.cross(v[:,1]-v[:,0],v[:,3]-v[:,0]).sum(0)@np.array(vector)<0:self.reverse()
    def outside(self):
        v=self.v[self.q]-self.v.mean(0)
        if np.sum(np.cross(v[:,2]-v[:,0],v[:,3]-v[:,1])*v.mean(1))<0:self.reverse()
    def val(self,key,values):
        self.attrs[key]=np.asarray(values,dtype='f').reshape(len(self.v),-1)
    def copy(self):
        import copy
        return copy.deepcopy(self)
    def mirror(self,name=None,ax=0):
        o=self.copy()
        o.name=name or self.name.replace('.L','.R')
        o.v[:,ax]*=-1
        o.reverse()
        return o
    def shift(self,t):
        self.v+=t;return self
    def report(self):
        edge=np.sort(np.column_stack((self.q.ravel(),np.roll(self.q,1,axis=1).ravel())),axis=1)
        ee,count=np.unique(edge,axis=0,return_counts=True)
        return len(self.v),len(self.q),sum(count==1),sum(count>2)
class Model:
    def __init__(self,*a):
        self.parts=[]
        for g in a:self.parts.extend(g.parts)
    def add(self,*parts):
        for p in parts:
            assert isinstance(p,Part) and p.q.shape[1]==4 and self.get(p.name) is None,p.name
            assert np.isfinite(p.v).all() and p.q.max()==len(p.v)-1
            self.parts.append(p)
        return parts[0]
    def get(self,k):return next((p for p in self.parts if p.name==k),None)
    def group(self,prefix):return [p for p in self.parts if p.group.startswith(prefix)]
    def renderdata(self,picks=None):
        return {i:(p.v*.001,p.q,p.uv) for i,p in enumerate(self.parts) if picks is None or picks(p)}
    def save(self,stem):
        with (D/(stem+'.pkl')).open('wb') as f:pickle.dump(self,f)
        print(stem,len(self.parts),'components;',np.sum([p.report() for p in self.parts],0))
    @classmethod
    def read(cls,stem):
        return pickle.loads((D/(stem+'.pkl')).read_bytes())
def ring_points(n,start=0):
    return 2*pi*np.arange(n)/n+start
def quads(nr,nc,wrap=False,cyclic=False):
    ii=np.arange(nc if wrap else nc-1)[None,:]
    jj=np.arange(nr if cyclic else nr-1)[:,None]
    def V(x,y):return ((jj+y)%nr)*nc+(ii+x)%nc
    return np.stack([V(0,0),V(1,0),V(1,1),V(0,1)],-1).reshape(-1,4)
def uvgrid(u,v):
    return np.stack(np.meshgrid(u,v),axis=-1)
def gridpart(name,group,mat,src,P,wrap=False,cyclic=False,cap=False,us=None,vs=None,**kw):
    P=np.asarray(P,dtype=float)
    nr,nc,_=P.shape
    q=quads(nr,nc,wrap,cyclic)
    v=P.reshape(-1,3).copy()
    uw=nc+int(wrap); vh=nr+int(cyclic)
    if us is None:us=seq(uw)
    if vs is None:vs=seq(vh)
    if np.ndim(us)==2: uv=np.stack(np.broadcast_arrays(us,vs),-1)
    else:uv=uvgrid(us,vs)
    uv=uv.reshape(-1,2)[quads(vh,uw)]
    assert len(q)==len(uv)
    ids=np.zeros(len(q),np.int32)
    if cap:
        assert wrap and nc%2==0 and not cyclic
        for end in [0,1]:
            if isinstance(cap,tuple) and not cap[end]:continue
            idx=np.arange(nc)+(nr-1)*end*nc
            t=ring_points(nc)
            uc=np.stack([.5+.49*cos(t),.5+.49*sin(t)],-1)
            if nc==4:
                qu=idx[None,:]; ua=uc[None,:,:]
            else:
                # Even perimeter. The extra pole lies inside the small final section.
                jj=np.arange(0,nc,2)[:,None]+np.arange(3)[None,:]
                jj=jj%nc
                qu=np.column_stack([idx[jj],np.full((len(jj),),len(v),int)])
                v=np.vstack([v,v[idx].mean(0)])
                ua=np.concatenate([uc[jj],np.full((len(jj),1,2),.5)],1)
            if end==0:qu=flip(qu);ua=flip(ua)
            q=np.vstack([q,qu]);uv=np.concatenate([uv,ua]);ids=np.r_[ids,np.full(len(qu),end+1,dtype='i')]
    obj=Part(name,group,mat,src,v,q,uv,ids,params={'shape':[nr,nc],'wrap':wrap,'cyclic':cyclic,**kw})
    if (cap is True or cyclic) and wrap:obj.outside()
    return obj
def rollvec(v,axis,t):
    return v*np.cos(t)+np.cross(axis,v)*np.sin(t)+axis*np.sum(axis*v,-1,keepdims=True)*(1-np.cos(t))
def frames(C,W,degree=0,closed=False):
    # Parallel-transport a width vector along the path.
    n=len(C)
    if closed:A=unit(np.roll(C,-1,axis=0)-np.roll(C,1,axis=0))
    else:A=unit(np.gradient(C,axis=0))
    if np.ndim(W)==1:
        U=np.empty_like(C)
        U[0]=unit(W-A[0]*(A[0]@W))
        for i in range(1,n):
            axis=np.cross(A[i-1],A[i]);ang=np.arctan2(lens(axis),A[i-1]@A[i])
            U[i]=rollvec(U[i-1],unit(axis),ang)
        if closed:
            corr=np.arctan2(np.cross(U[-1],U[0])@A[0],U[0]@U[-1])
            U=rollvec(U,A,(seq(n)*corr)[:,None])
    else:
        U=unit(W-A*(A*W).sum(-1)[:,None])
    U=rollvec(U,A,np.radians(np.broadcast_to(degree,n))[:,None]);V=np.cross(A,U)
    return A,U,V
def tube(name,group,mat,src,ctrl,width=(1,0,0),n=18,m=10,profile=1.,smooth=True,cap=True,closed=False,**kw):
    pts=np.array(ctrl,dtype=float)
    if closed:
        p=np.vstack([pts,pts[0]])
        r=CubicSpline(lengths(p[:,:3]),p,axis=0,bc_type='periodic')(np.arange(n)/n) if n else pts
    else:r=resample(pts,n,smooth=smooth) if n else pts
    C=r[:,:3];n=len(C);w=r[:,3];d=r[:,4] if r.shape[1]>4 else w
    rot=r[:,5] if r.shape[1]>5 else 0
    A,U,V=frames(C,np.array(width,float),rot,closed)
    t=ring_points(m,-pi/2)
    X=C[:,None,:]+(w[:,None]*U)[:,None,:]*spow(cos(t),profile)[None,:,None]+(d[:,None]*V)[:,None,:]*spow(sin(t),profile)[None,:,None]
    f=gridpart(name,group,mat,src,X,True,closed,cap and not closed,vs=seq(n+1) if closed else lengths(C),**kw)
    return f
def ellipsoid(name,group,mat,src,ctr,r,m=20,n=13,axes=None,profile=1.,**kw):
    t=ring_points(m)[None,:]
    a=np.linspace(-pi*.48,pi*.48,n)[:,None]
    P=xy(spow(sin(t),profile)*spow(cos(a),profile),-spow(cos(t),profile)*spow(cos(a),profile),spow(sin(a),profile))*r
    if axes is not None:P=P@np.array(axes)
    return gridpart(name,group,mat,src,P+ctr,True,False,True,**kw)
def layer(p,amount,edge=1.,side=None):
    # Close a thin garment patch with a separate inner UV island and an edge strip.
    n=len(p.v); q=p.q
    normal=norm(p.v,tris(q))
    if side is not None:normal=side
    P=np.vstack([p.v,p.v-normal*np.asarray(amount).reshape(-1,1)])
    e=np.column_stack((q.ravel(),np.roll(q,-1,axis=1).ravel()))
    _,ie,cc=np.unique(np.sort(e,1),axis=0,return_counts=True,return_index=True)
    boundary=e[ie[cc==1]]
    follow={a:b for a,b in boundary}
    m=1; borders=[];buv=[];bids=[]
    while follow:
        a=next(iter(follow));cycle=[a]
        while True:
            a=follow.pop(a)
            if a==cycle[0]:break
            cycle.append(a)
        ep=np.array(cycle+[a])
        ba=ep[:-1];bb=ep[1:]
        borders.append(np.stack([bb,ba,ba+n,bb+n],-1))
        lensu=lengths(p.v[ep])
        tex=uvgrid(lensu,[0.,1.])
        buv.append(tex.reshape(-1,2)[quads(2,len(ep))[:,[1,0,3,2]]])
        bids.extend([m+1]*len(ba));m+=1
    p.q=np.vstack([q,flip(q+n)]+borders)
    p.uv=np.concatenate([p.uv,flip(p.uv)]+buv)
    p.ids=np.r_[p.ids,p.ids+1,np.array(bids,int)]
    p.v=P;p.outside()
    p.params['shell']=True
    return p
def select(model,keys):
    return {i for i,p in enumerate(model.parts) if p.name in keys or p.group in keys}
def testmodel(model,stem,size=(720,720),scale=1.12,center=(0,0,.5),modes=['clay'],angles=[(0,0),(90,0),(180,0),(-40,5)],color=None,red=False,cols=2,aa=2,texture=None,pick=None):
    from render import Preview
    data=model.renderdata(pick)
    r=Preview(data,texture)
    for mode in modes:
        ims=[r.draw(a,b,size,scale,center,mode={i:color(model.parts[i]) for i in data} if mode=='color' else mode,red=red,aa=aa,shade=.6 if mode=='color' else 1.) for a,b in angles]
        grid(ims,cols,gap=2).save(C/(stem+'_'+mode+'.jpg'),quality=96,subsampling=0)
    r.close()

def qcache(model,tag):
    arr={'names':np.array([p.name for p in model.parts])}
    for p in model.parts:arr[p.name+'v']=p.v;arr[p.name+'q']=p.q
    np.savez(D/(tag+'_qc.npz'),**arr)
if __name__=='__main__':
    # Force canonical module identity when run directly.
    import meshlib
    for tag in sys.argv[1:]:meshlib.qcache(meshlib.Model.read(tag),tag)
