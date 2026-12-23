from ink import *
from charts import edgepairs
from scipy.ndimage import gaussian_filter1d
import cv2
S=.00134
UNIT=dict(body=S,bag=S*.401,folio=.000375,case=.000207)
def coords(p,kind):
    offset={'bag':[48.,0.,0.]}.get(kind,0.)
    return (p.v-offset)*UNIT[kind]
def family(p):
    if p.mat in ('Face','Neck','Leg','Hand'):return 'Skin' if p.mat=='Face' else 'SkinBody'
    if p.mat in ('Hair','Leather'):return p.mat
    if p.mat in ('PinIvory','BunNose','BunEye','Porcelain','PaintWell','Mixing','ShirtBtn'):return 'Clip'
    if p.mat in ('PinMetal','Btn','Nickel','TeethZip','Buckle','Pull','Grommet','Barrel','Hinge','Rivet'):return 'Metal'
    if sheet(p)=='Eye':return 'Eye'
    return 'Fabric'
def sdf():
    base=1024
    x=np.linspace(-258,258,base)[None,:]
    z=np.linspace(951,391,base)[:,None]
    def spot(a,b,w,h):return np.exp(-((x-a)/w)**2-((z-b)/h)**2)
    width=218.-.002*(z-619.)**2-55*ease(505,402,z)
    tone=.5+np.arcsin(np.clip((x+1.)/np.maximum(30.,width),-.998,.998))/np.pi
    tone-=.263*spot(-12,539,9,15)+.081*spot(-21,531,21,6)
    tone+=.085*spot(7,549,8,9)+.038*spot(-34,512,48,14)
    tone-=.045*spot(-79,626,89,15)+.06*spot(-16,467,44,5)
    cv2.imencode('.png',np.rint(np.clip(tone,.001,.999)*65535).astype('uint16'))[1].tofile(T/'09_面部方向阴影_SDF.png')
def rails(p,v):
    # Fit a smooth four-rail cage with linear interpolation along the whole lock.
    t=p.attrs['RootTip'].ravel().astype(float)
    size=25 if p.params.get('zone')=='long' else 15
    st=seq(size)
    d=np.exp(-((t[None,:]-st[:,None])*size*.84)**2)
    d/=d.sum(1)[:,None]
    cen=d@v
    def gs(c):return gaussian_filter1d(c,.79,axis=0,mode='nearest')
    cen=gs(cen)
    std=np.sqrt(np.maximum((d@(v*v))-(d@v)**2,.0005**2))
    std=gs(std)
    sign=np.sign(v.mean(0)[0])
    # Progressive local frame. The two long locks keep their left/right handedness.
    ax=np.gradient(cen,axis=0);ax=unit(ax)
    side=unit(np.cross(ax,np.array([0.,-1.,0.])))
    if side[0,0]*sign<0:side*=-1
    for j in range(1,size):
        a=side[j-1];side[j]=unit(a-ax[j]*(ax[j]@a))
    back=unit(np.cross(ax,side))
    if back[0,1]<0:back*=-1
    N=np.stack([-side,side,-back,back])
    dist=np.linalg.norm(std*N,axis=2)
    guides=(cen+N*(dist*1.57)[...,None]).astype('f')
    f=t*(size-1);i=np.clip(f.astype('i'),0,size-2);u=(f-i).astype('f')[:,None]
    def along(c):return c[i]+(c[i+1]-c[i])*u
    weights=[]
    for r in range(4):
        v0=along(cen);delta=along(guides[r])-v0
        proj=np.sum((v-v0)*delta,1)/np.maximum(1.e-12,(delta*delta).sum(1))
        weights.append(np.exp(1.45*np.clip(proj,-1.75,1.75)))
    weights=np.stack(weights)
    weights/=weights.sum(0)
    at={'rail.mix':u}
    for j in range(4):
        at['weight.'+str(j)]=weights[j]
        at['rail.'+str(j)]=i+j*size
        at['rest.'+str(j)]=along(guides[j])
    return guides,at
def seamloops(p):
    u=p.uv.reshape(-1,2)
    e=np.roll(p.uv,-1,axis=1).reshape(-1,2)
    i,j=edgepairs(p.q)
    keep=(lens(u[i]-e[j])>2.e-7)|(lens(e[i]-u[j])>2.e-7)
    return i[keep].astype('i')
def make():
    sdf();out={};manifest=[]
    for kind,tag in [('body','model'),('bag','bag3'),('folio','canvases'),('case','watercolor')]:
        m=Model.read(tag)
        for p in m.parts:
            key='p%03d.'%len(manifest)
            v=coords(p,kind)
            guides=None
            fields={k:a for k,a in p.attrs.items() if k in ['遮蔽','TripoID','面中深度调整','后肩重排','耳廓避让','领座补面','Flow','RootTip']}
            faceattrs={'UV岛':np.asarray(p.params['chart']).ravel()+1}
            if 'native' in p.params:
                rec=p.params['native'];kept=rec['kept_faces']
                faceattrs.update(TripoFace=np.maximum(kept+1,0),补线=np.where(kept==-2,3,rec['edits']))
            if p.mat=='Face':
                x,y,z=p.attrs['HeadCoord'].T
                fields['正脸']=ease(-36.,-142.,y)*ease(228,171,abs(x))*ease(886,714,z)
            if p.mat=='Hair' and p.params.get('zone') in ('long','tuft') and not p.params.get('detail'):
                guides,a=rails(p,v);fields.update(a)
            normals=p.attrs.get('着色法向',None)
            entry=dict(name=p.name,source=p.source,group=p.group,mat=p.mat,key=key,kind=kind,
                       strap=p.params.get('strap'),hinge=bool(p.params.get('hinge',False)),family=family(p),image=texfile(sheet(p)).name,
                       vertices=len(v),faces=len(p.q),attrs=[],uvs=[],guide=guides is not None,normal=normals is not None)
            if guides is not None:out[key+'rail']=guides
            if normals is not None:out[key+'normal']=normals
            out[key+'v']=v.astype('f');out[key+'q']=p.q.astype('i')
            out[key+'seam']=seamloops(p)
            for k,a in [('UVMap',p.uv),*p.uv2.items()]:
                if k=='Tripo 4K':continue
                assert np.isfinite(a).all() and len(a)==len(p.q)
                out[key+'uv.'+k]=a.astype('f');entry['uvs'].append(k)
            for dom,arr,count in [('POINT',fields,len(v)),('FACE',faceattrs,len(p.q))]:
                for k,val in arr.items():
                    assert len(val)==count and np.isfinite(val).all(),(k,len(val),count)
                    ty='INT' if dom=='FACE' or k=='TripoID' or k.startswith('rail.') and k!='rail.mix' else 'FLOAT_VECTOR' if val.size==count*3 else 'FLOAT'
                    entry['attrs'].append((dom,k,ty))
                    out[key+'attr.'+k]=val.astype('i' if ty=='INT' else 'f')
            manifest.append(entry)
    np.savez(D/'package.npz',**out)
    meta=dict(entries=manifest,units=UNIT)
    (D/'package.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
    (C/'网格索引.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
    print('guides',[r['name'] for r in manifest if r['guide']])
    print(len(manifest),sum(a['faces'] for a in manifest),sum(a['vertices'] for a in manifest))
if __name__=='__main__':make()
