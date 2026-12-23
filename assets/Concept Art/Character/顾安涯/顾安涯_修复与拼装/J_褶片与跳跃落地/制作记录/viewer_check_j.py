"""Read a local standalone viewer with Edge. Use player buttons, compare the displayed timestamps with the MP4 frames."""
from pathlib import Path
import sys,json,math
from urllib.parse import urlparse,unquote
from playwright.sync_api import sync_playwright
from catalog_j import *
from shots_j import COMPARE,WINDOWS
from reel_j import REELS
from viewer_j import PAGE
def check(root,dev=False):
 results={'modes':[],'steps':0,'sizes':[]};paths=set()
 def verify(link):
  v=urlparse(link);assert v.scheme=='file' and not v.netloc,link
  path=Path(unquote(v.path).lstrip('/') if os.name=='nt'else unquote(v.path)).resolve()
  assert path.is_relative_to(root),path
  if not dev or path.suffix!='.md':assert path.is_file(),path
  paths.add(str(path.relative_to(root)).replace('\\','/'))
 errors=[]
 with sync_playwright() as pl:
  b=pl.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-component-update'])
  p=b.new_page(viewport={'width':1370,'height':810})
  p.set_default_timeout(6700)
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('requestfailed',lambda e:errors.append(str(e.url)+' '+str(e.failure)) if not e.url.startswith('file:') else None)
  p.add_init_script("""window.stamps=[];document.addEventListener('DOMContentLoaded',()=>{
   const vid=document.querySelector("video");
   function track(n,md){window.stamps.push([vid.currentSrc,md.mediaTime]);vid.requestVideoFrameCallback(track)}
   vid.requestVideoFrameCallback(track)
  })""")
  ev=p.evaluate;wait=p.wait_for_function;click=p.click
  def ready():
   wait('!waiting && !v.seeking && v.readyState >= 2 && !loadingError && !started && v.paused')
  def testpos(k,mode,f=None,checkstamp=False):
   assert not errors,errors
   ready()
   a,z,offset,mult=1,NFR.get(k,20),0,1
   if mode!='full':
    _,win=REELS[mode];a,z=win[k];mult=1 if mode=='floor'else 2
    for j,(start,stop) in win.items():
     if k==j:break
     offset+=(stop-start+1)*mult
   info=ev("""[key,tab,fr,Math.floor(v.currentTime*30+.0001),v.videoWidth,v.videoHeight,+$('seek').value,
    +$('timeline').ariaValueNow,$('curveFrame').innerText,$('file').href,v.currentSrc,$('go').ariaLabel]""")
   f=info[2]if f is None else f
   frame=offset+(f-a)*mult
   assert a<=f<=z
   assert info[:9]==[k,mode,f,frame,1920,992 if mult==2 else 1212,f,f,'F '+str(f).zfill(3)],(info,k,mode,f,frame)
   assert info[-1]=='播放'
   for url in info[9:11]:verify(url)
   if checkstamp:
    wait('t=>stamps.length && stamps.at(-1)[0]===v.currentSrc && Math.round(stamps.at(-1)[1]*30)===t',arg=frame)
   results['steps']+=1
   return frame
  def shot(name):
   if dev:p.screenshot(path=str(stage()/('check_'+name+'.png')),full_page=True)
  p.goto((root/PAGE).as_uri()+'#side/spring/50')
  testpos('side','spring',50,True)
  assert ev("$('leftVal').innerText")=='44.73'
  p.goto((root/PAGE).as_uri())
  wait('key==="leap"')
  testpos('leap','full',39,True)
  assert ev("[$('rawNumbers').innerText.includes('70.0'),$('openedNumbers').innerText.includes('35.5'),$('minima').innerText.includes('1.29')]")==[True]*3
  for path in ev("[...document.links].map(e=>e.href)"):verify(path)
  def movie(k,mode):
   p.locator('#modes button').filter(has_text={'ab':'展褶对照','detail':'衣发近景','full':'双机位','floor':'定机位','spring':'惯性对照'}[mode]).click()
   ready()
   return testpos(k,mode,checkstamp=True)
  for i,k in enumerate(KEYS+['run']):
   print(k,flush=True)
   p.locator('#tabs button').nth(i).click()
   ready()
   for mode in (['ab']if k=='run'else ['full','ab','detail','spring']+(['floor']if k in REELS['floor'][1]else [])):
    ix=movie(k,mode)
    if k=='leap'and mode in ['ab','detail','spring','floor']:shot(k+mode)
    a,z=ev('[clip[1],clip[2]]')
    p.keyboard.press('Home');first=testpos(k,mode,a,True)
    p.keyboard.press('ArrowRight');testpos(k,mode,a+1)
    click('#back');testpos(k,mode,a)
    p.keyboard.press('End');last=testpos(k,mode,z,True)
    p.keyboard.press('ArrowLeft');testpos(k,mode,z-1)
    click('#next');testpos(k,mode,z)
    results['modes'].append([k,mode,a,z,first,last])
    click('#go');wait('started && !v.paused && fr>clip[1] && fr<clip[2]')
    click('#go');testpos(k,mode)
    if k=='leap':
     p.locator('#marks button').nth(1).click()
     testpos(k,mode,39)
   for j in [0,1]:
    p.locator('#minima button').nth(j).click()
    frame=ev('Math.round(item.minimum['+str(j)+'][0])')
    testpos(k,ev('tab'),frame)
  assert len(results['modes'])==24
  p.keyboard.press('2');ready()
  movie('leap','full')
  click('#marks button[data-f="39"]');testpos('leap','full',39)
  for k in ['ab','detail','spring','floor','full']:
   movie('leap',k)
   testpos('leap',k,39)
  p.select_option('#rate','0.25')
  assert ev('v.playbackRate')==.25
  p.keyboard.press('Space');wait('fr>=40&&started')
  p.keyboard.press('Space');testpos('leap','full')
  p.select_option('#rate','1.5')
  movie('leap','detail')
  p.select_option('#rate','1.5')
  assert ev('v.playbackRate')==3
  p.keyboard.press('End');p.keyboard.press('ArrowLeft')
  click('#go');wait('started && fr<35 && fr>19')
  click('#go');testpos('leap','detail')
  click('#loop');p.keyboard.press('End');p.keyboard.press('ArrowLeft');click('#go')
  wait('!started && fr===68 && v.paused')
  testpos('leap','detail',68)
  click('#loop')
  for j,mode in enumerate(['motion','distances','feet']):
   p.locator('#curveTabs button').nth(j).click()
   assert ev('curve')==mode
   box=p.locator('#timeline').bounding_box()
   start,span=ev('[coord.left,coord.span]')
   x=box['x']+start;y=box['y']+box['height']*.5
   p.mouse.click(x+span*.5,y)
   testpos('leap','detail',58)
   p.mouse.move(x+span*.5,y);p.mouse.down()
   p.mouse.move(x+span*.9,y,steps=6);p.mouse.up()
   testpos('leap','full',104)
   if j!=2:movie('leap','detail')
  for w,h in [(320,650),(375,812),(390,852),(768,1024),(1024,768),(1366,768),(1600,900),(1920,1080)]:
   p.set_viewport_size({'width':w,'height':h})
   p.wait_for_timeout(70)
   dim=ev("""[document.documentElement.scrollWidth,document.documentElement.scrollHeight, document.querySelector('.seg').scrollWidth<=document.querySelector('.seg').clientWidth+1,!!$('stick'),!document.body.innerText.includes('NaN')]""")
   assert dim[0]==w and all(dim[2:]),(w,h,dim)
   results['sizes'].append([w,h,dim[1]])
   if w in (390,1600):shot(str(w))
  for n in [4,2,6,5,1,3]:p.keyboard.press(str(n))
  ready();assert ev('key')=='side'
  movie('side','full')
  click('#full');wait('!!document.fullscreenElement')
  p.keyboard.press('f');wait('!document.fullscreenElement')
  assert not errors,errors
  results.update(errors=errors,links=sorted(paths),browser=b.version,tests=['videoFrameCallback','switchViews','minima','step','tapAndDragCurve','playback','speed','loop','endStop','fullscreen','relativeFiles'])
  b.close()
 print('ok',len(results['modes']),results['steps'],len(paths),flush=True)
 return results
if __name__=='__main__':
 root=release().resolve()
 dev='dev'in sys.argv
 report=check(root,dev)
 if not dev:Path(sys.argv[1]).write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf-8')
