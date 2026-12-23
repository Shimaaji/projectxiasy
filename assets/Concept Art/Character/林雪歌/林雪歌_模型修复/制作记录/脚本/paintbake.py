"""Produce artist-facing UV paint layers, directly from 3d surface passes."""
from ink import *
import paintpasses as pps
import time,gc
from collections import OrderedDict
import hashlib
HOME=Path(sys.executable).resolve().parents[1]/'分层工作'
HOME.mkdir(exist_ok=True)
DEST=O/'分层贴图'
LR=HOME/'色层';LR.mkdir(exist_ok=True)
def maskseq(a):
    # Each group has a disjoint base and all detail layers share the padded UV rectangle.
    p=a.p;mat=p.mat;tag=sheet(p)
    pps.register=[]
    if tag=='Face':
        c=pps.skin(a)
        if mat=='Face':
            pps.register=[]
            bare=pps.skin(a,contour_on=False)
            parts=[v for v in pps.register if v[0]!='刘海暖影']
            inner=~np.isin(a.id,[2,872,873])
            for name,v in parts:v[inner]=bare[inner]
            yield '01 · 肤色与妆面',parts+[('内眼角与眼眶边',bare),('刘海暖影',c)],None
        else:yield '02 · 唇形',[('唇内侧' if mat=='Mouth' else '唇线与弧光',c)],None
    if tag=='Eye':
        c=pps.eye(a)
        if mat=='Iris':yield '02 · 虹膜与瞳孔',pps.register+[('下缘星点与反光',c)],None
        elif mat=='Sclera':yield '01 · 眼白',pps.register+[('睑下明暗与内眼角',c)],None
        else:
            name='平眉' if mat=='Brow' else ('上睫与外眼角' if mat=='Ink' else ('双眼皮' if '双眼皮' in p.name else '下睫与下眼线'))
            yield '03 · 眉毛和眼线',[(name,c)],None
    if tag in ('Hair','Pony','Extra'):
        c=pps.hair(a)
        if mat in ('SnowBase','Snow'):
            yield '03 · 雪花发饰',[('乳白雪花' if mat=='Snow' else '夹脚',c)],None
        else:
            t=p.params['tag']
            group=('02 · 刘海与前额' if t.startswith('Fringe') or t=='Wisp2' else '01 · 发壳、鬓角和扎口') if tag=='Hair' else ('01 · 上段与外轮廓' if t in ('TailCore','EntireTail') else '02 · 独立卷梢')
            fr=group.startswith('02 · 刘海')
            final=pps.register[-1][1] if fr else c
            pps.register=[]
            clear=pps.hair(a,violet_on=False)
            base=pps.register[-1][1] if fr else clear
            layers=[v for v in pps.register if v[0] not in ('薰衣草色挑染','根部遮蔽与绺间反光')]
            layers+=[('根部遮蔽与绺间反光',base),('薰衣草色挑染',final)]
            if fr:layers.append(('樱粉反光与碎光',c))
            yield group,layers,None
    if tag=='Cloth':
        if mat in ('Cape','Jacket','Skirt'):
            f={'Cape':pps.cape,'Jacket':pps.suit,'Skirt':pps.skirt}[mat]
            c=f(a)
            group={'Cape':'03 · 披肩与兜帽','Jacket':'02 · 外套和袖口','Skirt':'01 · 百褶裙'}[mat]
            layers=pps.register+[('织物肌理',c)]
            if mat=='Cape':
                # Re-run all garment shading with no stripe. Its isolated, fully lit
                # difference is the last stroke. No part of it can leak into later work.
                pps.register=[]
                plain=pps.cape(a,stripe_on=False)
                layers=[v for v in pps.register if v[0]!='撞色横带与缝线']
                layers+=[('织物肌理',plain),('撞色横带与缝线',c)]
                inner=np.isin(a.id,[25,27,35,50,52])
                for _,c0 in layers[:3]:c0[inner]=layers[3][1][inner]
            yield group,layers,None
        else:
            c=pps.details(a)
            grp={'Shirt':'04 · 衬衫与立领','Collar':'04 · 衬衫与立领','Stand':'04 · 衬衫与立领','Tie':'05 · 领带','Ribbon':'06 · 蝴蝶结','Buckle':'07 · 象牙扣','Brass':'08 · 黄铜扣','Pocket':'09 · 嵌线口袋'}[mat]
            yield grp,pps.register+[('边缘遮蔽',c)],None
    if tag=='Lower':
        if mat=='Legs':
            c=pps.legs(a)
            is_sock=np.isin(a.id,[22,23,711,713])
            yield '01 · 双腿',pps.register[:3]+[('腰部内衬',c)],~is_sock
            yield '02 · 短袜',pps.register[3:]+[('袜褶阴影',c)],is_sock
        elif mat=='Hand':
            c=pps.hand(a)
            yield '03 · 双手',pps.register+[('指甲与甲面光点',c)],None
        else:
            c=pps.shoe(a)
            grp={'Sole':'04 · 鞋底','Welt':'05 · 鞋头围缝','Leather':'06 · 乐福鞋面','Keeper':'07 · 横皮带','Tongue':'08 · 鞋舌与提环'}[mat]
            yield grp,pps.register+[('皮革接缝遮蔽',c)],None
@numba.njit(cache=True)
def normal_layer(before,after):
    # Select an 8-bit coverage dividing 255. All three source-over channel values then
    # land on the requested byte even if the next stroke is evaluated in float.
    out=np.zeros((len(before),4),np.uint8)
    for j in range(len(out)):
        multiplier=256
        for k in range(3):
            a=np.int32(before[j,k]);diff=np.int32(after[j,k])-a
            if diff>0:multiplier=min(multiplier,(255-a)//diff)
            if diff<0:multiplier=min(multiplier,a//(-diff))
        if multiplier==256:continue
        # Avoid amplified saturated colours when only a weak modulation is needed.
        factor=1
        cap=min(85,max(1,int(multiplier*.83)))
        for choice in (85,51,17,15,5,3,1):
            if choice<=cap:
                factor=choice
                break
        for k in range(3):
            a=np.int32(before[j,k]);delta=np.int32(after[j,k])-a
            out[j,k]=a+delta*factor
        out[j,3]=255//factor
    return out
def points(m,tag):
    parts=[p for p in m.parts if sheet(p)==tag]
    size=sheets[tag][0]
    starts=np.cumsum([0]+[len(p.params['split']) for p in parts])
    uvs=np.vstack([p.uv.reshape(-1,2)[p.params['split']] for p in parts])
    idx,bw=rasterize(uvs.astype('f').astype(float)*[size,-size]+[-.5,size-.5],size)
    mask=idx>0
    dense=None
    path=(D/'独立衣装' if tag=='Cloth' else D)/('AO_'+tag+'.npy')
    if path.exists():
        dense=cv2.resize(np.load(path).astype('f'),(size,size),interpolation=cv2.INTER_LINEAR).reshape(-1,3)
    pix=np.flatnonzero(mask)
    qidx=idx.ravel()[pix]-1
    mapping=np.searchsorted(starts[1:],qidx,side='right')
    order=np.argsort(mapping,kind='stable')
    offset=np.cumsum(np.r_[0,np.bincount(mapping,minlength=len(parts))])
    del idx,uvs,mapping
    yield mask
    for a,p in enumerate(parts):
        for base in range(offset[a],offset[a+1],155000):
            ix=order[base:min(offset[a+1],base+155000)]
            slot=pix[ix]
            sample=Point(p,p.params['split'][qidx[ix]-starts[a]],bw.reshape(-1,2)[slot])
            if dense is not None:
                t=.97 if tag=='Cloth' else .76 if tag=='Lower' else .62 if tag=='Face' else .84
                sample.ao=mix(sample.ao,dense[slot],t)
            yield slot.astype('i'),sample
def bytes3(c):
    return np.clip(np.round(c),0,255).astype('uint8')
def build_layers(tag):
    start=time.perf_counter();print('reconstructing',tag,flush=True)
    m=Model.read('dressed')
    samples=points(m,tag)
    mask=next(samples);size=mask.shape[0]
    fg=np.zeros((size*size,3),np.uint8);counts=np.zeros(len(fg),'u1')
    blocks=OrderedDict()
    for slots,a in samples:
        for group,steps,choose in maskseq(a):
            ps=slots if choose is None else slots[choose]
            if not len(ps):continue
            counts[ps]+=1
            block=blocks.setdefault(group,OrderedDict())
            before=None
            for j,(name,c0) in enumerate(steps):
                c=bytes3(c0 if choose is None else c0[choose])
                if before is None:
                    delta=np.column_stack((c,np.full(len(c),255,'u1')))
                else:delta=normal_layer(before,c)
                before=c
                take=delta[:,3]>0
                a1=block.setdefault(name,[])
                if take.any():a1.append((ps[take],delta[take]))
            fg[ps]=before
    assert np.array_equal(mask.ravel(),counts)
    generated=pad(fg.reshape(size,size,3),mask,size,tag)
    expected=np.asarray(Image.open(texfile(tag)).convert('RGB'))
    diff=np.max(abs(expected.astype('i2')-generated.astype('i2')),axis=2)
    print('bake vs renderer',tag,'changed',(diff>0).sum(),'max',diff.max(),'elapsed',round(time.perf_counter()-start,2),flush=True)
    if diff.max():
        nz=np.where(diff.ravel()>0)[0]
        print('indices',nz[:5],np.percentile(diff[nz//size,nz%size],[0,50,99,100]),flush=True)
        Image.fromarray(generated).save(HOME/(tag+'_bake_check.png'))
    d,ix=cv2.distanceTransformWithLabels((~mask).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    j=(d<(22 if size>=3072 else 13))&(~mask)
    dst=np.flatnonzero(j).astype('i')
    src=np.flatnonzero(mask).astype('i')[ix[j]-1]
    bg=tuple(int(z) for z in generated[~(mask|j)][0])
    del ix,d,expected,generated,fg,counts
    order=[];kept=0
    for group,stages in sorted(blocks.items()):
        for name,items in list(stages.items()):
            if not items:continue
            rgba=np.zeros((size*size,4),np.uint8)
            for s,px in items:rgba[s]=px
            rgba[dst]=rgba[src]
            rgba=rgba.reshape(size,size,4)
            x,y,w,h=cv2.boundingRect(rgba[:,:,3].copy())
            assert w*h
            bbox=[x,y,w,h]
            region=rgba[y:y+h,x:x+w,:].copy()
            rel=tag+'_%03d.npy'%len(order)
            np.save(LR/rel,region)
            count=int(np.count_nonzero(region[:,:,3]))
            order.append(dict(group=group,title=name,path=rel,rect=bbox,texels=count))
            kept+=count
            stages[name]=None
            del rgba,region
    savejson(LR/(tag+'.json'),dict(tag=tag,size=size,background=bg,stages=order,different_pixels=int((diff>0).sum()),peak=int(diff.max()),pixels=kept))
    print(tag,'layers',len(order),'covered',kept,'seconds',round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':
    for tag in sys.argv[1:] or list(sheets):
        build_layers(tag)
        gc.collect()
