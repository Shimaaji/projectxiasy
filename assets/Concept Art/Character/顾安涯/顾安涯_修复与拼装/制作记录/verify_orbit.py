from pagecheck import *
import traceback
orb=DEST/'顾安涯_发束对照.html'
def launch3(p):
 return p.chromium.launch(executable_path=EDGE,headless=True)
def page3(host,w,h):
 page=host.new_page(viewport=dict(width=w,height=h))
 page.on('pageerror',lambda e:print('ERROR',e))
 page.on('console',lambda msg: print('console',msg.text[:220]) if msg.type in ('error','warning') else None)
 page.set_default_timeout(12500);page.goto(orb.as_uri())
 page.wait_for_selector('#status',state='hidden')
 return page
def shot(page,key):
 page.wait_for_function("!frame&&state.ready")
 page.screenshot(path=str(TEMP/('ov_'+key+'.png')),full_page=True)

from hashlib import sha256
def verify():
 data={'sha256':sha256(orb.read_bytes()).hexdigest(),'page':orb.name,'model':readj(D/'05_保存复验.json')['sha256'],'sizes':[],'checks':[]}
 with sync_playwright() as p:
  host=launch3(p);data['browser']='Edge '+host.version
  for w,h in [(1440,900),(1080,768),(884,765),(390,844),(360,720)]:
   errors=[]
   t=page3(host,w,h)
   t.on('pageerror',lambda e:errors.append(str(e)))
   def click(sel):t.locator(sel).first.click();t.wait_for_function('!frame')
   def state(q):return t.evaluate(q)
   def fit():
    assert state('document.documentElement.scrollWidth')<=w,(w,state('document.documentElement.scrollWidth'))
    assert state('gl.getError()===gl.NO_ERROR')
   fit();data['sizes'].append([w,h])
   assert state('locks.length')==44 and state('all.filter(o=>o.s===0&&o.code<40).length')==26
   if w==1440:
    assert state('raw.sha')==data['model']
    assert state('all.filter(o=>o.s).reduce((s,o)=>s+o.nf,0)')==351978
    assert state('all.filter(o=>o.s&&o.code<40).reduce((s,o)=>s+o.nq,0)')==63628
    data['highPreviewTriangles']=state('all.filter(o=>!o.s&&o.code!==42).reduce((s,o)=>s+o.nf,0)')
    shot(t,'ready')
   t.evaluate("window.scrollTo(0,0)")
   box=t.locator('#view').bounding_box();cx=box['x'];cy=box['y']+.51*box['height']
   for side in (.25,.75):
    t.mouse.click(cx+box['width']*side,cy)
    t.wait_for_function('!frame')
    assert state('state.sel?.code')==1,(w,side,state('state.sel?.n'))
    click('#reset')
    t.evaluate("window.scrollTo(0,0)")
   t.mouse.move(cx+.7*box['width'],cy);t.mouse.down();t.mouse.move(cx+.48*box['width'],cy-31,steps=4);t.mouse.up()
   assert state('state.az')!=180
   click('#center');click('#plus');assert state('state.zoom')>1;click('#minus')
   click('#cutBtn');fit()
   click('#levels button:nth-child(4)')
   assert state('el("level").value')=='211'
   assert state('hits.length')>19
   hit=state("""()=>{for(let [o,p] of hits){if(o.s&&o.code===1&&o.n.startsWith('21 ')){let r=cutCanvas.getBoundingClientRect();for(let y=1;y<r.height;y+=2)for(let x=r.width*.5;x<r.width;x+=2)if(cc.isPointInPath(p,x*dpr,y*dpr))return [x,y]}}}""")
   assert hit is not None
   t.locator('#cross').click(position={'x':hit[0],'y':hit[1]})
   assert state('state.sel?.code')==1
   t.select_option('#choose',label='中束偏右')
   click('#azimuth button:nth-child(3)')
   if w==1440:shot(t,'center')
   click('#see button:nth-child(2)');assert state('all.filter(visible).length')==3
   click('#see button:nth-child(3)');assert state('all.filter(visible).length')==2
   click('#next');click('#prev')
   assert state('state.sel?.n')=='27 中束偏右'
   click('#grid');click('#shead button:nth-child(2)');fit()
   if w==1440:shot(t,'mesh')
   t.keyboard.press('Escape');assert state('state.sel') is None
   click('#grid');click('#suit');click('#shead button:nth-child(3)')
   assert state('all.filter(visible).length')==122
   click('#preset button:nth-child(2)');assert state('state.az')==0
   click('#cutBtn');fit()
   if w==390:shot(t,'phone')
   assert not errors,errors
   if w==1440:
    for name in ('slice','ends','bangs','ear'):
     t.goto(orb.as_uri()+'#'+name);t.reload()
     t.wait_for_function('state.ready&&!frame')
     if name=='slice':assert state('state.cut') and state('state.sel?.n')=='27 中束偏右'
     if name=='ear':assert state('state.sel?.n')=='26 耳前细束.L'
     if name=='bangs':assert state('state.preset')==1
     if name=='ends':assert state('state.preset')==3
     shot(t,'p_'+name)
    for key in state('locks.map(o=>o.id)'):
     t.select_option('#choose',value=str(key));t.wait_for_function('!frame')
     assert state('state.sel.id')==key
    assert not errors
   print(w,'OK',flush=True);t.close()
  host.close()
 data['checks']=['two mesh panels','44 selectors','3D picking on both sides','cross-section picking','azimuth drag','zoom','isolation by region and object','body, wire and layer toggles','shortcuts','4 deep links','no overflow','no WebGL errors']
 writej(D/'12_发束对照复验.json',data)
if __name__=='__main__':verify()
