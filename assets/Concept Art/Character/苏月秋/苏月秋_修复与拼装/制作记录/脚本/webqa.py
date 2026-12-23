"""Local file development test for the self-contained HTML viewer. No installed user browser profile."""
from webgl_trial import *
import time
CHECK=D/'browser';CHECK.mkdir(exist_ok=True)
pagepath=O/'苏月秋_离线审模.html'
def page(pw,w=1440,h=880,touch=False):
    web=browser(pw)
    tab=web.new_page(viewport=dict(width=w,height=h),has_touch=touch,offline=True,accept_downloads=True,locale='zh-CN')
    tab.set_default_timeout(11000)
    issues=[];urls=[]
    def log(entry):
        issues.append(str(entry)[:430]);print('issue',entry,flush=True)
    tab.on('pageerror',lambda e:log(e.message))
    tab.on('console',lambda m:log(m.text[:360]) if m.type=='error' else None)
    tab.on('request',lambda r:urls.append(r.url) if not r.url.startswith(('data:','file:','blob:')) else None)
    tab.goto(pagepath.as_uri(),timeout=35000)
    return web,tab,issues,urls
def ready(tab):
    tab.locator('#loading').wait_for(state='hidden',timeout=22000)
    tab.evaluate('''()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))''')
def shot(tab,name,w=1250):
    tab.screenshot(path=CHECK/(name+'.png'))
    a=Image.open(CHECK/(name+'.png'));a.thumbnail((w,976));a.save(D/('web_'+name+'.jpg'),quality=94,subsampling=0)
def click(tab,key):
    tab.locator(key).first.click();ready(tab)
def sample(tab,id,compare=None):
    click(tab,'[data-scene="'+id+'"]')
    if compare:click(tab,'[data-comp="'+compare+'"]')
def smoke():
    with sync_playwright() as pw:
        web,tab,issues,urls=page(pw)
        try:
            ready(tab)
            print('Page',tab.title(),tab.evaluate("()=>[st.ready,st.scene,glview.lastMeshes.length,glview.gl.getError()]"),flush=True)
            shot(tab,'full')
            sample(tab,'head','high');shot(tab,'head')
            sample(tab,'case');shot(tab,'case')
            sample(tab,'wear');shot(tab,'wear')
            sample(tab,'bag','paper');shot(tab,'bag')
            sample(tab,'all','raw');shot(tab,'raw')
            print(issues,urls)
        except Exception as e:
            shot(tab,'error')
            raise
        finally:web.close()
if __name__=='__main__':smoke()

