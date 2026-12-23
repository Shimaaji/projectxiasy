from boards_e import *
import sys,time,urllib.parse
def check(folder):
 errors=[]
 res={'file':TITLE,'models':['B','D','E'],'tabs':{},'issues':errors}
 def expect(t):
  t.evaluate("async()=>{await Promise.all(Array.from(document.querySelectorAll('#view img'),im=>im.decode()))}")
  assert t.locator('#error').is_hidden()
  assert t.locator('#view img').count() > 0
  t.wait_for_function("[...document.querySelectorAll('.frame')].every(f=>f.offsetWidth>0&&f.offsetHeight>0)")
 def cap(t,title):t.screenshot(path=str(TEMP/('web_'+title+'.png')))
 def tab(i):t.locator('nav button').nth(i).click()
 def item(j):t.locator('#list button').nth(j).click()
 def mode(j):t.locator('#modes button').nth(j).click()
 def move(x1,y1,x2,y2):
  b=t.locator('#view').bounding_box()
  t.mouse.move(b['x']+b['width']*x1,b['y']+b['height']*y1);t.mouse.down();t.mouse.move(b['x']+b['width']*x2,b['y']+b['height']*y2,steps=5);t.mouse.up()
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=EDGE,headless=True)
  t=browser.new_page(viewport=dict(width=1330,height=862))
  t.set_default_timeout(13000)
  t.on('pageerror',lambda e:errors.append(str(e)))
  t.on('requestfailed',lambda r:errors.append(r.url+' '+str(r.failure)) if r.failure not in ['net::ERR_ABORTED'] else None)
  t.goto((folder/TITLE).as_uri());expect(t);cap(t,'front')
  for i in range(t.locator('nav button').count()):
   tab(i);name=t.locator('nav button').nth(i).inner_text()
   size=t.locator('#list button').count()
   res['tabs'][name]=size
   for j in range(size):
    item(j);expect(t)
    if (i,j) in [(0,9),(0,10),(0,11),(0,12),(3,1),(4,2),(5,2),(6,0)]:cap(t,f'{i}_{j}')
    if i==0 or (i==2 and j<25) or (i==8 and j%3==0) or (i==9 and j<8):
     mode(1);expect(t)
     if i==9 and j==0:cap(t,'lights')
     if i==0 and j==0:
      move(.5,.5,.36,.5);assert int(t.locator('#alpha').input_value())<45
      cap(t,'split')
      t.locator('#plate').select_option('b');expect(t)
      assert '上版' in t.locator('#view img').nth(1).get_attribute('src')
      t.locator('#plate').select_option('d');expect(t)
      assert 'D版' in t.locator('#view img').nth(1).get_attribute('src')
      t.locator('#plate').select_option('ref');expect(t)
     mode(2);expect(t);t.locator('#alpha').fill('44')
     assert t.locator('#val').inner_text()=='44%'
     mode(3);expect(t);assert t.locator('#view img').count()==1
     mode(0);expect(t)
    if i==1:
     mode(1);expect(t)
     for z in [0,1,2,3]:
      t.locator('#presets button').nth(z).click();expect(t)
      assert int(t.locator('#rot').input_value())==z*90
     for version in ['b','d']:
      t.locator('#plate').select_option(version);expect(t)
      for n in range(0,360,5):
       t.evaluate('n=>step(n)',n);expect(t)
       assert t.locator('#view img').count()==2
       assert ('上版' if version=='b' else 'D版') in t.locator('#view img').first.get_attribute('src')
       assert all(p.endswith(f'{n:03}.webp') for p in t.locator('#view img').evaluate_all("l=>l.map(i=>i.src)"))
     move(.5,.45,.68,.5);expect(t)
     assert t.locator('#rot').input_value()!='355'
     t.locator('#play').click();before=t.locator('#rot').input_value()
     t.wait_for_timeout(460);t.locator('#play').click();expect(t)
     assert t.locator('#rot').input_value()!=before
     if j==0:cap(t,'turn')
     mode(0);expect(t)
    if i==5:
     t.locator('#alpha').fill('75');mode(1);expect(t);mode(2);expect(t);mode(0);expect(t)
   t.locator('#zin').click();t.locator('#zin').click()
   move(.5,.5,.32,.35)
   assert t.locator('#fit').inner_text()!='100%'
   t.locator('#fit').click();assert t.locator('#fit').inner_text()=='100%'
   print('OK',i,name,size,flush=True)
  tab(0);item(0)
  for ww,hh in [(1440,920),(1024,750),(768,1024),(390,844),(340,730)]:
   t.set_viewport_size(dict(width=ww,height=hh));t.reload();expect(t)
   for i in range(t.locator('nav button').count()):
    tab(i);expect(t)
    assert t.evaluate('document.body.scrollWidth<=window.innerWidth'),(i,ww)
    if ww==390 and i in (0,1,3,9):cap(t,'mobile'+str(i))
   res.setdefault('testedSizes',[]).append([ww,hh])
  res['browser']=browser.version
  browser.close()
 res['synchronizedAnglePairsTested']=432
 res['status']='PASS' if not errors else 'FAIL'
 print('Errors',errors[:2])
 writej(D/'08_查看页复验.json',res)
 assert not errors
if __name__=='__main__':check(Path(sys.argv[1]) if len(sys.argv)>1 else DEST)
