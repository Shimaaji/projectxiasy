"""Load source PSDs in Blender, compare linear texture samples, test visibility switches on mesh. Never save this scene."""
from pathlib import Path
import sys,bpy,json,numpy as np
sys.path.insert(0,str(Path(__file__).parent))
import shoot as s
from shoot import C,W,O,sRGB
home=Path(sys.argv[-1]);folder=home/'分层源文件'
switched=home/'切换';renders=home/'近景';renders.mkdir(exist_ok=True)
materials=[mat for mat in bpy.data.materials if mat.use_nodes]
def check():
    evidence={}
    for path in sorted(folder.glob('*.psd')):
        image=bpy.data.images.load(str(path),check_existing=False)
        original=bpy.data.images.load(str(O/'贴图'/(path.stem+'.png')),check_existing=False)
        assert list(image.size)==list(original.size) and image.size[0]>1000
        assert image.colorspace_settings.name==original.colorspace_settings.name
        x=np.empty(len(image.pixels),dtype=np.float32);y=np.empty_like(x)
        image.pixels.foreach_get(x);original.pixels.foreach_get(y)
        assert np.isfinite(x).all()
        maximum=0.;count=0
        for k in range(0,len(x),262144):
            dv=abs(x[k:k+262144]-y[k:k+262144]);maximum=max(maximum,float(dv.max()));count+=int((dv>0.).sum())
        evidence[path.name]=dict(resolution=image.size[:],format=image.file_format,color=image.colorspace_settings.name,linear_samples=int(len(x)),difference=count,max_abs_linear_delta=maximum)
        print(path.name,evidence[path.name],flush=True)
        bpy.data.images.remove(image);bpy.data.images.remove(original)
        del x,y
    assert len(evidence)==7
    (C/'psd_in_blender.json').write_text(json.dumps(evidence,indent=1,ensure_ascii=False),'utf8')
def shots():
    v={
      '01':(-5.,1.,(.003,-.071,1.463),.358,1050,810),
      '02':(-6.,1.,(.051,-.105,1.411),.111,1050,810),
      '03':(-18.,12.,(.014,-.09,1.52),.323,1050,810),
      '04':(33.,5.,(.17,.005,1.333),.235,1050,810),
      '05':(166.,6.,(.004,.038,1.133),.658,1050,810),
      '06':(13.,5.,(.374,.006,.786),.141,1050,810)
    }
    nodes={}
    for m in materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and 'BaseColor' in n.image.name:
                nodes.setdefault(n.image.name[:2],[]).append(n)
    print('IDs',[(k,len(v)) for k,v in nodes.items()],flush=True)
    assert len(nodes)==6
    hair=[o for o in s.sc.objects if o.type=='MESH' and o.name[:2] in ('03','04','05','06')]
    assert len(hair)==31
    for tag,config in v.items():
        if tag=='01':
            for o in hair:o.hide_render=True
        original=nodes[tag][0].image
        s.render(tag+'_on',config,32,100,renders)
        off=bpy.data.images.load(str(switched/original.name),check_existing=False)
        for n in nodes[tag]:n.image=off
        s.render(tag+'_off',config,32,100,renders)
        for n in nodes[tag]:n.image=original
        if tag=='01':
            for o in hair:o.hide_render=False
if 'load' in sys.argv:check()
if 'shots' in sys.argv:shots()
