from detail import *
def gauss(x,c,r):return np.exp(-((x-c)/r)**2)
def addrows(p,vertices,q,uv,chart):
    orig=len(p.v);size=len(vertices)
    p.v=np.concatenate([p.v,vertices],axis=0)
    p.q=np.vstack([p.q,q])
    p.uv=np.concatenate([p.uv,uv])
    p.ids=np.r_[p.ids,np.full(len(q),chart)]
    for k,x in p.attrs.items():p.attrs[k]=np.vstack([x,np.zeros((size,x.shape[1]),'f')])
    for k,x in p.uv2.items():p.uv2[k]=np.concatenate([x,np.zeros_like(uv)],0)
    if 'native' in p.params:
        md=p.params['native']
        for k,t in [('kept_faces',-2),('edits',3)]:md[k]=np.r_[md[k],np.full(len(q),t)]
def capgrid(p,ring,chart=801,rise=0,axis=None,width=None):
    # Put a harmonic quad grid into a single even, directed perimeter.
    n=len(ring);assert n%2==0
    w=width or n//4;h=n//2-w;qq=quads(h+1,w+1)
    per=np.arange((h+1)*(w+1)).reshape(h+1,w+1)
    walk=np.r_[per[0,:-1],per[:-1,-1],per[-1,:0:-1],per[:0:-1,0]]
    others=per[1:-1,1:-1].ravel()
    idx=np.empty(per.size,dtype=int);idx[walk]=ring[::-1]
    idx[others]=np.arange(len(others))+len(p.v)
    a=adjmat(np.zeros((per.size,3)),qq)
    vv=p.v[idx[walk]]
    if len(others):
        sol=sp.linalg.spsolve(sp.eye(len(others),format='csr')-a[others][:,others],a[others][:,walk]@vv)
    else:sol=vv[:0]
    if rise:
        if axis is None:axis=unit(np.cross(vv,np.roll(vv,-1,0)).sum(0))
        sol+=np.outer(np.sin(np.pi*(others//(w+1))/h)*np.sin(np.pi*(others%(w+1))/w)*rise,axis)
    addrows(p,sol,idx[qq],uvgrid(seq(w+1),seq(h+1)).reshape(-1,2)[qq],chart)
def side(sign):return '.L' if sign==1 else '.R'
def orient_edge(p,angle=0):
    p.params['split']=angle
def material(p,name,group,mat,line=1.,**params):
    p.name=name;p.group=group;p.mat=mat;p.params.update(dict(line=line,**params));return p
def rawpart(m,i,name,group,mat,line=1.,**params):
    p=m.get(i).copy();return material(p,name,group,mat,line,**params)
def getlow(m):
    return {int(p.name[1:]):p for p in m.parts if p.name[1:].isdigit()}
def quarterarc(t):return np.sign(t)*np.abs(t)**.55
def boxround(name,g,m,src,ctr,halfwidth,halfdepth,halfheight,r=2,b=1,n=6,normal=None,**kw):
    a,d,h=halfwidth,halfdepth,halfheight
    r=min(r,d*.97,a*.97)
    b=min(r*.93,h*.84,b)
    t=np.linspace(0,pi/2,n+1)[:,None]
    coords=[]
    for dz,db in [(-h,b),(-h+.28*b,b*.28),(-h+b,0),(h-b,0),(h-.28*b,b*.28),(h,b)]:
        xy0=[]
        for j in range(4):
            an=t[:,0]+j*pi/2
            xy0.append(xy((a-r)*np.sign(cos(j*pi/2+pi/4))+(r-db)*cos(an),(d-r)*np.sign(sin(j*pi/2+pi/4))+(r-db)*sin(an),dz))
        coords.append(np.vstack(xy0))
    pts=np.stack(coords);obj=gridpart(name,g,m,src,pts,True,**kw)
    for j,rim in enumerate(rimloops(obj.q)):
        N=len(rim);z=obj.v[rim,2].mean()
        # an annular bevel and planar fan keep the rounded corners editable
        pts=obj.v[rim].copy()
        pts[:,:2]*=.94
        idx=append_band(obj,rim,[pts],j+1)
        # Every other vertex defines one diagonal-free strip per curved corner.
        c=np.array([0.,0.,z]);k2=len(obj.v)
        a0=np.array(idx)
        q=np.column_stack([np.roll(a0,-2)[::2],np.roll(a0,-1)[::2],a0[::2],np.full(N//2,k2)])
        uv=(np.vstack([obj.v,c])[q][:,:,:2]/[2*halfwidth,2*halfdepth])+.5
        addrows(obj,c[None],q,uv,j+3)
    obj.outside()
    if normal is not None:obj.v=obj.v@np.array(normal)
    return obj.shift(ctr)
def recordraw(p):
    if 'TripoID' in p.attrs:
        p.params['sourceV']=p.v.copy()
def statsxy(p):
    return np.round(np.r_[p.v.min(0),p.v.max(0)],1)
def tomodel(model,p,sign=1):
    model.add(p)
    return model.add(p.mirror())
def qcmodel(model,tag):
    model.save(tag);qcache(model,tag)
def components(s):
    a=getsrc(s);a.surf=np.load(D/(s+'-surfs.npy'));return a

