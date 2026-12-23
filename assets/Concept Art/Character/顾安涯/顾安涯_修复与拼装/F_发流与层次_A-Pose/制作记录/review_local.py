"""Check the local review page in Edge from a file path."""
from paths import *
from playwright.sync_api import sync_playwright
from viewer_f import TITLE
EDGE=os.environ.get('EDGE_EXE','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
timeOut=19000
def ready(p):p.evaluate("async ()=>{await document.fonts.ready;await Promise.all([...document.querySelectorAll('.page:not([hidden]) img')].filter(i=>i.getBoundingClientRect().width>0&&i.loading!='lazy').map(i=>i.decode())) }")
def shot(p,name):
 ready(p)
 p.wait_for_timeout(200)
 p.screenshot(path=str(TEMP/('ui_'+name+'.png')),full_page=True,timeout=timeOut)
def display():
 with sync_playwright() as ph:
  b=ph.chromium.launch(executable_path=EDGE,headless=True)
  p=b.new_page(viewport={'width':1290,'height':844})
  p.on('pageerror',lambda e:print(e,flush=True))
  p.on('console',lambda m:print(m.type,m.text[:210],flush=True))
  p.goto((DEST/TITLE).as_uri())
  p.wait_for_timeout(1000)
  print(p.evaluate("""[document.getElementById('geom').dataset,innerWidth,document.body.scrollWidth,innerHeight,document.body.scrollHeight]"""))
  shot(p,'first')
  for n,target in enumerate(['mark','turn','split','gallery']):
   p.locator('nav [data-page="'+target+'"]').click()
   shot(p,target)
  p.set_viewport_size({'width':390,'height':844});p.locator('nav [data-page="mesh"]').click();shot(p,'mob')
  b.close()
if __name__=='__main__':display()
