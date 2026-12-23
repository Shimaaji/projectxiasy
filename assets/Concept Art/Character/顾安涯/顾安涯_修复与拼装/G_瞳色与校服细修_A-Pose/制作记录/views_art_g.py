"""Standalone browser viewports onto the supplied drawing. Original pixels and full drawings are saved separately."""
from preview_gu import *
def crops():
 art=PIC/'原画参考'
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=EDGE,headless=True)
  t=browser.new_page(viewport=dict(width=600,height=600))
  t.goto(art.as_uri()+'/')
  for k,x,y,w,h in [('面部',546,85,363,380),('袖扣',641,602,220,282),('发梢',240,830,285,478),('鞋袜',483,2050,497,492)]:
   t.set_viewport_size(dict(width=w,height=h))
   t.set_content(f'<style>*{{margin:0}}body{{overflow:hidden}}</style><img src="顾安涯（校服）.png" style="position:absolute;left:-{x}px;top:-{y}px">')
   t.evaluate("document.images[0].decode()")
   t.screenshot(path=str(art/('原画取景_'+k+'.png')))
  browser.close()
if __name__=='__main__':crops()