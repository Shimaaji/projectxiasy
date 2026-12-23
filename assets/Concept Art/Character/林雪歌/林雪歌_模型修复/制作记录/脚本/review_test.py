from base import *
from playwright.sync_api import sync_playwright
from time import perf_counter
VIEWER=O/'林雪歌_审模.html'
def page_open(browser,wh=(1420,914),**kwargs):
    page=browser.new_page(viewport={'width':wh[0],'height':wh[1]},**kwargs)
    errors=[];req=[]
    def console(msg):
        if msg.type=='error':errors.append(msg.text[:350]);print('console',msg.text[:350])
    page.on('console',console)
    page.on('pageerror',lambda e:(errors.append(str(e)[:440]),print('Error',str(e)[:340])))
    page.on('request',lambda r:req.append(r.url[:50]) if r.url.startswith(('https','http')) else None)
    start=perf_counter()
    page.goto(VIEWER.resolve().as_uri(),wait_until='domcontentloaded')
    try:page.wait_for_selector('body[data-ready="1"]',timeout=17000)
    except:
        print(page.locator('#splash').inner_text()[:800])
        raise
    print('ready',round(perf_counter()-start,2),page.title(),flush=True)
    return page,errors,req
def capture(p,title):
    p.wait_for_function('()=>!scheduled');p.wait_for_timeout(180)
    p.screenshot(path=str(C/('review_'+title+'.png')),full_page=True,timeout=8000)
def smoke():
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True)
        p,e,r=page_open(b)
        capture(p,'first')
        p.locator('button[data-look="1"]').click()
        capture(p,'head')
        p.set_viewport_size({'width':1198,'height':730});p.locator('button[data-m="2"]').click();capture(p,'wire')
        print('err',e,r,p.evaluate("()=>[W,H,uw,gl.getError()]"))
        b.close()
if __name__=='__main__':smoke()