from pagecheck import *
from hashlib import sha256
from urllib.parse import unquote,urlparse
from PIL import Image
from pathlib import PureWindowsPath
def run():
 with sync_playwright() as p:
  bg=launch(p)
  ans={'browser':'Edge '+bg.version,'tested':[],'errors':[],'html':file.name,'sha256':sha256(file.read_bytes()).hexdigest()}
  for width,height in [(1440,900),(1024,768),(412,815),(360,720)]:
   t=bg.new_page(viewport=dict(width=width,height=height));errors=ans['errors']
   t.on('pageerror',lambda e:errors.append(str(e)))
   t.on('requestfailed',lambda e:errors.append(e.url) if e.failure!='net::ERR_ABORTED' else None)
   t.set_default_timeout(4200)
   t.goto(file.as_uri())
   def click(q):t.locator(q).first.click()
   def state():return t.locator('#angle').inner_text()
   def verify(k):
    t.wait_for_selector('#'+k+':visible')
    t.wait_for_function('window.scrollY === 0')
    t.evaluate("""async k=>{let images=document.querySelectorAll('#'+k+' img');await Promise.all(Array.from(images).map(i=>{i.loading='eager';return i.decode()}))}""",k)
    actual=t.evaluate('document.documentElement.scrollWidth')
    assert actual<=width,(width,k,actual)
    assert t.locator('header').bounding_box()['y']>=-.1
   def go(k):
    click('nav [data-page="'+k+'"]')
    verify(k)
   verify('turn');assert state()=='0°'
   click('#prev');assert state()=='355°';click('#next');assert state()=='0°'
   t.keyboard.press('ArrowRight');assert state()=='5°';t.keyboard.press('ArrowLeft');assert state()=='0°'
   point=t.locator('#orbit').bounding_box()
   x=point['x']+point['width']*.63;y=point['y']+.48*point['height']
   t.mouse.move(x,y);t.mouse.down();t.mouse.move(x-98,y,steps=7);t.mouse.up()
   assert state()!='0°'
   click('#mode button:nth-child(2)');verify('turn')
   click('#mode button:nth-child(3)');assert state()=='180°';verify('turn')
   click('[data-a="270"]');assert state()=='270°'
   click('#wide');t.wait_for_selector('#light[open]');click('#zoom')
   assert 'zoom' in t.locator('#bigbox').get_attribute('class')
   t.keyboard.press('Escape');click('#focusOne')
   t.wait_for_selector('#light[open]');click('#close')
   go('locks');click('#lockcompare .tile button');click('#close')
   assert t.locator('#locks .links a').count()==4
   assert t.locator('#locks .dark').get_attribute('href')=='顾安涯_发束对照.html'
   click('#hairlead .tile:nth-child(2) button');click('#close')
   click('#claycmp .tile:last-child button');click('#close')
   go('compare')
   for i in [1,2,3]:
    click(f'#axis button:nth-child({i})');verify('compare')
    assert ('94.92%' if i==2 else '96.06%') in t.locator('#scores').text_content()
    if i==2:
     t.locator('#slide').focus();t.keyboard.press('End')
     assert '100%' in t.locator('#split').get_attribute('style')
     t.keyboard.press('Home')
   go('fabric');go('inspect')
   t.locator('#mapSwitch').focus();t.keyboard.press('End')
   assert t.locator('#atlases').evaluate('e=>getComputedStyle(e).getPropertyValue("--uv").trim()')=='1'
   click('#atlases button')
   assert t.locator('#uvlarge').is_visible();click('#zoom');click('#close')
   t.go_back();verify('fabric')
   go('turn');t.close()
   ans['tested'].append([width,height])
   print(width,height,'OK',flush=True)
  bg.close()
  assert not errors,errors
  ans['testedControls']=['direct local load','5 panels','72 step wrap and angle buttons','pointer drag','arrow keys','face and hair views','modal open, fit, zoom, escape','comparison axes and wipe','UV overlay','history','no horizontal overflow']
  writej(D/'08_本地查看页复验.json',ans)
if __name__=='__main__':run()
