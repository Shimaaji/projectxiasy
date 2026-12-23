"""Layered sources for the seven texture atlases, with independently removable detail passes."""
from paintbake import *
from PIL import ImageCms
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import Compression,Resource,Tag,SheetColorType,BlendMode
from psd_tools.psd.image_resources import ImageResource,ShortInteger
from itertools import groupby
OUT=HOME/'分层源文件'; OUT.mkdir(exist_ok=True)
profile=HOME/'sRGB.icc'
if not profile.exists():profile.write_bytes(ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
def paintdata(tag):return json.loads((LR/(tag+'.json')).read_text('utf8'))
def path(tag,where=OUT):return where/(sheets[tag][1]+'_BaseColor.psd')
def merge(canvas,layer,left,top):
    h,w=layer.shape[:2]
    for y in range(0,h,256):
        window=canvas[top+y:top+min(y+256,h),left:left+w]
        q=layer[y:y+256].astype('uint16')
        a=q[:,:,3:4]
        window[:]=((q[:,:,:3]*a+window.astype('uint16')*(255-a)+127)//255).astype('u1')
PAINT_LIGHT={
  '双颊暖色与下颌','眼周底色','腮红笔触与光点','鼻尖与高光','唇色与下巴反光','内眼角与眼眶边',
  '放射纹与下部透光','睑下明暗与内眼角','上睑阴影',
  '顺发纹与细丝高光','根部遮蔽与绺间反光','发束连接的柔化',
  '外套明暗与遮蔽','帽肩与内衬遮蔽','边缘遮蔽','褶间明暗与腰部遮蔽','织物肌理',
  '下摆双折边','前袖和袖口上方折痕','披肩下的过渡阴影','后袖折返光','门襟与口袋上方省道',
  '肩线张力与帽檐下的折痕','褶侧反光与上沿渐变','膝盖与小腿高光','袜沿与裙摆下的过渡','袜褶阴影',
  '手掌遮蔽与指尖暖色','指间折痕与指节','表面反光与纹理','皮革接缝遮蔽'
}
def light_layers(canvas,layer,left,top):
    # The original stack is quantized after every stroke. Keep the byte differences as
    # native additive light and burn layers to preserve changes made to the base paint.
    h,w=layer.shape[:2]
    region=canvas[top:top+h,left:left+w]
    dv=np.empty((h,w,3),dtype='i2')
    for row in range(0,h,128):
        win=region[row:row+128]
        before=win.astype('i2')
        merge(win,layer[row:row+128],0,0)
        dv[row:row+128]=win.astype('i2')-before
    groups=[]
    for sign,mode,title in [(-1,BlendMode.LINEAR_BURN,'暗部'),(1,BlendMode.LINEAR_DODGE,'亮部')]:
        ink=np.empty((h,w,4),'u1')
        for i in range(0,h,256):
            block=ink[i:i+256]
            col=np.maximum(0,dv[i:i+256]*sign).astype('u1')
            block[:,:,:3]=col if sign>0 else 255-col
            block[:,:,3]=np.any(col>0,axis=2).astype('u1')*255
        x0,y0,width,height=cv2.boundingRect(ink[:,:,3].copy())
        if width*height:groups.append((ink[y0:y0+height,x0:x0+width].copy(),x0+left,y0+top,mode,title))
        del ink
    return groups
def blend_all(dst,layer,left,top,mode):
    if mode==BlendMode.NORMAL:
        merge(dst,layer,left,top);return
    h,w=layer.shape[:2];target=dst[top:top+h,left:left+w]
    assert mode in (BlendMode.LINEAR_DODGE,BlendMode.LINEAR_BURN)
    for i in range(0,h,128):
        rgb=layer[i:i+128,:,:3].astype('i2')
        region=target[i:i+128]
        alpha=layer[i:i+128,:,3]
        assert not np.any((alpha!=255)&(alpha!=0))
        sign=rgb if mode==BlendMode.LINEAR_DODGE else rgb-255
        region[:]=np.clip(region.astype('i2')+np.where((alpha>0)[:,:,None],sign,0),0,255)
def raster_psd(psd,skip=(),check=True):
    canvas=np.zeros((psd.height,psd.width,3),'u1')
    for g in psd.descendants():
        if g.is_group() or not g.is_visible() or g.name in skip or g.parent.name in skip:continue
        assert g.opacity==255
        layer=np.asarray(g.topil(apply_icc=False).convert('RGBA'))
        blend_all(canvas,layer,g.left,g.top,g.blend_mode)
    return canvas
def make(tag):
    t0=time.perf_counter()
    spec=paintdata(tag)
    size=spec['size'];name=sheets[tag][1]
    canvas=np.full((size,size,3),spec['background'],np.uint8)
    for entry in spec['stages']:
        x,y,w,h=entry['rect'];lay=np.load(LR/entry['path'],mmap_mode='r')
        merge(canvas,lay,x,y)
    ref=np.asarray(Image.open(texfile(tag)).convert('RGB'))
    d=np.max(abs(canvas.astype('i2')-ref.astype('i2')),axis=2)
    print(tag,'composite differing pixels',int((d>0).sum()),'max',d.max(),flush=True)
    assert not d.any(),tag
    psd=PSDImage.frompil(Image.fromarray(canvas),compression=Compression.RLE)
    ir=psd.image_resources
    ir[Resource.ICC_PROFILE]=ImageResource(key=Resource.ICC_PROFILE,data=profile.read_bytes())
    counter=0
    def ID(obj,mark):
        nonlocal counter
        counter+=1
        obj._record.name=mark+str(counter).zfill(3)
        obj.tagged_blocks.set_data(Tag.LAYER_ID,counter)
        return obj
    def put(group,label,im,x=0,y=0,vis=True,color=SheetColorType.NO_COLOR):
        record,channels=PixelLayer._build_layer_record_and_channels(im,'Paint',x,y,Compression.ZIP)
        obj=PixelLayer(group,record,channels)
        group.append(obj);obj.name=label
        ID(obj,'Color_' if vis else 'Ref_')
        obj.visible=vis
        if color:obj.sheet_color=color
        return obj
    put(psd,'画布底色',Image.new('RGB',(size,size),tuple(spec['background'])),color=SheetColorType.GRAY)
    colors={'Face':SheetColorType.ORANGE,'Hair':SheetColorType.GREEN,'Eye':SheetColorType.BLUE,'Pony':SheetColorType.VIOLET,'Extra':SheetColorType.VIOLET,'Lower':SheetColorType.ORANGE,'Cloth':SheetColorType.GREEN}
    priority={'刘海暖影','樱粉反光与碎光','薰衣草色挑染','撞色横带与缝线','主高光 · 双光点','指甲与甲面光点','袖口罗纹与缝线'}
    work=np.full((size,size,3),spec['background'],np.uint8)
    for i,(namegroup,parts) in enumerate(groupby(spec['stages'],lambda row:row['group'])):
        expand=namegroup.startswith(('02 · 刘海','03 · 披肩','01 · 肤色','02 · 虹膜','02 · 独立')) or tag=='Extra'
        folder=ID(psd.create_group(name=namegroup,open_folder=expand),'Group_')
        folder.sheet_color=colors[tag]
        for stage in parts:
            x,y,w,h=stage['rect'];layer=np.load(LR/stage['path'],mmap_mode='r')
            title=stage['title']
            if title in PAINT_LIGHT:
                pair=light_layers(work,layer,x,y)
                assert pair
                sub=folder
                if len(pair)>1:
                    from psd_tools.api.layers import Group
                    sub=ID(Group.new(folder,'Layer',open_folder=False),'Tone_')
                    sub.name=title
                    sub._record.name='Tone_'+str(counter)
                    sub.blend_mode=BlendMode.PASS_THROUGH
                for tone,left,top,mode,label in pair:
                    key=label if len(pair)>1 else title
                    obj=put(sub,key,Image.fromarray(tone),left,top)
                    obj.blend_mode=mode
                del tone,pair
            else:
                merge(work,layer,x,y)
                put(folder,title,Image.fromarray(layer),x,y,color=SheetColorType.YELLOW if title in priority else SheetColorType.NO_COLOR)
    assert np.array_equal(work,canvas)
    del work
    aids=ID(psd.create_group(name='绘制参考 · 导出前隐藏',open_folder=True),'Guides_')
    aids.sheet_color=SheetColorType.RED
    for suffix,title in [('ID','部件 ID · 按颜色选区'),('UV','UV 线框 · 红色为岛边界')]:
        with Image.open(O/'UV参考'/(name+'_'+suffix+'.png')) as a:
            put(aids,title,a.convert('RGBA'),vis=False,color=SheetColorType.RED)
    psd._update_record()
    records=psd._record.layer_and_mask_information.layer_info.layer_records
    active=next(i for i,record in enumerate(records) if i>0 and record.name.startswith('Color_'))
    ir[Resource.LAYER_STATE_INFO]=ImageResource(key=Resource.LAYER_STATE_INFO,data=ShortInteger(active))
    with path(tag).open('wb') as file:psd._record.write(file)
    print('PSD',tag,'layers',len(spec['stages']),'bytes',path(tag).stat().st_size,'time',round(time.perf_counter()-t0,2),flush=True)
if __name__=='__main__':
    for tag in (sys.argv[1:] or list(sheets)):
        make(tag);gc.collect()
