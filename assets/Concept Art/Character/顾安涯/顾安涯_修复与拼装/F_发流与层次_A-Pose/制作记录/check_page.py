"""Exercise browser behaviour against the exact local HTML and on-disk geometry."""
from review_local import *
from urllib.parse import unquote,urlsplit
from hashlib import sha256
from PIL import Image
import re
def review(dest=DEST,write=True):
 errors=[];net=[]
 vpath=dest/TITLE
 shotDir=TEMP/'检查截图'
 shotDir.mkdir(parents=True,exist_ok=True)
 checks={'viewer':vpath.name,'source':sha256(vpath.read_bytes()).hexdigest(),'fileCount':0}
 with sync_playwright() as ph:
  b=ph.chromium.launch(executable_path=EDGE,headless=True)
  checks['browser']=b.version
  p=b.new_page(viewport={'width':1420,'height':915},device_scale_factor=1)
  p.set_default_timeout(8500)
  p.on('pageerror',lambda exc:errors.append(str(exc)[:320]))
  p.on('requestfailed',lambda req: errors.append(unquote(req.url)) if 'ERR_ABORTED' not in (req.failure or '')else None)
  p.on('request',lambda req:net.append(req.url) if re.match('https?:',req.url)else None)
  def cap(name):
   ready(p);p.wait_for_timeout(130)
   p.screenshot(path=str(shotDir/(name+'.png')),full_page=True)
  def check(query):
   v=p.evaluate(query)
   assert v,query
  def nav(k):
   p.locator('nav [data-page="'+k+'"]').click()
   p.wait_for_function('n=>view===n',arg=k)
   ready(p)
  def cnt(n):
   p.wait_for_function('n=>+document.getElementById("geom").dataset.count===n',arg=n)
  def btn(css):p.locator(css).click()
  def click(id):btn('#'+id)
  p.goto(vpath.as_uri(),timeout=25000)
  p.wait_for_function("document.getElementById('geom').dataset.ready==='true'",timeout=20000)
  cnt(101)
  val=p.evaluate("""[GuModel.meshes.length,GuModel.meshes.reduce((a,m)=>a+m.q,0),GuModel.hash]""")
  assert val[0:2]==[101,189913] and val[2]==sha256((dest/'顾安涯_F_校服_A-Pose.blend').read_bytes()).hexdigest()
  checks['geometry']=val
  cap('01_全组')
  c=p.locator('#geom');r=c.bounding_box()
  point=lambda x,y:p.mouse.click(r['x']+x*r['width'],r['y']+y*r['height'])
  point(.5,.36)
  picked=p.evaluate("document.querySelector('#sel').selectedOptions[0].textContent")
  assert picked=='22 刘海 04',picked
  checks['click']=picked
  click('solo');cnt(1);click('wire');cap('02_单束布线')
  click('solo');cnt(101);click('clear');click('wire');click('only');cnt(18)
  check("document.querySelector('#layerbox input:checked').parentElement.dataset.group==='03.02 前脸刘海'")
  cap('03_只看刘海')
  btn('[data-angle="90"]')
  p.wait_for_function("document.getElementById('geom').dataset.az==='90'")
  cap('04_刘海侧面')
  btn('[data-angle="-90"]');cnt(18);click('framing');cnt(25)
  cap('05_三组')
  btn('[data-angle="90"]')
  cap('06_三组侧面')
  p.locator('#sel').select_option(label='23 耳前长束.L')
  click('solo');cnt(1);cap('07_中分单束')
  btn('#layerbox label:nth-child(2) input')
  cnt(25)
  click('all');cnt(101)
  btn('#layerbox label:nth-child(2) input');cnt(83)
  btn('#layerbox label:nth-child(2) input');cnt(101)
  click('clay')
  x=r['x']+r['width']*.5;y=r['y']+r['height']*.53
  p.mouse.move(x,y);p.mouse.down();p.mouse.move(x-230,y+28,steps=6);p.mouse.up()
  p.wait_for_function("+document.getElementById('geom').dataset.az>15")
  p.mouse.wheel(0,-75);cap('08_拖动灰模')
  click('geomHome');click('zoomin');click('zoomout');btn('[data-view=all]');btn('[data-view=head]')
  checks['maskCounts']=[101,1,18,25,83,101]
  nav('mark')
  check("document.querySelector('#markLines').naturalWidth===590")
  btn('#markSide button:nth-child(2)');click('mpre');ready(p)
  check("document.querySelector('#mcut').value==='50'")
  cap('09_侧面批注')
  click('showMark');check("document.getElementById('markLines').style.opacity==='0'")
  click('showMark');btn('#markVariant button:nth-child(4)');click('mref');ready(p)
  nav('turn')
  btn('#kind button:nth-child(2)');click('next');click('play')
  p.wait_for_function('degree>=15');click('play')
  check("model==='头发'&&!playing")
  btn('[data-shot="全身,180"]');ready(p)
  check("degree===180&&model==='全身'")
  click('next');check("degree===185");click('prev')
  nav('split')
  btn('#pairMode button:nth-child(2)');ready(p)
  check("artwork&&document.querySelector('#pairR').naturalWidth===1882")
  for value in p.locator('#category option').all_text_contents():
   p.locator('#category').select_option(label=value)
   ready(p)
   check("document.querySelector('#pairL').naturalWidth===document.querySelector('#pairR').naturalWidth")
  p.locator('#category').select_option(label='左侧')
  ready(p)
  b0=p.locator('#pairStack').bounding_box()
  p.mouse.click(b0['x']+.77*b0['width'],b0['y']+.41*b0['height'])
  check("Math.abs(+document.getElementById('pcut').value-77)<2")
  cap('10_侧面交互')
  btn('#switch button:nth-child(3)');check("document.getElementById('pairRule').hidden")
  nav('gallery')
  checks['galleryImages']=p.evaluate("Object.values(photos).flat().length")
  for opt in p.locator('#gkind option').all_text_contents():
   p.locator('#gkind').select_option(label=opt)
   click('gnext');ready(p)
   check("document.querySelector('#gimg').naturalWidth>0")
  print('UI ok',checks,flush=True)
  dims={}
  for w,h in [(375,810),(768,956),(1024,760),(1366,768),(1780,983)]:
   p.set_viewport_size({'width':w,'height':h})
   sizes=[]
   for tab in ['mark','split','turn','gallery','mesh']:
    nav(tab)
    wid=p.evaluate('[document.documentElement.clientWidth,document.documentElement.scrollWidth]')
    sizes.append(wid)
    assert wid[1]-wid[0]<=1,(tab,w,h,wid)
   dims[str(w)]=sizes
   if w in (375,768,1366):cap('屏幕_'+str(w))
  checks['breakpoints']=dims
  imgs=p.evaluate('Object.values(photos).flat().map(t=>t[1])')
  b.close()
 files={dest/n for n in imgs}
 for sub in ['面部','全身','头发']:
  files.update(dest/'对照'/'转面'/sub/(f'{d:03d}.webp') for d in range(0,360,5))
 assert len(files)>=300
 for file in files:
  assert file.is_file() and file.stat().st_size>100,file
  with Image.open(file) as im: im.verify()
 checks['fileCount']=len(files)
 checks['errors']=errors;checks['external']=len(net)
 assert not net and not errors, (net,errors[:10])
 if write:writej(D/'12_查看页检查.json',checks)
 print('Verified',len(files),'no errors',flush=True)
if __name__=='__main__':
 review(Path(sys.argv[1]) if len(sys.argv)>1 else DEST,len(sys.argv)==1)
