"""HTML typesetting of final Blender stills. All photographs of the model reference actual saved renders."""
from delivery_h import *
from playwright.sync_api import sync_playwright
from html import escape
import shutil
S=ART/'渲染';D=TMP/'boards'
source={
 'main':'01_托腮全身','beauty':'02_微露齿','art':'03_托腮半身','hand':'04_戒指与手势','angle':'05_右前方','other':'06_左前方','side':'07_弯肘与肩袖','shoes':'08_鞋袜与站位',
 'AP':'11_绑定正面','APs':'12_绑定侧面','APb':'13_绑定背面','APw':'14_绑定斜面','straight':'15_正脸','eyes':'16_眉梢与眼睫','lip':'17_唇线与上齿','portrait':'18_正面近景','face30':'19_左侧表情','faceN':'20_右侧表情'}
for j,t in enumerate(['正面','左前','左侧','背面','右前','右侧'],1):source['p'+str(j)]=str(20+j)+'_托腮'+t
swatches=['#2c3b2f','#72834e','#b6bc84','#dbbc78','#a488ac']
scores={'A':'绑定母版','P':'原画托腮','G':'抬手与浅笑','T':'转身与回摆'}
def path(tag):
 if tag in source:return S/(source[tag]+'.png')
 if tag in ['ref','detail','g']:return ART/'原画参考'/({'ref':'顾安涯（校服）.png','detail':'原画取景_面部.png','g':'G_上一版正脸.png'}[tag])
 if '/'in tag:return S/'动作帧'/(tag.replace('/','_')+'.png')
 raise KeyError(tag)
def src(tag):
 if tag in source:return TMP/'renders'/('P' if tag[0].islower()and tag not in ['straight','lip','eyes','portrait','face30','faceN'] else 'A')/tag/'0001.png'
 g,a,f=tag.split('/')
 return TMP/'renders'/g/a/f'{int(f):04d}.png'
actions=['G/glance/'+str(i)for i in [1,19,52,82,94,116]]+['T/step/'+str(i)for i in [1,42,74,103]]+['T/silk/76','T/silk_off/76','T/retour/76','T/retour/42']
def stage():
 mkdir()
 S.mkdir(parents=True,exist_ok=True);(S/'动作帧').mkdir(exist_ok=True)
 for tag in list(source)+actions:
  p=src(tag);q=path(tag)
  if not q.is_file() or sha(p)!=sha(q):shutil.copyfile(p,q)
 shutil.copyfile(G/'对照/原画参考/原画取景_面部.png',path('detail'))
 shutil.copyfile(G/'对照/细节/06 正脸.png',path('g'))
def rel(k):return path(k).relative_to(OUT).as_posix()
def uri(k):return path(k).resolve().as_uri()
def img(k,style=''):return f'<img src="{uri(k)}" style="{style}" alt="{escape(k)}">'
def box(x,y,w,h,inside='',style='',cls=''):
 return f'<div class="box {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}">{inside}</div>'
def image(x,y,w,h,k,mode='contain',style=''):
 return box(x,y,w,h,img(k,'object-fit:'+mode+';'+style),'background:var(--paper);overflow:hidden')
def label(x,y,w,n,caption,sub=''):
 return box(x,y,w,65,f'<b>{n}</b><span>{caption}</span><small>{sub}</small>',cls='caption')
def chip(x,y,w,n,caption):
 return box(x,y,w,40,f'<i>{n}</i>{caption}',cls='chip')
def rule(x,y,w,h=1):return box(x,y,w,h,'','background:#d3cdbf')
css="""
:root{--paper:#f5f3ee;--ink:#26382c;--light:#687065;--gold:#94773d;--serif:Georgia,'Noto Serif SC','SimSun',serif}
*{box-sizing:border-box;margin:0;padding:0}html,body{background:#fffdf9;color:var(--ink);font-family:'Microsoft YaHei',sans-serif;overflow:hidden}
body{position:relative}.box{position:absolute}.serif{font-family:var(--serif)}img,svg{width:100%;height:100%;display:block;object-fit:contain}
.caption,.chip,.spot{display:flex;align-items:center}.caption b,.chip i{font:italic 21px Georgia;display:inline-block;margin-right:19px;color:var(--gold)}.caption span{font:600 23px var(--serif);letter-spacing:2px}.caption small{font-size:16px;color:#6b6f63;margin-left:auto}
.chip{font-size:18px;letter-spacing:1px}.chip i{font-size:19px;margin-right:12px}
.spot{font:500 19px var(--serif);letter-spacing:2px;color:#57644e}
table{font-size:20px;width:100%;border-collapse:collapse}th,td{text-align:right;padding:17px 4px;border-bottom:1px solid #d3cdbf;font-weight:400;font-variant-numeric:tabular-nums}th{font-size:17px;color:#7a796a}td:first-child,th:first-child{text-align:left}tr.em td{font-weight:700;color:#2c4834;background:#edefe5}td:first-child,th:first-child{padding-left:10px}td:last-child,th:last-child{padding-right:10px}
"""
def heading(w,n,title,sub):
 if not n:title='顾安涯'
 mark='<div style="display:flex;gap:5px;align-items:center">'+''.join(f'<div style="width:21px;height:7px;background:{c}"></div>'for c in swatches)+'</div>'
 return (box(53,34,860,75,title,'font-weight:600;font-size:47px;letter-spacing:4px;line-height:1.48',cls='serif')+
 box(w-826,41,770,46,sub,'text-align:right;letter-spacing:2px;font:500 21px/46px var(--serif)')+
 rule(54,120,w-108)+box(54,119,76,3,'','background:#927846')+
 box(55,137,750,20,f'GU ANYA &nbsp; / &nbsp; {"CHARACTER" if not n else "CHARACTER STUDY"} &nbsp; &nbsp; H &nbsp; · &nbsp; {n:02d}','font:15px Georgia;letter-spacing:3px;color:#8b754b')+
 box(w-181,142,129,12,mark))
def footer(w,h,left,right='顾安涯　/　校服'):
 return rule(54,h-65,w-108)+box(55,h-56,w-110,42,f'<div>{left}</div><div>{right}</div>','display:flex;align-items:center;justify-content:space-between;font-size:17px;letter-spacing:.8px;color:#6f7367')
def hero():
 w,h=1668,1430
 q=heading(w,0,'','原画姿势　 /　 托腮浅笑')
 q+=image(54,185,632,1125,'main')+image(706,185,908,1125,'beauty')
 q+=label(56,1307,625,'01','托腮','全身')+label(708,1307,903,'02','一线齿白','近景')
 q+=footer(w,h,'左手托腮，食指停在下颌旁。眉梢微抬，笑意渐深。','BLENDER　 /　 H')
 return w,h,q
def compare():
 w,h=1544,1540
 q=heading(w,1,'原画与托腮','校服立绘　 /　 三维还原')
 q+=image(54,184,703,1224,'ref')+image(787,184,703,1224,'main')
 q+=label(55,1406,697,'01','设定原画','顾安涯（校服）')+label(789,1406,697,'02','三维模型','长焦全身')
 q+=footer(w,h,'画面右侧是角色左手。双脚前后略错开，重心轻偏向一侧。')
 return w,h,q
def face():
 w,h=1790,1444;q=heading(w,2,'眉眼与浅笑','眉梢、上睫、下睫　 /　 嘴角与齿白')
 for i,(k,a)in enumerate([('detail','原画取景'),('g','上一版'),('straight','这一版')]):
  x=54+i*567
  q+=image(x,183,548,598,k,'cover')+label(x,780,545,str(i+1).zfill(2),a,['托腮','G　/　闭唇','H　/　微露齿'][i])
 q+=image(54,865,952,422,'eyes','cover','object-position:50% 53%')+image(1027,865,709,422,'lip','cover')
 q+=label(54,1286,945,'04','眼尾与睫毛','眼角收尖，下睫疏开')+label(1028,1286,705,'05','唇弧','轻扬一侧嘴角')
 q+=footer(w,h,'眉梢、眨眼、笑意和微露齿都可以单独调节。')
 return w,h,q
def body():
 w,h=1710,1370;q=heading(w,3,'身段比例','A-Pose　 /　 同项目角色与参考工程')
 ht=1056;w0=594;x0=54;y0=185
 q+=image(x0,y0,w0,ht,'AP')
 rec=readj(TMP/'proportions.json')
 a,*b=rec['references']
 for k,label0 in [(0,'发顶'),(-1,'下巴'),(2,'肩'),(7,'髋'),(8,'膝'),(-2,'鞋底')]:
  z=a['mm'][k] if k>=0 else a['chin'] if k==-1 else 0
  y=y0+round(((824-z)/1764+.5)*ht)
  x=351+round({0:0,-1:0,2:128,7:80,8:75,-2:75}[k]*ht/1764)
  q+=box(x,y,665-x,1,'','border-top:1.5px dashed #87774d95')+box(x-4,y-4,8,8,'','border-radius:50%;background:#ae8a48;box-shadow:0 0 0 2px #fdf9ef')+box(673,y-17,78,34,label0,'font:17px/34px Microsoft YaHei;color:#675b3c')
 x=809;wid=w-x-54
 q+=box(x,183,wid,45,'穿鞋身高中的各段占比','font:600 30px var(--serif);letter-spacing:2px')
 q+=box(x,253,wid,60,'肩、髋、膝均取关节中心到底面的高度，除以各模型的总高。','font-size:19px;line-height:1.8;color:#5e685c')
 table='<table><tr><th>样本</th><th>头身比</th><th>肩高</th><th>髋高</th><th>膝高</th></tr>'
 for i,r in enumerate(rec['references']):
  title=['顾安涯 H','夏拾言 I','参考工程','林雪歌'][i];classes='em'if i==0 else''
  table+=f'<tr class="{classes}"><td>{title}</td><td>{r["heightDividedByHead"]:.2f}</td>'+''.join(f'<td>{r["percent"][j]:.2f}%</td>'for j in [2,7,8])+'</tr>'
 q+=box(x,315,wid,365,table+'</table>')
 for i,(v,t,a) in enumerate([('6.48','原画估算','按发顶至下巴的距离折算。歪头、脚位和透视都会影响这个数值。'),('6.33','模型实测','鞋底至发顶约 165.2 厘米，含发头高约 26.1 厘米。保留上一版轮廓。'),('31.65%','膝关节高度','小腿比夏拾言略长，和林雪歌接近。检查了屈膝、脚踝活动和转身落脚。')]):
  y=690+185*i
  q+=rule(x,y,wid)+box(x,y+37,195,80,v,'font:italic 47px Georgia;color:#866530')
  q+=box(x+211,y+27,wid-213,44,t,'font:600 25px var(--serif)')+box(x+211,y+76,wid-213,94,a,'font-size:19px;line-height:1.8;color:#505c51')
 q+=footer(w,h,'参考工程为夏拾言目录中的「人工智能+能工智人」5.3。林雪歌按发壳高度计算，未计高马尾和饰件。')
 return w,h,q
def row(n,title,sub,stuff,h0,note):
 step=int(1680/len(stuff));w=90+len(stuff)*step;h=185+h0+146
 q=heading(w,n,title,sub)
 for i,(k,txt)in enumerate(stuff):
  x=54+step*i
  q+=image(x,185,step-18,h0,k)+label(x+1,185+h0,step-21,f'{i+1:02d}',txt)
 q+=footer(w,h,note)
 return w,h,q
def ap():return row(4,'绑定三视图','A-Pose　 /　 正交相机',[('AP','正面'),('APs','角色左侧'),('APb','背面')],979,'保留 A-Pose。蒙皮后在零姿态与静置姿态间切换，顶点位置一致。')
def spin():return row(5,'托腮转面','肩、手腕、下颌　 /　 四向核对',[('p1','正面'),('p3','角色左侧'),('p4','背面'),('p6','角色右侧')],826,'两侧手势保持不对称。袖口黄铜扣随袖筒沿外侧转动，戒指随无名指弯曲。')
def hand():return row(6,'指尖与下颌','托腮　 /　 肩袖与表情',[('angle','从角色右侧看'),('beauty','正面近景'),('other','从角色左侧看')],652,'三幅画面采用同一姿势，食指与下巴之间保留很小的间距。')
def swing():
 w,h=1708,1468;q=heading(w,7,'发尾与裙摆','转身第 76 帧　 /　 相同机位与手调姿势')
 for x,tag,n,sub,t in [(54,'T/silk_off/76','01','关闭摆动','保留身体和衣发基础跟随'),(864,'T/silk/76','02','开启摆动','四个区域的摆幅均为 1')]:
  q+=image(x,185,790,763,tag,'cover')
  q+=label(x,948,790,n,sub,t)
 data=[a for a in readj(TMP/'finalT_scan.json')['records'] if a['detail']]
 q+=box(54,1041,1300,43,'各区控制骨的最大附加位移','font:600 24px var(--serif);letter-spacing:.8px')
 for i,(a,c) in enumerate([('后发　21.8 mm','#29654f'),('裙褶　18.1 mm','#986798')]):
  q+=box(1187+i*240,1040,238,43,'<b style="width:30px;height:4px;margin-right:14px;background:'+c+'"></b>'+a,'color:'+c,cls='spot')
 lines=[]
 for j in [0,10,20]:
  y=205-j*7.9
  lines.append(f'<text x="2" y="{y+6}" fill="#776f5f">{j}</text><path stroke="#d5cfc1" d="M 52 {y} H 1568"/>')
 for j in [1,25,49,73,97,121,145]:
  x=52+(j-1)*1516/144
  lines.append(f'<text x="{x}" y="240" text-anchor="middle" fill="#776f5f">{j}</text>')
 for key,c in [('locks','#29654f'),('pleat','#986798')]:
  a=np.array([i['detail'][key]for i in data])
  pos=[(52+i*1516/144,205-y*7.9)for i,y in enumerate(a)]
  pts=' '.join(f'{x:.2f},{y:.2f}'for x,y in pos)
  x,y=pos[np.argmax(a)]
  lines.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="3.6" stroke-linejoin="round"/><circle fill="{c}" cx="{x}" cy="{y}" r="5.7" />')
 q+=box(55,1096,1598,260,'<svg viewBox="0 0 1598 260" style="font:17px Microsoft YaHei">'+''.join(lines)+'</svg>')
 q+=footer(w,h,'横轴为帧数，纵轴为毫米。每帧记录该区最大的惯性偏移，不包含转身本身的移动。')
 return w,h,q
def timeline():
 w,h=1724,1326;q=heading(w,8,'托腮与转身','动作关键帧　 /　 30 帧每秒')
 for j,(f,t) in enumerate([(1,'收住笑意'),(19,'眨眼'),(52,'抬起左手'),(94,'微露齿白')]):
  x=54+408*j
  q+=image(x,185,392,490,'G/glance/'+str(f))+chip(x,680,392,f'{f:03d}',t)
 for j,(k,t) in enumerate([('step/1','准备'),('step/42','向左'),('retour/42','向左 · 背面'),('step/74','向右'),('retour/76','发尾跟随'),('step/103','回正')]):
  x=54+272*j
  q+=image(x,754,256,437,'T/'+k)+chip(x,1196,252,k.split('/')[1].zfill(3),t)
 q+=footer(w,h,'上排为托腮，下排为转身。转身第 145 帧接回第 1 帧，循环播放使用前 144 帧。')
 return w,h,q
def overlay(mode):
 z=readj(TMP/'rig.json');lines=[]
 back=mode=='hair'
 w,h=(1464,2600) if back else (1620,2880)
 def mapco(p):
  l=h/(1756 if back else 1764)
  return round(w*.5+p[0]*1000*l*(-1 if back else 1),2),round(h*.5+(824-p[2]*1000)*l,2)
 def line(a,b,color,th=4.8,dash=''):
  return f'<path d="M {a[0]},{a[1]} L {b[0]},{b[1]}" stroke="{color}" stroke-width="{th}" fill="none" stroke-linecap="round" stroke-dasharray="{dash or "none"}"/>'
 def dot(p,color,r=10):
  return f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" fill="{color}" stroke="#faf5df" stroke-width="3"/>'
 nodes=[]
 for name,b in z['bones'].items():
  g=b['group']
  if name=='root' or name.startswith('forearm.roll'):continue
  a,t=mapco(b['head']),mapco(b['tip'])
  if mode=='body':
   if g not in ['arms','legs','root','spine','digits']:continue
   C='#3f85ac' if name.endswith('.L') else '#bd6451' if name.endswith('.R') else '#92703b'
   th=5 if g=='digits' else 10
   lines+= [line(a,t,'#fffcf3',th+4),line(a,t,C,th)]
   nodes+= [dot(a,C,6 if g=='digits' else 15),dot(t,C,5 if g=='digits' else 9)]
  elif (mode=='hair' and g=='locks')or (mode=='cloth' and g in ['jacket','pleat','cascade']):
   c={'locks':'#368781','cascade':'#a96289','pleat':'#a27929','jacket':'#8e5f44'}[g]
   opacity=.58 if (mode=='cloth' and b['head'][1]>.01)else 1.
   nodes.append(f'<g opacity="{opacity}">'+dot(a,c,11.4 if g=='locks' else 12.8)+'</g>')
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'+''.join(lines+nodes)+'</svg>'
def diagram():
 w,h=1806,1466;q=heading(w,9,'骨架与衣发控制','静置骨骼投影　 /　 控制点位置')
 for i,(mode,k,name,sub)in enumerate([('body','AP','人体关节','左右分色'),('hair','APb','长发背面','88 个控制点'),('cloth','AP','耳前与校服','6 ＋ 20 ＋ 72 个控制点')]):
  x=54+572*i
  q+=image(x,185,554,984,k)+box(x,185,554,984,overlay(mode))
  q+=label(x,1168,552,f'{i+1:02d}',name,sub)
  bodytext=['红色为角色右侧，蓝色为角色左侧。骨架集合 10 可以显示手脚 IK 和肘、膝的极向控制。','后发由 11 列、每列 8 个位置控制。下段回摆更明显，靠近肩的位置保留厚度。','紫色为耳前发，棕色为西装下摆，金色为裙褶。裙子的 18 道褶各有 4 个高度可调。'][i]
  q+=box(x,1246,539,130,bodytext,'font-size:19px;line-height:1.82;color:#5c665b')
 q+=footer(w,h,'按实际绑定坐标投影。首图略去根骨与前臂旋转辅助骨，后两图只标示衣发控制骨的起点。')
 return w,h,q
boards=[hero,compare,face,body,ap,spin,hand,swing,timeline,diagram]
boardnames=['00_顾安涯','01_原画与托腮','02_眉眼与浅笑','03_身段比例','04_绑定三视图','05_托腮转面','06_指尖与下颌','07_发尾与裙摆','08_托腮与转身','09_骨架与衣发控制']
def boardpath(i):return ART/(boardnames[i]+'.png')
def draw(nums):
 D.mkdir(exist_ok=True)
 with sync_playwright()as p:
  browser=p.chromium.launch(channel='msedge',headless=True,args=['--disable-background-networking','--disable-component-update'])
  page=browser.new_page(viewport={'width':1600,'height':1400})
  for index in nums:
   w,h,inside=boards[index]();f=D/(str(index)+'.html')
   f.write_text(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>{css}</style><body style="width:{w}px;height:{h}px">{inside}</body></html>',encoding='utf-8')
   page.set_viewport_size(dict(width=w,height=h));page.goto(f.as_uri())
   page.evaluate('async()=>{await Promise.all(Array.from(document.images,i=>i.decode()));await document.fonts.ready}')
   problems=page.evaluate('Array.from(document.querySelectorAll(".box")).filter(a=>a.scrollHeight>a.clientHeight+2||a.scrollWidth>a.clientWidth+3).map(x=>[x.textContent.slice(0,70),x.scrollHeight,x.clientHeight,x.scrollWidth,x.clientWidth])')
   if problems:print('overflow',problems)
   page.screenshot(path=str(boardpath(index)))
   print(boardpath(index).name,flush=True)
  browser.close()
if __name__=='__main__':
 stage()
 draw([int(k)for k in sys.argv[1:]] or range(len(boards)))
