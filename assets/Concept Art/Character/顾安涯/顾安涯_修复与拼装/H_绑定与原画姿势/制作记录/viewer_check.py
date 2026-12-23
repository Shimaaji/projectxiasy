"""Offline playback, seek, links, navigation and viewport smoke tests for the packaged page."""
from viewer_h import *
import time
from urllib.parse import unquote,urlparse
def check(place=OUT):
 loc=(place/page).resolve()
 D=TMP/'viewer_tests';D.mkdir(exist_ok=True)
 sizes=[(1480,925),(1240,745),(920,1100),(390,844),(320,600)]
 with sync_playwright()as pl:
  br=pl.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-component-update','--disable-features=OptimizationHints,MediaRouter'])
  ctx=br.new_context(viewport={'width':1480,'height':925})
  p=ctx.new_page();p.set_default_timeout(9000)
  errors=[];fetch=[];vlist=[];shots=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:fetch.append(r.url)if not r.url.startswith(('file://','data:','blob:'))else None)
  p.on('console',lambda event:errors.append(event.text)if event.type=='error'else None)
  p.goto(loc.as_uri())
  def ready():
   p.wait_for_selector('main .stage')
   p.evaluate('async()=>{await Promise.all(Array.from(document.images,a=>a.decode()));await document.fonts.ready}')
  def checkframe():
   p.wait_for_function('document.querySelector("video")?.readyState>=2 && !document.querySelector("video").seeking')
  def click(key,n):p.locator('[data-'+key+'="'+str(n)+'"]').first.click()
  def inspect(name,screen=False):
   ready()
   res=p.evaluate("""()=>[document.body.scrollWidth-innerWidth,Array.from(document.querySelectorAll("button,h2,h1,.sub,.hint,summary,.menu,.note,.under,nav,.pills,.dataRow")).filter(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+2).map(x=>[x.textContent.slice(0,40),x.clientWidth,x.scrollWidth])]""")
   if res[0]>0 or res[1]:errors.append([name,res])
   for link in p.locator('a[href]').evaluate_all("els=>els.map(i=>i.getAttribute('href'))"):
    if not (place/unquote(link)).is_file() and not (link.endswith('.md') and place==OUT):errors.append(['link',link])
   if screen:
    p.screenshot(path=str(D/(name+'.png')));shots.append(name)
  print('Opened',p.title(),len(p.locator('nav button').all()),errors,flush=True)
  for i in range(5):
   click('clip',i);checkframe()
   f=76 if i==2 else 74 if i==1 else 94
   click('frame',f);checkframe()
   n=p.locator('#number').inner_text();assert int(n)==f,(n,f)
   assert p.locator('#play').evaluate("b=>getComputedStyle(b).backgroundColor") in ('rgb(49, 72, 59)','rgb(71, 100, 82)')
   if i in (0,1,2):inspect('video'+str(i),True)
   p.keyboard.press('ArrowRight');checkframe()
   assert int(p.locator('#number').inner_text())==f+1
   p.select_option('#rate','0.5');p.locator('#play').click()
   p.wait_for_function('(f)=>document.querySelector("video").currentTime>(f+2)/30.',arg=f)
   p.locator('#play').click()
   r=p.evaluate("()=>{let v=document.querySelector('video');return [v.videoWidth,v.videoHeight,v.duration,v.playbackRate,v.paused,v.currentTime]}")
   print('clip',i+1,r,flush=True)
   assert r[0] and r[3]==.5 and r[4]
   vlist.append(r[:5])
  p.locator('summary').click();assert p.locator("details[open] a[href$='.blend']").count()==4
  p.keyboard.press('Escape')
  for sw,sh in sizes:
   p.set_viewport_size(dict(width=sw,height=sh))
   for j in [0,1,2,3,4,5]:
    click('tab',j)
    if j==0:
     click('clip',0);checkframe();click('frame',115);checkframe()
    if j==1:
     for k in range(6 if sw==1480 else 2):click('angle',k);inspect(f'{sw}-angle{k}')
     for k in (1,2,0):
      p.locator('button[data-mode="'+str(k)+'"]').click();inspect(f'{sw}-mode{k}')
     if sw==1480:
      for k in range(36):
       p.evaluate('(x)=>pointTo(x)',k);ready()
       assert p.locator('#az').inner_text()==str(k*10).zfill(3)+'°'
       assert p.evaluate('document.querySelector("#turnhead").naturalWidth')==1024
       assert p.evaluate('document.querySelector("#turnbody").naturalWidth')==900
     click('angle',0)
     p.evaluate('scrollTo(0,0)');p.wait_for_function('window.scrollY===0')
     b=p.locator('.round').bounding_box()
     p.mouse.move(b['x']+b['width']*.5,b['y']+60);p.mouse.down()
     p.mouse.move(b['x']+b['width']*.28,b['y']+66,steps=4);p.mouse.up();ready()
     assert 2<=int(p.locator('#turnpos').input_value())<=7,(sw,b,p.locator('#turnpos').input_value())
     click('angle',0)
    if j==2:
     for k in range(5 if sw==1480 else 2):click('face',k);inspect(f'{sw}-face{k}')
    if j==3:
     click('pos',0);assert p.locator('#split').input_value()=='0'
     click('pos',100);assert p.locator('#split').input_value()=='100'
     p.evaluate('scrollTo(0,0)');p.wait_for_function('window.scrollY===0')
     b=p.locator('.slide').bounding_box()
     p.mouse.move(b['x']+b['width']*.12,b['y']+66);p.mouse.down()
     p.mouse.move(b['x']+b['width']*.51,b['y']+80,steps=3);p.mouse.up()
     assert abs(float(p.locator('#split').input_value())-51)<1.5
    if j==4:
     for k in range(3):click('bones',k);inspect(f'{sw}-bone{k}')
     p.locator('#overlay').click();assert p.locator('.imageZone svg').count()==0
     p.locator('#overlay').click();assert p.locator('.imageZone svg').count()==1
    if j==5:
     for k in range(10 if sw==1480 else 2):click('sheet',k);inspect(f'{sw}-sheet{k}')
    p.evaluate('scrollTo(0,0)')
    inspect(str(sw)+'-'+str(j),sw in(1480,390))
   print('width',sw,'errors',errors[:3],flush=True)
  result=dict(browser=br.version,dimensions=sizes,video_playback=vlist,errors=errors,external_requests=fetch,scenes=4)
  br.close()
  writej(D/'qa.json',result)
  print(str(result)[:1250])
  assert not errors and not fetch
if __name__=='__main__':check(Path(sys.argv[1])if len(sys.argv)>1 else OUT)
