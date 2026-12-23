"""Print local contact sheets in Edge. Input = saved Blender PNGs or the supplied artwork. No inpainting or retouching."""
from preview_gu import *
from proof_list import *
from html import escape
import re
SEAL=re.search(r'<svg id="seal".*?</svg>',(D/'查看页模板.html').read_text('utf8'),re.S).group()
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
html,body{background:#fcfbf7;color:#203e35;overflow:hidden;font-family:'Microsoft YaHei UI','Microsoft YaHei',sans-serif;font-synthesis:none}
h1,h2,.serif{font-family:STZhongsong,SimSun,'Noto Serif CJK SC',serif}
header{display:flex;align-items:center;position:absolute;top:0;left:64px;right:64px;height:145px;gap:23px;border-bottom:2px solid #c6c8b6}
#seal{color:#996d32;width:56px;height:67px}
h1{font-size:62px;letter-spacing:.09em;line-height:1.1;font-weight:600;color:#153d35}
h2{font-size:48px;font-weight:600;letter-spacing:.095em;padding-left:39px;border-left:2px solid #c4c6b9;line-height:1.1;margin-left:7px}
.sub{margin-left:8px;color:#5d6e5c;font:400 24px/1.5 'Microsoft YaHei UI';letter-spacing:.06em}
.no{margin-left:auto;display:flex;align-items:center;gap:27px;color:#a07537}
.no span{font:600 18px/1.45 Georgia;text-align:right;letter-spacing:4px}
.no b{font:italic 58px/1 Georgia}
aside{position:absolute;bottom:0;left:64px;right:64px;border-top:2px solid #c8cab9;height:80px;display:flex;align-items:center;justify-content:space-between;gap:18px}
aside span{font-size:23px;letter-spacing:.038em;line-height:1.4;color:#475e57}
aside em{font:normal 600 18px Georgia;letter-spacing:4px;color:#8c6d40}
figure{position:absolute;display:flex;flex-direction:column;min-height:0;overflow:hidden}
figure picture{width:100%;min-height:0;position:relative;flex:1;background:#f5f3ee;overflow:hidden}
img{object-fit:contain;width:100%;height:100%;position:absolute;top:0;left:0;display:block}
figcaption{line-height:1.42;flex:0 0 52px;display:flex;align-items:center;justify-content:center;gap:17px;color:#29473e;font-size:24px;white-space:nowrap;letter-spacing:.055em;overflow:hidden}
figcaption b{color:#986f38;letter-spacing:.05em;font:italic 600 23px Georgia}
.f b{color:#877b73}.f{color:#776d62}.art b{font:600 18px 'Microsoft YaHei UI';color:#92652c;letter-spacing:.1em}
.art picture{background:white}
"""
def target(n):
 if isinstance(n,int):
  return PIC/('细节' if n>0 else '上版')/(stem(abs(n))+'.png')
 if n.startswith('@'):return PIC/'材质调节'/(n[1:]+'.png')
 if n.startswith('_'):return PIC/'分色检查'/(n[1:]+'.png')
 if n.startswith('+'):return PIC/'袖衩与扣眼'/(n[1:]+'.png')
 return PIC/'原画参考'/(n+'.png')
def im(n,label,sizing='contain',pos='center',tag=None):
 file=target(n)
 assert file.is_file(),file
 if isinstance(n,int):key='f' if n<0 else 'g'
 elif n.startswith(('@','_','+')):key='g'
 else:key='art'
 pref=tag if tag is not None else dict(f='F',g='G',art='参考')[key]
 def draw(x,y,w,h):
  return f'<figure class="{key}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><picture><img src="{file.as_uri()}" style="object-fit:{sizing};object-position:{pos}"></picture><figcaption><b>{escape(pref)}</b>{escape(label)}</figcaption></figure>'
 return draw
def segment(row,*args,gap=22):
 weights=[a[0]for a in args]
 def draw(x,y,w,h):
  L=(w if row else h)-gap*(len(args)-1)
  result=''
  for j,(r,obj) in enumerate(args):
   q=round(sum(weights[:j])/sum(weights)*L)
   n=round(sum(weights[:j+1])/sum(weights)*L)-q
   pos=q+gap*j
   result+=obj(x+pos,y,n,h) if row else obj(x,y+pos,w,n)
  return result
 return draw
def cols(*args,**kw):return segment(True,*args,**kw)
def rows(*args,**kw):return segment(False,*args,**kw)
def line(*args,**kw):return cols(*[(1,x) for x in args],**kw)
def board(page,k,name,title,sub,foot,h,layout):
 width=2240;height=h+254
 content=f'<header>{SEAL}<h1>顾安涯</h1><h2>{title}</h2><div class="sub">{sub}</div><div class="no"><span>UNIFORM<br>A-POSE</span><b>{k:02}</b></div></header>'+layout(64,165,width-128,h)+f'<aside><span>{foot}</span><em>GU ANYA　 /　 G</em></aside>'
 page.set_viewport_size(dict(width=width,height=height))
 page.set_content('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>'+CSS+'</style><body>'+content+'</body></html>')
 page.evaluate('async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))}')
 ok=page.evaluate("""[...document.querySelectorAll('figcaption,header,aside,picture')].every(el=>el.scrollWidth<=el.clientWidth+1 && el.scrollHeight<=el.clientHeight+1)""")
 assert ok,name
 path=PIC/(str(k).zfill(2)+'_'+name+'.png')
 page.screenshot(path=str(path))
 print(path.name,width,height,flush=True)
def present(page):
 a=im
 board(page,0,'顾安涯','校服','眼神、长发与衣装细节','保持 A 姿与独立前发。正面、侧面和分件视角均可在离线转面页查看。',1210,
  cols((692,a(5,'左前侧　／　全身')),
       (795,rows((808,a(10,'浅笑　／　原画倾角','cover','center 81%')),(402,a(20,'内层挑染','cover','50% 91%')))),
       (581,rows((350,a(11,'烟紫虹膜','cover')),(384,line(a(28,'麦穗盾徽','cover'),a(39,'袖侧双扣','cover'))),(451,a(47,'白棉短袜与低跟乐福鞋','contain'))))))
 board(page,1,'全身与设定','全身比例','校服立绘与 A 姿','立绘用于核对用色和装饰。A 姿参考用于核对轮廓。G 版保持自然展开的双臂。',826,
  line(a('顾安涯（校服）','校服立绘'),a('顾安涯_全身A-Pose_正面','A 姿正面'),a(1,'模型正面'),a(5,'左前侧'),a(4,'背面')))
 board(page,2,'眉眼与浅笑','眉眼与浅笑','下缘紫光与单侧嘴角','笑弧的最低点回到面中。角色左嘴角微扬，两侧高度差从 1.76 毫米收至 0.62 毫米。',1254,
  rows((569,cols((492,a('原画取景_面部','原画局部')),(492,a(10,'相机对齐原画倾角')),(559,a(-9,'原唇线与眼神','cover')),(559,a(9,'调整后','cover')))),
       (680,cols((535,a(8,'右斜面','cover')),(535,a(6,'正面','cover')),(535,a(7,'左斜面','cover')),
           (497,rows((326,a(11,'虹膜下光','cover')),(345,a(13,'唇线','cover','50% 63%'))))))))
 board(page,3,'发内挑染','长发内侧','向下的丝色与错开的发梢','同一套长发网格。青蓝集中在内侧和下段，外层仍是墨绿。发尾保留不等长的分束。',1054,
  cols((700,a(-19,'内侧原色')),(700,a(19,'内侧竖向挑染')),
       (712,rows((671,cols((231,a('原画取景_发梢','立绘发梢')),(449,a(21,'耳后至发尾','contain','center')))),
                 (515,a(20,'细缕与冷色发尾','cover','50% 63%'))))))
 board(page,4,'鞋袜修复','乐福鞋与白袜','鞋口、足弓与连续袜身','鞋口降低，鞋身略加长。白袜由双层袜身与罗纹折边组成，鞋面、低跟和便士横带可单独编辑。',1333,
  rows((465,line(a(-47,'原鞋型'),a(47,'降低后帮与鞋口'),a(-54,'脱鞋看旧袜色'),a(54,'独立白棉短袜'))),
       (437,line(a(-49,'原鞋侧面'),a(49,'低跟与足弓'),a(55,'从袜筒到脚尖'),a(57,'单独袜身与罗纹'))),
       (407,cols((415,a('原画取景_鞋袜','校服原画')),(505,a(51,'便士带与围缝')),(352,a(53,'单鞋内衬')),(495,a(50,'后跟压片')),(520,a(52,'底纹与跟掌'))))))
 board(page,5,'双侧袖扣','双侧袖扣','正面与外侧','黄铜扣、扣眼和袖衩线沿同一袖筒方向转到外侧。白衬衣上的小扣独立保留。左右均按角色自身标注。',1090,
  rows((1,line(a('原画取景_袖扣','原画袖侧'),a(-37,'左袖正面'),a(37,'左袖正面'),a(38,'左袖外侧'),a(39,'左袖扣眼与开衩'))),
       (1,line(a(-41,'右袖侧面'),a(-40,'右袖正面'),a(40,'右袖正面'),a(41,'右袖外侧'),a(42,'右袖扣眼与开衩')))))
 board(page,6,'西装与盾徽','西装与盾徽','从布面到金线','翻领滚边和袋盖有独立选区。盾形包边与麦穗为单独网格，可从侧面查看绣线的厚度。',1270,
  rows((1,cols((720,a(-24,'原上装','cover')),(720,a(24,'调整后','cover')),(576,a(26,'衬衣领与罗纹','cover')))),
       (1,line(a(-28,'原胸袋与盾徽','cover'),a(28,'刺绣与袋边','cover'),a(29,'金线侧面','cover'),a(30,'肩下与肘弯','cover')))))
 board(page,7,'裙褶与双手','裙褶与双手','折边、指节与戒指','沿用 F 版的 18 道裙褶。裙摆补上内贴边和压线，手部细化了指节、甲面、掌纹及暗银戒。',1290,
  rows((584,line(a(-33,'原裙摆'),a(33,'裙腰到裙摆'),a(34,'裙边压线','cover'))),
       (700,cols((482,a(60,'右手')),(482,a(43,'左手')),(482,a(44,'掌心')),(652,a(45,'无名指上的暗银戒'))))))
 board(page,8,'眼神与唇线','表情细节','双眼与嘴角的转面','左右斜面采用相同的俯角与镜头倍率。眼白保留独立材质，瞳底紫光和上方映光可分别调节。',1199,
  rows((521,line(a(-12,'原双眼'),a(12,'上睑阴影与瞳底紫光'))),
       (661,cols((654,a(15,'右斜面')),(754,a(13,'正面')),(654,a(14,'左斜面'))))))
 board(page,9,'光向与色温','光向与色温','同机位的材质测试','各图仅切换主光方向或光色强度。可对照发冠、下颌和织物反光。',644,
  line(a('_基准','基准光'),a('_左窗','左侧来光'),a('_反打','背光'),a('_基础光色','关闭原画光色')))
 board(page,10,'扣眼与缝线','扣眼与缝线','双侧同机位检查','两侧扣眼都朝袖衩延伸。隐藏黄铜扣时仍会看到 A 姿预先计算的扣下阴影。',644,
  line(a('+左袖扣眼','左袖　／　隐藏黄铜扣'),a(39,'左袖　／　正常显示'),a('+右袖扣眼','右袖　／　隐藏黄铜扣'),a(42,'右袖　／　正常显示')))
def main():
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=EDGE,headless=True)
  page=b.new_page(device_scale_factor=1)
  page.goto(PIC.as_uri()+'/')
  present(page)
  b.close()
if __name__=='__main__':main()