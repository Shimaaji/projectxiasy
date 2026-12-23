from preview_gu import *
file=DEST/'顾安涯_查看与对照.html'
def launch(p):return p.chromium.launch(executable_path=EDGE,headless=True)
def inspect(page,pg='turn',w=1098,h=716):
 page.set_viewport_size(dict(width=w,height=h))
 page.goto(file.as_uri()+'#p-'+pg)
 page.evaluate("""async()=>{const list=Array.from(document.querySelectorAll('#'+location.hash.slice(3)+' img'));await Promise.all(list.map(im=>{im.loading='eager';return im.decode()}))}""")
 page.screenshot(path=str(TEMP/('page_'+pg+str(w)+'.png')))
if __name__=='__main__':
 with sync_playwright() as p:
  browser=launch(p);page=browser.new_page()
  page.on('pageerror',lambda e:print(e))
  inspect(page);inspect(page,'turn',412,815)
  for k in ['locks','compare','fabric','inspect']:inspect(page,k,1100,725)
  browser.close()
