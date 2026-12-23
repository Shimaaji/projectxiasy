"""Local evidence plates. All photographic panels are direct unmodified Blender renders.
The SVG cross sections use the measured vertices, with a common scale on both axes.
"""
from catalog_j import *
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,html,math
TMP=stage();OUT=release()/'对照'
PINE='#143934';COAL='#12322e';GOLD='#d5a454';SEAM='#93622f'
CSS="""
*{box-sizing:border-box}html,body{padding:0;margin:0}body{font-family:'Microsoft YaHei UI','Microsoft Yahei',sans-serif;background:#fffefa;color:#153c35;-webkit-font-smoothing:antialiased;font-size:24px;font-variant-numeric:tabular-nums}
figure,section,h1,h2,p{margin:0}img{display:block}h1{font-size:55px;font-weight:600;line-height:1.3;letter-spacing:.045em}h2{font-size:30px;line-height:1.44}
header{background:#11332f;color:#fcfaf2;padding:37px 55px 34px;display:flex;justify-content:space-between;align-items:center}
header p{font-size:20px;letter-spacing:.21em;color:#e3c995;margin-bottom:8px;font-weight:500}.r{text-align:right}header .r b{font-size:26px;display:block;margin-bottom:9px;letter-spacing:.04em}
header .r span{font-size:21px;color:#bfd4c8}main{padding:32px 48px 27px}
.lbl{color:#6f7e76;letter-spacing:.05em;font-size:22px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:26px}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.pic{position:relative;overflow:hidden;background:#f6f5f0}.pic img{width:100%;height:100%;object-fit:cover;object-position:50% 50%}
footer{display:flex;justify-content:space-between;align-items:center;padding:24px 49px;background:#ecf1eb;color:#425e53;font-size:21px}
footer b{color:#193f37;letter-spacing:.1em;font-family:Consolas;}
.key{display:flex;gap:28px;align-items:center;justify-content:center}.key span{display:flex;align-items:center}.key i{display:inline-block;width:31px;height:5px;margin-right:10px}
.bar{padding:2px 1px 17px;display:flex;justify-content:space-between;align-items:center}
.bar h2{display:flex;gap:15px;align-items:center}
.index{background:#305a4c;color:#fffdf7;padding:6px 13px;font-size:21px;border-radius:4px;letter-spacing:.04em}
.fig{background:#f4f4ef;border-top:1px solid #dddeda;padding:0 10px}
.fig svg{display:block;width:100%;height:auto}.legend{display:flex;align-items:center;justify-content:space-between;font-size:22px;padding:20px 2px 14px;color:#46665b}
.summary{display:flex;align-items:baseline;justify-content:space-between;border-top:1px solid #cad5cf;padding:18px 3px 0;color:#4f6d62;font-size:21px}
.summary strong{font-weight:500;color:#153c35;font-family:'Segoe UI';font-size:36px;line-height:1.2}
.summary b{font-size:18px;letter-spacing:.01em;font-weight:normal}
.cap{position:absolute;left:17px;top:17px;color:#315649;background:#fffdf6ee;padding:7px 14px;font-size:20px;letter-spacing:.025em}
"""
def header(side,title,role,meta):
 return f'<header><div><p>顾安涯　/　J　　{side}</p><h1>{title}</h1></div><div class="r"><b>{role}</b><span>{meta}</span></div></header>'
def footer(s,idx):return f'<footer><span>{s}</span><b>G · J　 /　 {idx}</b></footer>'
def img(path,style=''):
 p=TMP/(path+'.png');assert p.is_file(),p
 return f'<img src="{p.resolve().as_uri()}" style="{style}"/>'
def doc(t):return '<!doctype html><html lang="zh-CN"><meta charset=utf-8><style>'+CSS+'</style><body>'+t+'</body></html>'
def take(b,w,key,content):
 target=TMP/'plates';target.mkdir(exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
 f=target/(key+'.html');f.write_text(doc(content),'utf-8')
 p=b.new_page(viewport={'width':w,'height':700})
 p.goto(f.resolve().as_uri());p.evaluate('Promise.all([...document.images].map(x=>x.decode()))')
 p.evaluate('document.fonts.ready')
 h=p.evaluate('document.body.scrollHeight')
 p.set_viewport_size({'width':w,'height':h})
 assert p.evaluate('document.documentElement.scrollWidth')==w
 p.screenshot(path=str(OUT/(key+'.png')),full_page=True)
 print(key,w,h,flush=True);p.close()
def line(v,colour,r,shift=0):
 x=lambda v:45.+v[0]*7.84;y=lambda v:58.-v[1]*7.84
 pts=' '.join(f'{x(p):.2f},{y(p):.2f}' for p in v)
 return f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="{r}" stroke-linecap="round" stroke-linejoin="round"/>'
def diagram(d,ref):
 v=d['points']
 def dot(p,c):return f'<circle cx="{45.+p[0]*7.84:.3f}" cy="{58.-p[1]*7.84:.3f}" r="5.6" fill="{c}"/>'
 base='<path d="M 45 58 H 699" stroke="#bccdc1" fill="none" stroke-width="1.8" stroke-dasharray="5 6"/>'
 ink=base+line(v[10:21+1],SEAM,5.)+line(v[:11],PINE,6.5)+dot(v[0],PINE)+dot(v[10],PINE)+dot(v[-1],SEAM)
 span=ref['exterior']
 leg='<path d="M 45 157 v 9 h 78.4 v-9" stroke="#708a7c" fill="none" stroke-width="2.3"/><text x="84" y="194" fill="#526e61" text-anchor="middle" font-size="19">10 mm</text>'
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 715 224">{ink}{leg}</svg>'
def cmp_plate(b,k,key,side,desc,angle):
 v=json.loads((TMP/'fold_metrics.json').read_text('utf-8'))[k]['strip']
 i=v['frame'];ref=v['rest']
 A=v['raw'][i-1];B=v['opened'][i-1]
 text=header('百褶裙',side,desc+'　/　第 '+str(i)+' 帧',f'同一姿态　·　{angle}　·　静姿褶面宽 {ref["exterior"]:.1f} mm')
 text+='<main><div class="grid2">'
 for j,(lab,d)in enumerate([('off',A),('on',B)]):
  name,mode=(('原蒙皮','关闭展开修正'),('展开内褶','开启展开修正'))[j]
  colour=['#7c6b53','#255943'][j]
  text+=f'<section><div class="bar"><h2><span class="index" style="background:{colour}">'+('A'if not j else'B')+f'</span>{name}</h2><div class="lbl">{mode}</div></div>'
  text+='<div class="pic" style="height:512px">'+img(f'proof2/{k}/{lab}_{i:04}', 'object-position:50% 22%')+'</div>'
  text+='<div class="fig">'+diagram(d,ref)+'</div>'
  text+='<div class="summary">'+''.join(f'<span>{a}　<strong>{d[label]:.1f}</strong> <b>mm</b></span>' for a,label in [('褶面宽','exterior'),('内褶开口','gap'),('总跨度','span')])+'</div></section>'
 text+='</div><div class="legend" style="margin-top:24px"><div class="key">'+f'<span><i style="background:{PINE}"></i>外露褶面</span><span><i style="background:{SEAM}"></i>内侧折返</span></div>'
 text+=f'<div>第 {v["pleat"]} 片近裙边截面　 ·　两图同一比例　 ·　长度按三维网格测量</div></div></main>'
 text+=footer(f'外露褶面贴近静姿宽度，内褶开口由 {A["gap"]:.1f} mm 增至 {B["gap"]:.1f} mm。腿部与两侧折线的位置保持一致。',key[:2])
 take(b,1680,key,text)
def main(args):
 with sync_playwright()as pl:
  b=pl.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-component-update'])
  if 'ab'in args:
   cmp_plate(b,'leap','01_抬膝与内褶展开','高抬膝时的褶面与内褶','前跃','左侧')
   cmp_plate(b,'repeat','02_二次落地与缓冲','落地缓冲时的褶面变化','连续弹跳','左侧')
   cmp_plate(b,'run','03_跑步修正对照','跑步时的侧面褶线','轻快跑步','右侧')
  more(b,args)
  b.close()
def contact(b):
 data=json.loads((TMP/'sections.json').read_text('utf-8'))
 text=header('碰撞复核','距离最近的两个时刻','五组新动作　/　6,229 次采样','按交付工程计算　·　相机画面与几何截面对照')
 text+='<main><div class="grid2">'
 for k,name,shot,x0,y0,labels in [
  ('hop','轻跳　·　蹬离前','F_24.25',632.21,198.69,('右肩袖','后发')),
  ('repeat','连跳　·　蹲停下压','D_88.5',568.37,309.75,('左大腿','内褶'))]:
  d=data[k];m=d['distance'];x=359.5;scale=29.;a=x-.5*scale*m;u=x+.5*scale*m
  text+=f'<section><div class="bar"><h2>{name}</h2><div class="lbl">第 {d["frame"]} 帧</div></div>'
  text+='<div class="pic" style="height:475px">'+img('proof2/'+k+'/'+shot,'object-position:50% 32%')
  text+=f'<div style="position:absolute;inset:0;overflow:hidden"><svg viewBox="0 0 960 892" style="width:100%;top:-80.65px;position:absolute;left:0"><g fill="none"><circle cx="{x0}" cy="{y0}" r="35" stroke="#183c33" stroke-width="7"/><circle cx="{x0}" cy="{y0}" r="35" stroke="#ffda84" stroke-width="4"/></g></svg></div></div>'
  wires=''
  for ss,col in zip(d['section'],[PINE,SEAM]):
   outline=' '.join(f'M {x+v[0]*scale:.3f} {139-v[1]*scale:.3f} L {x+w[0]*scale:.3f} {139-w[1]*scale:.3f}'for v,w in ss)
   wires+=f'<path d="{outline}" fill="none" stroke-width="3.6" stroke="{col}" stroke-linecap="round"/>'
  text+=f'<div class="fig"><svg viewBox="0 0 719 278" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="mesh{k}" width="29" height="29" patternUnits="userSpaceOnUse"><path fill="none" d="M0 29V0H29" stroke="#dce4dc"/></pattern></defs><rect width="719" height="278" fill="url(#mesh{k})"/>{wires}<path d="M{a} 139H{u}" stroke="#b34c32" stroke-width="3"/><circle cx="{a}" cy="139" r="5" fill="{PINE}"/><circle cx="{u}" cy="139" r="5" fill="{SEAM}"/><path d="M30 236v7h58v-7" fill="none" stroke="#547165" stroke-width="2"/><text x="30" y="227" font-size="18" fill="#507065">2 mm</text></svg></div>'
  text+=f'<div class="summary"><div class="key"><span><i style="background:{PINE}"></i>{labels[0]}</span><span><i style="background:{SEAM}"></i>{labels[1]}</span></div><div>最小间距　<strong>{m:.3f}</strong> mm</div></div></section>'
 text+='</div></main>'+footer('金圈标出最近点的画面位置。下图沿最近点连线剖开，红线为两表面间距，每格 1 毫米。','05')
 take(b,1680,'05_最小间距与网格截面',text)
def overview(b):
 text=header('动作一览','跳跃、落地与下蹲','五组动作　/　615 帧','30 帧/秒　·　每列为同一动作的两个时刻')
 grid='<div style="display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px">'
 text+='<main>'+grid
 shots=[('hop','A',34,'腾空','B',46,'落地屈膝'),('leap','B',39,'前跃提膝','A',52,'错步缓冲'),('side','A',34,'向右腾空','B',46,'收脚承重'),('sit','B',47,'屈髋停留','A',75,'侧移重心'),('repeat','A',50,'第二跳','B',89,'落地蹲停')]
 for j,(k,a,fr,desc,b2,fr2,desc2)in enumerate(shots):
  text+=f'<section><div class="bar"><h2 style="font-size:28px"><span class="index">0{j+1}</span>{CN[k]}</h2></div>'
  for angle,i,s in [(a,fr,desc),(b2,fr2,desc2)]:
   text+='<div class="pic" style="aspect-ratio:960/1112">'+img(f'rush/{k}/{angle}_{i:04}')+'</div>'
   text+=f'<div style="display:flex;justify-content:space-between;align-items:center;margin:11px 5px 19px"><span style="font-size:22px">{s}</span><b style="font:22px Consolas;color:#637568">F {i:03}</b></div>'
  text+='</section>'
 text+='</div></main>'+footer('在动作对照页切换镜头，可同帧查看发尾摆动、裙褶开口和鞋底落点。','00')
 take(b,1840,'00_动作一览',text)
def hair(b):
 text=header('长发随动','腾空后的发尾与衣袖','前跃与侧跳　/　后侧近景','每一行从左向右读　·　逐帧定位可看半速近景')
 text+='<main>'
 for k,title1,kind,arr in [('leap','前跃','左脚先落，屈膝减速，发尾随后回落',[(38,'提膝'),(46,'左脚触地'),(52,'重心压低'),(57,'发尾回落')]),('side','侧跳','右脚先落，手臂收回，后发滑过袖外',[(34,'向右腾空'),(41,'换脚承重'),(52,'手臂回收'),(57,'重心回正')])]:
  text+=f'<div class="bar"><h2>{title1}</h2><div class="lbl">{kind}</div></div><div class="grid4">'
  for i,s in arr:
   text+='<section><div class="pic" style="aspect-ratio:960/892">'+img(f'proof2/{k}/F_{i:04}')+'</div>'
   text+=f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:22px;margin:12px 6px 20px"><span>{s}</span><b style="font:22px Consolas;color:#637568">F {i:03}</b></div></section>'
  text+='</div>'
  if k=='leap':text+='<div style="border-top:1px solid #d2dbd3;margin:4px 0 23px"></div>'
 text+='</main>'+footer('画面中重叠的轮廓可结合网格截面复查。两段均使用交付工程中的烘焙动作。','04')
 take(b,1780,'04_袖臂与腰背避让',text)
def more(b,args):
 if 'rest'in args:overview(b);hair(b)
 if 'near'in args:contact(b)
if __name__=='__main__':main(sys.argv[1:])