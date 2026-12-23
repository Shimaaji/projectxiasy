"""Lay out the orthographic Cycles stills. No paint-over, enlargement of limbs or background erasing."""
from catalog_i import *
import json,numpy as np
from playwright.sync_api import sync_playwright
T=stage();OUT=release()/'对照'
colors=['#146053','#c28230']
def image(p,cl=''):
 path=T/(p+'.png')
 assert path.exists()
 return f'<img class="{cl}" src="{path.as_uri()}">'
def pic(k,f,c):return image(f'rush/{k}/{c}_{f:04}')
def metadata(m,u):
 return '<header><span class="id"><b></b>顾安涯</span><h1>'+m+'</h1><span class="sub">'+u+'</span></header>'
def intro():
 names=[('walk',1,'A','左脚落跟'),('run',9,'B','双脚腾空'),('stop',57,'B','回身换重心'),('cut',58,'A','左转后蹬地'),('link',135,'A','压低重心')]
 body=metadata('步行、跑步与回身','动作集　 I　 /　 30 帧每秒')
 body+='<div class="series">'
 for j,(k,f,c,action)in enumerate(names):
  body+=f'<article><div class="scene">{pic(k,f,c)}</div><div class="legend"><div class="line"><i>{j+1:02}</i> {CN[k]}</div><div class="detail"><strong>F {f:03}</strong>{action}</div></div></article>'
 return body+'</div><footer><span>01、02 可循环，另有原地版</span><span>03 向右回身约 180°　 /　04 向左转约 90°　 /　05 从步行连贯过渡到急停</span></footer>'
def closeup(label):
 left=label=='sleeve'
 f=15 if left else 7
 gap=json.loads((T/'all_run.json').read_text('utf-8'))[(f-1)*16]['pairs'][0 if left else 1][0]
 head='发束与衣袖' if left else '裙摆与大腿'
 cause='肘部后摆，衣袖穿进长发' if left else '膝盖前送，大腿穿过前裙褶'
 fix='外层随肘部抬起，内层沿肩背滑过' if left else '受力的裙褶向前抬，邻近褶片一起展开'
 body=metadata(head,'02　轻快跑步　　 /　　 F '+f'{f:03}')
 body+='<div class="pair">'
 for j,p in enumerate(['lines_run_'+label,f'proof/I/run/{label}_{f:04}']):
  title='I　修正后' if j else 'H　原绑定套用同一动作'
  desc=fix if j else cause
  body+=f'<section><div class="mid"><span>{title}</span>{desc}</div><div class="zoom">{image(p)}</div></section>'
 note='发束与袖臂' if left else '裙褶与腰腿'
 body+='</div><footer><span><em></em>橙线是三角面的交线投影，包含被遮挡的位置</span><span>同帧同机位　 /　修正后'+note+f'最近间距　<b>{gap:.2f} mm</b></span></footer>'
 return body
def return_flow():
 # Compare signed changes with the final pose, in two anatomical frames.
 path=T/'all_stop_motion.npz'
 d=np.load(path if path.is_file()else T/'accept_stop_motion.npz')
 y=d['a']
 dy=np.column_stack([y[:,:3,1].mean(1),y[:,3:21,1].mean(1)])
 t=d['f'];mask=t>=37;dy=dy[mask]-dy[-1];t=t[mask]
 body=metadata('急停后的回摆','03　急停回身　　/　　侧面跟拍')
 frames=[(41,'制动'),(50,'右跟换向'),(57,'转体'),(66,'回摆'),(78,'收势'),(112,'回落')]
 body+='<div class="seq">'+''.join('<article><div class="scene">'+pic('stop',f,'A')+'</div><div class="cap"><strong>F '+f'{f:03}</strong>{name}</div></article>'for f,name in frames)+'</div>'
 body+='<div class="plotname">相对收势的前后位移　<span>毫米，向后为正</span><u></u><div><i></i>发尾相对上身</div><div><i></i>裙摆相对骨盆</div></div>'
 w,h=1780,270
 x=lambda f:120+(f-37)/(118-37)*(w-158)
 a=lambda val:16+(131.-val)*1.02
 s=f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
 for v in [120,60,0,-60]:
  H=a(v)
  s+=f'<text x="98" y="{H+7}" text-anchor="end">{v}</text><path d="M 118 {H} H {w-38}" stroke="#{"a7ada0" if not v else "e1e0d7"}"/>'
 for f,label in frames+[(92,'')]:
  X=x(f)
  s+=f'<path d="M {X} 18 V 220" stroke="#d4d7d0" stroke-dasharray="5,6"/><text x="{X}" y="251" text-anchor="middle">{f}</text>'
 for j,clr in enumerate(colors):
  points=' '.join(f'{x(f):.2f},{a(v):.2f}' for f,v in zip(t,dy[:,j]))
  s+=f'<polyline fill="none" points="{points}" stroke="{clr}" stroke-width="4"/>'
  for f,_ in frames:
   s+=f'<circle cx="{x(f)}" cy="{a(dy[np.where(t==f)[0][0],j])}" r="6" fill="{clr}" stroke="#fbfaf6" stroke-width="2"/>'
 body+='<div class="curve">'+s+'<text x="1776" y="251" text-anchor="end">帧</text></svg></div>'
 body+='<footer><span>发尾取左、中、右三组的平均值，裙摆取 18 道褶片底边的平均值。</span><span>两条曲线都以第 118 帧为零点</span></footer>'
 return body
style="""
*{box-sizing:border-box}body{margin:0;background:#f8f7f1;color:#192f29;font-family:"Microsoft YaHei",sans-serif;font-weight:500;overflow:hidden}
header,footer,.line,.cap,.mid,.plotname,.plotname>div{display:flex;align-items:center}
header{padding:0 58px;height:126px;background:#172e27;color:#fffdf6}
.id{font-weight:600;color:#f1d29b;letter-spacing:.12em;font-size:32px;display:flex;align-items:center}
.id b{background:#dfb269;height:40px;width:5px;margin-right:22px}h1{font-size:42px;margin:0 0 0 43px;letter-spacing:.03em;line-height:1.25}
.sub{margin-left:auto;color:#d0dbd1;font-size:24px;letter-spacing:.035em}
footer{justify-content:space-between;height:83px;padding:0 55px;background:#e7eae0;color:#354e44;font-size:22px}
footer b{font-size:28px;font-weight:700;color:#175b4c}
.series,.pair,.seq{display:grid;grid-template-columns:358fr 438fr 358fr 392fr 374fr}
article,section{min-width:0}article+article,section+section{border-left:1px solid #deded6}
.scene,.zoom{overflow:hidden;display:flex;align-items:center;justify-content:center;background:#f5f3ee}
.scene{height:590px}.scene img{height:100%;flex:none}
.legend{padding:24px 0 27px 42px;border-top:2px solid #bebfac}
.line{font-weight:700;font-size:31px;gap:14px;line-height:1.33}.line i{font:italic 35px Georgia;color:#966121}
.detail{padding-top:11px;color:#596961;font-size:23px}
strong{font:600 21px Consolas;margin-right:15px;color:#83603a}
.pair{grid-template-columns:repeat(2,1fr)}
.zoom img{width:100%}
.mid{padding:0 35px;font-size:24px;height:100px;justify-content:space-between;color:#4c6157}
.mid span{font-weight:700;color:#192f29;font-size:28px}section+section .mid span{color:#11705c}
em{display:inline-block;height:5px;width:38px;background:#ed582c;border-radius:4px;margin:0 15px 7px 0}
.seq{grid-template-columns:repeat(6,1fr)}.seq .scene{height:526px}
.cap{height:73px;justify-content:center;line-height:1;font-weight:bold;font-size:25px;border-top:1px solid #dadace}
.plotname{margin:0 55px;padding:34px 0 12px 10px;border-top:1px solid #cccdc3;font-size:26px;font-weight:700}
.plotname span,.plotname>div{font-size:22px;font-weight:500;color:#526357}
.plotname u{flex:1}.plotname i{display:inline-block;width:37px;height:5px;margin:0 14px 0 40px;background:#146053}
.plotname>div+div i{background:#c28230}
.curve{text-align:center;padding:0 0 22px}svg text{font:21px "Microsoft YaHei";fill:#556559}
"""
def build():
 OUT.mkdir(exist_ok=True,parents=True)
 jobs=[('00_动作一览',intro()),('01_发束与衣袖',closeup('sleeve')),('02_裙摆与大腿',closeup('hem')),('03_急停回摆',return_flow())]
 with sync_playwright()as pl:
  b=pl.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-component-update'])
  p=b.new_page(viewport={'width':1920,'height':1400})
  for name,body in jobs:
   path=T/(name+'.html');path.write_text('<!doctype html><meta charset="UTF-8"><style>'+style+'</style><main>'+body+'</main>','utf-8')
   p.goto(path.as_uri())
   p.evaluate('Promise.all([...document.images].map(e=>e.decode()))')
   assert p.evaluate('[...document.querySelectorAll("article,section,footer")].every(e=>e.getBoundingClientRect().right<1921&&e.scrollWidth<=e.clientWidth+1)'),name
   print(name,p.locator('main').bounding_box(),flush=True)
   p.locator('main').screenshot(path=str(OUT/(name+'.png')),timeout=15000)
  b.close()
if __name__=='__main__':build()
