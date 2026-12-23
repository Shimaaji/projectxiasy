'use strict'
const $=id=>document.getElementById(id),qa=sel=>[...document.querySelectorAll(sel)]
function button(label,parent,fn,cls){
 let b=document.createElement('button');b.textContent=label;b.onclick=fn
 if(cls)b.className=cls;$(parent).append(b);return b
}
function press(el,v){el.setAttribute('aria-pressed',v?'true':'false')}
const sw=(v,min,max)=>Math.max(min,Math.min(v,max))
let current='',mode='面容',angle=0,timer=null,frameSeq=0,firstMesh=false
const info={
 全身:['01　/　A-POSE','校服全身','看正面比例、侧面重心与背后的发量。校服下摆和长发相互遮挡的区域，也可在「校服」和「头发」中单独查看。',[5,23,46],24],
 面容:['02　/　PORTRAIT','紫瞳与浅笑','上睑压住虹膜的深色部分，紫光落在下缘。唇线从面中向外轻扬，角色左侧的嘴角稍高。',[9,11,10],9],
 头发:['03　/　HAIR','长发内侧','正面看耳后和发尾的青蓝挑染。浅橄榄色从颈后往下过渡，外侧仍保留墨绿。',[19,20,21],19],
 校服:['04　/　UNIFORM','衣褶与金线','单独显示衬衣、西装和百褶裙。转到侧面看两枚黄铜袖扣，再看贴袋上的金线和包边。',[27,39,32],38],
 鞋袜:['05　/　LOAFERS','便士乐福鞋','单看左脚的鞋与袜。稍高的视角可以看清横带开孔、鞋头围缝、足弓和鞋口。',[47,49,53],47],
 白袜:['06　/　STOCKINGS','白棉短袜','脱去鞋和脚部模型，只保留左袜的双层袜身及罗纹折边。转到侧面能看到袜尖、足跟与袜筒相接。',[54,55,57],54]
}
function page(id,keep=false){
 if(!['turn','split','reference','mesh','photo'].includes(id))id='turn'
 pause();expand(false);current=id
 let shown=['reference','split'].includes(id)?'compare':id
 qa('.page').forEach(sec=>sec.hidden=sec.id!==shown)
 qa('[data-page]').forEach(el=>press(el,el.dataset.page===id))
 if(id==='mesh')loadMesh()
 if(shown==='compare')compareSetup(id,keep)
 if(id==='photo'&&!keep)photoDisplay()
 if(id==='turn')turnAt(angle)
 if(location.hash!=='#'+id)history.replaceState(null,'','#'+id)
 window.scrollTo(0,0)
}
function meshFail(e){console.warn(e);$('loading').hidden=true;$('fallback').hidden=false}
function addScript(src){
 return new Promise((resolve,reject)=>{
  let n=document.createElement('script')
  n.src=src;n.onload=resolve;n.onerror=()=>reject(Error('无法加载 '+src));document.body.append(n)
 })
}
async function loadMesh(){
 if(firstMesh){window.guRepaint?.();return}
 firstMesh=true
 try{
  await Promise.all([addScript('制作记录/分束预览数据.js'),addScript('制作记录/分束视图.js')])
  await buildView()
 }catch(e){meshFail(e)}
}
qa('[data-page]').forEach(b=>b.onclick=()=>page(b.dataset.page))
function expand(on){
 document.body.classList.toggle('expanded',on)
 qa('[data-expand]').forEach(b=>b.textContent=on?'收起':'展开')
 if(on)window.scrollTo(0,0)
}
function src(k,f){return '对照/转面/'+k+'/'+String(f*5).padStart(3,'0')+'.webp'}
function pause(){
 clearInterval(timer);timer=null
 press($('play'),false);$('play').textContent='▶';$('play').setAttribute('aria-label','播放转面')
}
function togglePlay(){
 if(timer){pause();return}
 press($('play'),true);$('play').textContent='Ⅱ';$('play').setAttribute('aria-label','暂停转面')
 timer=setInterval(()=>turnAt(angle+1),112)
}
function turnAt(i){
 angle=(i+72*10)%72
 $('turnRange').value=angle
 $('turnDeg').textContent=angle*5+'°'
 qa('[data-rot]').forEach(b=>press(b,+b.dataset.rot===angle*5))
 if($('rot').getAttribute('src')!==src(mode,angle))$('rot').src=src(mode,angle)
 let frame=++frameSeq
 requestAnimationFrame(()=>{
  if(frame!==frameSeq||current!=='turn')return
  for(const a of [1,2,-1]){const img=new Image();img.src=src(mode,(angle+a+72)%72)}
 })
}
function jumpCmp(i){
 const sections=BOOK.compare
 cmState.split.tab=Object.keys(sections).find(k=>sections[k].some(o=>o.index===i))
 cmState.split.pos=sections[cmState.split.tab].findIndex(o=>o.index===i)
 cmState.split.layout='wipe'
 page('split',true)
}
function jumpImg(i){
 const sections=BOOK.photo
 pcat=Object.keys(sections).find(k=>sections[k].some(o=>o.index===i))
 pind=sections[pcat].findIndex(o=>o.index===i)
 page('photo')
}
function setMode(k,reset=true){
 pause()
 mode=k
 $('turnView').dataset.bg=k
 let [number,title,text,links,ci]=info[k]
 $('numLabel').textContent=number;$('partTitle').textContent=title;$('partText').textContent=text
 $('partLabel').textContent=k+'　/　G'
 qa('[data-type]').forEach(b=>press(b,b.dataset.type===k))
 $('choices').replaceChildren()
 let list=[['对比 F 与 G',()=>jumpCmp(ci)],...links.map(i=>[BOOK.labels[i-1],()=>jumpImg(i)])]
 for(let [lbl,fn]of list)button(lbl,'choices',fn).innerHTML='<span>'+lbl+'</span><span class="arr">↗</span>'
 zoomers.rot.reset()
 turnAt(reset?0:angle)
}
for(let k in info){
 let b=button(k,'deck',()=>setMode(k),'cover')
 let pic=document.createElement('img')
 pic.src=src(k,{全身:4,面容:0,头发:2,校服:5,鞋袜:9,白袜:11}[k])
 pic.alt='';b.prepend(pic);b.dataset.type=k
}
$('play').onclick=togglePlay
$('turnRange').oninput=e=>{pause();turnAt(+e.target.value)}
$('backStep').onclick=()=>{pause();turnAt(angle-1)}
$('nextStep').onclick=()=>{pause();turnAt(angle+1)}
qa('[data-rot]').forEach(b=>b.onclick=()=>{pause();turnAt(+b.dataset.rot/5)})
$('rotReset').onclick=()=>setMode(mode)
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
function syncMenu(box,choices,cur,cmd){
 $(box).replaceChildren()
 choices.forEach((name,i)=>{let b=button(name,box,()=>cmd(name,i));press(b,cur===name)})
}
function syncList(box,list,cur,cmd,thumb){
 $(box).replaceChildren()
 list.forEach((o,i)=>{
  let b=button('',box,()=>cmd(i),thumb?'thumb':'')
  if(thumb){
   let im=document.createElement('img')
   im.src=o.src;im.alt='';im.loading='lazy';im.decoding='async';b.append(im)
  }
  let tag=document.createElement('span')
  tag.textContent=o.name
  let count=document.createElement('small')
  count.textContent=String(i+1).padStart(2,'0')
  b.append(tag,count);press(b,cur===i)
 })
}
let cmState={
 split:{tab:Object.keys(BOOK.compare)[0],pos:0,layout:'wipe',ratio:50},
 reference:{tab:Object.keys(BOOK.ref)[0],pos:0,layout:'pair',ratio:50}
}
function cmpList(){
 let isRef=current==='reference',s=cmState[current],sets=isRef?BOOK.ref:BOOK.compare
 return sets[s.tab]
}
function compareSetup(id,keep){
 let isRef=id==='reference',s=cmState[id],sets=isRef?BOOK.ref:BOOK.compare
 $('cmpTop').textContent=isRef?'ARTWORK　/　G':'F　/　G'
 $('cmpTitle').textContent=isRef?'核对原设':'同机位对照'
 syncMenu('cmpCats',Object.keys(sets),s.tab,k=>{s.tab=k;s.pos=0;compareSetup(id,true)})
 drawComparison()
}
function drawComparison(){
 let s=cmState[current],list=cmpList(),o=list[s.pos]
 let ref=current==='reference'
 syncList('cmpList',list,s.pos,idx=>{s.pos=idx;drawComparison()},false)
 $('before').src=o.left;$('after').src=o.right
 $('openL').href=o.left;$('openR').href=o.right
 let alt=ref?o.label:'F　修订前'
 $('before').alt=alt+' · '+o.name;$('after').alt='G · '+o.name
 $('tagL').textContent=alt;$('tagR').textContent='G　'+(ref?'模型':'修订后')
 $('plainL').textContent=ref?'只看参考':'只看 F'
 $('openL').textContent=ref?'参考大图 ↗':'F 大图 ↗'
 $('splitName').textContent=o.name
 $('cmpHint').textContent=ref?o.note:BOOK.hints[s.tab]
 $('cmpHint').title='横拖分隔线，Shift 拖动平移。双击放大或还原。'
 if(s.layout==='onlyL'||s.layout==='onlyR')s.layout=ref?'pair':'wipe'
 zoomers.aligned.reset()
 layoutCmp(s.layout)
}
function moveCmp(i){
 let s=cmState[current],n=cmpList().length
 s.pos=(s.pos+n+i)%n;drawComparison()
}
qa('[data-delta]').forEach(b=>b.onclick=()=>moveCmp(+b.dataset.delta))
function layoutCmp(type){
 let s=cmState[current]
 if(type!==s.layout){s.layout=type;zoomers.aligned.reset()}
 $('compView').classList.toggle('pair',type==='pair')
 let scrub=type==='wipe'||type==='fade'
 $('before').hidden=type==='onlyR';$('afterBox').hidden=type==='onlyL'
 $('tagL').hidden=$('before').hidden;$('tagR').hidden=$('afterBox').hidden
 qa('[data-layout]').forEach(b=>press(b,b.dataset.layout===type))
 press($('plainL'),type==='onlyL');press($('plainR'),type==='onlyR')
 $('splitRange').hidden=$('cmpReadout').hidden=!scrub;$('rule').hidden=type!=='wipe'
 $('compView').style.cursor=type==='wipe'?'ew-resize':'grab'
 ratio(s.ratio)
}
function ratio(n){
 let s=cmState[current]
 n=s.ratio=sw(Math.round(n),0,100)
 $('splitRange').value=n
 $('cmpReadout').textContent=(s.layout==='fade'?'G ':'')+n+'%'
 $('afterBox').style.opacity=s.layout==='fade'?n/100:1
 $('rule').style.left=n+'%'
 if(zoomers.aligned)zoomers.aligned.paint()
}
qa('[data-layout]').forEach(b=>b.onclick=()=>layoutCmp(b.dataset.layout))
$('plainL').onclick=()=>layoutCmp('onlyL')
$('plainR').onclick=()=>layoutCmp('onlyR')
$('splitRange').oninput=e=>ratio(+e.target.value)
let pcat=Object.keys(BOOK.photo)[0],pind=0
function photoDisplay(){
 let options=BOOK.photo[pcat],entry=options[pind]
 syncMenu('photoCats',Object.keys(BOOK.photo),pcat,k=>{pcat=k;pind=0;photoDisplay()})
 syncList('photoList',options,pind,i=>{pind=i;photoDisplay()},true)
 $('photoName').textContent=entry.name
 $('imgNum').textContent=(pind+1)+' / '+options.length
 $('poster').onload=()=>{$('photoDim').textContent=$('poster').naturalWidth+' × '+$('poster').naturalHeight}
 $('poster').src=entry.src;$('poster').alt=entry.name;$('photoLarge').href=entry.src
 zoomers.poster.reset()
}
function photoMove(i){pind=(pind+BOOK.photo[pcat].length+i)%BOOK.photo[pcat].length;photoDisplay()}
$('imgPrev').onclick=()=>photoMove(-1);$('imgNext').onclick=()=>photoMove(1)
const zoomers={}
function zoomArea(id){
 const pic=$(id),host=pic.parentElement,panel=host.querySelector('.overlayTools')
 panel.innerHTML='<button class="out" aria-label="缩小">−</button><button class="factor" title="复位">100%</button><button class="in" aria-label="放大">＋</button><button data-expand>展开</button>'
 let z=1,x=0,y=0,start=null,pts=new Map(),lastDist=0
 function paint(){
  let w=host.clientWidth,h=host.clientHeight
  x=sw(x,-(z-1)*w/2,(z-1)*w/2);y=sw(y,-(z-1)*h/2,(z-1)*h/2)
  panel.querySelector('.factor').textContent=Math.round(z*100)+'%'
  pic.style.transform='translate('+x+'px,'+y+'px) scale('+z+')'
  if(id==='aligned'&&cmState[current]){
   let s=cmState[current]
   $('afterBox').style.clipPath=s.layout==='wipe'?'inset(0px 0px 0px '+((w*(s.ratio*.01-.5)-x)/z+w*.5)+'px)':'none'
  }
 }
 function zoom(f,dx=0,dy=0){
  let nz=sw(z*f,1,7.5)
  x=dx-(dx-x)*nz/z;y=dy-(dy-y)*nz/z;z=nz
  paint()
 }
 function reset(){z=1;x=y=0;paint()}
 panel.querySelector('.out').onclick=()=>zoom(1/1.33)
 panel.querySelector('.in').onclick=()=>zoom(1.33)
 panel.querySelector('.factor').onclick=reset
 function centred(ev){let rect=host.getBoundingClientRect();return [ev.clientX-rect.x-rect.width/2,ev.clientY-rect.y-rect.height/2]}
 host.addEventListener('wheel',ev=>{
  ev.preventDefault();zoom(Math.exp(sw(-ev.deltaY,-140,140)*.00182),...centred(ev))
 },{passive:false})
 host.ondblclick=ev=>{
  if(ev.target.closest('button,a,.overlayTools'))return
  if(z>1)reset();else zoom(2.3,...centred(ev))
 }
 function splitAt(ev){
  let rect=host.getBoundingClientRect()
  ratio(100*(ev.clientX-rect.x)/rect.width)
 }
 host.onpointerdown=ev=>{
  if(ev.target.closest('button,a,.overlayTools'))return
  if(id==='rot')pause()
  host.setPointerCapture(ev.pointerId)
  pts.set(ev.pointerId,centred(ev))
  if(pts.size!==1){lastDist=0;return}
  let type='pan'
  if(!ev.shiftKey&&ev.button===0){
   if(id==='aligned'&&cmState[current].layout==='wipe')type='split'
   if(id==='rot')type='turn'
  }
  start={px:ev.clientX,py:ev.clientY,x,y,angle,type}
  if(type==='split')splitAt(ev)
 }
 host.onpointermove=ev=>{
  if(!pts.has(ev.pointerId))return
  pts.set(ev.pointerId,centred(ev))
  if(pts.size>=2){
   let [a,b]=Array.from(pts.values())
   let d=Math.hypot(a[0]-b[0],a[1]-b[1])
   if(lastDist&&d>.05)zoom(d/lastDist,(a[0]+b[0])*.5,(a[1]+b[1])*.5)
   lastDist=d;start=null;return
  }
  if(!start)return
  let a=ev.clientX-start.px,b=ev.clientY-start.py
  if(start.type==='split')splitAt(ev)
  else if(start.type==='turn')turnAt(start.angle-Math.round(a/Math.max(4,Math.min(11,host.clientWidth/63))))
  else{x=start.x+a;y=start.y+b;paint()}
 }
 function release(ev){pts.delete(ev.pointerId);start=null;lastDist=0}
 host.onpointerup=host.onpointercancel=host.onlostpointercapture=release
 host.oncontextmenu=e=>e.preventDefault()
 new ResizeObserver(paint).observe(host);return {paint,reset}
}
for(let id of ['rot','aligned','poster'])zoomers[id]=zoomArea(id)
qa('[data-expand]').forEach(b=>b.onclick=()=>expand(!document.body.classList.contains('expanded')))
window.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&document.body.classList.contains('expanded')){expand(false);return}
 if(e.target.matches('input,select,canvas')||e.altKey||e.ctrlKey||e.metaKey)return
 if(e.key===' '&&current==='turn'&&!e.target.matches('button,a')){e.preventDefault();togglePlay()}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
  let i=e.key==='ArrowLeft'?-1:1
  if(current==='turn'){pause();turnAt(angle+i)}
  if(current==='split'||current==='reference')moveCmp(i)
  if(current==='photo')photoMove(i)
 }
})
window.addEventListener('hashchange',()=>page(location.hash.slice(1)))
setMode('面容')
page(location.hash.slice(1)||'turn')

qa('#cmpMobile button[data-q]').forEach(b=>b.onclick=()=>document.querySelector('#compView .overlayTools .'+b.dataset.q).click())
