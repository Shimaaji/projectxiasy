"""Read-only browser playback check with a fresh, headless Edge profile."""
from base import *
from playwright.sync_api import sync_playwright
def run():
    file=O/'动作预览.html'
    errors=[];passed=[]
    with sync_playwright()as p:
        browser=p.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-sync','--no-first-run'])
        tab=browser.new_page(viewport={'width':1440,'height':902})
        tab.on('pageerror',lambda err:errors.append(str(err)))
        tab.on('console',lambda msg:errors.append(msg.text)if msg.type=='error'else None)
        tab.set_default_timeout(6000)
        tab.goto(file.as_uri(),wait_until='load')
        def seekcheck(f,mode):
            tab.wait_for_function("a => mode===a[1] && !v.seeking && v.paused && !locked && cur===a[0] && v.readyState>=2 && Math.abs(1+v.currentTime*30*tick()-cur)<.10 && $('error').hidden",arg=[f,mode])
            passed.append([f,mode,round(tab.evaluate('v.currentTime'),5)])
        def photo(n):
            tab.screenshot(path=D/('page_'+n+'.png'),full_page=True)
        def size(w,h):
            tab.set_viewport_size(dict(width=w,height=h));tab.wait_for_timeout(80)
            assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
        try:
            seekcheck(1,0)
            photo('start')
            assert tab.evaluate("Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)")
            for link in tab.locator('a').all():assert (O/link.get_attribute('href')).is_file()
            tab.locator('.jump').nth(5).click();seekcheck(464,0)
            tab.locator('#inspect').click();seekcheck(541.5,1)
            photo('hero')
            tab.keyboard.press('ArrowLeft');seekcheck(541,1)
            tab.locator('#main').click();seekcheck(541,0)
            tab.keyboard.press('ArrowRight');seekcheck(542,0)
            tab.locator('#prev').click();seekcheck(541,0)
            tab.locator('#n').fill('324.5');tab.locator('#n').press('Enter');seekcheck(324.5,1)
            tab.locator('#main').click();seekcheck(324,0)
            tab.locator('#next').click();seekcheck(325,0)
            tab.locator('#n').fill('365');tab.locator('#n').press('Enter');seekcheck(365,0)
            tab.locator('#loop').click()
            tab.locator('#speed').select_option('1.5')
            tab.keyboard.press('Space')
            tab.wait_for_function('cur>275&&cur<310&&!v.paused&&v.playbackRate==1.5')
            tab.locator('#play').click()
            assert tab.evaluate('v.paused&&section==3&&loop')
            tab.locator('#loop').click()
            tab.locator('#seek').evaluate("(x)=>{x.value=187;x.dispatchEvent(new Event('input'))}")
            seekcheck(187,0)
            for w,h in [(1920,1080),(1366,768),(1130,746),(1024,760),(821,1024),(700,960),(391,832),(350,674),(320,583)]:
                size(w,h)
                if w in [1366,391]:photo(str(w))
            tab.locator('.jump').nth(2).click();tab.locator('#inspect').click();seekcheck(194.5,1)
            tab.locator('#play').click()
            tab.wait_for_function('cur>=196&&!v.paused')
            tab.locator('#main').click()
            tab.wait_for_function('cur>=197&&!v.paused&&mode===0')
            tab.locator('#play').click()
            tab.goto(file.as_uri()+'?check#f=620.5&detail')
            seekcheck(620.5,1);tab.keyboard.press('ArrowRight');seekcheck(620.5,1)
            tab.locator('#n').fill('614');tab.locator('#n').press('Enter');seekcheck(614,1)
            tab.keyboard.press('Space');tab.wait_for_function('v.ended&&cur===620.5')
            tab.keyboard.press('Space');tab.wait_for_function('!v.ended&&cur<60&&!v.paused')
            assert not errors,errors
            print('tested',passed,'errors',errors)
            savejson(A/'离线预览核对.json',dict(sha256=sha(file),edge=browser.version,seek=passed,errors=errors,sizes=[1920,1440,1366,1130,1024,821,700,391,350,320],loop=True,playback_rate=1.5,main_detail_switch_playing=True))
        except:
            print('issues',errors,passed,'player',tab.evaluate('({mode,cur,section,loop,t:v.currentTime,ready:v.readyState,paused:v.paused,seeking:v.seeking,err:v.error?.message})'));photo('error');raise
        finally:browser.close()
if __name__=='__main__':run()