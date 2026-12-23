from unwrap import *
from packing import pack
sheets=dict(Face=(2048,'01_脸与颈'),Eye=(2048,'02_眼睛与兔夹'),Hair=(4096,'03_奶茶金头发'),Cloth=(4096,'04_校服与针织开衫'),Lower=(2048,'05_手腿与鞋袜'),Bag=(4096,'06_书包与兔子'),Folio=(2048,'07_画夹'),Paint=(2048,'08_水彩盒'))
def sheet(p):
    if p.params.get('sheet'):return p.params['sheet']
    if p.mat in ['Face','Neck']:return 'Face'
    if p.mat in ['Hair','HairTie','Band']:return 'Hair'
    if p.mat in ['Hand','Leg','Sock','Leather']:return 'Lower'
    if p.params.get('head'):return 'Eye'
    return 'Cloth'
def density(p,f):
    m=p.mat
    if m=='Artwork':return 2.87 if np.mean(p.attrs['Local'][p.q[f],2])>4.9 else .52 if p.ids[f[0]]>800 else 1.24
    if m in ('Lining','BackBoard','Paper') and p.ids[f[0]]<800:return 1.12
    if m=='BackBoard' and np.mean(p.attrs['Local'][p.q[f],2])>0:return .51
    if m=='PaintWell' and np.mean(p.attrs['PaintCoord'][p.q[f],2])<51.:return .61
    if m=='Walnut' and len(f)>300:return .73
    if m=='Mixing' and np.mean(p.attrs['Local'][p.q[f],2])<0:return .73
    if m=='Face':return 1.62 if len(f)>3500 else .64 if len(f)>1400 or len(f)<250 else 1.12
    if m=='PinIvory':return 1.23 if p.attrs['PinLocal'][p.q[f],1].mean()<0 else .64
    if m=='Hair':
        if p.params.get('detail'):return .96
        return dict(cap=.91,front=1.36,tuft=1.17,long=1.08).get(p.params['zone'],1.04)
    return p.params.get('density',dict(Iris=2.64,Sclera=1.17,Teeth=1.,Neck=.81,Tongue=.81,PinMetal=.54,Lid=1.5,Lash=1.41,LipLine=1.73,ShirtBtn=2.2,Hand=1.62,Leather=1.25,Bow=1.86,Ribbon=1.72,Knot=1.68,Shirt=1.48,Placket=1.57,Rib=1.22,Vest=.97,Fleece=1.15,Btn=2,Stitch=1.6,Skirt=.87).get(m,1.))
def upright(p,f,u):
    x=p.v[p.q[f]]
    if (p.mat=='Face' and len(f)>500) or p.mat in ('Iris','Sclera','PinIvory') or p.params.get('upright'):
        if p.mat=='PinIvory':x=p.attrs['PinLocal'][p.q[f]]
        a=np.linalg.lstsq(u.reshape(-1,2),x[...,0].ravel(),rcond=None)[0]
        a=unit(a)
        if lens(a)>.9:return u@np.column_stack((a,[-a[1],a[0]]))
    rect=cv2.minAreaRect(u.astype('f').reshape(-1,2))
    a=np.deg2rad(rect[2])
    r=u@np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
    w,h=np.ptp(r,(0,1))
    if h<w:r=r[...,[1,0]]*[1.,-1.]
    z=x[...,2].ravel()
    if np.sum((z-z.mean())*r[...,1].ravel())<0:r=-r
    return r
def validate(m,save=True):
    out={}
    for tag,(res,name) in sheets.items():
        parts=[p for p in m.parts if sheet(p)==tag]
        if not parts:continue
        u=np.vstack([p.uv for p in parts]).astype('f').astype(float)
        d=qa(u)*res**2
        pairs,ar=overlaps(u*res,1.e-9)
        x=np.vstack([p.v[p.q] for p in parts])
        dist,scale,wt=sdev(x,u)
        out[tag]=dict(quads=len(u),min_px_corner_2=d.min(),min_uv=u.min(),max_uv=u.max(),overlaps=len(pairs),area=ar.sum(),negative=int((d<=0).sum()),stretch_p50_95_99=np.exp(np.percentile(dist,[50,95,99])))
        print(tag,len(u),'deg',np.count_nonzero(d<=0),'overlaps',len(pairs),round(ar.sum(),7),'stretch',np.round(out[tag]['stretch_p50_95_99'],2))
        if save:
            folder=T/'UV线框';folder.mkdir(parents=True,exist_ok=True)
            a=np.zeros((res,res,4),'uint8')
            v=np.zeros((1228,1228,3),'uint8');v[:]=[247,243,237]
            for k,p in enumerate(parts):
                uv=p.uv*[res,-res]+[0,res]
                cv2.polylines(a,np.rint(uv*16).astype('i'),True,(245,245,245,254),1,cv2.LINE_AA,4)
                cuv=p.uv*[1224,-1224]+[2.,1226.]
                h=np.rint(cuv*16).astype('i')
                col=np.array([[205,145,122],[110,145,154],[159,153,101],[146,111,143],[116,158,137],[186,134,100]])[k%6]
                for w in h:cv2.fillConvexPoly(v,w,tuple(np.rint(col*.43+143).tolist()),cv2.LINE_AA,4)
                cv2.polylines(v,h,True,tuple(col.tolist()),1,cv2.LINE_AA,4)
            Image.fromarray(a).save(folder/(name+'_UV.png'),compress_level=4)
            Image.fromarray(v).save(C/(name+'_UV.jpg'),quality=94)
    return out
def prepare(stem,solution,save):
    m=Model.read(stem)
    by=defaultdict(list)
    for p in m.parts:
        p.params['paintuv']=p.uv.copy()
        p.params['atlas']=sheet(p)
        p.params['chart']=np.full(len(p.q),-1,int)
        p.uv=p.uv.astype(float)
    for i,f,h,c in pickle.loads((D/(solution+'-sol.pkl')).read_bytes()):
        p=m.parts[i];u=upright(p,f,h)
        assert qa(u).min()>0,(i,len(f),qa(u).min())
        u-=u.min((0,1));w=density(p,f)
        by[sheet(p)].append((p,f,u*w))
    info={}
    for tag,charts in by.items():
        info[tag]=pack(charts,sheets[tag][0],tag)
    assert all((p.params['chart']>=0).all() for p in m.parts)
    m.save(save)
    data=validate(m)
    for k,d in data.items():info[k].update(d)
    savejson(C/(save+'_UV.json'),info)
if __name__=='__main__':prepare(*sys.argv[1:4])

