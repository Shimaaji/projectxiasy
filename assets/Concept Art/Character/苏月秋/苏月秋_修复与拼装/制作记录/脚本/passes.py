from ink import *
import artpaint,bagpaint,portrait,fabric,shoes,haircolor
from collections import defaultdict
import gc
LR=D/'passes';LR.mkdir(exist_ok=True)
GROUPS={
'Face':'面部与耳朵','Neck':'颈部','Iris':'双眼虹膜','Sclera':'眼白','Lash':'上睫与眼尾','Lid':'眼褶与下睑','Brow':'眉毛','LipLine':'唇线','Teeth':'上齿','Tongue':'舌面','PinMetal':'兔夹底座',
'Band':'绕绳','HairTie':'小辫扎口','Knit':'开衫袖口与口袋','Fleece':'绒毛领','Shirt':'衬衣与翻领','Placket':'衬衣门襟','ShirtTail':'衬衣下摆','ShirtBtn':'衬衣扣','Bow':'领结双翼','Ribbon':'领结垂带','Knot':'领结束芯','Rib':'罗纹 V 领','Vest':'针织背心','Skirt':'百褶裙','Btn':'青果扣','Stitch':'扣眼锁线',
'Leg':'腿部','Sock':'短袜','Hand':'双手','Leather':'乐福鞋',
'BagMain':'主仓与背垫','BagPocket':'前袋','BagSide':'两侧插袋','BunFace':'趴趴兔脸与垂耳','BunBody':'趴趴兔身体','BunPaw':'趴趴兔后爪','BunEye':'眼珠','BunNose':'鼻子','BunCharm':'白兔挂件','Ruler':'木尺','Nickel':'银环与链节','Piping':'织带滚边','TeethZip':'链牙','ZipBed':'拉链底布','Pull':'拉片','Buckle':'金属扣','BagStrap':'原肩带',
'Artwork':'封面原绘','Lining':'两张衬纸','Elastic':'松紧带','BackBoard':'背板','Grommet':'铜质鸡眼','DarkSnap':'扣眼底',
'Barrel':'轴套','Rivet':'铆钉','Hinge':'黄铜合页','Mixing':'调色区','LipWood':'木框止口','Porcelain':'瓷白底盘'}
def group(p):
    if p.mat in GROUPS:return GROUPS[p.mat]
    if p.mat=='Webbing':return '贴肩与调节带' if p.params.get('strap')=='wear' else '提手与原调节带'
    if p.mat=='PinIvory':return '兔夹耳朵' if '耳' in p.name else '兔夹脸'
    if p.mat=='Hair':
        if p.params.get('detail'):return '补充分束与飞丝'
        return p.name.split(' | ')[-1]
    if p.mat=='Walnut':return '上盖木框' if p.params.get('hinge') else '底座木框'
    if p.mat in ('Paper','PaintWell'):return p.name.split(' | ')[-1]
    raise KeyError(p.name)
def final_detail(p):
    return dict(Face='唇内与口腔',Iris='瞳孔高光',PinIvory='粉色耳心' if '耳' in p.name else '兔子鼻线与胡须',Hair='根部遮蔽与发丝转折',Knit='袖口与口袋遮蔽',Rib='毛衣遮蔽',Hand='指甲与高光',Fleece='领下遮蔽',Leg='膝盖与裙摆阴影',Leather='鞋带与接缝反光',Sock='罗纹与袜褶',PaintWell='色格边沿',BagMain='袋边与口袋遮蔽',BagPocket='滚边和拉链阴影',Artwork='遮蔽与边缘修整',BunCharm='绒毛与遮蔽',BunFace='绒毛与遮蔽',BunBody='绒毛与遮蔽',BunPaw='绒毛与遮蔽').get(p.mat,'质感与明暗')
def loadmodel(tag):
    return Model.read(dict(Face='glaze',Eye='glaze',Hair='glaze',Bag='bag3',Folio='canvases',Paint='watercolor').get(tag,'model'))
def raster(tag):
    m=loadmodel(tag)
    ps=[p for p in m.parts if sheet(p)==tag];res=sheets[tag][0]
    artist=dict(Face=portrait.skin,Eye=portrait.eyes,Hair=haircolor.locks,Cloth=fabric.uniform,Lower=shoes.limbs,Bag=bagpaint.paint,Folio=artpaint.folio,Paint=artpaint.wooden)[tag]
    starts=np.cumsum([0]+[len(p.params['split']) for p in ps])
    uv=np.vstack([p.uv.reshape(-1,2)[p.params['split']] for p in ps])
    inds,bw=rasterize(uv.astype('f').astype(float)*[res,-res]+[-.5,res-.5],res)
    sel=inds>0
    flat=inds.ravel()
    target=np.asarray(Image.open(texfile(tag)).convert('RGB')).reshape(-1,3)
    pix=np.flatnonzero(sel)
    dist,ix=cv2.distanceTransformWithLabels((~sel).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    ids=np.where(sel,np.searchsorted(starts[1:],inds-1,side='right')+1,0).astype('u2')
    srcpix=pix.reshape(-1)[ix.ravel()-1].astype('i')
    radius=22 if res>=3072 else 13
    idsfull=ids.ravel()[srcpix];idsfull[dist.ravel()>=radius]=0
    bg=np.flatnonzero(idsfull==0)
    assert (target[bg]==target[bg[0]]).all(),tag
    mask=np.flatnonzero(idsfull);seqps=idsfull[mask]-1
    sections=defaultdict(list)
    for j,p in enumerate(ps):sections[group(p)].append(j)
    sort=np.argsort(seqps,kind='stable');end=np.cumsum(np.r_[0,np.bincount(seqps,minlength=len(ps))])
    meta={'title':sheets[tag][1],'size':res,'background':target[bg[0]].tolist(),'groups':[],'names':[p.name for p in ps]}
    np.save(LR/(tag+'_owner.npy'),ids)
    bw=bw.reshape(-1,2)
    del sel,dist,ix,pix,idsfull,bg,seqps,uv
    for g,(title,owners) in enumerate(sections.items()):
        indices=[mask[sort[end[j]:end[j+1]]].astype('i') for j in owners]
        locations=np.concatenate(indices)
        n=len(locations)
        prev=0;passImages={};headorder=[]
        for j,block in zip(owners,indices):
            p=ps[j];labels=[]
            for a in range(0,len(block),141000):
                slots=block[a:a+141000];r=srcpix[slots]
                draw=Point(p,p.params['split'][flat[r]-1-starts[j]],bw[r])
                order=[]
                def sink(label,c):
                    if label not in passImages:passImages[label]=np.empty((n,3),'u1')
                    passImages[label][prev+a:prev+a+len(slots)]=np.clip(np.rint(c),0,255).astype('u1')
                    order.append(label)
                draw.sink=sink
                endcol=artist(draw)
                sink(final_detail(p),endcol)
                if not headorder:headorder=order
                assert order==headorder,(p.name,title,headorder,order)
            prev+=len(block)
        assert n==prev
        ref=target[locations]
        diff=abs(passImages[headorder[-1]].astype('i2')-ref.astype('i2'))
        if diff.max()>0:
            # AVX library alignment can move a value next to an exact half by a few ULPs.
            assert diff.max()<=1 and (diff>0).sum()<.001*diff.size,(tag,title,diff.max(),(diff>0).sum())
            passImages[headorder[-1]]=ref
        name=f'{tag}_{g:02d}.npz'
        np.savez(LR/name,slots=locations,**{'stage'+str(j):v for j,v in enumerate(passImages.values())})
        meta['groups'].append(dict(name=title,owners=owners,stages=headorder,file=name,px=n))
        del passImages
    savejson(LR/(tag+'.json'),meta)
    print(tag,len(meta['groups']),'groups',sum(len(q['stages']) for q in meta['groups']),'passes',flush=True)
if __name__=='__main__':
    for tag in (sys.argv[1:] or list(sheets)):raster(tag);gc.collect()
