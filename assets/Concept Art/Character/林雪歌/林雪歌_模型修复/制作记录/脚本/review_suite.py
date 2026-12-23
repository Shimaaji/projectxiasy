from review_test import *
import hashlib
import math
def writeqa():
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True)
        page,errs,req=page_open(b,(1440,900))
        E=page.evaluate
        def after():
            page.wait_for_function('()=> (S.spin || !scheduled) && $("splash").hidden')
            assert E('()=>gl.getError()')==0
        def acc(key,expected=None):
            val=E('()=>'+key)
            if expected is not None:assert expected==val,(expected,val)
            return val
        def act(selector):
            page.locator(selector).click();after()
        def look(i):act('[data-look="'+str(i)+'"]')
        def mode(i):act('[data-m="'+str(i)+'"]')
        def variant(k):act('[data-v="'+k+'"]');acc('S.ver',k)
        def clickXY(canvas,x,y):
            rect=page.locator(canvas).bounding_box()
            page.mouse.click(rect['x']+rect['width']*x,rect['y']+rect['height']*y);after()
        def counts(n,q,t=0):
            acc('parts().length',n)
            acc('parts().map(x=>x.quads).reduce((a,b)=>a+b,0)',q)
            acc('parts().map(x=>x.tris).reduce((a,b)=>a+b,0)',t)
        def pin():
            data=acc('({name:S.choice.title,atlas:D.images[S.choice.atlas].label,uv:[S.pin.u,S.pin.v],face:S.pin.face,x:S.pin.pos,ref:$("hex").textContent,px:$("pixelValue").textContent})')
            uv=data['uv'];file=T/data['atlas']
            if not file.exists():file=next(D.glob('quad_*/**/'+data['atlas']))
            with Image.open(file) as tex:
                px=math.floor(tex.width*uv[0]),math.floor(tex.height*(1-uv[1]))
                val=tex.convert('RGB').getpixel(px)
            expected='#%02X%02X%02X'%val
            assert expected==data['ref'] or (file.suffix=='.jpg' and max(abs(int(data['ref'][1+2*i:3+2*i],16)-val[i]) for i in range(3))<=2),(data,expected)
            assert data['px']==str(px[0])+' , '+str(px[1])
            data['original_pixel']=expected
            return data
        counts(85,89475)
        sel=[];evi=[];names=[];layout=[]
        for i in range(6):
            look(i)
            screen=acc('(()=>{for(let n of [[.5,.5],[.45,.46],[.52,.32],[.55,.64],[.39,.41],[.6,.42],[.58,.7],[.44,.67]])if(pick(n[0]*W,n[1]*H))return n;return null})()')
            assert screen
            clickXY('#mesh',*screen)
            value=pin()
            sel.append(value);names.append(value['name'])
            back=acc('(()=>{const m=fromMap(S.pin.u,S.pin.v);return [m.p.title,m.face,...m.pos]})()')
            assert back[0]==value['name'] and back[1]==value['face'] and max(abs(x-y) for x,y in zip(back[2:],value['x']))<1.e-5,(back,value)
            if i==1:
                capture(page,'check_head_pick');act('#nearUV');acc('S.scale',5)
                clickXY('#uv',.50,.50)
                assert value['name']==pin()['name'];act('#fitUV')
                act('#hairflag');acc('parts().filter(isHair).some(visible)',False)
                capture(page,'check_face');act('#all')
            if i==2:
                prev=acc('[S.a,S.b,S.span,S.center]')
                variant('B');counts(80,86452);acc('[S.a,S.b,S.span,S.center]',prev);capture(page,'check_alt')
                variant('C');counts(2,46533,8298);acc('[S.a,S.b,S.span,S.center]',prev);capture(page,'check_raw')
                acc('$("hairflag").disabled',True);acc('$("capeflag").disabled',True)
                clickXY('#mesh',*screen);sel.append(pin());variant('A')
            if i==3:
                act('#capeflag');acc('parts().filter(isCape).some(visible)',False);capture(page,'check_cape')
                act('#all')
            if i==5:capture(page,'check_shoe')
        print('Id and pixel',names,flush=True)
        look(1);mode(1)
        for idx in ['0','90','180','-90']:
            act('button[data-view="'+idx+'"]');acc('S.a',int(idx));acc('S.b',0)
        act('button[data-view="0"]')
        # Test explicit selection and a real UV click on another island.
        page.locator('#object').select_option(value='3');after()
        a=acc('S.choice.title')
        pt=acc('(()=>{const t=parts().find(p=>p.title.includes("虹膜.R"));for(let k=t.start*14;k<(t.start+t.count)*14;k+=42){let x=(DATA[k+6]+DATA[k+20]+DATA[k+34])/3,y=(DATA[k+7]+DATA[k+21]+DATA[k+35])/3;if(x>.19&&x<.30&&((y>.188&&y<.273)||(y>.7&&y<.8)))return [x,1-y]}return null})()')
        assert pt
        clickXY('#uv',*pt);other=pin();sel.append(other)
        assert '虹膜.R' in other['name']
        act('#solo');acc('parts().filter(visible).length',1)
        act('#focus');capture(page,'check_eye')
        act('#solo');act('#hide');acc('parts().filter(visible).length',84);act('#all');acc('parts().filter(visible).length',85)
        act('#reset');acc('S.look',0);acc('S.mode',0)
        mode(3);look(2);capture(page,'check_parts');mode(2);look(3);capture(page,'check_uniform')
        act('#orbit');page.wait_for_timeout(220);act('#orbit');assert acc('S.a')!=-14
        act('#openHelp');acc('$("help").open',True);page.keyboard.press('Escape');acc('$("help").open',False)
        act('#reset')
        R=page.locator('#mesh').bounding_box()
        x,y=R['x']+R['width']/2,R['y']+R['height']/2
        page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+80,y-30,steps=6);page.mouse.up();after()
        assert abs(acc('S.a')+16)>20 and abs(acc('S.b')-3)>5
        before=acc('S.center')
        page.mouse.down(button='right');page.mouse.move(x,y,steps=6);page.mouse.up(button='right');after()
        assert before!=acc('S.center')
        old=acc('S.span');page.mouse.wheel(0,-180);page.wait_for_timeout(200);assert acc('S.span')<old
        page.keyboard.press('w');after();acc('S.mode',2)
        page.keyboard.press('1');after();acc('S.look',0)
        act('#reset')
        for w,h in [(1920,1080),(1366,768),(1120,720),(1040,720),(930,764),(901,699),(800,1048),(685,780),(596,920),(430,940),(390,844),(360,800),(320,710)]:
            page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(120)
            rec=acc('''(()=>{const overflow=Array.from(document.querySelectorAll("header,#stageTop,#looks,#mode,#views,#under,aside,#coords,#uvbar,button")).filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>[(x.id||x.textContent.trim().slice(0,9)),x.clientWidth,x.scrollWidth]);return {w:innerWidth,h:innerHeight,overflow,canvas:[W,H],bodyW:document.body.scrollWidth,atlas:uw}})()''')
            layout.append(rec)
            if rec['overflow'] or rec['bodyW']>w+1:print('overflow',rec,flush=True)
            if w in [390,930,1366,685]:capture(page,'size'+str(w))
        print('requests',req,'errors',errs)
        assert not req and not errs
        savejson(C/'review_test.json',dict(browser=b.version,page=VIEWER.name,hash=hashlib.sha256(VIEWER.read_bytes()).hexdigest(),clicks=sel,layout=layout,errors=errs,external=req,mesh_uv_roundtrip=6))
        b.close()
if __name__=='__main__':writeqa()