"""Build native PSD layers from paint pass boundaries. Each group owns the bleed around its UV islands."""
from ink import *
import colorsys,gc,hashlib,csv,time
from PIL import ImageCms
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer,Group
from psd_tools.constants import Compression,Resource,Tag,SheetColorType,BlendMode
from psd_tools.psd.image_resources import ImageResource,ShortInteger
OUT=O/'分层贴图'; OUT.mkdir(exist_ok=True)
IDS=T/'部件选区'; IDS.mkdir(exist_ok=True)
LR=D/'passes'
PROFILE=OUT/'sRGB.icc'
if not PROFILE.is_file():PROFILE.write_bytes(ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
def spec(tag):return json.loads((LR/(tag+'.json')).read_text('utf8'))
def dest(tag):return OUT/(sheets[tag][1]+'_BaseColor.psd')
def makeids():
    rows=[];ix=0
    for tag in sheets:
        t=spec(tag);directory={i:g['name'] for g in t['groups'] for i in g['owners']}
        im=np.load(LR/(tag+'_owner.npy'))
        colors=[(0,0,0,0)]
        counts=np.bincount(im.ravel(),minlength=len(t['names'])+1)
        for i,p in enumerate(t['names']):
            h=(.052+ix*.618033988749895)%1;ix+=1
            rgb=tuple(round(u*255) for u in colorsys.hsv_to_rgb(h,[.55,.82,.71,.67][(ix//5)%4],[.96,.72,.84][ix%3]))
            rows.append([t['title'],i+1,directory[i],p,'#%02X%02X%02X'%rgb,*rgb,counts[i+1]])
            colors.append((*rgb,255))
        assert len(set(colors))==len(colors)
        Image.fromarray(np.array(colors,'u1')[im]).save(IDS/(t['title']+'_ID.png'))
    assert min(r[-1] for r in rows)>0 and len(set(r[4] for r in rows))==len(rows)
    with (IDS/'部件与颜色.csv').open('w',encoding='utf-8-sig',newline='') as file:
        w=csv.writer(file);w.writerow(['图集','图内序号','PSD 图层组','网格名称','色值','R','G','B','岛内像素数']);w.writerows(rows)
    print(len(rows),'meshes with UV selections')
def piece(s,res,c):
    x=s%res;y=s//res
    a=int(x.min());b=int(y.min())
    im=np.zeros((y.max()+1-b,x.max()+1-a,4),'u1')
    im[y-b,x-a,:3]=c
    im[y-b,x-a,3]=255
    return Image.fromarray(im),a,b
def generate(tag):
    t=spec(tag);stamp=time.time()
    sz=t['size'];label=t['title'];i=0
    psd=PSDImage.frompil(Image.open(texfile(tag)).convert('RGB'),compression=Compression.RLE)
    resources=psd.image_resources
    resources[Resource.ICC_PROFILE]=ImageResource(key=Resource.ICC_PROFILE,data=PROFILE.read_bytes())
    def label_obj(obj,title,mark,color=None):
        nonlocal i
        i+=1
        obj.name=title
        obj._record.name=mark+str(i).zfill(3)
        obj.tagged_blocks.set_data(Tag.LAYER_ID,i)
        if color:obj.sheet_color=color
        return obj
    def folder(parent,title,color=None,expand=False):
        f=Group.new(parent,'Set',open_folder=expand)
        f.blend_mode=BlendMode.PASS_THROUGH
        return label_obj(f,title,'Set_',color)
    def layer(parent,name,im,x=0,y=0,mode=BlendMode.NORMAL,color=None,vis=True,mark='Pass_'):
        record,channels=PixelLayer._build_layer_record_and_channels(im,'Paint',x,y,Compression.ZIP)
        obj=PixelLayer(parent,record,channels);parent.append(obj)
        obj.visible=vis;obj.blend_mode=mode
        return label_obj(obj,name,mark,color)
    layer(psd,'画布底色',Image.new('RGB',(sz,sz),tuple(t['background'])),color=SheetColorType.GRAY)
    colors=dict(zip(sheets,[SheetColorType.ORANGE,SheetColorType.GREEN,SheetColorType.VIOLET,SheetColorType.GREEN,SheetColorType.ORANGE,SheetColorType.GREEN,SheetColorType.BLUE,SheetColorType.YELLOW]))
    for j,g in enumerate(t['groups']):
        f=folder(psd,f'{j+1:02d} · '+g['name'],colors[tag],g['name'] in ('面部与耳朵','双眼虹膜','分缝刘海与颊发','开衫袖口与口袋','主仓与背垫','封面原绘','调色区','双手'))
        passes=np.load(LR/g['file'])
        s=passes['slots']
        first=passes['stage0']
        tone=np.array([np.bincount(first[:,i],minlength=256).cumsum().searchsorted(len(s)//2+1) for i in range(3)],'u1')
        if tag=='Hair' and len(g['stages'])>1:tone[:]=[234,192,172]
        if tag=='Face':tone[:]=[247,185,162]
        prior=tone
        layer(f,'底色  #%02X%02X%02X'%tuple(tone),*piece(s,sz,tone),color=SheetColorType.YELLOW,mark='Base_')
        for k,title in enumerate(g['stages']):
            current=passes['stage'+str(k)]
            delta=current.astype('i2')-prior
            prior=current
            pair=[]
            for sign,mode,mark in [(-1,BlendMode.LINEAR_BURN,'暗部'),(1,BlendMode.LINEAR_DODGE,'亮部')]:
                jx=(delta*sign>0).any(axis=1)
                if jx.any():pair.append((jx,sign,mode,mark))
            if not pair:continue
            group=folder(f,title) if len(pair)>1 else f
            for jx,sign,mode,mark in pair:
                z=np.maximum(delta[jx]*sign,0).astype('u1')
                if sign<0:z=255-z
                label=mark if len(pair)>1 else title
                layer(group,label,*piece(s[jx],sz,z),mode=mode)
        passes.close()
    aids=folder(psd,'选区参考 · 导出时隐藏',SheetColorType.RED,True)
    for place,suffix,text in [(IDS,'ID','部件分色 · 按色选区'),(T/'UV线框','UV','UV 边线')]:
        with Image.open(place/(t['title']+'_'+suffix+'.png')) as im:
            layer(aids,text,im.convert('RGBA'),color=SheetColorType.RED,vis=False,mark='Guide_')
    psd._update_record()
    records=psd._record.layer_and_mask_information.layer_info.layer_records
    active=next(i for i,record in enumerate(records) if record.name.startswith('Base_'))
    resources[Resource.LAYER_STATE_INFO]=ImageResource(key=Resource.LAYER_STATE_INFO,data=ShortInteger(active))
    with dest(tag).open('wb') as fp:psd._record.write(fp)
    print('PSD',tag,i,'entries',round(dest(tag).stat().st_size/1048576,2),'MiB',round(time.time()-stamp,2),'s',flush=True)
if __name__=='__main__':
    makeids()
    for tag in sys.argv[1:] or sheets:
        generate(tag);gc.collect()

