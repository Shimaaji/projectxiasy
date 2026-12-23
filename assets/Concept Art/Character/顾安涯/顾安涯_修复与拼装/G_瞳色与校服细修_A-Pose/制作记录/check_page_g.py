"""Exercise local assets and real browser input on the saved G review page."""
from preview_gu import *
from viewer_g import TITLE
from urllib.parse import unquote,urlsplit
from hashlib import sha256
from PIL import Image
import re
def review(dest=DEST,write=True,draft=False):
 dest=dest.resolve()
 errors=[];net=[];pending=[]
 vpath=dest/TITLE
 root=TEMP/'检查截图'
 root.mkdir(parents=True,exist_ok=True)
 report=dict(viewer=vpath.name,source=sha256(vpath.read_bytes()).hexdigest())
 with sync_playwright() as ph:
  b=ph.chromium.launch(executable_path=EDGE,headless=True)
  report['browser']=b.version
  p=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
  p.set_default_timeout(15000)
  p.on('pageerror',lambda exc:errors.append(str(exc)[:320]))
  p.on('requestfailed',lambda req: errors.append(unquote(req.url)) if 'ERR_ABORTED' not in (req.failure or '')else None)
  p.on('request',lambda req:net.append(req.url) if re.match('https?:',req.url)else None)
  def cap(name):
   p.wait_for_timeout(140)
   p.screenshot(path=str(root/(name+'.png')),full_page=True)
  def check(q):
   assert p.evaluate(q),q
  def count(n):
   p.wait_for_function('n=>+$("geom").dataset.count===n',arg=n)
  def btn(css):
   p.locator(css).click()
  def click(id):btn('#'+id)
  def nav(k):
   btn('nav [data-page="'+k+'"]')
   p.wait_for_function("n=>current===n",arg=k)
  def name(box,k):
   p.locator('#'+box+' button').filter(has_text=re.compile('^'+k+'$')).click()
  def done(*names):
   p.wait_for_function('ls=>ls.every(k=>$(k).complete&&$(k).naturalWidth>0)',arg=names)
  def drag(host,x1,y1,x2,y2):
   r=p.locator('#'+host).bounding_box()
   def go(u,v,steps):
    p.mouse.move(r['x']+u*r['width'],r['y']+v*r['height'],steps=steps)
   go(x1,y1,1);p.mouse.down();go(x2,y2,5);p.mouse.up()
  p.goto(vpath.as_uri(),timeout=30000)
  done('rot')
  check('current==="turn" &&mode==="面容"&&angle===0')
  report['sections']=p.locator('nav button').all_text_contents()
  cap('01_面容')
  click('backStep');check('angle===71');click('nextStep');check('angle===0')
  click('play');p.wait_for_function('angle>=3');click('play');check('timer===null')
  p.locator('#turnRange').press('End');check('angle===71');click('rotReset')
  drag('turnView',.51,.43,.65,.50);check('angle!==0')
  btn('#turnView .in');check('$("rot").style.transform.includes("scale(1.33)")')
  p.keyboard.down('Shift');drag('turnView',.3,.43,.42,.43);p.keyboard.up('Shift')
  check('!$("rot").style.transform.includes("translate(0px, 0px)")')
  click('rotReset');check('angle===0')
  btn('#turnView [data-expand]');check('document.body.classList.contains("expanded")')
  p.keyboard.press('Escape');check('!document.body.classList.contains("expanded")')
  report['turn']=p.evaluate("Object.keys(info)")
  for t in report['turn']:
   btn('[data-type="'+t+'"]');done('rot')
   btn('[data-rot="90"]');done('rot');check('angle===18')
   check('$("rot").getAttribute("src")===src(mode,18)')
   if t=='白袜':cap('02_白袜')
   btn('#choices button:first-child');done('before','after');check('current==="split"&&cmpList()[cmState.split.pos].index===info[mode][4]')
   nav('turn');btn('#choices button:nth-child(3)');done('poster');check('current==="photo"&&BOOK.photo[pcat][pind].index===info[mode][3][1]')
   nav('turn')
  nav('split')
  name('cmpCats','面容')
  done('before','after')
  drag('compView',.22,.45,.76,.45)
  check('Math.abs(cmState.split.ratio-76)<1.5&&$("afterBox").style.clipPath.startsWith("inset")')
  btn('[data-layout="fade"]')
  p.locator('#splitRange').press('Home')
  check('+$("afterBox").style.opacity===0');p.locator('#splitRange').press('End')
  check('+$("afterBox").style.opacity===1')
  click('plainL');check('$("afterBox").hidden');click('plainR');check('$("before").hidden')
  btn('[data-layout="pair"]')
  name('cmpCats','鞋袜');btn('#cmpList button:nth-child(7)')
  done('before','after');check('$("splitName").textContent==="脱鞋看短袜"')
  cap('03_袜面')
  btn('[data-delta="1"]');check('$("splitName").textContent==="短袜侧面"')
  name('cmpCats','袖扣');btn('#cmpList button:nth-child(2)');done('before','after')
  cap('04_左侧双扣')
  nav('reference')
  done('before','after')
  check('cmState.reference.layout==="pair"&&$("splitName").textContent==="眼神与浅笑"')
  cap('05_原画')
  name('cmpCats','A 姿设定');btn('[data-layout="fade"]');done('before','after')
  check('cmState.reference.layout==="fade"&&$("before").naturalHeight>0')
  name('cmpCats','分色开关');btn('#cmpList button:nth-child(2)')
  done('before','after');check('$("splitName").textContent==="发内挑染"')
  name('cmpCats','袖扣拆看');btn('[data-layout="pair"]');btn('#cmpList button:nth-child(2)')
  done('before','after');check('$("splitName").textContent==="右袖外侧"')
  cap('05b_袖衩与扣眼')
  nav('mesh')
  p.wait_for_function("document.getElementById('loading').hidden",timeout=35000)
  check('$("geom").dataset.ready==="true" && $("fallback").hidden')
  count(115)
  val=p.evaluate('[GuModel.meshes.length,GuModel.meshes.reduce((a,m)=>a+m.q,0),GuModel.hash]')
  assert val[:2]==[115,306675] and val[2]==sha256((dest/'顾安涯_G_校服_A-Pose.blend').read_bytes()).hexdigest(),val
  report['geometry']=val
  cap('06_三维')
  g=p.locator('#geom')
  r=g.bounding_box();p.mouse.click(r['x']+r['width']*.5,r['y']+r['height']*.36)
  picked=p.evaluate('$("sel").selectedOptions[0].textContent')
  assert '刘海' in picked,picked
  report['click']=picked
  click('solo');count(1);click('wire');cap('07_发束布线')
  click('solo');count(115);click('clear');click('wire');click('only');count(18)
  check("document.querySelector('#layerbox input:checked').parentElement.dataset.group==='03.02 前脸刘海'")
  click('framing');count(25);btn('[data-angle="90"]');p.wait_for_function('+$("geom").dataset.az===90')
  g.press('ArrowLeft');p.wait_for_function('+$("geom").dataset.az===85')
  drag('geom',.55,.46,.33,.53)
  p.wait_for_function('+$("geom").dataset.az!==85')
  btn('[data-focus="inner"]');count(52);click('clay');click('zoomin');click('zoomout')
  btn('[data-focus="footwear"]');count(16);cap('08_鞋袜')
  btn('[data-focus="leather"]');count(12);btn('[data-pack="08"]');count(4);btn('[data-pack="02,08"]');count(5)
  click('geomHome');count(115)
  p.locator('#sel').select_option(label='09 袖扣 1.L');click('frameItem')
  p.wait_for_function('+$("geom").dataset.az===79')
  click('solo');count(1);cap('09_黄铜扣')
  click('clear');count(115)
  btn('#layerbox .layer:first-child');count(114)
  click('geomHome');count(115)
  check('$("geom").getContext("webgl2").getError()===0')
  nav('photo');name('photoCats','对照板');done('poster');cap('10_对照板')
  click('imgNext');click('imgPrev');check('pind===0')
  name('photoCats','灯光测试');btn('#photoList button:nth-child(2)');done('poster')
  btn('#photoView .in');check('$("poster").style.transform.includes("scale(1.33)")')
  btn('#photoView .factor');check('$("poster").style.transform.includes("scale(1)")')
  allSet=p.evaluate('''()=>{
    const pairs=Object.values(BOOK.compare).flat(),refs=Object.values(BOOK.ref).flat()
    const photos=Object.values(BOOK.photo).flat()
    const paths=[...pairs,...refs].flatMap(v=>[v.left,v.right]).concat(photos.map(v=>v.src))
    for(const k of Object.keys(info))for(let a=0;a<72;a++)paths.push(src(k,a))
    return {pairs:pairs.length,ref:refs.length,photos:photos.length,files:[...new Set(paths)]}
   }''')
  assert allSet['pairs']==49 and allSet['ref']==19
  images=allSet.pop('files')
  for path in images:
   f=(dest/path).resolve();assert f.is_relative_to(dest) and f.is_file(),f
   if not draft:
    with Image.open(f) as i:i.verify()
  report.update(allSet)
  report['uniqueImages']=len(images)
  report['widths']={}
  for w,h in [(1440,900),(1024,760),(768,1024),(390,844),(360,800)]:
   p.set_viewport_size(dict(width=w,height=h))
   row={}
   for tab in ['turn','reference','split','photo','mesh']:
    nav(tab)
    if tab=='reference':
     name('cmpCats','校服原画');btn('[data-layout="pair"]')
     done('before','after')
     if w==390:
      btn('#cmpMobile [data-q="in"]');check('$("aligned").style.transform.includes("scale(1.33)")');btn('#cmpMobile [data-q="factor"]')
    if tab=='turn':btn('[data-type="面容"]');done('rot')
    p.wait_for_timeout(100)
    row[tab]=p.evaluate('document.documentElement.scrollWidth-innerWidth')
    if w==390:cap('移动端_'+tab)
   print('widths',w,row,flush=True)
   assert max(row.values())<=1,row
   report['widths'][str(w)]=row
  nav('reference')
  if not draft:
   for fn in p.evaluate("qa('a[href]').map(a=>a.getAttribute('href'))"):
    assert (dest/unquote(fn)).is_file(),fn
  b.close()
 assert not net and not errors,(net[:12],errors[:12])
 report.update(externalRequests=net,errors=errors)
 if write and not draft:writej(D/'16_查看页复验.json',report)
 print(report)
if __name__=='__main__':
 args=[k for k in sys.argv[1:] if not k.startswith('--')]
 review(Path(args[0]) if args else DEST,not args,'--draft' in sys.argv)