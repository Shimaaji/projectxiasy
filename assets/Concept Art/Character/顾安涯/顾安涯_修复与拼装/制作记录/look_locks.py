"""Contact sheet from the saved scene's colour views."""
from pagecheck import *
def look():
 icon=file.read_text(encoding='utf8').split('<svg',1)[1].split('</svg>',1)[0]
 layout="""<!doctype html><meta charset=utf-8><html lang=zh-CN><style>
 *{box-sizing:border-box;margin:0}
 body{color:#213c32;background:#f5f3ee;width:1740px;height:1070px;padding:0 46px;font:18px/1.45 "Microsoft YaHei UI",sans-serif;overflow:hidden}
 header,small,figcaption{display:flex;align-items:center}
 header{height:99px;gap:21px;border-bottom:1px solid #b1baae}
 svg{width:42px;color:#426450}h1{letter-spacing:.15em;font:600 43px/1 STZhongsong,SimSun,serif;letter-spacing:.16em}
 h2{border-left:1px solid #a6b2a7;padding-left:22px;letter-spacing:.16em;font-weight:400;font-size:21px;color:#445948}
 small{margin-left:auto;font:16px/1 Consolas,monospace;letter-spacing:.16em;color:#8b6d39}
 main{display:grid;grid-template-columns:653px 483px 482px;grid-template-rows:469px 432px;gap:15px;height:916px;margin-top:24px}
 figure{position:relative;width:100%;height:100%;overflow:hidden;border-radius:3px;border:1px solid #d1d3c6;background:#f5f3ee}
 img{width:100%;height:100%;object-fit:cover;display:block}
 figure:first-child{grid-row:1/3}figure:first-child img{object-fit:cover}
 figure:nth-child(2) img{object-position:50% 35%}
 figure:nth-child(3) img{object-position:50% 33%}
 figure:last-child{grid-column:2/4}figure:last-child img{object-position:50% 100%}
 figcaption{position:absolute;bottom:0;left:0;background:#faf9f3f2;gap:14px;padding:8px 15px 9px;font-size:17px;letter-spacing:.1em;border-radius:0 3px 0 0;color:#374d42}
 b{font:normal 15px/1.15 Georgia,serif;color:#8b6d37;border-right:1px solid #b4b69c;padding-right:13px;letter-spacing:.04em}
 </style><header><svg"""+icon+"""</svg><h1>顾安涯</h1><h2>发束与层次</h2><small>GU ANYA　 /　 HAIR STUDY　 /　 44 LOCKS</small></header>
 <main><figure><img src="对照/发束/12 背面全长.png"><figcaption><b>01</b>后发全长</figcaption></figure>
 <figure><img src="对照/细节/06 面容.png"><figcaption><b>02</b>额前分梢</figcaption></figure>
 <figure><img src="对照/细节/19 额发与耳前.png"><figcaption><b>03</b>耳前叠束</figcaption></figure>
 <figure><img src="对照/细节/18 发梢斜后.png"><figcaption><b>04</b>发尾转折</figcaption></figure></main></html>"""
 with sync_playwright() as p:
  host=launch(p);page=host.new_page(viewport=dict(width=1740,height=1070))
  page.goto(file.as_uri())
  page.set_content(layout)
  page.evaluate("async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}")
  page.screenshot(path=str(PIC/'顾安涯_发束层次.png'));host.close()
if __name__=='__main__':look()
