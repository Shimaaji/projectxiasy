'use strict';
const $=id=>document.getElementById(id),find=(q,root=document)=>Array.from(root.querySelectorAll(q)),on=(id,ev,fn)=>$(id).addEventListener(ev,fn);
const icon=name=>'<svg aria-hidden="true"><use href="#ic-'+name+'"/></svg>';
const fmt=n=>n.toLocaleString('en-US'),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),wrap=x=>((x+180)%360+360)%360-180;
const cam=$('scene'),panel=$('parts'),stage=$('stage'),modes=['着色','固有色','白模','分件','修补'];
const configs={
    all:['全身','校服与人物','hb',-18,2,1,'从三视图看比例，或切换到直出件观察修复前的轮廓。人物为静态 A 字姿态。'],
    head:['头部','头部与发饰','h',18,2,11,'默认显示独立头部。切换到校服版，可在同一镜位查看长鬓发绕开毛领后的弧度。'],
    body:['校服','校服与四肢','b',-12,1,4,'隐藏头部，查看衬衣、背心和开衫的层次。衣物覆盖处只做了局部衔接。'],
    wear:['试背','试背与贴肩带','hbk',148,6,5,'试背肩带按当前校服放样。与独立书包共用包身、兔子及大部分附件。'],
    bag:['书包','书包与两只兔子','k',-27,7,6,'这里保留原型肩带。选择高模参考可比较主仓弧度、袋体厚度与配件层次。'],
    folio:['画夹','画夹与速写纸','p',27,8,7,'两块封板、两张衬纸、七张内页和绑带分别保留，可从侧面逐层查看。'],
    case:['水彩盒','水彩盒与调色盖','a',-16,42,8,'拖动开度可沿合页旋转盒盖。直出件与设定图保持原开度。每格颜料都有独立底色。']
};
let glview,st={scene:'all',mode:0,compare:'one',az:0,el:0,zoom:1,span:1.8,center:[0,0,.8],light:29,open:123.96,sel:0,natural:true,wire:false,spin:false,angleTag:null,paper:0,theme:0,ready:false,follow:true};
let group=[],before=[],high=null,hidden=new Set(),expanded=new Set(),solo=null,noticeTimer,queue=0,request=0,photoNo=1,frameId=0,prevT=0;
const mobile=()=>innerWidth<950;
const all=meta.objects.slice(),chosen=()=>all[st.sel-1],visible=()=>group.filter(p=>!hidden.has(p.id));
for(const p of [...all,...meta.natural]){p.tone=hexRGB(p.rgb);p.label=p.name.replace(/^\d+\s*\|\s*/,'')}
function chooseHair(){
    const loose=st.scene==='head'&&st.natural;
    for(let p of meta.natural)all[p.id-1]=loose?p:meta.objects[p.id-1];
    group=group.map(p=>all[p.id-1]);
}
for(let b of find('[data-fall]'))b.addEventListener('click',()=>{
    if(!st.ready||st.scene!=='head')return;
    st.natural=b.dataset.fall==='loose';
    chooseHair();controls();refresh();
});
function press(btn,active){btn.setAttribute('aria-pressed',String(active))}
function notice(msg,ms=1900){
    clearTimeout(noticeTimer);$('notice').textContent=msg;$('notice').hidden=false;
    noticeTimer=setTimeout(()=>$('notice').hidden=true,ms);
}
function fail(e){
    console.error(e);
    st.ready=false;$('loading').hidden=false;$('loadingtxt').textContent='无法载入交互模型\n'+e.message;
    $('rescue').hidden=false;
}
function resize(){
    const w=cam.clientWidth,h=cam.clientHeight;
    if(!w||!h||!glview||!st.ready)return;
    const dpr=Math.min(2.25,window.devicePixelRatio||1,mathLimit(w,h));
    const size=[2*Math.round(w*dpr*.5),Math.round(h*dpr)];
    if(cam.width!==size[0]||cam.height!==size[1]){cam.width=size[0];cam.height=size[1]}
    st.span=autoSpan()/st.zoom;
    requestDraw();
}
function mathLimit(w,h){return Math.min(4800/Math.max(w,h),Math.sqrt(11800000/(w*h)))}
function aspect(){return cam.clientWidth/Math.max(1,cam.clientHeight)/(st.compare==='one'?1:2)}
function autoSpan(){return Math.max(st.frameH||1.6,(st.frameW||1)/Math.max(.08,aspect()))}
function transformPoint(p,x,y,z){
    if(st.scene==='wear'&&p.type==='k')return [-x,.00134*(149+.108*306*.401)-y-.108*z,.00134*602+z];
    if(p.hinge){
        let a=rad(123.96-st.open),s=Math.sin(a),c=Math.cos(a),b=84*.000207;
        return [x,y*c-(z-b)*s,b+y*s+(z-b)*c];
    }
    return [x,y,z];
}
function frame(parts=group,pad=1.105){
    if(!parts.length)return;
    const [X,Y,Z]=axes(st.az,st.el);
    let x0=1e5,x1=-1e5,y0=x0,y1=x1,z0=x0,z1=x1;
    for(let p of parts){
        const carry=st.scene==='wear'&&p.type==='k',hinge=p.hinge;
        glview.forPoints(p,(x,y,z)=>{
            if(carry||hinge)[x,y,z]=transformPoint(p,x,y,z);
            const u=x*X[0]+y*X[1],v=x*Y[0]+y*Y[1]+z*Y[2],w=x*Z[0]+y*Z[1]+z*Z[2];
            x0=Math.min(x0,u);x1=Math.max(x1,u);y0=Math.min(y0,v);y1=Math.max(y1,v);z0=Math.min(z0,w);z1=Math.max(z1,w);
        },parts.length>10&&p.count>2000?4:1);
    }
    st.center=X.map((x,i)=>(x*(x0+x1)+Y[i]*(y0+y1)+Z[i]*(z0+z1))*.5);
    st.frameW=Math.max(.012,(x1-x0)*pad);
    st.frameH=Math.max(.012,(y1-y0)*pad);
    st.span=autoSpan();st.zoom=1;st.follow=parts===group;
}
function resetAngle(tag=0,defaultPose=false){
    if(!st.ready)return;
    spin(false);let [az,el]=configs[st.scene].slice(3,5);
    if(!defaultPose){
        [az,el]=st.scene==='case'?[[0,42],[-83,38],[174,-9],[0,89.95],[0,0]][tag]:
            [[0,0],[st.scene==='bag'?-90:90,0],[180,0],[st.scene==='bag'?90:-90,0],[0,0]][tag];
    }
    st.az=az;st.el=el;st.angleTag=defaultPose?null:tag;
    const limit=st.scene==='head'&&st.compare!=='one'?1.16:st.scene==='case'?1.26:st.compare==='paper'?1.12:1.105;
    if(tag===4){
        st.center=st.scene==='wear'?[.014,.095,1.128]:[.01,-.04,1.407];
        if(st.scene==='wear'){st.az=150;st.el=6}
        if(st.scene==='head'||st.scene==='all'){st.az=12;st.el=1}
        st.frameH=st.scene==='wear'?1.148:.453;st.frameW=st.scene==='wear'?1.05:.525;
        st.zoom=1;st.span=autoSpan();st.follow=false;
    }else{
        frame(group,limit);

    }
    if(st.compare==='paper'){
        if(tag>=0&&tag<3)st.paper=tag;
        $('paper').querySelector('img').src=assetImage(meta.refs[st.scene][st.paper]);
    }
    controls();requestDraw();
}
function resetCam(){
    if(st.compare==='paper')resetAngle(st.paper);else resetAngle(0,true);
}
function requestDraw(){
    if(queue||!st.ready)return;
    queue=requestAnimationFrame(()=>{queue=0;render()});
}
function render(){
    if(!st.ready)return;
    const shown=visible();
    glview.draw(st,shown,before,high);overlay();
    const az=Math.round(wrap(st.az)),el=Math.round(st.el);
    $('angleinfo').textContent='ORTHO   '+az+'°  /  '+el+'°';
    $('measure').textContent='正交   '+az+'° / '+el+'°    ·    视野高度 '+(st.span>1?st.span.toFixed(2)+' m':(st.span*1000).toFixed(1)+' mm');
    $('empty').hidden=!!shown.length;
}
function zoomAt(rate,x=cam.clientWidth*.5,y=cam.clientHeight*.5){
    if(!st.ready)return;
    const w=cam.clientWidth/(st.compare==='one'?1:2),h=cam.clientHeight;
    const u=(x%w-w*.5)/h,v=(h*.5-y)/h;
    const [X,Y]=axes(st.az,st.el),was=st.span;
    st.zoom=clamp(st.zoom*rate,.16,100);st.span=autoSpan()/st.zoom;
    if(arguments.length>1)st.center=st.center.map((a,i)=>a+(X[i]*u+Y[i]*v)*(was-st.span));
    st.follow=false;requestDraw();
}
function pan(x,y){
    const [X,Y]=axes(st.az,st.el);
    st.center=st.center.map((t,i)=>t+(Y[i]*y-X[i]*x)*st.span/cam.clientHeight);
    st.follow=false;
}


function controls(){
    for(let b of find('nav button'))press(b,b.dataset.scene===st.scene);
    for(let b of find('[data-comp]')){
        let c=b.dataset.comp;
        b.hidden=c==='high'&&!['head','bag'].includes(st.scene)||st.scene==='wear'&&c!=='one';
        press(b,c===st.compare);
    }
    $('compare').hidden=st.scene==='wear';
    for(let b of find('[data-style]'))press(b,+b.dataset.style===st.mode);
    for(let b of find('[data-angle]'))press(b,+b.dataset.angle===st.angleTag);
    const dual=st.compare!=='one';
    $('paper').hidden=st.compare!=='paper';
    $('line').hidden=$('leftCap').hidden=$('rightCap').hidden=!dual;
    $('angleinfo').hidden=dual;
    let left='';
    if(st.compare==='raw'){
        const f=before.reduce((a,p)=>a+p.faces,0);
        left='<strong>Tripo 直出</strong><span>'+fmt(f)+' 面'+(before.some(p=>p.type==='h')?' · 头部无 UV':'')+'</span>';
    }else if(st.compare==='high'&&high)left='<strong>高模轻量副本</strong><span>'+fmt(high.count/3)+' / '+fmt(high.full)+' 三角面</span>';
    else if(st.compare==='paper')left='<strong>设定 · '+['正面','侧面','背面'][st.paper]+'</strong><span>原图比例</span>';
    $('leftCap').innerHTML=left;
    $('rightCap').innerHTML='<strong>修复件</strong><span>'+modes[st.mode]+(st.wire?' · 布线':'')+'</span>';
    $('caseControl').hidden=st.scene!=='case';
    $('hairControl').hidden=st.scene!=='head';
    for(let b of find('[data-fall]'))press(b,(b.dataset.fall==='loose')===st.natural);
    $('legend').hidden=st.mode!==4;
    stage.classList.toggle('duo',dual);
    press($('wire'),st.wire);press($('turn'),st.spin);
    $('light').value=st.light;$('lightval').value=st.light+'°';
    $('light').disabled=$('sun').disabled=st.mode!==0;
    $('hinge').value=st.open;$('degree').value=Number(st.open.toFixed(2))+'°';
    $('parttitle').textContent=configs[st.scene][1];
    $('hint').textContent=innerWidth<=620?'拖动旋转　双指缩放平移　轻触选件　双击聚焦':'拖动旋转　右键平移　滚轮缩放　单击选件　双击聚焦';
}
async function loadScene(scene,compare='one'){
    if(!glview)return;
    if(checkView.on)checkToggle(false);
    const serial=++request;
    spin(false);
    let changed=scene!==st.scene||!group.length;
    const keepCam=!changed&&st.compare!=='paper'&&compare!=='paper';
    const old=st.compare;
    st.ready=false;st.scene=scene;st.compare=compare;
    $('loading').hidden=false;$('rescue').hidden=true;
    $('loadingtxt').textContent=compare==='high'?'正在读取高模轻量副本…':'正在读取内嵌网格…';
    chooseHair();
    const types=configs[scene][2];
    group=all.filter(p=>types.includes(p.type)&&!(scene==='wear'?p.strap==='solo':p.strap==='wear'));
    before=compare==='raw'?meta.low.filter(p=>types.includes(p.type)):[];
    high=compare==='high'?meta.high.find(p=>types===p.type):null;
    if(changed){
        st.sel=0;st.open=123.96;hidden.clear();solo=null;expanded.clear();$('query').value='';st.paper=0;
        $('tree').scrollTop=0;
    }
    $('angles').innerHTML=['正面','侧面','背面',scene==='case'?'俯视':'反侧',scene==='wear'?'背带':'面部'].map((s,i)=>i===4&&!['all','head','wear'].includes(scene)?'':'<button data-angle="'+i+'">'+s+'</button>').join('');
    controls();
    try{
        await glview.load(group,before,high);
        if(request!==serial)return;
        st.ready=true;
        $('loading').hidden=true;
        if(!keepCam){
            if(compare==='paper')resetAngle(0);
            else resetCam();
        }else if(st.follow&&st.zoom===1&&old!==compare)frame(group,st.scene==='case'?1.26:1.135);
        resize();refresh();render();
        const err=glview.gl.getError();
        if(err)throw Error('WebGL '+err);
    }catch(e){if(request===serial)fail(e)}
}
function count(){
    let a=visible();$('counts').textContent=a.length+' / '+group.length+' 件可见　'+fmt(a.reduce((s,p)=>s+p.faces,0))+' 四边面';
}
function eyeButton(id,show,mixed=false){
    return '<button title="'+(show?'隐藏':'显示')+'" aria-label="'+(show?'隐藏':'显示')+'" class="gaze '+(mixed?'mixed':'')+'" data-eye="'+id+'">'+icon(show||mixed?'sight':'nosight')+'</button>';
}
function tree(){
    const q=$('query').value.trim().toLowerCase(),el=$('tree');
    let grouped=new Map(),html='';
    for(let p of group){
        if(q&&!(p.group+p.name+p.layer+p.source).toLowerCase().includes(q))continue;
        if(!grouped.has(p.group))grouped.set(p.group,[]);
        grouped.get(p.group).push(p);
    }
    for(let g of Array.from(grouped.keys()).sort()){
        const a=grouped.get(g),id=g.substring(0,2),open=q!==''||expanded.has(id),n=a.filter(p=>!hidden.has(p.id)).length;
        html+='<div class="branch '+(n?'':'off')+'"><button data-group="'+id+'" aria-expanded="'+open+'">'+icon('angle')+'<span>'+g.slice(5)+'</span><b>'+a.length+'</b></button>'+eyeButton('g'+id,n>0,n>0&&n<a.length)+'</div>';
        if(open)for(let p of a)html+='<div class="leaf '+(hidden.has(p.id)?'off ':'')+(st.sel===p.id?'chosen':'')+'"><button title="'+p.name+'" class="name" data-id="'+p.id+'"><i class="swatch" style="background:'+p.rgb+'"></i><span>'+p.label+'</span></button>'+eyeButton(p.id,!hidden.has(p.id))+'</div>';
    }
    el.innerHTML=html||'<p style="margin:18px">当前分类中没有匹配部件</p>';
}
function inspect(){
    let p=chosen(),el=$('inspector'),c=configs[st.scene];
    if(!p){
        el.innerHTML='<div class="kicker">SU YUEQIU　 /　'+String(Object.keys(configs).indexOf(st.scene)+1).padStart(2,'0')+'</div><h3>点选模型，查看部件</h3><p>'+c[6]+'</p><div class="bgroup"><button data-act="plate">看细节图</button>'+(st.scene==='bag'||st.scene==='head'?'<button data-act="highplate">完整高模对照</button>':'')+'</div>';
    }else{
        let info=fmt(p.vertices)+' 点 · '+fmt(p.faces)+' 四边面 · '+p.rgb;
        el.innerHTML='<div class="picked"><i class="swatch" style="background:'+p.rgb+'"></i><h3>'+p.label+'</h3><button data-act="clear" aria-label="取消选中">'+icon('close')+'</button></div><p>'+info+'</p><p class="source">'+p.source+(p.guide?' · 发束引导线':'')+'</p><p>PSD '+String(p.atlas).padStart(2,'0')+' · '+p.layer+'</p><div class="bgroup"><button data-act="uv">看 UV</button><button data-act="focus">聚焦</button><button data-act="solo">'+(solo&&solo.id===p.id?'还原':'单看')+'</button><button data-act="hide">'+(hidden.has(p.id)?'显示':'隐藏')+'</button></div>';
    }
}
function refresh(){count();tree();inspect();syncChecks();requestDraw()}
function select(id,follow=false){
    st.sel=id||0;
    if(id){
        let key=chosen().group.slice(0,2);
        expanded.add(key);
        if(follow)$('query').value='';
    }
    refresh();
    if(id&&follow){
        let a=$('tree').querySelector('[data-id="'+id+'"]');
        if(a)a.scrollIntoView({block:'nearest'});
        if(panel.hidden)notice(chosen().label+'　·　'+fmt(chosen().faces)+' 四边面');
    }
}
function reveal(){
    releasePair();hidden.clear();solo=null;refresh();
}
function toggleMembers(ids){
    releasePair();solo=null;
    const show=!ids.some(i=>!hidden.has(i));
    for(let id of ids)show?hidden.delete(id):hidden.add(id);
    refresh();
}
function focus(){
    if(!st.sel)return;
    spin(false);hidden.delete(st.sel);frame([chosen()],1.31);st.angleTag=null;controls();refresh();
    if(mobile())setPanel(false);
}
function isolate(){
    if(!st.sel)return;
    releasePair();
    if(solo&&solo.id===st.sel){
        hidden=solo.previous;solo=null;
    }else{
        solo={id:st.sel,previous:solo?solo.previous:new Set(hidden)};
        hidden=new Set(group.filter(p=>p.id!==st.sel).map(p=>p.id));
    }
    refresh();
}
function setPanel(open){panel.hidden=!open;press($('partswitch'),open)}


function spin(active){
    if(!st.ready&&active)return;
    st.spin=active;press($('turn'),active);
    if(frameId)cancelAnimationFrame(frameId);
    frameId=0;prevT=0;
    if(!active)return;
    st.angleTag=null;controls();
    const step=t=>{
        if(!st.spin)return;
        if(prevT)st.az=wrap(st.az+Math.min(70,t-prevT)*.024);
        prevT=t;requestDraw();frameId=requestAnimationFrame(step);
    };frameId=requestAnimationFrame(step);
}
function style(mode){st.mode=mode;controls();requestDraw()}
function toggleWire(){st.wire=!st.wire;controls();requestDraw()}
function changeOpen(value){
    st.open=clamp(+value,0,180);
    if(st.follow&&st.ready&&st.compare==='one'&&st.zoom===1)frame(group,1.26);
    $('degree').value=Number(st.open.toFixed(2))+'°';$('hinge').value=st.open;
    requestDraw();
}
function pick(x,y){
    const r=cam.getBoundingClientRect();
    x-=r.left;y-=r.top;
    if(x<0||y<0||x>=r.width||y>=r.height||st.compare!=='one'&&x<r.width/2)return -1;
    return glview.draw(st,visible(),before,high,[Math.floor(x*cam.width/r.width),cam.height-1-Math.floor(y*cam.height/r.height)]);
}
const pointers=new Map();let moved=false,dualTouch=false,lastTouch={time:0};
function pinchState(){
    let [a,b]=Array.from(pointers.values());
    return {x:(a.x+b.x)*.5,y:(a.y+b.y)*.5,d:Math.max(2,Math.hypot(a.x-b.x,a.y-b.y))};
}
on('scene','contextmenu',e=>e.preventDefault());
on('scene','pointerdown',e=>{
    if(!st.ready)return;
    e.preventDefault();spin(false);cam.focus({preventScroll:true});
    cam.setPointerCapture(e.pointerId);cam.classList.add('drag');
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,pan:e.button===1||e.button===2||e.shiftKey});
    if(pointers.size===1){moved=false;dualTouch=false}else{dualTouch=true;moved=true}
});
on('scene','pointermove',e=>{
    let pt=pointers.get(e.pointerId);if(!pt||!st.ready)return;
    const old=pointers.size===2?pinchState():null;
    if(!moved&&Math.hypot(e.clientX-pt.x0,e.clientY-pt.y0)<3)return;
    let dx=e.clientX-pt.x,dy=e.clientY-pt.y;
    pt.x=e.clientX;pt.y=e.clientY;moved=true;
    if(old){
        let now=pinchState(),r=cam.getBoundingClientRect();
        zoomAt(now.d/old.d,now.x-r.left,now.y-r.top);pan(now.x-old.x,now.y-old.y);
    }else if(!dualTouch&&pt.pan)pan(dx,dy);
    else if(!dualTouch){
        st.az=wrap(st.az-.4*dx);st.el=clamp(st.el+.4*dy,-89.99,89.99);
        if(st.angleTag!==null){st.angleTag=null;controls()}
    }
    requestDraw();
});
function release(e){
    let pt=pointers.get(e.pointerId);
    if(!pt)return;
    pointers.delete(e.pointerId);if(!pointers.size)cam.classList.remove('drag');
    if(st.ready&&e.type==='pointerup'&&!pt.pan&&!dualTouch&&!moved){
        let n=pick(e.clientX,e.clientY);if(n<0)return;
        select(n,true);
        const now=performance.now();
        if(n>0&&n===lastTouch.id&&now-lastTouch.time<380&&Math.hypot(e.clientX-lastTouch.x,e.clientY-lastTouch.y)<12){
            focus();lastTouch.time=0;
        }else lastTouch={time:now,id:n,x:e.clientX,y:e.clientY};
    }
}
for(const k of ['pointercancel','pointerup','lostpointercapture'])on('scene',k,release);
cam.addEventListener('wheel',e=>{
    e.preventDefault();let r=cam.getBoundingClientRect();
    zoomAt(Math.exp(clamp(-e.deltaY*(e.deltaMode ? .048 : .00145),-.45,.45)),e.clientX-r.left,e.clientY-r.top);
},{passive:false});
function dialogShow(el){spin(false);if(!el.open)el.showModal()}
function openAlbum(n){
    let list=$('photos');photoNo=n;
    if(!list.children.length){
        list.innerHTML=meta.lib.map((t,i)=>'<button data-photo="'+(i+1)+'" title="'+t+'"><img alt="'+t+'" src="'+assetImage('p'+(i+1))+'"><span>'+t.slice(0,2)+'</span></button>').join('');
    }
    $('photoTitle').textContent=meta.lib[n-1].replace('_','  ·  ');
    $('photo').querySelector('img').src=assetImage('p'+n);
    $('photo').classList.remove('zoom');$('natural').textContent='放大查看';
    for(let b of list.children)press(b,+b.dataset.photo===n);
    dialogShow($('album'));
    list.children[n-1].scrollIntoView({behavior:'instant',inline:'nearest',block:'nearest'});
}
function zoomImage(){
    const el=$('photo'),isBig=el.classList.toggle('zoom');
    $('natural').textContent=isBig?'适应窗口':'放大查看';
    if(isBig){el.scrollTop=(el.scrollHeight-el.clientHeight)/2;el.scrollLeft=(el.scrollWidth-el.clientWidth)/2}
}
async function openUV(){
    let p=chosen();if(!p)return;
    let im=new Image();im.src=assetImage('t'+p.atlas);await im.decode();
    let t=$('uvpaint'),ctx=t.getContext('2d'),k=t.width;
    ctx.drawImage(im,0,0,k,k);
    ctx.fillStyle='#0d2023a9';ctx.fillRect(0,0,k,k);
    let [lines,fill]=glview.uvPath(p,k);
    ctx.save();ctx.clip(fill);ctx.drawImage(im,0,0,k,k);ctx.restore();
    if($('uvlines').getAttribute('aria-pressed')==='true'){
        ctx.lineWidth=1.5;ctx.strokeStyle='#1d272eaf';ctx.stroke(lines);
        ctx.lineWidth=.95;ctx.strokeStyle='#afffdbaa';ctx.stroke(lines);
    }
    $('uvTitle').textContent='UVMap · '+p.label;
    $('uvfoot').textContent=meta.titles[p.atlas]+'　/　PSD · '+p.layer+'　/　ID '+p.rgb;
    dialogShow($('uv'));
}
async function png(){
    if(!st.ready)return;
    spin(false);render();
    let t=document.createElement('canvas'),g=t.getContext('2d');
    t.width=cam.width;t.height=cam.height;
    if(st.compare==='paper'){
        const im=$('paper').querySelector('img');await im.decode();
        const f=Math.min(.45*t.width/im.naturalWidth,.90*t.height/im.naturalHeight),w=im.naturalWidth*f,h=im.naturalHeight*f;
        g.fillStyle='#ffffff';g.fillRect(0,0,t.width*.5,t.height);g.drawImage(im,(t.width*.5-w)/2,(t.height-h)/2,w,h);
    }
    g.drawImage(cam,0,0);if(checkView.on)g.drawImage($('tracecanvas'),0,0);
    const a=document.createElement('a');a.href=t.toDataURL('image/png');a.download='苏月秋_'+configs[st.scene][0]+'_'+modes[st.mode]+'_'+Math.round(st.az)+'度.png';
    a.click();notice('已生成当前视图 PNG');
}


const actions={
    plate:()=>openAlbum(configs[st.scene][5]),highplate:()=>openAlbum(st.scene==='head'?16:17),clear:()=>select(0),
    uv:openUV,focus,solo:isolate,hide:()=>toggleMembers([st.sel])
};
function register(){
    listenChecks();
    $('scenes').innerHTML=Object.keys(configs).map(id=>'<button data-scene="'+id+'">'+configs[id][0]+'</button>').join('');
    $('legend').innerHTML=['沿用面','并三角','四边化','补片','新建'].map((s,i)=>'<span><i style="background:'+['#adc9bf','#7087db','#338f7d','#f78a42','#bf6b7d'][i]+'"></i>'+s+'</span>').join('');
    document.addEventListener('click',async e=>{
        const b=e.target.closest('button');
        if(!b)return;let d=b.dataset;
        if(d.exit!==undefined){b.closest('dialog').close();return}
        if(d.photo){openAlbum(+d.photo);return}
        if(d.scene){if(mobile())setPanel(false);loadScene(d.scene);return}
        if(d.comp){loadScene(st.scene,d.comp);return}
        if(d.style){style(+d.style);return}
        if(d.angle){resetAngle(+d.angle);return}
        if(d.open){changeOpen(d.open);return}
        if(d.act){actions[d.act]();return}
        if(d.group){expanded.has(d.group)?expanded.delete(d.group):expanded.add(d.group);tree();return}
        if(d.id){select(+d.id);return}
        if(d.eye){
            const ids=d.eye[0]==='g'?group.filter(p=>p.group.startsWith(d.eye.slice(1))).map(p=>p.id):[+d.eye];
            toggleMembers(ids);return;
        }
    });
    for(let dlg of find('dialog'))dlg.addEventListener('click',e=>{
        const r=dlg.getBoundingClientRect();
        if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dlg.close();
    });
    for(const [id,fn] of Object.entries({
        fit:resetCam,plus:()=>zoomAt(1.23),minus:()=>zoomAt(1/1.23),turn:()=>spin(!st.spin),
        partswitch:()=>setPanel(panel.hidden),closeparts:()=>setPanel(false),showall:reveal,reveal,
        sun:()=>{st.light=29;controls();requestDraw()},color:()=>{st.theme=(st.theme+1)%3;stage.classList.toggle('dark',st.theme===1);stage.classList.toggle('white',st.theme===2)},
        wire:toggleWire,gallery:()=>openAlbum(configs[st.scene][5]),rescue:()=>openAlbum(1),guide:()=>dialogShow($('manual')),
        natural:zoomImage,photo:zoomImage,uvlines:()=>{press($('uvlines'),$('uvlines').getAttribute('aria-pressed')!=='true');openUV()},
        screenshot:png,screen:async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{notice('请按 F11 切换全屏')}}
    }))on(id,'click',fn);
    on('query','input',tree);
    on('light','input',e=>{st.light=+e.currentTarget.value;$('lightval').value=st.light+'°';requestDraw()});
    on('hinge','input',e=>changeOpen(e.currentTarget.value));
    document.addEventListener('keydown',e=>{
        if(document.querySelector('dialog[open]')){
            if($('album').open&&['ArrowRight','ArrowLeft'].includes(e.key)){
                e.preventDefault();let n=meta.lib.length;
                openAlbum((photoNo+n+(e.key==='ArrowLeft'?-2:0))%n+1);
            }
            return;
        }
        if(!st.ready||e.ctrlKey||e.altKey||e.metaKey||e.target.tagName==='INPUT')return;
        if((e.key===' '||e.key==='Enter')&&e.target.tagName==='BUTTON')return;
        const k=e.key.toLowerCase();
        let cmd={1:()=>resetAngle(0),2:()=>resetAngle(1),3:()=>resetAngle(2),r:resetCam,c:()=>checkToggle(),f:focus,a:reveal,w:toggleWire,i:isolate,h:()=>{if(st.sel)toggleMembers([st.sel])},escape:()=>{select(0);if(mobile())setPanel(false)},' ':()=>spin(!st.spin)}[k];
        if(cmd){e.preventDefault();cmd()}
    });
    setPanel(!mobile());
    window.addEventListener('resize',()=>{controls();resize()});
    const bp=window.matchMedia('(max-width:949px)');
    bp.addEventListener('change',()=>setPanel(!bp.matches));
    new ResizeObserver(resize).observe(cam);
    cam.addEventListener('webglcontextlost',e=>{e.preventDefault();spin(false);fail(Error('WebGL 上下文丢失，请刷新页面后重试。'))});
    document.addEventListener('visibilitychange',()=>{if(document.hidden)spin(false)});
}
register();
try{glview=new Studio(cam);loadScene('all')}catch(e){fail(e)}

