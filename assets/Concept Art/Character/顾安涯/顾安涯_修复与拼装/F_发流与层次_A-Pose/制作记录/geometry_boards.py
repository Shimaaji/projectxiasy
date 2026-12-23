"""Clay proofs are geometry projections with no hair textures or ramps."""
from parting_eval import *
from preview_gu import EDGE,sync_playwright
from pathlib import Path
BUNDLE=PIC/'发束'
def proof(n,img):
 BUNDLE.mkdir(exist_ok=True,parents=True)
 Image.fromarray(img).save(BUNDLE/(n+'.png'))
def stills(m):
 e=load()
 targets=[(0,(0,-46.,86.,77.,696,326),'根部'),(0,(0,-49.,173.,291.,590,632),'正面'),(90,(0,-19.,167.,291.,590,632),'侧面'),(38,(0,-40.,163.,278.,590,632),'斜面')]
 for azi,box,loc in targets:
  for tag in ['E','F','Q','H']:
   surf=m if tag=='F' else e
   out=region(surf,azi,0,params=box)if tag in ['E','F'] else rawpart(azi,tag,0,params=box)
   proof(tag+'_'+loc,out)
   if tag in ['E','F'] and loc!='根部':proof(tag+'_分色'+loc,region(surf,azi,1,params=box))
 for tag,surf in [('E',e),('F',m)]:
  for az,side in zip([0,59,90],['正','斜','侧']):
   proof(tag+'_连续'+side,region(surf,az,1,params=(0,-52.,269.,495.,646,1046)))
def htmlpage(head,sub,body,footer,ext=''):
 return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
 <style>
 *{{box-sizing:border-box}}body{{background:#f9f8f3;color:#23302d;margin:0;padding:38px 44px 31px;font-family:'Microsoft YaHei UI',sans-serif;font-size:22px}}header{{display:flex;align-items:center;justify-content:space-between;gap:30px;margin-bottom:21px}}h1{{font-weight:600;letter-spacing:1px;font-size:39px;margin:0}}p{{margin:0;line-height:1.55}}.stamp{{font-size:19px;letter-spacing:3px;color:#46746b;font-weight:bold}}.lead{{font-size:22px;color:#58665f;margin-top:8px}}main{{display:grid;grid-template-columns:repeat(4,1fr);gap:11px}}article{{display:grid;align-content:start;grid-template-columns:minmax(0,1fr);gap:7px}}article img{{display:block;width:100%;background:#efeee9}}.bar{{padding:13px 17px;display:flex;justify-content:space-between;gap:4px;font-weight:600;color:#263934;background:#e1e8e2;align-items:baseline}}.bar span{{font-size:.74em;font-weight:400}}.f .bar{{background:#205752;color:#fff}}footer{{margin:21px 0 0;color:#4b5e54;font-size:19px;display:flex;align-items:center;justify-content:space-between;gap:35px}}{ext}</style></head><body><header><div><h1>{head}</h1><p class="lead">{sub}</p></div><div class="stamp">顾 安 涯　 /　F</div></header><main>{body}</main><footer>{footer}</footer></body></html>"""
def snap(path,width,content,zoom=1):
 with sync_playwright()as p:
  b=p.chromium.launch(executable_path=EDGE,headless=True)
  t=b.new_page(viewport={'width':width,'height':20},device_scale_factor=zoom)
  t.goto(PIC.as_uri()+'/');t.set_content(content)
  t.evaluate("async () => {await document.fonts.ready; await Promise.all([...document.images].map(i=>i.decode()))}")
  t.screenshot(path=str(path),full_page=True);b.close()
def columns(specs):
 out=''
 for title,tag,q,files in specs:
  imgs=''.join('<img src="'+(f if isinstance(f,Path)else BUNDLE/(f+'.png')).absolute().as_uri()+'">' for f in files)
  out+='<article class="'+q+'"><div class="bar">'+title+'<span>'+tag+'</span></div>'+imgs+'</article>'
 return out
def boards():
 desc=[('旧版 E','原分束','', 'E'),('Tripo 高模','轮廓参考','','H'),('直出四边面','截面参考','','Q'),('修订 F','连续厚束','f','F')]
 body=columns([(t,h,b,[tag+'_'+s for s in ['根部','正面','侧面']])for t,h,b,tag in desc])
 snap(PIC/'03_中分与厚束.png',1728,htmlpage('中分与刘海的高低差','每列从上到下依次为中分局部、正面和侧面。四组使用相同的正交投影。',body,'<p>原始参考包含 Tripo 生成的脸部，修订版沿用 E 的头型与五官。这里仅对照发束。</p><b>无贴图几何检查</b>'))
 body=columns([(t,s,cl,[tag+'_连续'+v])for t,s,cl,tag,v in [('旧版 E','正面','','E','正'),('修订 F','正面','f','F','正'),('修订 F','斜侧','f','F','斜'),('修订 F','侧面','f','F','侧')]])
 snap(PIC/'04_整束分色.png',1768,htmlpage('从中分连续落向胸前','青色标出左右两条独立的主束。橙色的贴脸短束从刘海两侧向下收尖。',body,'<p>黄、橙、赭色属于前脸刘海，粉紫是耳下细发，灰蓝色是后发。</p><b>模型分色检查</b>'))
if __name__=='__main__':
 tag=sys.argv[1]
 if tag!='only':stills(load('F')if tag=='F' else Model().load(tag))
 boards()
