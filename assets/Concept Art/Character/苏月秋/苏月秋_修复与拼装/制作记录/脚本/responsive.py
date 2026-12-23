from webqa import *
def trial():
    with sync_playwright() as pw:
        web,tab,errors,urls=page(pw,390,844,True)
        try:
            ready(tab)
            results=[]
            for name,w,h,id,cmp in [('phone',390,844,'all',None),('phigh',390,844,'head','high'),('ppaint',390,844,'case',None),('prows',360,740,'bag',None),('tablet',768,1024,'head',None),('laptop',1280,720,'case','paper'),('tiny',950,637,'head','high'),('narrow',1024,600,'all',None),('mini',320,600,'all',None),('horiz',844,390,'head','high')]:
                tab.set_viewport_size(dict(width=w,height=h));ready(tab);sample(tab,id,cmp)
                a=tab.evaluate('''()=>[cam.width,cam.height,getComputedStyle(panel).display,Array.from(document.querySelectorAll('button')).filter(el=>el.offsetWidth&&el.getBoundingClientRect().right>innerWidth+.01).map(el=>el.title||el.textContent).slice(0,6)]''')
                print(name,a,flush=True)
                assert not a[-1] and a[0]>0 and a[1]>0,a
                shot(tab,name)
                click(tab,'#trace')
                tab.locator('#pair').wait_for(state='visible');ready(tab)
                status=tab.evaluate("""()=>({width:cam.clientWidth,height:cam.clientHeight,bad:Array.from(document.querySelectorAll('#tracebar button,#tracebar select,#tracebar output,.bar button')).filter(q=>{
                    const r=q.getBoundingClientRect();return q.offsetWidth&&(r.left<-.1||r.right>innerWidth+.1||r.bottom>innerHeight+.1)
                }).map(q=>q.title||q.id||q.textContent)})""")
                print('contact',name,status,flush=True)
                if name in ['phigh','horiz','mini','tiny']:shot(tab,name+'traces')
                results.append(dict(width=w,height=h,group=id,mode=cmp or 'one',canvas=a[:2],overflow=a[-1],check_overlay=status))
                click(tab,'#endcheck')
            assert not errors and not urls
            savejson(C/'审模页_视口尺寸.json',dict(sha256=hashlib.sha256(pagepath.read_bytes()).hexdigest(),version=web.version,viewports=results,console_errors=errors,external=urls))
            print(errors,urls)
        finally:web.close()
if __name__=='__main__':trial()
