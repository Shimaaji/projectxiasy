from webqa import *
def event(t,key):
    t.keyboard.press(key);ready(t)
def css(q,s):return '[data-'+q+'="'+str(s)+'"]'
def state(t):
    return t.evaluate('''()=>({view:st.scene,compare:st.compare,visible:glview.lastMeshes.length,q:glview.lastMeshes.reduce((n,p)=>n+p.faces,0),picked:st.sel,name:chosen()?.name||'',actualWidth:cam.width,actualHeight:cam.height,light:st.light,angle:[st.az,st.el],span:st.span,mode:st.mode,wire:st.wire,error:glview.gl.getError()})''')
def pixels(t):
    return t.evaluate('''()=>{
      const gl=glview.gl,w=cam.width,h=cam.height;
      let p=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,p);
      let bands=st.compare==='one'?1:2,ww=w/bands,boxes=[];
      for(let a=0;a<bands;a++){
        let l=ww,r=0,b=h,top=0,count=0,crc=0,diff=0;
        for(let y=0;y<h;y++)for(let x=0;x<ww;x++){
          let j=(w*y+a*ww+x)*4;
          if(p[j+3]<45)continue;
          l=Math.min(l,x);r=Math.max(r,x);b=Math.min(b,y);top=Math.max(top,y);count++;
          let s=p[j]+257*p[j+1]+65543*p[j+2];
          crc=(Math.imul(crc,16777619)^s)>>>0;
          if(Math.abs(p[j]-p[j+2])>16)diff++;
        }
        boxes.push({padding:[l,b,ww-1-r,h-1-top],covered:count,colored:diff,hash:crc});
      }
      return boxes;
    }''')
def change(t,sel,value):
    t.locator(sel).evaluate('(el,val)=>{el.value=val;el.dispatchEvent(new Event("input"))}',str(value));ready(t)
def check(t,sc,c,out):
    status=state(t)
    assert status['view']==sc and status['error']==0
    px=pixels(t)
    assert px[-1]['covered']>7000,(sc,c,px)
    if c=='paper':
        t.locator('#paper img').evaluate('async el=>await el.decode()')
    if c in ('high','raw'):assert px[0]['covered']>7000
    if any(min(row['padding'])<=0 for row in px if row['covered']):print('framing',sc,c,px,flush=True)
    out.append(dict(view=status,pixels=px))
def tests():
    result=dict(viewer=pagepath.name,sha256=hashlib.sha256(pagepath.read_bytes()).hexdigest(),network='offline, isolated Playwright context, local file',views=[],modes={},selection={},light=[],angles={},interactions=[])
    with sync_playwright() as pw:
        web,t,err,urls=page(pw,1440,900)
        result['version']=web.version
        try:
            ready(t)
            assert t.evaluate("()=>glview.gl.getError()")==0
            checks={'all':(84,98882),'head':(50,48669),'body':(34,50213),'wear':(128,141920),'bag':(44,44850),'folio':(21,9122),'case':(49,16076)}
            for sc,(num,q) in checks.items():
                sample(t,sc);check(t,sc,'one',result['views'])
                s=state(t);assert (s['visible'],s['q'])==(num,q),s
                print(sc,num,q,flush=True)
                if sc=='wear':
                    shot(t,'trial')
                    click(t,css('angle',0));check(t,sc,'front',result['views'])
                    continue
                click(t,css('comp','raw'));check(t,sc,'raw',result['views'])
                if sc in ('head','bag'):
                    click(t,css('comp','high'));check(t,sc,'high',result['views'])
                    shot(t,'proof'+sc)
                click(t,css('comp','paper'))
                for a in range(3):
                    click(t,css('angle',a));check(t,sc,'paper',result['views'])
                    assert t.evaluate('st.paper')==a
                if sc=='body':shot(t,'suit')
            print('All sources compared',flush=True)
            sample(t,'head')
            for k in range(5):
                click(t,css('style',k))
                s=state(t);assert s['mode']==k and s['error']==0
                result['modes'][str(k)]=pixels(t)[0]['hash']
                if k==4:shot(t,'ops')
            assert len(set(result['modes'].values()))==5
            click(t,'#wire');assert state(t)['wire']
            result['modes']['wire']=pixels(t)[0]['hash']
            assert result['modes']['wire']!=result['modes']['4']
            click(t,css('style',2));shot(t,'wire');click(t,'#wire')
            click(t,css('style',0));click(t,css('angle',4))
            for ang in [-148,-85,0,47,98]:
                change(t,'#light',ang)
                result['light'].append([ang,pixels(t)[0]['hash']])
                if ang in (-85,47):shot(t,'light'+str(ang))
            assert len(set(x[1] for x in result['light']))==5
            click(t,'#sun')
            bbox=t.locator('#scene').bounding_box()
            x=bbox['x']+bbox['width']*.5;y=bbox['y']+bbox['height']*.5
            t.mouse.click(x,y);ready(t)
            s=state(t);print('Picked',s['name'],flush=True)
            assert s['picked']!=0
            result['selection']['canvas']=s
            click(t,css('act','focus'))
            click(t,css('act','solo'))
            assert state(t)['visible']==1
            click(t,css('act','hide'));assert state(t)['visible']==0
            click(t,'#reveal');assert state(t)['visible']==50
            t.fill('#query','兔夹');ready(t)
            hits=t.locator('.leaf').count()
            if not hits:t.fill('#query','兔');ready(t);hits=t.locator('.leaf').count()
            print('search matches',hits,flush=True)
            assert hits>=4
            click(t,'.leaf .name');sid=state(t)['picked'];assert sid
            result['selection']['list']=state(t)
            click(t,css('act','uv'));t.locator('#uv').wait_for(state='visible');shot(t,'uv')
            assert len(t.locator('#uvfoot').inner_text())>20
            click(t,'#uvlines');t.wait_for_timeout(100);event(t,'Escape')
            t.fill('#query','');click(t,'#fit');select=t.evaluate('chosen().group.slice(0,2)')
            click(t,css('eye','g'+select));assert state(t)['visible']<50
            click(t,'#showall')
            event(t,'Escape')
            assert state(t)['picked']==0 and state(t)['visible']==50
            t.mouse.move(x,y);s=state(t);t.mouse.wheel(0,-210);t.wait_for_timeout(160);ready(t)
            assert state(t)['span']<s['span']
            t.mouse.down();t.mouse.move(x+120,y+71,steps=4);t.mouse.up();ready(t)
            assert state(t)['angle']!=s['angle']
            old=t.evaluate('st.center');t.mouse.down(button='right');t.mouse.move(x+30,y+54,steps=4);t.mouse.up(button='right');ready(t)
            assert old!=t.evaluate('st.center')
            event(t,'r');s=state(t);click(t,'#turn');t.wait_for_timeout(450);click(t,'#turn')
            assert not t.evaluate('st.spin') and s['angle']!=state(t)['angle']
            result['interactions']=['component visibility','group visibility','isolate','focus','show all','search','UV','pointer pick','pan','orbit','wheel zoom','spin','keyboard']
            sample(t,'case')
            for a in ('0','180','123.96'):
                click(t,css('open',a));assert t.evaluate('st.open')==float(a)
                result['angles'][a]=pixels(t)[0]
                if a=='0':shot(t,'shut')
            assert len(set(r['hash'] for r in result['angles'].values()))==3
            change(t,'#hinge',52.79);assert t.evaluate('st.open')==52.79
            with t.expect_download() as grab:click(t,'#screenshot')
            dest=CHECK/'sample.png';grab.value.save_as(dest);im=Image.open(dest)
            alpha=np.asarray(im.getchannel('A'))
            assert im.size==tuple(t.evaluate('[cam.width,cam.height]')) and alpha.min()==0 and alpha.max()==255
            result['png']={'dimensions':im.size,'alpha':True,'title':grab.value.suggested_filename}
            click(t,'#gallery');t.locator('#album').wait_for(state='visible')
            result['plates']=t.evaluate('''async()=>{let a=Array.from(document.querySelectorAll('#photos img'));await Promise.all(a.map(el=>el.decode()));return a.map(el=>[el.alt,el.naturalWidth,el.naturalHeight])}''')
            assert len(result['plates'])==23
            event(t,'ArrowRight');assert t.evaluate('photoNo')==9
            click(t,'#natural');assert t.locator('#photo').evaluate('el=>el.classList.contains("zoom")')
            event(t,'Escape')
            from webactions import checkactions
            result['hair_and_contacts']=checkactions(t,state,pixels,css)
            result['interactions']+=['hair variants','intersection lines','gap pins','pair visibility restore','lid lines']
            print('passed',result['interactions'],result['png'],flush=True)
            result['consoleErrors']=err;result['externalRequests']=urls
            assert not err and not urls
            savejson(C/'审模页_离线交互.json',result)
        except Exception:
            shot(t,'fault');print(state(t));raise
        finally:web.close()
if __name__=='__main__':tests()
