"""Layout the original plate and the aligned Blender renders at identical scale in a local Edge instance."""
from paths import *
from playwright.sync_api import sync_playwright
import html
EDGE=os.environ.get('EDGE_EXE','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
TITLE='顾安涯_F_转面与对照.html'
front=[PIC/'原画参考'/'顾安涯_全身A-Pose_正面.png',PIC/'同机位'/'E_全身.png',PIC/'细节'/'01 正面.png']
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
 if not labels:labels=[('REF','设定图'),('E','上版'),('F','修订版')]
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
 for t,n,c,w,capt in [
  ('正面 · 眉眼与鬓角','10_正面设定与模型',(300,12,341,337),691,'三图按同一正交构图排列，脸型与五官沿用 E，额前投影按新刘海重算。'),
  ('校服 · 正面','11_全身设定与模型',(0,0,941,1672),694,'中分长束落到胸前，独立刘海止于眼周与脸颊。全身沿用原有 A 姿和校服。'),
  ('肩颈 · 长束落点','12_肩颈与长束',(243,187,455,388),666,'对照颊侧短束、衣领前后的遮挡，以及长束落点。'),
 ]:layout(pg,t,n,c,w,capt)
if __name__=='__main__':
 from geometry_boards import htmlpage,columns,snap
 import shutil
 L=PIC/'同机位'
 L.mkdir(parents=True,exist_ok=True)
 def move(src,p):
  if src.exists():shutil.copyfile(src,p)
  assert p.exists(),p
 keys='crown,profile,profileR,angle,other,front,ridge,ridgeL,fronttop,bust,left,right,rear,three,threeR,tips,fore,head,part'.split(',')
 names='正面,左侧,右侧,左前,右前,胸前,发际,发际斜面,发顶,半身,左侧全发,右侧全发,后发,后左,后右,发梢,颈侧,俯视,耳后'.split(',')
 for a,t in zip(keys,names):
  for k,v in [('FINAL','F'),('PRIOR','E')]:move(TEMP/'render'/(k+'_'+a+'.png'),L/(v+'_'+t+'.png'))
 move(GU/'顾安涯_修复与拼装'/'E_原画光色_A-Pose'/'对照'/'细节'/'01 正面.png',L/'E_全身.png')
 with sync_playwright() as ph:
  b=ph.chromium.launch(executable_path=EDGE,headless=True);pg=b.new_page();make(pg);b.close()
 def shots(tag,names):return [L/(tag+'_'+k+'.png') for k in names]
 for row,head,sub,bottom,name in [
  (['正面','左前','左侧'],'刘海、鬓角与中分长束','正面看刘海与中分的落差，转到侧面看贴脸短束收尖的位置。','<p>保留脸颊两侧细短的鬓角。中分长束从外侧经过耳前，落在衣领外。</p><b>Cycles · 正交</b>','05_上色近景'),
  (['正面','左侧','右侧'],'前额轮廓与明暗','上排为 E 版，下排为 F 版。两排的观察角度、灯光方向和曝光相同。','<p>两侧亮度差来自场景里设定的主光方向。</p><b>上 E　下 F</b>','06_上色前后'),
  (['左前','左侧全发','后发','后右'],'前后层次与发尾','上排为 E 版，下排为 F 版。对照发束过肩的走势、后发的交叠和下段分叉。','<p>长束仍由完整封闭网格组成，小分梢可以单独编辑。</p><b>上 E　下 F</b>','07_整发前后'),
  (['发际','发际斜面','发顶'],'中分根部','先看前额双拱的厚度，再看它从侧上方过渡到头顶的方式。','<p>上排为 E 版，下排为 F 版。</p><b>上 E　下 F</b>','08_发际前后')]:
  specs=[]
  for k in (['F']if name.startswith('05')else ['E','F']):
   for t in row:specs.append((t,k+' 版','f' if k=='F' else '',shots(k,[t])))
  extra='main{grid-template-columns:repeat('+str(len(row))+',minmax(0,1fr))}article{height:100%;background:#f5f3ee;align-content:stretch;grid-template-rows:auto 1fr} article img{height:100%;object-fit:contain;background:#f5f3ee}'
  snap(PIC/(name+'.png'),1970 if len(row)==3 else 2110,htmlpage(head,sub,columns(specs),bottom,extra))