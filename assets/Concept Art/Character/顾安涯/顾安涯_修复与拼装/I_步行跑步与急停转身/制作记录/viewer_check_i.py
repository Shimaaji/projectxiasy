"""Run end-to-end local media and controls checks on the HTML file, without a web server."""
from viewer_i import *
import sys,time
from playwright.sync_api import sync_playwright
def verify(dest,capture=True):
 url=(release()/PAGE).as_uri()
 with sync_playwright()as pl:
  b=pl.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-component-update','--disable-default-apps'])
  p=b.new_page(viewport={'width':1440,'height':900},locale='zh-CN')
  errors=[];rows=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('requestfailed',lambda req:errors.append(req.url)if req.failure!='net::ERR_ABORTED' and '.mp4'not in req.url else None)
  p.goto(url);p.set_default_timeout(12000)
  def ready():p.wait_for_function("!v.seeking&&v.readyState>=2&&v.videoWidth===1920&&$('failure').hidden")
  def shot(label):
   if capture:p.screenshot(path=str(TMP/('web_'+label+'.png')))
  def resize(w,h):
   p.set_viewport_size({'width':w,'height':h})
   r=p.evaluate("""()=>({width:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth,
     player:Math.round(document.querySelector('.player').getBoundingClientRect().bottom),
     right:Math.round(document.querySelector('aside').getBoundingClientRect().bottom),wide:[...document.querySelectorAll('nav,article,.meter,aside,main,header,button')].filter(e=>e.scrollWidth-e.clientWidth>1).map(e=>e.id||e.innerText)})""")
   print(w,h,r,flush=True)
   assert r['overflow']==0 and not r['wide']
   return r
  ready();p.evaluate('Promise.all([...document.images].map(e=>e.decode()))')
  views=[resize(1440,900)];shot('main')
  for w,h in [(1920,1080),(1366,768),(1280,800),(1080,740),(1024,820),(768,900),(412,920),(375,932),(360,780),(320,700)]:
   views.append(resize(w,h))
   if w in [1366,375]:shot(str(w))
  resize(1440,900)
  for j in (0,1,2,3,4,5,6,7,8):
   p.locator('nav button').nth(j).click();ready()
   p.locator('#speed').select_option('0.5'if j%2 else '1')
   p.locator('#play').click();p.wait_for_function("!v.paused&&v.currentTime>0.16&&n>1")
   p.locator('#play').click();p.wait_for_function('v.paused')
   rate=p.evaluate('v.playbackRate')
   assert rate==(.5 if j%2 else 1)
   assert p.evaluate('Math.abs(v.duration-sizes[id]/30)<.002')
   def check():
    ready()
    u=p.evaluate("""()=>{const [i,f]=displays[n];return {n,f,i,time:v.currentTime,frame:$('frame').textContent,tag:$('phase').textContent,dist:[...document.querySelectorAll('strong.mm')].map(e=>e.textContent),target:C[i].gap[f-1].map(q=>q.toFixed(2)),url:$('model').getAttribute('href')}}""")
    assert abs(u['time']*30-u['n'])<.27 and u['frame']=='F '+str(u['f']).zfill(3) and u['dist']==u['target'],u
    assert (release()/u['url']).exists()
    return u
   points=[]
   buttons=p.locator('#jump button')
   for ix in range(buttons.count()):
    buttons.nth(ix).click();u=check();assert u['n']==int(buttons.nth(ix).get_attribute('data-frame'))
    points.append(u)
    if capture and ((j==7 and ix in (1,3,6))or (j==6 and ix==3)or (j==5 and ix==8)or (j==8 and ix in [2,4,8])):shot(str(j)+'_'+str(ix))
   for key in ['m0','m1']:
    p.locator('#'+key).click();u=check()
    assert p.evaluate("n===many[displays[n][0]]["+key[-1]+"]")
   p.locator('#prev').click();a=check()
   p.locator('#next').click();b0=check()
   assert (a['n']+(2 if j==7 else 1))%p.evaluate('sizes[id]')==b0['n']
   p.locator('#timeline').fill('0');ready()
   p.locator('#next').click();assert check()['n']==(2 if j==7 else 1)
   p.locator('#repeat').click();assert not p.evaluate('v.loop')
   p.locator('#repeat').click();assert p.evaluate('v.loop')
   print('clip',j,'marks',len(points),'rate',rate,flush=True)
   rows.append({'clip':j,'rate':rate,'anchors':points})
  assert not errors,errors
  print('OK',len(rows),sum(len(e['anchors'])for e in rows),flush=True)
  result=dict(browser=b.version,views=views,play=rows,errors=errors)
  dest.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf-8')
  b.close()
if __name__=='__main__':verify(Path(sys.argv[1]),'quiet'not in sys.argv)
