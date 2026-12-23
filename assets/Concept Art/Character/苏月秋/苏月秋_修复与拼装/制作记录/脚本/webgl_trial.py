from webdata import *
from playwright.sync_api import sync_playwright
EDGE=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
def browser(pw):
    return pw.chromium.launch(executable_path=EDGE,headless=True,args=['--enable-unsafe-swiftshader','--no-first-run','--disable-background-networking','--ignore-gpu-blocklist','--disable-component-update','--no-default-browser-check'])
if __name__=='__main__':
    info=json.loads((V/'geo.json').read_text('utf8'))
    files={x.stem:b64(x) for x in V.iterdir() if x.suffix in ('.gz','.webp','.png')}
    page='<meta charset=utf-8><body style="margin:0;background:#f8f6f0"><canvas width=1152 height=680></canvas><script>const meta='+json.dumps(info)+',assets='+json.dumps(files)+';'+(Path(__file__).parent/'webgl.js').read_text('utf-8-sig')+'''
const ctx=new Studio(document.querySelector('canvas'));
for(let o of meta.objects)o.tone=hexRGB(o.rgb);
const group=meta.objects.filter(x=>x.type==="h"),high=meta.high[0],st={compare:'high',mode:0,wire:false,scene:'head',az:18,el:0,center:[.011,-.017,1.423],span:.402,sel:0,light:29,open:123.96};
async function go(){
 await ctx.load(group,[],high);
 ctx.draw(st,group,[],high);
 return [ctx.gl.getError(),ctx.draw(st,group,[],high,[836,314]),ctx.gl.getError(),group.length];
}
</script>'''
    path=D/'shadertest.html';path.write_text(page,'utf8')
    with sync_playwright() as pw:
        web=browser(pw);tab=web.new_page(viewport=dict(width=1152,height=680))
        tab.on('console',lambda m:print(m.type,m.text[:680]))
        tab.on('pageerror',lambda m:print(m.message[:800]))
        tab.goto(path.as_uri());print(tab.evaluate('go()'))
        tab.screenshot(path=D/'shader-test.jpg',quality=96);web.close()

