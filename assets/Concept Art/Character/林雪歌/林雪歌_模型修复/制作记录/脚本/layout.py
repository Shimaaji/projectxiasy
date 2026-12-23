from unwrapopt import *
import cv2,os
sheets={'Face':(2048,'01_脸与颈'),'Eye':(2048,'02_眼睛与眉睫'),'Hair':(4096,'03_发型与雪花'),'Pony':(2048,'04_高马尾'),'Cloth':(4096,'05_校服'),'Lower':(2048,'06_手腿与鞋袜'),'Extra':(2048,'04B_原马尾对照')}
def sheet(p):
    if p.group.startswith('01'):return 'Face'
    if p.group.startswith('02'):return 'Eye'
    if p.mat in ['Snow','SnowBase','Crown','Hair']:
        if p.group.startswith('05'):return 'Extra' if p.params.get('tag')=='EntireTail' else 'Pony'
        return 'Hair'
    if p.mat in ['Hand','Legs','Leather','Keeper','Sole','Welt','Tongue']:return 'Lower'
    return 'Cloth'
def density(p,f):
    d={'Face':1.,'Iris':2.25,'Sclera':1.,'Ink':1.14,'Lid':1.08,'Brow':1.06,'Mouth':1.2,'Lips':2.7,'Hand':1.25,'Brass':1.55,'Sole':.75,'Welt':1.26,'Shirt':.83,'Stand':.72,'Buckle':1.6,'Ribbon':1.46,'Tie':1.25,'Pocket':1.2,'Snow':1.15,'SnowBase':.82}.get(p.mat,1.)
    if p.mat=='Face':
        if len(f)>1200:return 1.76
        if p.ids[f[0]]==2:return .54
        if p.ids[f[0]]==899:return .97
        return 1.28
    if p.mat=='Crown':return .84
    if p.mat=='Hair' and p.group[:2]=='03':return 1.22
    if p.mat=='Cape':
        if p.ids[f[0]]==2:return 1.14
        if p.ids[f[0]] in [25,27]:return .81
    return d
def flat(p,f):
    u=p.uv[f].copy()
    x=p.v[p.q[f]]
    if p.mat not in ['Iris','Sclera','Lips','Mouth'] and not (p.mat=='Snow' and p.ids[f[0]] in [0,1]):
        dx=x[:,2]-x[:,0];dy=x[:,3]-x[:,1]
        du=u[:,2]-u[:,0];dv=u[:,3]-u[:,1]
        a=abs(orient(du,dv))
        uu=lens(dx*dv[:,1:2]-dy*du[:,1:2])
        vv=lens(dy*du[:,0:1]-dx*dv[:,0:1])
        r=np.clip(np.exp(np.average(np.log(np.maximum(uu,1e-13)/np.maximum(vv,1e-13)),weights=a)),.022,45.)
        u[...,0]*=np.sqrt(r);u[...,1]/=np.sqrt(r)
    if p.mat=='Iris':u[...,0]*=76.2/94.2
    if p.mat=='Sclera':u[...,1]*=.706
    if p.mat=='Lips' and p.ids[f[0]]==0:u[...,0]*=.14
    if p.mat=='Mouth':u[...,1]*=.23
    return canon(u,quadarea(x).sum())
def upright(p,f,u):
    x=p.v[p.q[f]]
    if p.mat=='Face' and len(f)>1200:
        r=-(u-u.mean((0,1)))
        # Ensure the positive horizontal axis agrees with world X.
        m=abs(x[...,0]-.8)<1.7
        if np.corrcoef(r[...,0].ravel(),x[...,0].ravel())[0,1]<.9:
            a=np.linalg.lstsq(u.reshape(-1,2),x[...,0].ravel(),rcond=None)[0]
            a=unit(a);r=u@np.column_stack((a,[-a[1],a[0]]))
        return r
    if p.mat in ['Iris','Sclera','Mouth','Lips','Snow','Ink','Lid','Brow'] or not p.params.get('native'):
        if p.mat=='Hair' and p.params.get('guided'):return -u
        return u
    if len(f)<3:return u
    rect=cv2.minAreaRect(u.astype('f').reshape(-1,2))
    a=np.deg2rad(rect[2])
    r=u@np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
    w,h=np.ptp(r,(0,1))
    if h<w:r=r[...,[1,0]]*[1.,-1.]
    z=x[...,2].ravel()
    if np.sum((z-z.mean())*r[...,1].ravel())<0:r=-r
    return r
def split_j1(p,f,h):
    # Split along the two narrowest throats of the opened ponytail.
    if p.params['tag']=='EntireTail':h=-h
    sub,qu=tid(h)
    shell=Part('','','','',np.c_[sub,np.zeros(len(sub))],qu,h,p.ids[f])
    X,Y=h.mean(1).T
    a=pcost(shell,np.arange(len(qu)),X+.095*(Y+47)+30,r=9)
    b=pcost(shell,np.arange(len(qu)),Y+.50*X+53.,r=9)
    bits=np.where(a==0,0,1+b)
    n,lab=partition(qu,h,bits)
    return [(f[lab==i],h[lab==i]) for i in range(n)]
def allcharts(m):
    pieces=defaultdict(list)
    for i,f,h in pickle.loads((D/'solution.pkl').read_bytes()):
        p=m.parts[i]
        if i in [47,85] and len(f)>3500:pieces[i]+=split_j1(p,f,h)
        else:pieces[i].append((f,h))
    for i,p in enumerate(m.parts):
        p.params['paintuv']=p.uv.copy()
        p.params['atlas']=sheet(p)
        p.params['chart']=np.full(len(p.q),-1,int)
        if not p.params.get('native'):
            pieces[i]=[(f,flat(p,f)) for f in islands(p)]
        valid=np.sort(np.concatenate([f for f,h in pieces[i]]))
        assert (valid==np.arange(len(p.q))).all(),(i,p.name)
        for f,h in pieces[i]:
            u=upright(p,f,h)
            assert qa(u).min()>0,(p.name,p.ids[f[0]],qa(u).min())
            w=density(p,f)
            u-=u.min((0,1))
            yield p,f,u*w
def pack(charts,res,tag):
    pad=11 if res>3000 else 6
    wh=np.array([u.max((0,1)) for p,f,u in charts])
    mx=(res-pad*2.25)/wh.max()
    hi=min(mx,res/np.sqrt(np.prod(wh,1).sum()))
    lo=0.;best=None
    do_rotate=tag not in ['Face','Eye','Hair']
    for step in range(13):
        s=(lo+hi)*.5 if step else hi
        size=np.ceil(wh*s).astype(int)
        size=np.maximum(size,9)+2*pad
        packer=rp.newPacker(pack_algo=rp.MaxRectsBssf,sort_algo=rp.SORT_LSIDE,rotation=do_rotate)
        packer.add_bin(res,res,count=1)
        for idx,(x,y) in enumerate(size):packer.add_rect(int(x),int(y),rid=idx)
        packer.pack()
        done=packer.rect_list()
        if len(done)==len(size):
            best=done;lo=s;ori=size
            if step==0:break
        else:hi=s
    assert best is not None
    used=0
    for _,X,Y,w,h,i in best:
        p,f,u=charts[i]
        u=u*lo
        if ori[i,0]!=w:
            u=u[...,[1,0]]*[1.,-1.];u-=u.min((0,1))
        whs=u.max((0,1))
        scale=np.maximum(1.,9./np.maximum(whs,1.e-12))
        u*=scale
        uv=(u+np.array([X+w*.5,Y+h*.5])-u.max((0,1))*.5)/res
        p.uv[f]=uv.astype('f')
        p.params['chart'][f]=i
        used+=qa(uv).sum()/4
    print(tag,len(charts),'density',round(lo,3),'coverage',round(used,3),'min px',round(min(qa(p.uv[f]).min()*res*res for p,f,u in charts),5))
    return dict(scale=lo,pad=pad,n=len(charts),coverage=used)
def prepare():
    m=projects()
    by=defaultdict(list)
    for p,f,uv in allcharts(m):by[sheet(p)].append((p,f,uv))
    info={}
    for tag,arr in by.items():info[tag]=pack(arr,sheets[tag][0],tag)
    savejson(C/'UV_密度.json',info)
    m.save('uvready')
def validate(m,save=True):
    out={}
    for tag,(res,name) in sheets.items():
        parts=[p for p in m.parts if sheet(p)==tag]
        u=np.vstack([p.uv for p in parts]).astype('f').astype(float)
        d=qa(u)*res**2
        pairs,ar=overlaps(u*res,1.e-9)
        out[tag]=dict(quads=len(u),min_px_corner_2=d.min(),min_uv=u.min(),max_uv=u.max(),overlaps=len(pairs),area=ar.sum(),negative=int((d<=0).sum()))
        print(tag,len(u),'deg',np.count_nonzero(d<=0),'overlaps',len(pairs),round(ar.sum(),7))
        if save:
            a=np.full((1620,1620,3),241,'uint8')
            for k,p in enumerate(parts):
                uv=p.uv*[1600,-1600]+[10,1610]
                c=tuple(map(int,np.array([27,55,70])+np.array([52,23,35])*k%113))
                cv2.polylines(a,uv.astype('i'),True,c,1,cv2.LINE_AA)
            Image.fromarray(a).save(C/('UV_'+tag+'.png'))
    savejson(C/'UV_check.json',out)
if __name__=='__main__':
    prepare()
    validate(Model.read('uvready'))