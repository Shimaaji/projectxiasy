from pagecheck import *
def make():
 icon=file.read_text(encoding='utf-8').split('<svg',1)[1].split('</svg>')[0]
 layout="""<!doctype html><html lang="zh-cn"><meta charset="utf-8"><style>
 *{box-sizing:border-box;margin:0}
 body{background:#f5f3ee;color:#24382d;font-family:"Microsoft YaHei UI",sans-serif;width:1500px;height:922px;overflow:hidden}
 header{display:flex;align-items:center;height:96px;border-bottom:1px solid #bcc3b2;margin:0 39px;gap:18px}
 header svg{width:43px;color:#516347}
 h1{font-family:STZhongsong,SimSun,serif;font-size:38px;letter-spacing:.19em}
 h2{border-left:1px solid #b5bfa8;padding-left:21px;font-size:17px;font-weight:500;letter-spacing:.15em;color:#495642}
 small{font-family:Consolas,monospace;font-weight:500;font-size:15px;letter-spacing:.18em;color:#786d53}
 header small{margin-left:auto}
 main{display:grid;height:818px;grid-template-columns:467px 463px 1fr;gap:2px;padding:21px 37px 17px 29px}
 figure{height:100%;width:100%;position:relative}
 figure img{width:100%;height:735px;object-fit:contain;display:block}
 label{display:flex;align-items:center;gap:12px;font-size:16px;color:#425142;letter-spacing:.13em}
 label b{font-size:14px;font-family:Georgia,serif;font-weight:400;letter-spacing:.03em;color:#987939;border-right:1px solid #acaa88;padding-right:12px}
 figure label{justify-content:center;margin-top:7px}
 aside{display:grid;grid-template-rows:414px 341px;gap:22px;padding-top:3px;padding-left:19px}
 section{position:relative;border:1px solid #c6c9bc;overflow:hidden;border-radius:2px;background:#f1efe8}
 section img{width:100%;height:100%;object-fit:cover;display:block;object-position:50% 19%}
 section+section img{object-position:50% 98%}
 section label{position:absolute;bottom:0;right:0;background:#f9f8f3f7;padding:8px 15px;letter-spacing:.07em;font-size:15px}
 </style><header><svg"""+icon+"""</svg><h1>顾安涯</h1><h2>基础校服</h2><small>GU ANYA　 /　 A-POSE　 /　 BLENDER</small></header>
 <main><figure><img src="对照/细节/01 正面.png"><label><b>01</b>正面</label></figure><figure><img src="对照/细节/04 背面.png"><label><b>02</b>背面</label></figure>
 <aside><section><img src="对照/细节/07 侧颜.png"><label><b>03</b>侧颜与刘海</label></section><section><img src="对照/细节/09 发梢.png"><label><b>04</b>发尾分束</label></section></aside></main></html>"""
 with sync_playwright() as p:
  bg=launch(p);page=bg.new_page(viewport=dict(width=1500,height=922))
  page.goto(file.as_uri())
  page.set_content(layout)
  page.evaluate('''async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}''')
  page.screenshot(path=str(PIC/'顾安涯_形象与发束.png'));bg.close()
if __name__=='__main__':make()
