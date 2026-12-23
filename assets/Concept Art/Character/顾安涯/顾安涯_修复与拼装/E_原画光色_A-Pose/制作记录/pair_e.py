"""Aligned A-pose checks. Only the browser layout and the scales below are used for the two views."""
from boards_e import *
headlabels=[(41,'发顶'),(211.5,'眼睛'),(263.5,'唇线'),(292.5,'下巴'),(338,'衬衫扣'),(464,'校徽'),(542,'外套扣')]
fulllabels=[(41,'发顶'),(211.5,'眼睛'),(338,'衬衫扣'),(464,'校徽'),(542,'上扣'),(630,'下扣'),(839,'发尾'),(894,'指尖'),(983,'裙摆'),(1628,'鞋底')]
def card(pg,close):
 w=552 if close else 528
 x,y,span,h=(267.5,18,406,559) if close else (0,0,941,1672)
 z=w/span;hh=round(h*z);gw=92
 bg='#f0f0e8'; label='头发、五官与肩颈' if close else '全身轮廓与比例'
 content=f"""<meta charset="utf-8"><style>
 *{{margin:0;box-sizing:border-box}}body{{background:{bg};font:16px/1.2 'Microsoft YaHei UI','Microsoft YaHei',sans-serif;color:#1e3d34}}
 main{{display:grid;grid-template-columns:{w}px {gw}px {w}px}}.frame{{position:relative;overflow:hidden;height:{hh}px;background:#fff}}
 img{{position:absolute;height:auto;left:{-x*z}px;top:{-y*z}px;width:{941*z}px}}
 aside{{position:relative;border-left:1px solid #deded6;border-right:1px solid #d6d8cd}}
 .scale{{position:absolute;transform:translateY(-50%);display:flex;align-items:center;left:-17px;right:-17px;z-index:1;font-size:15px;font-weight:500;letter-spacing:1.5px;line-height:22px;color:#385449}}
 .scale:before,.scale:after{{content:"";height:1px;flex:1;background:#819384}}
 .scale:before{{margin-right:7px}}.scale:after{{margin-left:7px}}
 header,footer{{height:60px;display:flex;align-items:center;gap:22px;padding:0 23px}}
 header{{background:#1b3832;color:#f6f6ef}}b{{font-size:24px;letter-spacing:3px}}header span{{color:#efd9a8;letter-spacing:1.5px;font-size:17px;border-left:1px solid #82938c;padding-left:19px}}
 strong{{font:600 13px 'Segoe UI';letter-spacing:2.6px;margin-left:auto;color:#c2d1c7}}
 h3{{display:flex;align-items:center;gap:13px;height:46px;padding-left:23px;background:#eceae4;letter-spacing:1px;font-size:18px;border-bottom:1px solid #deded5}}
 h3 i{{color:#697d71;font:600 13px 'Segoe UI';letter-spacing:2px}}h3:last-of-type{{background:#d9e4db}}
 .ref{{font-size:13px;font-weight:500;display:flex;align-items:center;justify-content:center;color:#607568;letter-spacing:1px;border-bottom:1px solid #d9dcd2}}
 footer{{border-top:1px solid #dbdcd2;font-size:15px;background:#f5f4ee;height:50px;color:#50645a}}footer span{{color:#607569;margin-left:auto;font:600 13px 'Segoe UI';letter-spacing:2px}}
 </style><header><b>顾安涯</b><span>{label}</span><strong>SCHOOL UNIFORM　 /　 A-POSE</strong></header>
 <main><h3><i>REF</i>正面设定图</h3><div class="ref">高度参照</div><h3><i>E</i>模型正面渲染</h3>
 <div class="frame"><img src="{front[0].as_uri()}"></div><aside>"""
 for row,title in (headlabels if close else fulllabels):
  content+=f'<div class="scale" style="top:{(row-y)*z}px">{title}</div>'
 content+=f"""</aside><div class="frame"><img src="{front[2].as_uri()}"></div></main>
 <footer>两图按全身比例对齐。中间刻度标示相同高度，便于目测细节。<span>FRONT　/　{'01' if close else '02'}</span></footer>"""
 pg.set_viewport_size(dict(width=2*w+gw,height=hh+156))
 pg.set_content(content);pg.evaluate("async()=>{await Promise.all([...document.images].map(i=>i.decode()))}")
 pg.screenshot(path=str(PIC/('10_正面设定与模型.png' if close else '11_全身设定与模型.png')),full_page=True)
if __name__=='__main__':
 with sync_playwright() as p:
  r=p.chromium.launch(executable_path=EDGE,headless=True)
  t=r.new_page(device_scale_factor=1.5)
  t.goto(PIC.as_uri()+'/')
  for close in [True,False]:card(t,close)
  r.close()
