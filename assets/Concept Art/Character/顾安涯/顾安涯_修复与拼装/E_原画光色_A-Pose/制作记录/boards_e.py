"""Layout the original plate and the aligned Blender renders at identical scale in a local Edge instance."""
from paths import *
from playwright.sync_api import sync_playwright
import html
EDGE=os.environ.get('EDGE_EXE','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
TITLE='顾安涯_E_转面与对照.html'
front=[PIC/'原画参考'/'顾安涯_全身A-Pose_正面.png',PIC/'上版'/'细节'/'01 正面.png',PIC/'细节'/'01 正面.png']
css="""
*{margin:0;box-sizing:border-box}
body{font:16px/1.25 'Microsoft YaHei UI','Microsoft YaHei',sans-serif;color:#233a36;background:#f6f4ef}
header{display:flex;align-items:center;height:72px;padding:0 26px;gap:18px;color:#fbf9f0;background:#203f39}
header b{font-size:26px;letter-spacing:4px}header .tag{font-size:18px;color:#f3e6c2;padding-left:20px;letter-spacing:1px;border-left:1px solid #8f9e83}header strong{margin-left:auto;font:600 14px/1.1 'Segoe UI';letter-spacing:3px;color:#c3cfc5}
main{display:flex;background:#d6d5ce;gap:1px}section{position:relative;background:#fff}section div{overflow:hidden;position:relative}section p{padding:13px 20px 12px;display:flex;gap:14px;background:#edebe5;font-weight:600;align-items:baseline;font-size:18px;border-bottom:1px solid #d6d5ce}
section p i{font:600 14px 'Segoe UI';letter-spacing:1.5px;color:#6a7970}section:last-child p{background:#d8e3da;color:#154238}
img{position:absolute;max-width:none;height:auto}
footer{height:52px;display:flex;align-items:center;padding:0 25px;border-top:1px solid #d5d5cd;font-size:15px;color:#59695f;background:#f5f3ee;gap:24px}footer i{width:13px;height:13px;display:inline-block;margin-right:8px;vertical-align:-1px}
"""
def layout(pg,head,name,crop,w,caption,spec=front,labels=None):
 if not labels:labels=[('REF','设定图'),('B','早期修订'),('E','当前模型')]
 x,y,span,h=crop
 scale=w/span;height=round(h*scale)
 layout='<style>'+css+'</style><header><b>顾安涯</b><span class="tag">'+head+'</span><strong>SCHOOL UNIFORM　 /　 A-POSE</strong></header><main>'
 for item,(id,label) in zip(spec,labels):
  p=item
  ox,oy,iw=-x*scale,-y*scale,941*scale
  if isinstance(item,tuple):
   p,k,ax,ay,itemW=item
   ox,oy,iw=(ax-x)*scale,(ay-y)*scale,itemW*k*scale
  assert p.is_file(),p
  layout+=f'<section><p><i>{id}</i>{label}</p><div style="width:{w}px;height:{height}px"><img src="{p.as_uri()}" style="left:{ox}px;top:{oy}px;width:{iw}px"></div></section>'
 layout+='</main><footer>'+caption+'</footer>'
 pg.set_viewport_size(dict(width=(w+1)*len(spec)-1,height=height+154))
 pg.set_content(layout)
 pg.evaluate("async()=>{await Promise.all([...document.images].map(i=>i.decode()))}")
 pg.screenshot(path=str(PIC/(name+'.png')),full_page=True)
def make(pg):
 pg.goto(PIC.as_uri()+'/')
 layout(pg,'正面校对　／　脸、颈部与肩线','01_正面近景',(282.5,19,376,400),510,'按同一张全身设定图取景。两版模型使用相同的正交相机，未单独缩放头部。')
 layout(pg,'正面校对　／　全身','02_正面全身',(0,0,941,1672),528,'从头顶到鞋底采用统一比例，原画边缘的彩色轮廓光也保留在图中。')
 layout(pg,'正面校对　／　领口、徽章与衣摆','03_校服上身',(233.5,276,474,543),530,'同一正面相机局部。留意衣领高度、侧发落点、校徽位置和外套下摆。')
 layout(pg,'正面校对　／　裙褶、膝盖与鞋袜','04_裙摆鞋袜',(238.5,741,464,925),480,'同一正面相机局部。原画的斜向光斑和袜口高度作为对照。')
 s=readj(D/'06_设定图对照.json')['versions']
 sub=[PIC/'轮廓'/(c+'版与设定.png') for c in 'BE']
 labs=[(c,'轮廓交并比　%.1f%%'%(s[c]['scores']['32']['IoU']*100)) for c in 'BE']
 legend=''.join('<span><i style="background:#'+col+'"></i>'+name+'</span>' for name,col in [('重合','2A433E'),('只在设定图中','4796CF'),('只在模型中','DD6F3D')])
 layout(pg,'正投影轮廓　／　全身','05_正面轮廓',(0,0,941,1672),590,legend+'<span style="margin-left:auto">该数值只衡量正面剪影轮廓</span>',sub,labs)
 for j,(title,yaw,source,crop,desc) in enumerate([
   ('侧面发束','03 左侧','侧面',(84,3,200,335),'辅助侧面图按身高对齐，原图的视角略斜。注意耳前长束与翻领之间的距离、肩后发量及腰背间隙。'),
   ('背面发束','04 背面','背面',(75,5,198,339),'正背视图。保留大束之间的遮挡，外侧细发和内层分梢错开。')]):
  side=j==0;k=(615 if side else 612)/2376
  specs=[(PIC/'原画参考'/('顾安涯_全身A-Pose_'+source+'.png'),1.,0.,0.,352)]
  for d in [PIC/'上版'/'细节',PIC/'细节']:
   specs.append((d/(yaw+'.png'),k,(170 if side else 174.5)-(631 if side else 728)*k,(14 if side else 15)-72*k,1456))
  layout(pg,'发量校对　／　'+source,'0'+str(6+j)+'_'+title,crop,460,desc,specs,[('REF','辅助设定'),('B','早期修订'),('E','当前模型')])
 layout(pg,'局部校对　／　五官和鬓发','08_五官与鬓发',(332.5,109,276,214),514,'同一张全身设定图局部。D 和 E 共用同一形体。对照眉上散影、鬓发明暗及下颌转折。',[front[0],PIC/'D版'/'细节'/'01 正面.png',front[2]],[('REF','设定图'),('D','基础光色'),('E','当前模型')])
if __name__=='__main__':
 with sync_playwright() as p:
  r=p.chromium.launch(executable_path=EDGE,headless=True)
  t=r.new_page(device_scale_factor=1.3)
  make(t);r.close()
