from paintfile import *
off={'Face':('刘海暖影',),'Eye':('主高光 · 双光点','下缘星点与反光'),'Hair':('樱粉反光与碎光',),'Pony':('薰衣草色挑染',),'Extra':('薰衣草色挑染',),'Cloth':('撞色横带与缝线',),'Lower':('指甲与甲面光点',)}
altDir=HOME/'切换';altDir.mkdir(exist_ok=True)
def digest(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def delta(ref,test):
    d=np.max(abs(ref.astype('i2')-test.astype('i2')),axis=2)
    return int((d>0).sum()),int(d.max())
def qc(tag):
    t0=time.perf_counter()
    psd=PSDImage.open(path(tag));spec=paintdata(tag);s=sheets[tag][0]
    assert psd.width==psd.height==s and psd.depth==8 and psd.has_preview()
    assert psd.image_resources.get_data(Resource.ICC_PROFILE)==profile.read_bytes()
    subs=[(folder.name,obj.name,obj.bbox) for folder in list(psd)[1:-1] for obj in folder]
    tones=[obj for folder in list(psd)[1:-1] for obj in folder if obj.is_group()]
    num_layers=sum(not obj.is_group() and obj.is_visible() and obj.parent!=psd for obj in psd.descendants())
    assert len(subs)==len(spec['stages'])
    assert all(g.blend_mode==BlendMode.PASS_THROUGH and len(g)==2 for g in tones)
    assert len(set(obj.layer_id for obj in psd.descendants()))==len(list(psd.descendants()))
    for (group,name,bbox),q in zip(subs,spec['stages']):
        x,y,w,h=q['rect']
        assert group==q['group'] and name==q['title'] and tuple(bbox)==(x,y,x+w,y+h),(name,q['title'],bbox,(x,y,x+w,y+h))
    ref=np.asarray(Image.open(texfile(tag)).convert('RGB'))
    raster=raster_psd(psd)
    d1=delta(ref,raster)
    d2=delta(ref,np.asarray(Image.open(path(tag)).convert('RGB')))
    d3=delta(ref,np.asarray(psd.topil(apply_icc=False).convert('RGB')))
    print(tag,'manual layer mix, Pillow, psd preview',d1,d2,d3,flush=True)
    assert d1[0]==d2[0]==d3[0]==0
    del raster
    for code,layer in zip(('ID','UV'),psd[-1]):
        assert not layer.is_visible()
        im=np.asarray(layer.topil(apply_icc=False).convert('RGBA'))
        expected=np.asarray(Image.open(O/'UV参考'/(sheets[tag][1]+'_'+code+'.png')).convert('RGBA'))
        assert not delta(expected,im)[0],code
        del im,expected
    clean=raster_psd(psd,skip=off[tag])
    count,peak=delta(ref,clean)
    assert count>50 and peak>1
    Image.fromarray(clean).save(texfile(tag,altDir),compress_level=3)
    print(tag,'hidden',off[tag],count,peak,'time',round(time.perf_counter()-t0,2),flush=True)
    savejson(C/(tag+'_psd.json'),dict(name=path(tag).name,sha256=digest(path(tag)),rgb_sha=digest(texfile(tag)),size=s,depth=8,profile='sRGB',groups=len(psd)-2,passes=len(subs),detail_layers=num_layers,split_light_pairs=len(tones),guides_off=2,guide_difference=0,reassembled_difference=d1[0],preview_difference=d2[0],psdpreview_difference=d3[0],switch_layers=off[tag],changed_pixels=count,largest_rgb_delta=peak))
def validate_flat(tag):
    t0=time.perf_counter()
    psd=PSDImage.open(path(tag));s=sheets[tag][0]
    ref=np.asarray(Image.open(texfile(tag)).convert('RGB'))
    from psd_tools.composite import composite
    bad=0;peak=0;rounded=0;float_peak=0.
    step=2048 if s<=2048 else 1024
    for y in range(0,s,step):
        color,shape,alpha=composite(psd,viewport=(0,y,s,y+step),force=True)
        assert alpha.min()>.99999
        piece=np.clip(color*255.,0.,255.)
        d,k=delta(ref[y:y+step],piece.astype('u1'))
        rounded+=delta(ref[y:y+step],np.rint(piece).astype('u1'))[0]
        float_peak=max(float_peak,float(np.max(abs(piece-ref[y:y+step]))))
        bad+=d;peak=max(peak,k)
        print(tag,y,'psd-tools recomposite',d,k,'rounded',rounded,'float',float_peak,'time',round(time.perf_counter()-t0,2),flush=True)
        del piece,color,alpha,shape;gc.collect()
    savejson(C/(tag+'_psdcomposite.json'),dict(sha256=digest(path(tag)),width=s,recomposed_pixels=s*s,truncated_difference=bad,truncated_peak=peak,rounded_difference=rounded,float_peak=float_peak))
if __name__=='__main__':
    tags=[k for k in sys.argv[1:] if k in sheets] or list(sheets)
    for tag in tags:
        if '--flat' in sys.argv:validate_flat(tag)
        else:qc(tag)
        gc.collect()
