from review_test import *
import hashlib
def runcheck():
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True)
        p,e,r=page_open(b,(1450,876))
        checks=[]
        E=p.evaluate
        for kind in ['A','B']:
            p.locator('[data-v="'+kind+'"]').click()
            p.locator('#inspection').click()
            capture(p,'cross'+kind)
            assert E('()=>!!review')
            arr=E('''()=>{
             const out=[];
             for(const pair of listContact()){
               currentZone(pair.category,pair.objects);
               if(review.objects.some(p=>!p)||review.objects[1]===review.objects[0])throw Error("missing");
               if(contactData().objects.join()!=pair.objects.join())throw Error("pair");
               const seg=pair.segment_um;
               if(seg.length!==6*(pair.hits-pair.tol_only))throw Error("length");
               let outside=0;
               for(let i=0;i<seg.length;i+=3){
                  const [x,y]=surface(seg[i]*1e-6,seg[i+1]*1e-6,seg[i+2]*1e-6);
                  if(x<0||y<0||x>W||y>H)outside++;
               }
               if(outside||parts().filter(visible).length!==2)throw Error("bad frame");
               out.push([pair.objects,pair.hits,outside]);
             }
             return out
            }''')
            assert len(arr)==(120 if kind=='A' else 107)
            checks.append(dict(version=kind,pairs=len(arr),triangle_pairs=sum(q[1] for q in arr),outside=sum(q[2] for q in arr)))
            p.locator('#zone').select_option(value='袖口与手腕')
            p.locator('#nextContact').click()
            assert E('()=>review.pos')==1
            p.locator('#prevContact').click()
            assert E('()=>review.pos')==0
            p.locator('#pairWide').click()
            p.locator('#pairFlag').click()
            p.locator('#pairOnly').click()
            assert E('()=>!review.only&&!review.line')
            p.locator('#pairFrame').click()
            p.locator('#pairFlag').click()
            p.locator('#pairOnly').click()
            p.locator('[data-m="2"]').click()
            capture(p,'wrist'+kind)
            p.locator('#endInspection').click()
            assert E('()=>!review && $("contactPane").hidden && !$("uvpane").hidden')
        p.locator('#inspection').click()
        p.locator('[data-v="C"]').click()
        p.wait_for_function('()=>S.ver==="C"')
        assert E('()=>!review&&$("inspection").disabled')
        p.locator('[data-v="A"]').click()
        p.locator('#inspection').click()
        p.locator('#zone').select_option(value='披肩与蝴蝶结')
        capture(p,'capecontact')
        p.keyboard.press('Escape')
        assert E('()=>!review')
        for w in [320,360,390,415,640,651,680,716,720,721,745,795,880,899,901,960,1010,1031,1100,1151,1161,1240,1366,1440,1600]:
            p.set_viewport_size({'width':w,'height':805});p.wait_for_timeout(60)
            over=E('''()=>[document.body.scrollWidth>innerWidth,...Array.from(document.querySelectorAll("header,#stageTop,#looks,#mode,#views,#actions,#under,aside,#coords,#uvbar,button")).filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>[(x.id||x.textContent.trim().slice(0,9)),x.clientWidth,x.scrollWidth])]''')
            if over!=[False]:print('Overflow',w,over)
        print('verified',checks,len(e),len(r))
        assert not e and not r
        savejson(C/'review_contacts.json',dict(browser=b.version,checks=checks,sha256=hashlib.sha256(VIEWER.read_bytes()).hexdigest(),errors=e,external=r))
        b.close()
if __name__=='__main__':runcheck()