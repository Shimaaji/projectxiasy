from layout import *
import numba
from functools import lru_cache
@numba.njit(cache=True)
def rasterize(f,size):
    # Map each painted texel to one Blender loop triangle plus barycentric weights.
    index=np.zeros((size,size),np.int32)
    weight=np.zeros((size,size,2),np.float32)
    for k in range(len(f)):
        a=f[k,0];b=f[k,1];c=f[k,2]
        x0,x1=max(0,math.ceil(min(a[0],b[0],c[0]))),min(size,1+math.floor(max(a[0],b[0],c[0])))
        y0,y1=max(0,math.ceil(min(a[1],b[1],c[1]))),min(size,1+math.floor(max(a[1],b[1],c[1])))
        ux,uy=b[0]-a[0],b[1]-a[1]
        vx,vy=c[0]-a[0],c[1]-a[1]
        d=ux*vy-uy*vx
        if abs(d)<1.e-16:continue
        for y in range(y0,y1):
            iy=y-a[1]
            for x in range(x0,x1):
                ix=x-a[0]
                s=(ix*vy-iy*vx)/d;t=(iy*ux-ix*uy)/d
                if s>=-1.e-9 and t>=-1.e-9 and s+t<=1.000000001:
                    index[y,x]=k+1;weight[y,x,0]=s;weight[y,x,1]=t
    return index,weight
class Point:
    def __init__(self,p,tri,uv):
        self.p=p
        self.idx=tri
        self.ijk=p.q.ravel()[tri]
        self.mix=np.c_[1.-uv.sum(-1),uv]
        self.id=p.ids[tri[:,0]//4]
        self.P=self.val(p.v)
        self.N=unit(self.attr('法向'));self.NS=unit(self.attr('柔化法向'))
        self.ao=self.attr('遮蔽')
        self.u,self.v=self.corner(p.params['paintuv']).T
    def val(self,v):
        return np.einsum('ij,ijd->id',self.mix,v[self.ijk]).astype('f')
    def corner(self,u):return np.einsum('ij,ijd->id',self.mix,u.reshape(-1,2)[self.idx]).astype('f')
    def attr(self,k):return self.val(self.p.attrs[k])
def pad(rgb,mask,size,tag,border=None):
    d,ix=cv2.distanceTransformWithLabels((~mask).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    if border is None:border=22 if size>=3072 else 13
    j=(d<border)&(~mask)
    rgb[j]=rgb[mask][ix[j]-1]
    bg={'Face':[237,188,176],'Eye':[111,87,83],'Hair':[202,161,142],'Pony':[133,189,191],'Extra':[133,189,191],'Cloth':[186,159,127],'Lower':[182,141,117]}
    rgb[d>=border]=bg.get(tag,[146,146,146])
    return rgb
def texfile(tag,place=T):
    return place/(sheets[tag][1]+'_BaseColor.png')
def bake(m,tag,artist,scale=1.,where=T):
    parts=[p for p in m.parts if sheet(p)==tag]
    size=int(sheets[tag][0]*scale)
    starts=np.cumsum([0]+[len(p.params['split']) for p in parts])
    uvs=np.vstack([p.uv.reshape(-1,2)[p.params['split']] for p in parts])
    uvs=uvs.astype('f').astype(float)*[size,-size]+[-.5,size-.5]
    idx,bw=rasterize(uvs,size)
    mask=idx>0
    dense=None
    path=D/('AO_'+tag+'.npy')
    if path.exists():
        dense=cv2.resize(np.load(path).astype('f'),(size,size),interpolation=cv2.INTER_LINEAR).reshape(-1,3)
    pix=np.flatnonzero(mask)
    qidx=idx.ravel()[pix]-1
    t=np.searchsorted(starts[1:],qidx,side='right')
    order=np.argsort(t,kind='stable')
    k=np.cumsum(np.r_[0,np.bincount(t,minlength=len(parts))])
    del idx,uvs
    rgb=np.zeros((size,size,3),'uint8')
    for a,p in enumerate(parts):
        for base in range(k[a],k[a+1],155000):
            ix=order[base:min(k[a+1],base+155000)]
            slot=pix[ix]
            sample=Point(p,p.params['split'][qidx[ix]-starts[a]],bw.reshape(-1,2)[slot])
            if dense is not None:
                t=.97 if tag=='Cloth' else .76 if tag=='Lower' else .62 if tag=='Face' else .84
                sample.ao=mix(sample.ao,dense[slot],t)
            c=artist(sample)
            assert np.isfinite(c).all(),(tag,p.name,base)
            rgb.reshape(-1,3)[slot]=np.clip(np.round(c),0,255).astype('uint8')
    del bw,pix,t,order
    rgb=pad(rgb,mask,size,tag)
    where.mkdir(exist_ok=True)
    Image.fromarray(rgb).save(texfile(tag,where),compress_level=5)
    print(tag,'px',mask.sum(),flush=True)
def col(rgb):return np.asarray(rgb,'f')
def sat(x):return np.clip(x,0.,1.)
def layer(a,b,w):return mix(col(a),col(b),sat(np.asarray(w,'f'))[...,None])
def add(c,h,w):return col(c)+col(h)*np.asarray(w,'f')[...,None]
def gauss(x):return np.exp(-x*x)
def area(x,y,a,b,w,h,skew=0.):
    return gauss((x-a)/w)*gauss((y-b-skew*(x-a))/h)
def spot(x,y,a,b,w,h,blur=.08,skew=0.):
    return ease(1.+blur,1.-blur,np.sqrt(((x-a)/w)**2+((y-b-skew*(x-a))/h)**2))
def ramp(t,pairs):
    c=np.array(pairs,'f')
    return np.stack([np.interp(t,c[:,0],a).astype('f') for a in c[:,1:].T],-1)
def tri(t):return 1.-abs((t%1.)*2.-1.)
def full(P,c):return np.broadcast_to(col(c),P.shape).copy()
def preview(m,folder=T,subset=None,alltags=None):
    from render import Preview
    from fit import bas as bodycolor
    g={};tex={}
    for i,(tag,(res,label)) in enumerate(sheets.items()):
        ps=[p for p in m.parts if sheet(p)==tag and (subset is None or subset(p))]
        if not ps:continue
        q=np.vstack([p.q.ravel()[p.params['split']]+start for p,start in zip(ps,np.cumsum([0]+[len(p.v) for p in ps]))])
        uvs=np.vstack([p.uv.reshape(-1,2)[p.params['split']] for p in ps])
        g[i]=(np.vstack([p.v for p in ps])*.001,q,uvs,np.vstack([p.attrs.get("着色法向",p.attrs["法向"]) for p in ps]))
        if texfile(tag,folder).is_file() and (alltags is None or tag in alltags):tex[i]=Image.open(texfile(tag,folder))
        else:
            del g[i]
            for j,p in enumerate(ps):
                g[1000*(i+1)+j]=(p.v*.001,p.q,p.uv)
                tex[1000*(i+1)+j]=Image.new('RGB',(4,4),bodycolor(p))
    return Preview(g,lambda i:tex[i])
def frameset(m,name,angles=[0,90,180,-32],size=(610,640),center=(.033,0.,1.075),scale=.338,folder=T,subset=None,shade=.185,aa=2,cols=2):
    p=preview(m,folder,subset)
    ims=[]
    for a in angles:
        az,el=(a,0.) if isinstance(a,(int,float)) else a
        ims.append(p.draw(az,el,size,scale,center,mode='tex',aa=aa,shade=shade,bg=(246,245,244)))
    grid(ims,cols,gap=3).save(D/(name+'.jpg'),quality=97,subsampling=0)
    p.close()


def recordpass(a,label,c):
    sink=getattr(a,'sink',None)
    if sink is not None:sink(label,c)
