"""Read PSD channel records, blend from bottom up and test an isolated change on each atlas."""
from layers import *
PROBE={
    'Face':('双颊红晕','腮红排线'),
    'Eye':{'双眼虹膜':(36,9,80)},
    'Hair':{'*发色':(-65,-18,12)},
    'Cloth':('颜料笔触与干笔边缘',),
    'Lower':{'短袜':(-112,-104,-94)},
    'Bag':{'主仓与背垫':(104,13,9),'前袋':(104,13,9),'两侧插袋':(104,13,9)},
    'Folio':{'松紧带':(130,57,38)},
    'Paint':{'02 蔷薇':(-164,64,82)}}
SAMPLES=D/'layer-test';SAMPLES.mkdir(exist_ok=True)
def paint(target,layer,rgba,add=None):
    mode=layer.blend_mode
    for a in range(0,layer.height,128):
        f=rgba[a:a+128];alpha=f[:,:,3]
        m=alpha==255
        assert ((alpha==0)|m).all()
        q=target[layer.top+a:layer.top+a+len(f),layer.left:layer.right]
        if mode==BlendMode.NORMAL:
            col=f[:,:,:3] if add is None else np.clip(f[:,:,:3].astype('i2')+add,0,255).astype('u1')
            np.copyto(q,col,where=m[:,:,None])
        else:
            assert mode in (BlendMode.LINEAR_BURN,BlendMode.LINEAR_DODGE)
            delta=f[:,:,:3].astype('i2')-(255 if mode==BlendMode.LINEAR_BURN else 0)
            out=np.clip(q.astype('i2')+delta,0,255).astype('u1')
            np.copyto(q,out,where=m[:,:,None])
def test(tag):
    t=spec(tag)
    file=dest(tag)
    doc=PSDImage.open(file)
    t0=time.time()
    sz=t['size']
    original=np.asarray(Image.open(texfile(tag)).convert('RGB'))
    assert (sz,sz)==doc.size
    assert np.array_equal(original,np.asarray(doc.topil(apply_icc=False).convert('RGB')))
    assert doc.image_resources.get_data(Resource.ICC_PROFILE)==PROFILE.read_bytes()
    assert len(doc)==len(t['groups'])+2
    full=np.zeros_like(original);edited=np.zeros_like(original)
    groups=[];layers=0;colors=0;hidden=0;selection=PROBE[tag];hits=[]
    for obj in doc.descendants():
        if obj.is_group():
            assert obj.blend_mode==BlendMode.PASS_THROUGH
            groups.append(obj.name)
            continue
        im=np.asarray(obj.topil(apply_icc=False).convert('RGBA'))
        if not obj.is_visible():
            hidden+=1
            fr=(IDS/(t['title']+'_ID.png')) if '分色' in obj.name else T/'UV线框'/(t['title']+'_UV.png')
            assert np.array_equal(im,np.asarray(Image.open(fr).convert('RGBA')))
            continue
        assert obj.opacity==255
        layers+=1
        paint(full,obj,im)
        if obj.name.startswith('底色'):colors+=1
        if isinstance(selection,dict):
            delta=None
            if obj.name.startswith('底色'):
                name=obj.parent.name.split(' · ',1)[-1]
                if name in selection:delta=selection[name]
                if '*发色' in selection and name not in ('小辫扎口','绕绳'):delta=selection['*发色']
                if delta:hits.append(name)
            paint(edited,obj,im,delta)
        elif obj.name in selection or obj.parent.name in selection:
            hits.append(obj.name if obj.name in selection else obj.parent.name)
        else:paint(edited,obj,im)
    changed=np.count_nonzero(np.any(edited!=full,-1))
    err=np.count_nonzero(np.any(full!=original,-1))
    assert colors==len(t['groups']) and hidden==2 and changed>0 and hits and err==0
    Image.fromarray(edited).save(texfile(tag,SAMPLES),compress_level=3)
    evidence=dict(file=file.name,bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),size=sz,groupCount=colors,stages=sum(len(g['stages']) for g in t['groups']),pixelLayersVisible=layers,hiddenReferences=hidden,previewDifferentPixels=0,channelCompositeDifferentPixels=err,editTest=selection,probeChangedPixels=changed)
    print(tag,'layers',layers,'preview and composition errors',err,'edit changed',changed,'pixels in',round(time.time()-t0,1),'s',flush=True)
    return evidence
if __name__=='__main__':
    log=[]
    for tag in sys.argv[1:] or sheets:
        log.append(test(tag));gc.collect()
    if len(log)==len(sheets):
        savejson(C/'PSD_原生图层回读.json',{'method':'psd-tools reads individual 8-bit layer channels and masks. Independent integer sRGB source-over and linear burn/dodge compositing, merged preview checked separately. Native Photoshop not tested.','files':log})

