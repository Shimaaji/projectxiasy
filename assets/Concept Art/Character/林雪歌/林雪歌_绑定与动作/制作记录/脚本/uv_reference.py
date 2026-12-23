"""Per-piece vector UV lines at the measured pixel size, including a blank pass layout region."""
from base import *
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET
target=W/'道具UV';target.mkdir(parents=True,exist_ok=True)
data=np.load(D/'rig.npz')
specs=js(D/'rig.json')['rows']
size=2048
safe=(952,780,1580,1852)
def pix(uv):return np.array([0.,size])+uv*[size,-size]
def v2(a):return f'{a[0]:.2f} {a[1]:.2f}'
def wire(i):
    uv=np.rint(pix(data[f'{i}_uv'])*100.).astype('i')
    runs=Counter()
    for poly in uv:
        for j in range(4):
            a=tuple(poly[j-1]);b=tuple(poly[j]);runs[tuple(sorted([a,b]))]+=1
    def path(flag):
        return ''.join('M'+v2(np.array(a)/100.)+'L'+v2(np.array(b)/100.)for(a,b),num in runs.items()if (num==1)==flag)
    assert max(runs.values())==2
    edge=path(True);inside=path(False)
    return ('<g id="Part_%s"><title>%s</title>'%(i,escape(specs[i]['name']))+
        '<path d="'+inside+'" stroke="#3a93ac" stroke-width=".82" stroke-opacity=".68"/>'+
        '<path d="'+edge+'" stroke="#f36c3f" stroke-width="1.9"/></g>')
def svg(file,content):
    p=target/file
    p.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048" fill="none" stroke-linejoin="round">\n'+content+'\n</svg>','utf8')
    ET.parse(p)
for label,items in [('08_相机与背带_UV.svg',[85,86,87,88,91,93,94]),('09_证件与颈绳_UV.svg',[89,90,92])]:
    svg(label,'\n'.join(wire(i)for i in items))
# Verify the full rectangular editing region really lies on the front island with no slot or hole.
uv=pix(data['89_uv'][data['89_chart']==8])
check=Image.new('L',(2048,2048))
d=ImageDraw.Draw(check)
for poly in uv:d.polygon([tuple(p)for p in poly],fill=255)
x,y,a,b=safe
assert check.crop(safe).getextrema()==(255,255)
z=np.linalg.lstsq(np.c_[uv.reshape(-1,2),np.ones(uv.size//2)],data['89_v'][data['89_q'][data['89_chart']==8].flatten()]*1000.,rcond=None)[0]
assert z[0,0]>.08 and z[1,2]<-.08
svg('09_卡面内容区.svg',f'<defs><clipPath id="pass"><rect x="{x}" y="{y}" width="{a-x}" height="{b-y}"/></clipPath></defs><g id="Card_content" clip-path="url(#pass)"><title>证件正面内容</title></g><g id="Hide_before_export"><title>输出前隐藏</title><rect x="{x}" y="{y}" width="{a-x}" height="{b-y}" stroke-width="3" stroke-dasharray="10 8" stroke="#00766c"/></g>')
mask=Image.new('L',(2048,2048))
ImageDraw.Draw(mask).rectangle((x,y,a-1,b-1),fill=255)
mask.save(target/'09_正面内容蒙版.png')
savejson(A/'卡面坐标.json',dict(source='LXG_09_证件与颈绳.png',uv_chart=8,origin='top left',origin_xy=[x,y],size_wh=[a-x,b-y],inside_face=True,uv_xy_to_world_mm=z))
print('UVs',list(p.name for p in target.iterdir()))
