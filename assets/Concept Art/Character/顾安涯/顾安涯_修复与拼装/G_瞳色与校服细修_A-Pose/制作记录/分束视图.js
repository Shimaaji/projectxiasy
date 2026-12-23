/* Local inspection of Blender geometry. No online calls. */
async function buildView(){
const sk=document.getElementById('geom'),$=id=>document.getElementById(id)
const q=(sel)=>Array.from(document.querySelectorAll('#mesh '+sel))
const gl=sk.getContext('webgl2',{alpha:false,antialias:true,depth:true,preserveDrawingBuffer:true})
if(!gl||!window.DecompressionStream||!window.GuModel)throw Error('需要支持 WebGL 2 的新版浏览器')
const M=window.GuModel
const compressed=Uint8Array.from(atob(M.data),c=>c.charCodeAt(0))
const bytes=await new Response(new Blob([compressed]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()
const vs=`#version 300 es
precision highp float;
layout(location=0)in vec3 attr;
layout(location=1)in vec3 normals;
uniform vec3 extent,low,axisX,axisY,axisZ,centre;
uniform vec2 scale,pan;
out vec3 N;
void main(){
 vec3 p=low+attr*extent-centre;
 gl_Position=vec4((vec2(dot(p,axisX),dot(p,axisY))+pan)*scale,-dot(p,axisZ)/2500.,1.);
 N=vec3(dot(normals,axisX),dot(normals,axisY),dot(normals,axisZ));
}`
const fs=`#version 300 es
precision highp float;
in vec3 N;
out vec4 frag;
uniform vec3 tint;
uniform float bright,id,mode;
void main(){
 if(mode>1.5){frag=vec4(id/255.,1.,.0,1.);return;}
 if(mode>.5){frag=vec4(.07,.13,.12,.63);return;}
 vec3 n=normalize(N);
 if(!gl_FrontFacing)n=-n;
 float light=dot(n,normalize(vec3(-.45,.63,.75)));
 float shade=.69+.30*max(0.,light)+.038*max(.0,n.y)-.048*max(.0,-light);
 float glint=pow(max(0.,dot(n,normalize(vec3(-.25,.46,1.)))),14.);
 float rim=pow(1.-max(.0,dot(n,vec3(0,0,1))),3.);
 vec3 c=tint*shade*bright+vec3(.058,.053,.039)*glint+vec3(.042,.031,.022)*rim;
 frag=vec4(c,1.);
}`
let pg=gl.createProgram()
;[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]].forEach(([kind,src])=>{
 let sh=gl.createShader(kind);gl.shaderSource(sh,src);gl.compileShader(sh)
 if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh))
 gl.attachShader(pg,sh)
})
gl.linkProgram(pg);if(!gl.getProgramParameter(pg,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pg))
gl.useProgram(pg)
let uni={}
'extent low axisX axisY axisZ centre scale pan tint bright id mode'.split(' ').forEach(n=>uni[n]=gl.getUniformLocation(pg,n))
const data=(kind,value)=>{
 let bf=gl.createBuffer();gl.bindBuffer(kind,bf);gl.bufferData(kind,value,gl.STATIC_DRAW);return bf
}
const meshes=M.meshes
const groups=[...new Set(meshes.map(m=>m.zone))].sort()
const hair=meshes.filter(m=>m.zone.startsWith('03.'))
const front='03.02 前脸刘海'
for(const m of meshes){
 let base=m.base
 const p=new Uint16Array(bytes,base,3*m.n);base+=m.n*6
 const v=new Int8Array(bytes,base,3*m.n);base+=(3*m.n+1)&~1
 const f=new Uint16Array(bytes,base,6*m.q);base+=12*m.q
 const q4=new Uint16Array(bytes,base,4*m.q);base+=8*m.q
 let edges=new Uint16Array(m.q*8),j=0
 for(let i=0;i<q4.length;i+=4)for(let k=0;k<4;k++){
  edges[j++]=q4[i+k];edges[j++]=q4[i+(k+1)%4]
 }
 m.va=gl.createVertexArray();gl.bindVertexArray(m.va)
 data(gl.ARRAY_BUFFER,p);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.UNSIGNED_SHORT,true,0,0)
 data(gl.ARRAY_BUFFER,v);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,3,gl.BYTE,true,0,0)
 m.faces=data(gl.ELEMENT_ARRAY_BUFFER,f);m.edges=data(gl.ELEMENT_ARRAY_BUFFER,edges)
 m.tint=m.color.map(n=>n/255)
 m.hair=m.zone.startsWith('03.')
}
let state={az:0,el:0,span:327,centre:[0,-40,-172],pan:[0,0],layers:new Set(groups),wire:false,clay:false,active:null,single:false}
let s=state
const asRad=t=>t*Math.PI/180
function resize(){
 const {width:w,height:h}=sk.getBoundingClientRect()
 if(w<5||h<5)return
 const ratio=Math.min(2,window.devicePixelRatio*1.22,2250/Math.max(w,h))
 const x=Math.round(w*ratio),y=Math.round(h*ratio)
 if(x!==sk.width||y!==sk.height){sk.width=x;sk.height=y}
}
function axes(){
 let a=asRad(s.az),e=asRad(s.el),cos=Math.cos,sin=Math.sin
 let sx=[cos(a),sin(a),0],sy=[-sin(a)*sin(e),cos(a)*sin(e),cos(e)],sz=[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]
 return [sx,sy,sz]
}
function size(){
 let ratio=sk.width/sk.height
 return Math.max(s.span,s.span*.89/ratio)
}
function draw(pick=false){
 resize()
 gl.viewport(0,0,sk.width,sk.height)
 gl.clearColor(...(pick?[0,0,0,1]:[.953,.949,.926,1]))
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL)
 let [x,y,z]=axes()
 gl.uniform3fv(uni.axisX,x);gl.uniform3fv(uni.axisY,y);gl.uniform3fv(uni.axisZ,z)
 gl.uniform3fv(uni.centre,s.centre);gl.uniform2fv(uni.pan,s.pan)
 gl.uniform2f(uni.scale,2*sk.height/sk.width/size(),2/size())
 const cur=s.active,visible=meshes.filter(m=>s.single&&cur?m===cur:s.layers.has(m.zone))
 let wire=s.wire&&!pick
 function render(m,lines){
  gl.bindVertexArray(m.va);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,lines?m.edges:m.faces)
  gl.uniform3fv(uni.extent,m.ext);gl.uniform3fv(uni.low,m.lo)
  gl.uniform1f(uni.id,m.id)
  gl.uniform1f(uni.bright,cur&&!s.single&&m!==cur?.71:1.)
  let c=s.clay?(m.hair?[.87,.83,.72]:[.69,.72,.69]):m.tint
  if(cur===m&&!s.single)c=[.99,.57,.25]
  gl.uniform3fv(uni.tint,c);gl.uniform1f(uni.mode,pick?2:lines?1:0)
  gl.drawElements(lines?gl.LINES:gl.TRIANGLES,(lines?8:6)*m.q,gl.UNSIGNED_SHORT,0)
 }
 if(wire){gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.4,1.55)}
 visible.forEach(m=>render(m,false))
 if(wire){
  gl.disable(gl.POLYGON_OFFSET_FILL);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false)
  visible.forEach(m=>{if(cur?m===cur:true)render(m,true)})
  gl.depthMask(true);gl.disable(gl.BLEND)
 }
 gl.bindVertexArray(null)
 if(!pick){
  $('az').textContent=Math.round((s.az%360+360)%360)+'°'
  $('el').textContent=(s.el>0?'+':'')+Math.round(s.el)+'°'
  $('visible').textContent=visible.length+' 件  ·  '+visible.reduce((a,b)=>a+b.q,0).toLocaleString()+' 四边面'
  sk.dataset.count=visible.length;sk.dataset.az=Math.round(s.az);sk.dataset.visible=s.layers.size
 }
}
let frame=0
function paint(){if(!frame)frame=requestAnimationFrame(()=>{draw();frame=0})}
const colors=['#cdc1a9','#d1c4aa','#695e54','#e5b55d','#42a29b','#a77496','#8e9caa','#8392a0','#71889b','#788aa3','#dcc9ae','#819f8e','#78978e','#c0a46a','#b8cde0','#776962','#596664','#a38365','#8a6d57']
let box=$('layerbox')
for(const [i,g] of groups.entries()){
 let l=document.createElement('label')
 l.className='layer';l.innerHTML='<input type="checkbox" checked><i></i><span>'+g.replace(/^\d\d(?:\.\d\d)? /,'')+'</span><small>'+meshes.filter(m=>m.zone===g).length+'</small>'
 l.querySelector('i').style.background=colors[i];l.dataset.group=g
 l.querySelector('input').onchange=ev=>{
  leaveSolo()
  if(ev.target.checked)s.layers.add(g)
  else{s.layers.delete(g);if(s.active?.zone===g)s.active=null}
  sync()
 }
 box.append(l)
}
let select=$('sel')
for(let g of groups){
 let opt=document.createElement('optgroup');opt.label=g
 for(let m of meshes.filter(m=>m.zone===g)){
  let option=document.createElement('option');option.value=m.id;option.text=m.name;opt.append(option)
 }
 select.append(opt)
}
function sync(){
 let cur=s.active
 $('sel').value=cur?cur.id:''
 $('description').textContent=cur?cur.zone+'　·　'+cur.q.toLocaleString()+' 四边面'+(cur.mm?'　·　'+cur.mm.toFixed(1)+' mm':''):'点击模型即可查到 Blender 对象名'
 $('frameItem').disabled=!cur;$('solo').disabled=!cur;$('clear').disabled=!cur
 $('solo').textContent=s.single?'返回组合':'单看选中'
 $('solo').setAttribute('aria-pressed',!!s.single)
 q('.layer').forEach(l=>l.querySelector('input').checked=s.single&&cur?l.dataset.group===cur.zone:s.layers.has(l.dataset.group))
 $('only').setAttribute('aria-pressed',s.layers.size===1&&s.layers.has(front)&&!s.single)
 $('all').setAttribute('aria-pressed',s.layers.size===groups.length&&!s.single)
 $('framing').setAttribute('aria-pressed',s.layers.size===3&&s.layers.has(front)&&!s.single&&s.layers.has('03.03 中分长束')&&s.layers.has('03.04 耳下细发'))
 q('[data-pack]').forEach(b=>{
 let ids=groups.filter(x=>b.dataset.pack.split(',').some(p=>x.startsWith(p)))
 b.setAttribute('aria-pressed',!s.single&&ids.length===s.layers.size&&ids.every(x=>s.layers.has(x)))
})
 $('wire').setAttribute('aria-pressed',s.wire);$('clay').setAttribute('aria-pressed',s.clay)
 paint()
}
function resetFrame(span=327,c=[0,-40,-172],a=0,e=0){
 s.az=a;s.el=e;s.span=span;s.centre=c;s.pan=[0,0]
}
let memo=null
function leaveSolo(){
 if(s.single&&memo){Object.assign(s,memo);memo=null}
 s.single=false
}
function setActive(id){
 leaveSolo()
 s.active=meshes.find(m=>m.id===Number(id))||null
 if(s.active)s.layers.add(s.active.zone)
 sync()
}
select.onchange=()=>{
 setActive(select.value)
 if(s.active)focusSelection()
}
function focusSelection(){
 const m=s.active;if(!m)return
 resetFrame(Math.max(54,Math.hypot(...m.ext)*1.35),m.lo.map((v,i)=>v+m.ext[i]*.5),s.az,s.el)
 if(m.name.startsWith('09 袖扣')){s.az=m.name.endsWith('.L')?79:-79;s.el=21}
 paint()
}
$('frameItem').onclick=focusSelection
$('clear').onclick=()=>setActive(0)
$('solo').onclick=()=>{
 let cur=s.active
 if(!cur)return
 if(s.single)leaveSolo()
 else{
  memo={pan:[...s.pan],centre:s.centre,span:s.span}
  let centre=cur.lo.map((v,i)=>v+.5*cur.ext[i])
  s.single=true;resetFrame(Math.max(12,Math.hypot(...cur.ext)*1.17),centre,s.az,s.el)
 }
 sync()
}
$('only').onclick=()=>{leaveSolo();s.active=null;s.layers=new Set([front]);resetFrame(236,[0,-69,-174]);sync()}
$('framing').onclick=()=>{leaveSolo();s.active=null;s.layers=new Set(groups.filter(x=>/^03\.0[234]/.test(x)));resetFrame(514,[0,-40,-274],29,0);sync()}
$('all').onclick=()=>{leaveSolo();s.active=null;s.layers=new Set(groups);resetFrame();sync()}
q('[data-pack]').forEach(b=>b.onclick=()=>{
 leaveSolo();s.active=null
 s.layers=new Set(groups.filter(x=>b.dataset.pack.split(',').some(p=>x.startsWith(p))))
 let [h,c,a,e]={
  footwear:[491,[0,-27,-1512],32,14],socks:[435,[0,-25,-1515],32,16],leather:[481,[0,-24,-1560],31,16],
  uniform:[854,[0,-1,-637],0,0],bust:[288,[0,-49,-201],0,0],
  inner:[917,[0,79,-441],0,0],sleeve:[192,[325,0,-717],78,17],
  hands:[238,[359,-9,-804],7,0]
 }[b.dataset.focus]
 resetFrame(h,c,a,e);sync()
})
$('wire').onclick=()=>{s.wire=!s.wire;sync()}
$('clay').onclick=()=>{s.clay=!s.clay;sync()}
$('geomHome').onclick=()=>{s.wire=false;s.clay=false;$('all').click()}
function zoom(f){
 s.span=Math.min(2500,Math.max(12.,s.span*f));paint()
}
$('zoomin').onclick=()=>zoom(.77);$('zoomout').onclick=()=>zoom(1.3)
q('[data-angle]').forEach(b=>b.onclick=()=>{s.az=+b.dataset.angle;s.el=+(b.dataset.tilt||'0');s.pan=[0,0];paint()})
q('[data-view]').forEach(b=>b.onclick=()=>{
 leaveSolo()
 let conf={head:[317,[0,-40,-182]],bust:[551,[0,-16,-288]],hair:[901,[0,76,-440]],shoes:[470,[0,-28,-1514]],cloth:[843,[0,0,-649]],all:[1701,[0,33,-835]]}[b.dataset.view]
 resetFrame(conf[0],conf[1],s.az,s.el);sync()
})
function getPixel(ev){
 let r=sk.getBoundingClientRect()
 let x=Math.min(sk.width-1,Math.max(0,Math.floor((ev.clientX-r.left)*sk.width/r.width))),y=Math.min(sk.height-1,Math.max(0,sk.height-1-Math.floor((ev.clientY-r.top)*sk.height/r.height)))
 let dot=new Uint8Array(4);draw(true)
 gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,dot)
 draw()
 return dot[1]===255?dot[0]:0
}
let held=new Map(),moved=0
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n))
sk.oncontextmenu=e=>e.preventDefault()
sk.onpointerdown=ev=>{
 if(held.size===0)moved=0
 sk.setPointerCapture(ev.pointerId)
 held.set(ev.pointerId,[ev.clientX,ev.clientY]);sk.style.cursor='grabbing'
}
sk.onpointermove=ev=>{
 let k=ev.pointerId,pt=held.get(k);if(!pt)return
 let dx=ev.clientX-pt[0],dy=ev.clientY-pt[1]
 moved+=Math.abs(dx)+Math.abs(dy)
 if(held.size>1){
  let o=[...held].find(([id])=>id!==k)[1]
  let d=Math.hypot(pt[0]-o[0],pt[1]-o[1]),now=Math.hypot(ev.clientX-o[0],ev.clientY-o[1])
  if(d>0&&now>0)zoom(d/now)
  s.pan[0]+=.5*dx*size()/sk.clientHeight;s.pan[1]-=.5*dy*size()/sk.clientHeight
  moved=50
 }else if(ev.shiftKey||ev.buttons===2||ev.buttons===4){
  s.pan[0]+=dx*size()/sk.clientHeight;s.pan[1]-=dy*size()/sk.clientHeight
 }else{
  s.az-=dx*210/Math.min(sk.clientWidth,sk.clientHeight);s.el=clamp(s.el+dy*150/sk.clientHeight,-90,90)
 }
 held.set(k,[ev.clientX,ev.clientY]);paint()
}
sk.onpointerup=ev=>{
 if(held.has(ev.pointerId)&&moved<5&&!s.single)setActive(getPixel(ev))
 held.delete(ev.pointerId);if(!held.size)sk.style.cursor='grab'
}
sk.onpointercancel=ev=>{held.delete(ev.pointerId)}
sk.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(.0012*clamp(e.deltaY,-260,260)))},{passive:false})
sk.onkeydown=e=>{
 const a=e.key
 if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','0','-','=','+','Escape',' '].includes(a))return
 e.preventDefault()
 if(a==='Escape')setActive(0)
 if(a==='0')$('geomHome').click()
 if(a===' '&&s.active)$('solo').click()
 if(a==='ArrowLeft')s.az-=5
 if(a==='ArrowRight')s.az+=5
 if(a==='ArrowUp')s.el=clamp(s.el+5,-90,90)
 if(a==='ArrowDown')s.el=clamp(s.el-5,-90,90)
 if(a==='-')zoom(1.2)
 if(a==='+'||a==='=')zoom(1/1.2)
 paint()
}
sk.addEventListener('webglcontextlost',ev=>{ev.preventDefault();meshFail(Error('图形上下文丢失，请重载文件'))})
new ResizeObserver(paint).observe(sk)
sync();draw()
if(gl.getError()!==gl.NO_ERROR)throw Error('绘制时发生错误')
$('loading').hidden=true;sk.dataset.ready='true';window.guRepaint=paint
}