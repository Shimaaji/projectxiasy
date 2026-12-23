<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5">
<title>顾安涯 · E 版 A-Pose 设定校对</title>
<style>
:root{--pine:#20463c;--gold:#dbc998;--mid:#526b5f;--line:#d5d7cc;--pale:#e5ede4;--paper:#f5f4ef;--text:#203932;--muted:#65736e;--panel:#f9f9f5}
*{box-sizing:border-box}body{font:14px/1.55 'Microsoft YaHei UI','PingFang SC',system-ui,sans-serif;margin:0;background:var(--paper);color:var(--text)}
button,select,input{font:inherit;accent-color:var(--pine);color:inherit}button,a,select{cursor:pointer;transition:background .16s,color .16s,border-color .16s}
button,select{padding:7px 12px;background:transparent;border:1px solid var(--line);border-radius:7px;white-space:nowrap}
button:hover,select:hover{background:#e5ece2}button[aria-pressed=true],button.primary{background:var(--pine);color:white;border-color:var(--pine)}
button:disabled{opacity:.45;cursor:default}a{text-decoration:none;color:var(--pine)}:focus-visible{outline:3px solid #cb963d;outline-offset:2px}
a:hover{text-decoration:underline}a:focus-visible{border-radius:2px}
header{background:#1b3b33;color:#f6f5eb}.cap,nav,main,.end{width:min(100%,1720px);margin:auto;padding-left:clamp(14px,2.7vw,52px);padding-right:clamp(14px,2.7vw,52px)}
.cap{min-height:76px;display:flex;align-items:center;justify-content:space-between;gap:10px}
h1,h2,p{margin:0}h1{font:600 27px/1.3 'Microsoft YaHei',sans-serif;letter-spacing:4px}
.brand{display:flex;align-items:center;gap:21px}.brand section{padding-left:20px;border-left:1px solid #5d756a}
.cap .tag{font-size:15px;font-weight:600;letter-spacing:2px}.above{font:600 11px/1.4 'Segoe UI',sans-serif;letter-spacing:2.1px;margin-bottom:4px;color:var(--gold)}
.files{display:flex;align-items:center;gap:24px}.files a{color:#ebf1e4;font-size:13px}.files a:first-child{color:var(--gold);font-weight:600}
.bar{border-bottom:1px solid var(--line);background:var(--panel)}
nav{display:flex;gap:clamp(18px,2.35vw,40px);overflow:auto;scrollbar-width:none}nav button{padding:16px 1px 13px;border:none;border-bottom:3px solid transparent;font-size:15px;border-radius:0;color:var(--muted);font-weight:500}
nav button[aria-pressed=true],nav button:hover{color:var(--pine);background:none;border-color:var(--pine);font-weight:bold}
main{display:grid;grid-template-columns:minmax(190px,222px) minmax(0,1fr);gap:clamp(16px,2.1vw,40px);padding-top:20px;padding-bottom:15px}
aside{min-width:0;padding-top:3px;display:flex;flex-direction:column;gap:15px}.over{font:600 12px/1.5 'Segoe UI',sans-serif;color:#83907f;letter-spacing:1.3px;margin-bottom:6px}
h2{font-size:21px;line-height:1.4;letter-spacing:.5px}.desc{font-size:13px;color:var(--muted);line-height:1.8;margin-top:8px}
#list{display:flex;flex-direction:column;gap:4px;overflow:auto;max-height:50vh;scrollbar-width:thin;scrollbar-color:#c7cfc4 transparent;padding-right:4px}
#list button{display:flex;gap:13px;text-align:left;align-items:center;border-color:transparent;border-radius:6px;padding:10px;font-size:14px}
#list button[aria-pressed=true]{background:#dce6dc;border-color:#cddad0;color:#1c4536;font-weight:600}
#list button i{font:500 12px/1.2 'Segoe UI',sans-serif;letter-spacing:1px;color:#879688}#list button[aria-pressed=true] i{color:#376048}
#note{font-size:13px;line-height:1.85;color:#53675b;padding:13px 1px 0;border-top:1px solid var(--line)}#note b{font-weight:600;color:#234638}
#work{min-width:0;background:#fdfdfa;border:1px solid var(--line);border-radius:9px;overflow:hidden;display:grid;grid-template-rows:auto 1fr auto}
.toolbar,#ctrl,.base,.cluster{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.toolbar{padding:12px 14px;justify-content:space-between;border-bottom:1px solid var(--line);min-height:57px}.toolbar button,select,#ctrl button{font-size:13px;padding:6px 12px;min-height:33px}
#tools{gap:5px}#tools button{min-width:33px;padding:5px 9px}#full{margin-left:4px}#hires{margin-left:6px;font-size:13px;font-weight:600}
#view{background:#f1f0eb;min-width:0;min-height:420px;height:calc(100dvh - 308px);display:grid;overflow:hidden;position:relative;touch-action:pan-y;user-select:none}
#view.pair{grid-template-columns:repeat(2,minmax(0,1fr));gap:1px;background:var(--line)}
#view.turn,#view.move{cursor:ew-resize}#view.zoom{cursor:grab;touch-action:none}#view.zoom:active{cursor:grabbing}
.panel{position:relative;overflow:hidden;background:#f4f2ed;background:linear-gradient(90deg,#eeede7,#f4f2ed 5%,#f4f2ed 95%,#eeede7)}.panel.white{background:white}
.frame,.layer{position:absolute;overflow:hidden}.frame img{position:absolute;border:none;left:0;top:0;width:100%;height:100%;pointer-events:none;display:block;-webkit-user-drag:none;max-width:none}
.layer{inset:0}.label{position:absolute;z-index:3;top:12px;left:12px;padding:5px 10px;font-size:12px;font-weight:600;letter-spacing:.4px;border:1px solid #dedfd6;background:#fcfcf4ee;border-radius:5px;pointer-events:none}
.label.last{left:auto;right:12px;color:#eef4ee;background:#224838ef;border-color:transparent}
.split{width:2px;background:#276451;height:100%;position:absolute;z-index:2;top:0;transform:translateX(-1px);pointer-events:none}
.split:after{content:'‹  ›';white-space:pre;text-align:center;font:600 20px/34px Arial;color:white;position:absolute;top:84%;left:-16px;width:34px;height:34px;border-radius:50%;box-shadow:0 0 0 2px #fff9;background:var(--pine)}
#ctrl{background:#fdfdfa;min-height:57px;justify-content:center;padding:10px 15px;border-top:1px solid var(--line);font-size:13px;color:var(--mid)}
#ctrl input{min-width:95px;flex:1;max-width:520px;cursor:pointer;touch-action:none}#ctrl .value{font:600 14px 'Segoe UI';font-variant-numeric:tabular-nums;min-width:45px;text-align:center}
#ctrl .sp{flex:1}#ctrl .tone{width:11px;height:11px;display:inline-block;border-radius:2px;vertical-align:-1px;margin-right:6px}
#ctrl #play{min-width:68px}#error{color:#953c1c;padding:12px;background:#f7eae4}
.end{font-size:12px;color:#68766f;display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;padding-bottom:17px}.end a{color:#526a60}#work:fullscreen{border:none;border-radius:0;grid-template-rows:auto minmax(0,1fr) auto;height:100dvh;width:100vw}#work:fullscreen #view{height:auto;min-height:0}
@media(max-width:1120px){main{grid-template-columns:177px minmax(0,1fr)}.toolbar{gap:7px;padding:8px}.toolbar button,select,#ctrl button{padding:5px 8px}#view{height:calc(100dvh - 326px)}#list button{gap:9px;font-size:13px}}
@media(max-width:880px){
.cap{min-height:64px}.cap h1{font-size:23px;letter-spacing:2px}.brand{gap:12px}.brand section{padding-left:12px}.above{font-size:10px;margin-bottom:1px}.files{gap:11px}.files a:last-child{display:none}.cap .tag{font-size:13px}
nav button{font-size:14px;padding:12px 1px 10px}main{display:flex;flex-direction:column;gap:10px;padding-top:10px}aside{display:contents}aside>div:first-child{display:none}#note{order:3;border:none;padding:1px 5px}
#list{flex-direction:row;max-height:none;padding:2px 0;gap:6px;scrollbar-width:none}#list button{border-color:var(--line);padding:7px 12px;font-size:13px}#list button i{display:none}
#view{height:clamp(345px,58dvh,740px);min-height:0}#hires{font-size:12px}.label{font-size:11px;top:7px;left:7px;padding:3px 6px}.label.last{right:7px}#ctrl{min-height:52px;font-size:12px;padding:9px;gap:6px}.end{gap:4px}.base{gap:6px}
}
@media(max-width:580px){.files a:nth-child(2){display:none}.toolbar{padding:7px}#modes{gap:4px}.toolbar button,select,#ctrl button{font-size:12px;min-height:32px}#tools button{min-width:32px}#tools{margin-left:auto}.files a{font-size:12px}.above{letter-spacing:1px}.end{font-size:11px}.cap .tag{letter-spacing:0}#view.pair{height:clamp(280px,47dvh,500px)}#ctrl .sp{display:none}#ctrl .choices{flex-basis:100%;justify-content:center}#view.turn{touch-action:pan-y}}
</style></head>
<body>
<header><div class="cap"><div class="brand"><h1>顾安涯</h1><section><div class="above">SCHOOL UNIFORM</div><div class="tag">E 版　/　A-Pose</div></section></div>
<div class="files"><a href="./顾安涯_E_校服_A-Pose.blend">Blender 工程 ↗</a><a href="./顾安涯_E_发束引导.hairmesh">发束引导 ↗</a><a href="./00_使用说明.md">制作说明 ↗</a></div></div></header>
<div class="bar"><nav id="tabs" aria-label="检查内容"></nav></div>
<main>
<aside><div><div class="over" id="num"></div><h2 id="heading"></h2><p class="desc" id="desc"></p></div>
<div id="list" aria-label="视图选择"></div><div id="note"></div></aside>
<section id="work" aria-label="模型对照区"><div class="toolbar"><div class="cluster" id="modes"></div>
<div id="tools" class="cluster"><button id="out" title="缩小" aria-label="缩小">−</button><button id="fit" title="恢复适配并居中">100%</button><button id="zin" title="放大" aria-label="放大">＋</button><button id="full">全屏</button><a id="hires" target="_blank" rel="noopener" href="#">看原图 ↗</a></div></div>
<div id="view" aria-label="图像区域"></div><div id="ctrl"></div><div id="error" role="alert" hidden></div></section>
</main>
<div class="end"><span>静态 A-Pose　 ·　 101 个网格　 /　 189,913 个四边面　 /　 51 束头发</span><span><a href="对照/顾安涯_三视图.png" target="_blank">三视图 ↗</a>　　 <a href="制作记录/05_保存复验.json" target="_blank">工程复验 ↗</a></span></div>
<script>
"use strict";
const $=s=>document.getElementById(s), view=$('view'),modes=$('modes'),ctrl=$('ctrl'),list=$('list');
const paths=__IMAGES__;
const a='对照/',orig=a+'原画参考/',d=a+'细节/',b=a+'上版/细节/',before=a+'上版/',mark=orig+'顾安涯_全身A-Pose_正面.png',front='01 正面.png';
const cam=[
 ['脸与颈部',[282.5,19,376,400],'对照发际线、眉眼、下巴和领口。第一颗衬衫纽扣随领口一起上移。'],
 ['全身',[0,0,941,1672],'全身按同一尺度比较。拖动分界线可以查看肩宽、指尖和鞋底。'],
 ['刘海与五官',[339,29,263,277],'刘海沿弧线落在两眼之间，耳前保留弯曲的长束和较细的分梢。'],
 ['衣领与肩线',[232.5,244,476,354],'看颈部露出的长度、衬衫领尖、针织背心和胸前两缕头发。'],
 ['外套与裙褶',[195,295,551,728],'校徽在角色左胸。每侧两枚袖扣、腰侧口袋、下摆和十八道褶都可在工程中分别检查。'],
 ['左手与戒指',[710,590,205,335],'左手指尖向外舒展。单枚戒指跟随校服原画，安放在无名指。辅助正视图另有一圈亮色。'],
 ['右手与袖口',[21,589,205,335],'两枚金属袖扣朝向前外侧，袖口和衬衫白边保留厚度。'],
 ['背发与发尾',[216,435,509,465],'观察发尾在手臂与腰间的负空间。背面的发束可在转面页单独查看。'],
 ['腿与鞋袜',[246,905,449,765],'膝盖、袜口、鞋舌和鞋底采用全身画面的相同比例。'],
 ['侧面全身',[16,0,320,640],'辅助侧面图的视角略斜。以相同身高和头部中线为准观察背发厚度，双腿重合程度不同。','侧面','03 左侧.png'],
 ['侧脸与肩颈',[97,4,160,178],'保留侧脸轮廓和耳前长束弧线。辅助侧面图分辨率较低，近看请同时参考头部三视图。','侧面','03 左侧.png'],
 ['背面全身',[6,0,340,640],'同身高对比。观察发尾是否挡住衣摆、后背光影和手臂角度。','背面','04 背面.png'],
 ['背面发量',[77,4,197,337],'背发保留较厚的大束，中间发梢收尖，内外层的分叉高度错开。','背面','04 背面.png']
];
const details=paths.detail.map(q=>[q.replace(/^\d+ /,''),d+q+'.png',q.match(/^\d/) ? b+q+'.png':null]);
const maps=paths.maps.map(k=>[k.replace('_','　'),'贴图/'+k+'.png',a+'拓扑/'+k+'.png']);
const tabs=[
 {name:'设定对照',eng:'DESIGN',title:'同尺度校对',desc:'模型与全身 A-Pose 设定图共用取景范围。切换左侧底图，可以对比设定、B 版或 D 版。',items:cam},
 {name:'转面',eng:'ROTATION',title:'多角度查看',desc:'从 B 或 D 版选一版与 E 同步对照，每 5° 一帧。拖动视图或使用左右方向键，空格播放与暂停。',items:[['全身','全身'],['脸部','面部'],['单独看头发','头发']]},
 {name:'局部细节',eng:'DETAIL',title:'模型近景',desc:'选取相同相机位置下的两版画面。单独的校服图隐藏了身体和头发。',items:details},
 {name:'发束',eng:'HAIR',title:'发量与分束',desc:'分色图只用于识别发束。深色内层是贴头发底，外层按 51 束分件。',items:[['发色与外形',a+'发束/01 发色与外形.png'],['发束分色',a+'发束/02 发束分色.png'],['下段分叉',a+'发束/03 发尾分色.png'],...['正面','左侧','背面','右侧'].map((t,i)=>[t+'分色',a+'发束/分色_'+i*90+'.png'])]},
 {name:'布线',eng:'TOPOLOGY',title:'四边面布线',desc:'从保存后重读的四边面绘制可见边。以各部件独立视图核对转折处的走线。',items:paths.topo.map(k=>[k.slice(3),a+'拓扑/'+k+'.png'])},
 {name:'贴图与 UV',eng:'TEXTURE',title:'主贴图与 UV',desc:'查看八组主贴图，调节白色线框的可见度。灯光和流向控制图保存在贴图目录。',items:maps},
 {name:'轮廓',eng:'SILHOUETTE',title:'正面剪影',desc:'在 941 × 1672 像素的正面原图上，以相同正交投影比较两版可见区域。',items:[['全身差异',[0,0,941,1672]],['头肩',[222.5,12,496,434]],['发梢与手指',[15,457,911,468]],['腿部',[214,868,513,784]]]},
 {name:'原画与图板',eng:'REFERENCES',title:'设计依据',desc:'校服原画用于核对配色和配件，辅助 A-Pose 主要用于轮廓。下方还可查看静态对照图。',items:[
 ['校服原画',orig+'顾安涯（校服）.png'],['全身正面',mark],['全身三视图',orig+'顾安涯_全身A-Pose_三视图.png'],['头部正面',orig+'顾安涯_头部含发_正面.png'],['头发三视图',orig+'顾安涯_头部含发_三视图.png'],['身体与制服',orig+'顾安涯_身体含颈与校服_三视图.png'],['服装三视图',orig+'顾安涯_整套校服_三视图.png'],['模型三视图',a+'顾安涯_三视图.png'],...['正面近景','正面全身','校服上身','裙摆鞋袜','正面轮廓','侧面发束','背面发束','五官与鬓发','材质分色','正面设定与模型','全身设定与模型','原画光色'].map((t,i)=>[t+'对照',a+String(i+1).padStart(2,'0')+'_'+t+'.png'])]},
 {name:'高模核对',eng:'SCULPT',title:'高模与素模',desc:'以原有配准和同一正交相机检查几何。合并比例下的原始发尾较短，修后长度依据全身设定。',items:['正面','侧面','背面'].flatMap((n,i)=>[
 [n+'素模',a+'轮廓/修后_'+n+'.png',a+'轮廓/高模_'+n+'.png'],
 [n+'叠合',a+'轮廓/叠合_'+n+'.png'],
 [n+'直出贴图',a+'轮廓/直出_'+n+'.png']])},
 {name:'光色',eng:'SHADING',title:'原画光色',desc:'在 Blender 场景属性的自定义属性中，调整「原画光色」。0 与 D 版相同，1 为 E 版。可并排或叠看同机位的实际渲染。',items:[
  ['光色 0 和 1','基准','基础光色','光色 1','光色 0'],
  ['光色 0 和 0.5','过渡','基础光色','光色 0.5','光色 0'],
  ['左侧窗光','左窗','基准','左窗','默认'],
  ['逆光','反打','基准','逆光','默认'],
  ['上方来光','斜顶','基准','斜顶','默认'],
  ['EEVEE 对照','EEVEE','基准','EEVEE','Cycles'],
  ['EEVEE 光色切换','EEVEE','EEVEE基础光色','光色 1','光色 0'],
  ['EEVEE 左侧来光','EEVEE左窗','EEVEE','左窗','默认'],
  ['EEVEE 全身','EEVEE全身',null,'EEVEE']
 ].map(([n,k,p,r,l])=>[n,a+'分色检查/'+k+'.png',p?a+'分色检查/'+p+'.png':null,r,l])}
];
let tab=0,index=0,zoom=1,pan=[0,0],angle=0,reference=true,mode=innerWidth<650?'split':'pair',amount=50,opacity=55,play=0,drag=null,frames=[],labels=[],prior='d';
const clamp=(x,l,r)=>Math.max(l,Math.min(r,x)),fmt=i=>String(i).padStart(2,'0');
function btn(p,txt,click,sel,ttl){let e=document.createElement('button');e.innerHTML=txt;e.type='button';e.onclick=click;if(sel!==undefined)e.setAttribute('aria-pressed',sel?'true':'false');if(ttl)e.title=ttl;p.append(e);return e}
function txt(p,t,id){let e=document.createElement('span');e.textContent=t;if(id)e.id=id;p.append(e);return e}
function range(start,end,val,step,fn,t){let e=document.createElement('input');e.type='range';e.min=start;e.max=end;e.step=step;e.value=val;e.oninput=()=>fn(+e.value);e.setAttribute('aria-label',t);ctrl.append(e);return e}
function choose(i){
 if(i!==tab)index=[0,0,5,0,0,2,0,0,0,0][i];
 tab=i;pause();mode=(i===0?(innerWidth<650?'split':'pair'):(i===6||i===8)?'pair':i===5?'uv':'solo');reference=true;drawTab();
}
function drawTab(){
 const t=tabs[tab];
 [...$('tabs').children].forEach((e,i)=>e.setAttribute('aria-pressed',String(i===tab)));
 $('heading').textContent=t.title;$('desc').textContent=t.desc;$('num').textContent=fmt(tab+1)+'　/　'+t.eng;
 list.innerHTML='';t.items.forEach((r,j)=>btn(list,'<i>'+fmt(j+1)+'</i>'+r[0],()=>{index=j;selectView()},j===index));selectView();
}
function selectView(){
 if(tab===8)mode=index%3===0?'pair':'solo';
 if(tab===9)mode=index===8?'solo':'pair';
 pause();reset(false);
 [...list.children].forEach((e,i)=>e.setAttribute('aria-pressed',String(i===index)));
 const active=list.children[index];if(active){if(innerWidth>880){if(active.offsetTop<list.offsetTop+list.scrollTop)list.scrollTop=active.offsetTop-list.offsetTop;if(active.offsetTop+active.offsetHeight>list.offsetTop+list.scrollTop+list.clientHeight)list.scrollTop=active.offsetTop-list.offsetTop+active.offsetHeight-list.clientHeight}
 else if(active.offsetLeft<list.scrollLeft+list.offsetLeft||active.offsetLeft+active.offsetWidth>list.offsetLeft+list.scrollLeft+list.clientWidth)list.scrollLeft=active.offsetLeft-list.offsetLeft-3}
 let guide=['','两版会同时转动。放大后可拖动画面，转动请用下方角度条。','点击放大可检查边缘。放大后直接拖动，双击可恢复居中。','每束从根部到末梢保持连续。下段各束从不同高度错开，外层保留少数细发。','眼线、袖口、裙摆和鞋口等有设计开边。可在工程中查看完整拓扑。','主 UV 独占贴图区。顺发笔触另用纵向坐标，头发主贴图为 4096 × 4096。','<b>交并比　B　89.9%<br>　　　　　E　96.5%</b><br>该指标只测正面剪影。设定图中的彩边和背景阈值都会影响结果。','原画保留原始比例。切换全屏或点右上角的原图链接查看细节。','高模叠合图中的橙色来自高模，青色来自 E 版，两者重合处为灰绿色。素模图不含贴图和描边。','光色中间值取自工程实际渲染。EEVEE 使用与材质预览相同的分色节点，关闭了合成器的彩色描边。'];
 $('note').innerHTML=tab===0?cam[index][2]:guide[tab];
 update()
}
function older(){return prior==='d'?a+'D版/':before}
function olderName(){return prior==='d'?'D 版':'B 版'}
function selectRef(choices=true){
 let s=document.createElement('select');s.setAttribute('aria-label','底图');s.id='plate';
 s.innerHTML=(choices?'<option value="ref">设定图</option>':'')+'<option value="d">D 版</option><option value="b">B 版</option>';
 s.value=choices&&reference?'ref':prior;s.onchange=()=>{reference=choices&&s.value==='ref';if(!reference)prior=s.value;if(mode==='solo')mode='pair';update()};modes.append(s);
}
function update(){
 let t=tabs[tab],r=t.items[index];modes.innerHTML='';view.innerHTML='';ctrl.innerHTML='';frames=[];labels=[];$('error').hidden=true;
 function mod(m){
  for(const [k,l] of m)btn(modes,l,()=>{mode=k;update()},k===mode)
 }
 let A=null,C=r[1],left=olderName(),right='E 版',crop=null;
 const pair=[['pair','并排'],['split','划线'],['mix','叠看'],['solo','只看 E']];
 if(tab===0){selectRef();mod(pair);C=d+front;A=reference?mark:older()+'细节/'+front;left=reference?'设定图':olderName();crop=r[1];
 if(r[3]){C=d+r[4];A=reference?orig+'顾安涯_全身A-Pose_'+r[3]+'.png':older()+'细节/'+r[4];left=reference?'辅助设定':olderName()}
 }
 if(tab===1){selectRef(false);mod([['solo','只看 E'],['pair','同步对照']]);C=turnPath(false);A=turnPath(true)}
 if(tab===2){if(r[2]){selectRef(false);mod(pair);A=older()+'细节/'+r[1].split('/').pop()}else mode='solo'}
 if(tab===8){if(r[2]){mod(pair);A=r[2];left='Tripo 高模'}else{mode='solo';right=r[0]}}
 if(tab===9){right=r[3];if(r[2]){mod([['pair','并排'],['split','划线'],['mix','叠看'],['solo','只看右图']]);A=r[2];left=r[4]}else mode='solo'}
 if(tab===5){mod([['uv','UV 叠线'],['solo','仅贴图'],['lines','仅布线']]);right=r[1].split('/')[1].split('.')[0];left='贴图';C=mode==='lines'?r[2]:r[1]}
 if(tab===6){mod([['pair','并排'],['split','划线'],['solo','只看 E']]);A=a+'轮廓/B版与设定.png';C=a+'轮廓/E版与设定.png';crop=r[1];left='B　89.9%';right='E　96.5%'}
 if(!modes.children.length){txt(modes,r[0]).style.fontWeight='600'}
 if(tab===7)right=r[0];
 let duo=A&&mode!=='solo';
 view.className=mode==='pair'?'pair':(mode==='split'?'move':'');
 view.classList.toggle('turn',tab===1);
 if(duo&&mode==='pair'){
  panel(A,left,crop,false);panel(C,right,crop,true);
 }else if(duo){
  panel(C,right,crop,true,A,left)
 }else if(mode==='uv'){
  panel(C,right,crop,true,r[2])
 }else panel(C,right,crop,true);
 $('hires').href=C;
 if(tab===1)turnControls();else{
 if(mode==='split'||mode==='mix'||mode==='uv'){
  txt(ctrl,mode==='split'?'分界位置':mode==='mix'?left+'占比':'布线浓度');
  let s=range(0,100,mode==='uv'?opacity:amount,1,n=>{if(mode==='uv')opacity=n;else amount=n;blending()},'对照强度');s.id='alpha';
  txt(ctrl,'','val').className='value';btn(ctrl,'居中',()=>{if(mode==='uv')opacity=50;else amount=50;blending()});
 }else if(tab===6){
  ctrl.innerHTML='<span><i class="tone" style="background:#2A433E"></i>重合</span>　<span><i class="tone" style="background:#4796CF"></i>仅设定图</span>　<span><i class="tone" style="background:#DD6F3D"></i>仅模型</span>';
 }else if(tab===0){
  txt(ctrl,mode==='pair'?'两张图使用同一比例，切换「划线」可拖动分界。':'E 版取景，可放大并拖动。');
 }else txt(ctrl,'放大后拖动平移，双击复位。');
 }
 arrange();blending();
}
function panel(path,title,crop,last,other,subtitle){
 const el=document.createElement('div');el.className='panel'+(path===mark||path.startsWith(orig)?' white':'');view.append(el);
 const f=document.createElement('div');f.className='frame';el.append(f);
 let ims=[],width=crop?crop[2]:0,height=crop?crop[3]:0;
 if(tab===1)[width,height]=[[770,1250],[995,990],[800,1100]][index];
 let record={el,f,ims,width,height,crop,last};frames.push(record);
 function add(parent,path1,alt){
  let im=document.createElement('img');im.alt=alt;im.draggable=false;
  im.onload=()=>{if(!f.isConnected)return;if(!record.width){record.width=im.naturalWidth;record.height=im.naturalHeight;arrange()}};
  im.onerror=()=>{if(!f.isConnected)return;$('error').hidden=false;$('error').textContent='无法读取 '+path1+'。请保留工程旁的对照和贴图文件夹。'};
  if(crop){
    let [x,y,w,h]=crop,iw=941,ih=1672;
    if(tab===0&&cam[index][3]){
     if(path1.startsWith(orig)){ iw=352;ih=640 }
     else{
      let side=cam[index][3]==='侧面',scale=2376/(side?615:612);
      x=(x-(side?170:174.5))*scale+(side?631:728);
      y=(y-(side?14:15))*scale+72;w*=scale;h*=scale;
      iw=1456;ih=2526;
     }
    }
    im.style.cssText='left:'+(-100*x/w)+'%;top:'+(-100*y/h)+'%;width:'+(100*iw/w)+'%;height:'+(100*ih/h)+'%';
  }
  parent.append(im);ims.push(im);im.src=path1;
 }
 add(f,path,title);
 if(other){
  let layer=document.createElement('div');layer.className='layer';f.append(layer);add(layer,other,subtitle||'UV');
  if(mode==='split'){let line=document.createElement('div');line.className='split';f.append(line)}
  if(subtitle)txt(el,subtitle).className='label';
 }
 if(![4,5,7].includes(tab)||view.classList.contains('pair'))txt(el,title).className='label'+(last?' last':'');
}
function arrange(){
 let dims=frames.map(r=>{
  let {el,f,width:w,height:h}=r;if(!w||!h)return;
  let sc=Math.min(el.clientWidth/w,el.clientHeight/h)*zoom;
  return [w*sc,h*sc,el.clientWidth,el.clientHeight]
 });
 let lim=[0,0];
 for(let t of dims)if(t)for(let i of [0,1])lim[i]=Math.max(lim[i],(t[i]-t[i+2])/2);
 for(let i of [0,1])pan[i]=clamp(pan[i],-lim[i],lim[i]);
 dims.forEach((sizes,j)=>{
  if(!sizes)return;let [w,h,pw,ph]=sizes;
  Object.assign(frames[j].f.style,{width:w+'px',height:h+'px',left:((pw-w)/2+pan[0])+'px',top:((ph-h)/2+pan[1])+'px'})
 });
 $('fit').textContent=Math.round(zoom*100)+'%';$('out').disabled=zoom<=1;$('zin').disabled=zoom>=6;
 view.classList.toggle('zoom',zoom>1);
}
function blending(){
 let el=view.querySelector('.layer');if(!el)return;
 const s=mode==='uv'?opacity:amount;
 if(mode==='split'){
 el.style.clipPath='inset(0 '+(100-s)+'% 0 0)';view.querySelector('.split').style.left=s+'%'
 }else el.style.opacity=s/100;
 $('val').textContent=s+'%';$('alpha').value=s;
}
function reset(doArrange=true){zoom=1;pan=[0,0];if(doArrange)arrange()}
function scale(n){zoom=clamp(Math.round(zoom*n*100)/100,1,6);if(zoom<1.03)reset();else arrange()}
function turnPath(old){return (old?older():a)+'转面/'+tabs[1].items[index][1]+'/'+String(angle).padStart(3,'0')+'.webp'}
function step(n){
 angle=(Math.round(n/5)*5+3600)%360;
 for(let {ims,last} of frames)ims[0].src=turnPath(!last);
 $('hires').href=turnPath(false);$('rot').value=angle;$('deg').textContent=angle+'°';
 [...$('presets').children].forEach((e,i)=>e.setAttribute('aria-pressed',String(angle===i*90)));
}
function pause(){clearInterval(play);play=0;if($('play'))$('play').textContent='播放'}
function toggle(){if(play){pause();return}if(tab!==1)return;play=setInterval(()=>{if(frames.every(r=>r.ims[0].complete))step(angle+5)},108);$('play').textContent='暂停'}
function turnControls(){
 btn(ctrl,play?'暂停':'播放',toggle).id='play';
 btn(ctrl,'‹',()=>{pause();step(angle-5)},undefined,'上一个角度');
 range(0,355,angle,5,n=>{pause();step(n)},'旋转角度').id='rot';
 btn(ctrl,'›',()=>{pause();step(angle+5)},undefined,'下一个角度');
 txt(ctrl,'','deg').className='value';
 let ps=document.createElement('div');ps.id='presets';ps.className='cluster choices';ctrl.append(ps);
 ['正','左','背','右'].forEach((t,i)=>btn(ps,t,()=>{pause();step(i*90)},false,t+'面'));step(angle);
}
function line(ev){
 let r=frames[0].f.getBoundingClientRect();
 amount=clamp(Math.round((ev.clientX-r.left)*100/r.width),0,100);blending()
}
view.onpointerdown=ev=>{
 if(ev.button!==0||!frames.length)return;
 let type=zoom>1?'pan':mode==='split'?'split':tab===1?'rot':'';
 if(!type)return;if(tab===1)pause();
 drag={id:ev.pointerId,x:ev.clientX,y:ev.clientY,angle,pan:[...pan],type};
 view.setPointerCapture(ev.pointerId);if(type==='split')line(ev)
};
view.onpointermove=ev=>{
 if(!drag||drag.id!==ev.pointerId)return;
 const dx=ev.clientX-drag.x;
 if(drag.type==='split')line(ev);
 if(drag.type==='pan'){pan=[drag.pan[0]+dx,drag.pan[1]+ev.clientY-drag.y];arrange()}
 if(drag.type==='rot'){let n=drag.angle+Math.round(dx/Math.max(4,view.clientWidth/120))*5;if((n+3600)%360!==angle)step(n)}
};
view.onpointerup=view.onlostpointercapture=view.onpointercancel=()=>drag=null;
view.ondblclick=()=>reset();
$('fit').onclick=()=>reset();$('out').onclick=()=>scale(.8);$('zin').onclick=()=>scale(1.25);
$('full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await $('work').requestFullscreen()}catch(_){$('full').textContent='全屏不可用'}};
document.onfullscreenchange=()=>{$('full').textContent=document.fullscreenElement?'退出全屏':'全屏';arrange()};
document.onvisibilitychange=()=>{if(document.hidden)pause()};
document.addEventListener('keydown',e=>{
 if(tab!==1||e.target.matches('select,input')||e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();pause();step(angle+(e.key==='ArrowLeft'?-5:5))}
 else if(e.code==='Space'&&(!e.target.matches('button,a')||e.target.id==='play')){e.preventDefault();toggle()}
});
new ResizeObserver(arrange).observe(view);
tabs.forEach((t,i)=>btn($('tabs'),t.name,()=>choose(i),i===tab));choose(0);
</script></body></html>
