'use strict';
const $=s=>document.getElementById(s),all=s=>[...document.querySelectorAll(s)];
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),rad=Math.PI/180,num=n=>n.toLocaleString('en-US'),ang=x=>((x+540)%360+360)%360-180;
const add=(a,b,t=1)=>a.map((x,i)=>x+b[i]*t),dot=(a,b)=>a.reduce((c,x,i)=>c+x*b[i],0),mix=(a,b,t)=>a.map((x,i)=>x*(1-t)+b[i]*t);
const fmt=(n,k=2)=>n.toFixed(k),press=(id,v)=>$(id).setAttribute('aria-pressed',String(!!v)),set=(id,val)=>$(id).textContent=val;
const VS=`#version 300 es
precision highp float;
layout(location=0) in vec3 p;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 tex;
layout(location=3) in vec4 extra;
layout(location=4) in float diagonal;
uniform vec3 target;
uniform vec2 factor;
uniform mat3 camera;
out vec3 N;
out vec2 uv;
out vec4 aux;
out vec3 bar;
void main(){
 vec3 r=camera*(p-target);
 gl_Position=vec4(r.xy*factor, -r.z*.55,1.);
 N=normal; uv=tex; aux=extra;
 int c=gl_VertexID%3;
 bar=vec3(c==0?1.:0.,c==1?1.:0.,c==2?1.:0.);
 if(diagonal>=-.1) bar[int(diagonal)]+=8.;
}`;
const FS=`#version 300 es
precision highp float;
precision highp int;
in vec3 N;
in vec2 uv;
in vec4 aux;
in vec3 bar;
uniform vec3 idcolor,L,V;
uniform int family,mode;
uniform float weight,dpr;
uniform sampler2D atlas,sdf;
out vec4 color;
vec3 gammaOut(vec3 l){return mix(12.92*l,1.055*pow(max(l,vec3(0)),vec3(.4166667))-.055,step(.0031308,l));}
vec3 toon(vec3 base,vec3 n,float nl,float nv){
 if(family==0)return base*(.89+.129*nl+.056*nv);
 if(family==1)return base;
 vec3 shade=vec3(.694,.768,.772),rim=vec3(.57,.60,.60);
 if(family==2){shade=vec3(.88,.715,.687);rim=vec3(.65,.453,.41);}
 if(family==3){shade=vec3(.627,.769,.825);rim=vec3(.48,.626,.67);}
 if(family==5){shade=vec3(.86,.727,.723);rim=vec3(.65,.453,.41);}
 if(family==6)shade=vec3(.66,.673,.774);
 if(family==7)shade=vec3(.72,.742,.676);
 if(family==8)shade=vec3(.89,.798,.782);
 float dark=(1.-smoothstep(.018,.187,nl))*.87+(1.-smoothstep(-.72,.87,nl))*.15;
 if(family==2){
   float theta=acos(clamp(-normalize(L.xy).y,-1.,1.))/3.141592654;
   vec2 st=vec2(L.x<0.?1.-aux.x:aux.x,aux.y);
   float edge=texture(sdf,st).r;
   dark=mix(dark,.9*smoothstep(-.035,.035,theta-edge),clamp(aux.z,0.,1.));
 }
 vec3 col=mix(base,base*shade,clamp(dark,0.,1.));
 float spec=0.;
 vec3 gloss=vec3(1.,.945,.992);
 vec3 H=normalize(V+L); float nh=dot(H,n);
 if(family==3){
   float d=abs(dot(H,normalize(aux.xyz)));
   spec=((1.-smoothstep(.038,.228,d))*.161*smoothstep(.29,.95,nh)+.053*smoothstep(.84,.996,nh))*mix(.33,1.,smoothstep(.01,.19,aux.w));
 }else if(family==6){
   spec=.049*smoothstep(.88,.985,nh)+.102*smoothstep(.972,.998,nh);
   gloss=vec3(1.,.795,.58);
 }else if(family>=7){
   spec=.134*smoothstep(.636,.99,nh)+.32*smoothstep(.89,.99,nh);
   gloss=family==7?vec3(1.,.958,.784):vec3(1.,.984,.956);
 }
 col=mix(col,gloss,spec*.82);
 return mix(col,base*rim,(1.-smoothstep(.035,.3,nv))*.5396);
}
void main(){
 vec3 n=normalize(N+vec3(1e-10));
 if(!gl_FrontFacing)n=-n;
 float nl=dot(n,L),nv=abs(dot(n,V));
 vec3 base=texture(atlas,uv).rgb;
 vec3 lit=gammaOut(mode==0?toon(base,n,nl,nv):base);
 vec3 ddx=dFdx(bar),ddy=dFdy(bar);
 vec3 d=bar/max(vec3(.0000001),sqrt(ddx*ddx+ddy*ddy));
 float w=1.-smoothstep(dpr*.49-.65,dpr*.49+.65,min(d.x,min(d.y,d.z)));
 if(mode==2){
   vec3 fill=mix(lit,vec3(.948,.975,.962),.74)*(.82+.12*nl+.08*nv);
   lit=mix(fill,vec3(.025,.162,.166),.9*w);
 }else if(mode==3){
   lit=idcolor*(.87+.10*nl+.07*nv);
 }
 if(weight<.5)lit=mix(lit,vec3(.862,.914,.895),.65);
 if(weight>1.5)lit=mix(lit,vec3(.10,.59,.52),.22*(1.-nv));
 color=vec4(clamp(lit,0.,1.),1.);
}`;


const state={ver:'A',mode:0,choice:null,selection:null,a:-15,b:3,center:[0,0,.827],span:1.75,clip:.94,look:0,light:32,hidden:new Set(),solo:false,pin:null,spin:false,lines:true,scale:1,cu:.5,cv:.5};
const S=state,mesh=$('mesh'),pin=$('pin'),uv=$('uv');
const gl=mesh.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:false}),uvctx=uv.getContext('2d'),marks=pin.getContext('2d');
let D,DATA,P,U={},W=1,H=1,px=1,uw=1,loadDone=false,scheduled=false,timeout;
const presets=[
 [-16,3,[0,0,.827],1.75,.938,'01 | 头型与双耳'],
 [0,0,[.039,-.018,1.432],.548,.484,'03 | 中分 · 扫眉'],
 [42,4,[.142,.02,1.411],.452,.38,'05 | 前卷 · 向外'],
 [-14,13,[.004,-.059,1.19],.435,.606,'12 | 披肩 · 兜帽与内衬'],
 [17,4,[.366,.005,.806],.256,.26,'07 | 手掌与五指.L'],
 [33,13,[.125,-.043,.135],.315,.36,'13 | 乐福鞋面.L']
];
function message(s){set('instruction',s);$('instruction').style.opacity='1';clearTimeout(timeout);timeout=setTimeout(()=>$('instruction').style.opacity='0',3000);}
function bindGL(){
 const shader=(kind,src)=>{
   const sh=gl.createShader(kind);gl.shaderSource(sh,src);gl.compileShader(sh);
   if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
   return sh;
 };
 P=gl.createProgram();
 gl.attachShader(P,shader(gl.VERTEX_SHADER,VS));gl.attachShader(P,shader(gl.FRAGMENT_SHADER,FS));
 gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(P));
 gl.useProgram(P);
 for(const n of ['target','factor','camera','atlas','sdf','L','V','idcolor','mode','family','dpr','weight'])U[n]=gl.getUniformLocation(P,n);
 const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,DATA,gl.STATIC_DRAW);
 let start=0;
 for(const [i,n] of [3,3,2,4,1].entries()){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,56,start);start+=n*4;}
 gl.uniform1i(U.atlas,0);gl.uniform1i(U.sdf,1);
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.disable(gl.CULL_FACE);
 gl.clearColor(0,0,0,0);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
}
async function imageFor(k){
 const im=D.images[k];
 if(im.loading)return im.loading;
 if(im.texture)return im;
 im.loading=(async()=>{
   if(!im.pic){const pic=new Image();pic.src=im.src;await pic.decode();im.pic=pic;im.src=null;}
   const t=gl.createTexture();
   gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
   gl.texImage2D(gl.TEXTURE_2D,0,k=='Shadow'?gl.RGBA8:gl.SRGB8_ALPHA8,gl.RGBA,gl.UNSIGNED_BYTE,im.pic);
   gl.generateMipmap(gl.TEXTURE_2D);
   if(gl.getError()!==gl.NO_ERROR)throw Error('贴图载入失败 '+im.label);
   im.texture=t;im.loading=null;
   return im;
 })();
 return im.loading;
}
function basis(){
 const a=S.a*rad,b=S.b*rad,x=Math.cos(a),y=Math.sin(a),z=Math.cos(b),q=Math.sin(b);
 return [[x,y,0],[-y*q,x*q,z],[y*z,-x*z,q]];
}
function parts(){return D.parts.filter(p=>p.role===S.ver||(p.role==='both'&&S.ver!=='C'))}
function visible(p){if(review)return !review.only||reviewObject(p);return S.solo?S.choice===p:!S.hidden.has(p.cid)}
function selectBtn(id,field,value){all('#'+id+' button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset[field]===String(value))))}
function notify(){if(!scheduled){scheduled=true;requestAnimationFrame(()=>{scheduled=false;if(loadDone)draw()})}}
function fitScale(){S.span=Math.max(S.base,S.clip*H/W)}
function resize(){
 const host=$('viewport');W=Math.max(host.clientWidth,1);H=Math.max(host.clientHeight,1);px=Math.min(window.devicePixelRatio||1,2);
 for(let el of [mesh,pin]){el.width=Math.round(W*px);el.height=Math.round(H*px)}
 uw=Math.max(uv.clientWidth,2);uv.width=uv.height=Math.round(uw*px);
 if(loadDone){if(S.look>=0)fitScale();notify();mapDraw()}
}
function surface(x,y,z){const [r,t,n]=basis(),d=add([x,y,z],S.center,-1);return [W/2+dot(r,d)*H/S.span,H/2-dot(t,d)*H/S.span,dot(n,d)]}
function guide(ctx,x,y,k=1){
 ctx.save();ctx.translate(x,y);ctx.scale(k,k);ctx.beginPath();ctx.arc(0,0,7,0,Math.PI*2);
 ctx.strokeStyle='#fffcf7';ctx.lineWidth=5;ctx.stroke();ctx.strokeStyle='#d36243';ctx.lineWidth=2;ctx.stroke();
 ctx.beginPath();ctx.arc(0,0,1.5,0,Math.PI*2);ctx.fillStyle='#b43c25';ctx.fill();ctx.restore();
}

function draw(){
 gl.useProgram(P);gl.viewport(0,0,mesh.width,mesh.height);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 const [R,T,N]=basis(),a=S.light*rad;
 gl.uniformMatrix3fv(U.camera,false,[R[0],T[0],N[0],R[1],T[1],N[1],R[2],T[2],N[2]]);
 gl.uniform3fv(U.target,S.center);gl.uniform2f(U.factor,2*H/(S.span*W),2/S.span);
 gl.uniform1i(U.mode,S.mode);gl.uniform1f(U.dpr,px);
 gl.uniform3f(U.L,Math.sin(a)*.823,-Math.cos(a)*.823,.56805);
 gl.uniform3fv(U.V,N);
 gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,D.images.Shadow.texture);gl.activeTexture(gl.TEXTURE0);
 for(const part of parts()){
   if(!visible(part))continue;
   gl.bindTexture(gl.TEXTURE_2D,D.images[part.atlas].texture);
   gl.uniform1i(U.family,part.fam);gl.uniform3fv(U.idcolor,displayColor(part).map(x=>x/255));
   gl.uniform1f(U.weight,review?(reviewObject(part)?1:0):S.selection&&!S.solo?(S.choice===part?2:0):1);
   gl.drawArrays(gl.TRIANGLES,part.start,part.count);
 }
 marks.setTransform(px,0,0,px,0,0);marks.clearRect(0,0,W,H);
 if(review)markContact();
 if(S.pin&&visible(S.choice)){const pt=surface(...S.pin.pos);guide(marks,pt[0],pt[1]);}
 const len=[500,250,100,50,25,10,5,2,1,.5,.25,.1].find(v=>v<.12*W*S.span/H*1000)||.1;
 $('scaleBar').style.width=(len*H/S.span*.001)+'px';
 set('scaleLabel',len>=10?(len/10)+' cm':len+' mm');
 set('readout',Math.round(ang(S.a))+'° / '+(S.b>0?'+':'')+Math.round(S.b)+'°');
 selectBtn('views','view',Math.abs(S.b)<.01?ang(S.a)===-180?180:ang(S.a):'');
}
function xyz(k){return [DATA[k],DATA[k+1],DATA[k+2]]}
function hit(p,i,w0,w1,w2){
 const g=k=>DATA[i+k]*w0+DATA[i+14+k]*w1+DATA[i+28+k]*w2;
 return {p,pos:[g(0),g(1),g(2)],u:g(6),v:g(7),face:DATA[i+13]};
}
function pick(x,y){
 const [r,t,n]=basis(),sx=(x-W/2)*S.span/H+dot(S.center,r),sy=(H/2-y)*S.span/H+dot(S.center,t);
 let best=null,z=-Infinity;
 const proj=(k,q)=>DATA[k]*q[0]+DATA[k+1]*q[1]+DATA[k+2]*q[2];
 for(const p of parts())if(visible(p)){
   const end=(p.start+p.count)*14;
   for(let i=p.start*14;i<end;i+=42){
     const x0=proj(i,r),x1=proj(i+14,r),x2=proj(i+28,r);
     if(sx<Math.min(x0,x1,x2)||sx>Math.max(x0,x1,x2))continue;
     const y0=proj(i,t),y1=proj(i+14,t),y2=proj(i+28,t);
     if(sy<Math.min(y0,y1,y2)||sy>Math.max(y0,y1,y2))continue;
     const dx=sx-x0,dy=sy-y0,ax=x1-x0,ay=y1-y0,bx=x2-x0,by=y2-y0,den=ax*by-ay*bx;
     if(Math.abs(den)<1e-14)continue;
     const b=(dx*by-dy*bx)/den,c=(ax*dy-ay*dx)/den,a=1-b-c;
     if(a<0||b<0||c<0)continue;
     const dep=proj(i,n)*a+proj(i+14,n)*b+proj(i+28,n)*c;
     if(dep>z){best=hit(p,i,a,b,c);z=dep}
   }
 }
 return best
}
function fromMap(u,v){
 for(const p of parts())if(p.atlas===S.choice.atlas){
   const end=(p.start+p.count)*14;
   for(let i=p.start*14;i<end;i+=42){
     const x=DATA[i+6],y=DATA[i+7],x1=DATA[i+20],y1=DATA[i+21],x2=DATA[i+34],y2=DATA[i+35];
     if(u<Math.min(x,x1,x2)||u>Math.max(x,x1,x2)||v<Math.min(y,y1,y2)||v>Math.max(y,y1,y2))continue;
     const dx=u-x,dy=v-y,ax=x1-x,ay=y1-y,bx=x2-x,by=y2-y,den=ax*by-ay*bx;
     if(Math.abs(den)<1e-16)continue;
     const b=(dx*by-dy*bx)/den,c=(ax*dy-ay*dx)/den,a=1-b-c;
     if(a>=0&&b>=0&&c>=0)return hit(p,i,a,b,c)
   }
 }
 return null;
}

const pixelCanvas=document.createElement('canvas');pixelCanvas.width=pixelCanvas.height=1;
const pixel=pixelCanvas.getContext('2d',{willReadFrequently:true});
function wirePath(p){
 if(p.path)return p.path;
 const pen=new Path2D(),stop=(p.start+p.count)*14;
 let u0=1,v0=1,u1=0,v1=0;
 for(let i=p.start*14;i<stop;i+=42){
   const diagonal=DATA[i+12];
   for(let j=0;j<3;j++){
     const a=i+14*j,b=i+14*((j+1)%3),u=DATA[a+6],v=DATA[a+7];
     u0=Math.min(u,u0);u1=Math.max(u,u1);v0=Math.min(v,v0);v1=Math.max(v,v1);
     if((j+2)%3===diagonal)continue;
     pen.moveTo(u,1-v);pen.lineTo(DATA[b+6],1-DATA[b+7]);
   }
 }
 p.rect=[u0,v0,u1,v1];p.path=pen;return pen
}
function mapDraw(){
 if(review)return;
 const c=uvctx,p=S.choice;if(!p)return;
 const img=D.images[p.atlas];if(!img.pic)return;
 const w=uv.width,sz=w*S.scale;
 c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,w,w);
 const x=w/2-S.cu*sz,y=w/2-(1-S.cv)*sz;
 c.imageSmoothingEnabled=sz<img.size*2;c.imageSmoothingQuality='high';
 c.drawImage(img.pic,x,y,sz,sz);
 if(S.lines){
    c.save();c.translate(x,y);c.scale(sz,sz);
    c.lineWidth=(S.scale>=3?.93:.60)*px/sz;
    c.strokeStyle=S.scale>=3?'rgba(6,39,44,.67)':'rgba(13,41,44,.50)';
    c.stroke(wirePath(p));c.restore();
 }
 if(S.pin)guide(c,x+sz*S.pin.u,y+sz*(1-S.pin.v),px);
}
function mapLabels(){
 const img=D.images[S.choice.atlas];set('textureName',img.label);
 set('resolution',num(img.size).replace(',','')+'²');
 let values=['—','—','—'],col='transparent';
 if(S.pin){
   const {u,v}=S.pin,x=clamp(Math.floor(u*img.size),0,img.size-1),y=clamp(Math.floor((1-v)*img.size),0,img.size-1);
   pixel.drawImage(img.pic,x,y,1,1,0,0,1,1);
   const d=pixel.getImageData(0,0,1,1).data;
   col='#'+[d[0],d[1],d[2]].map(t=>t.toString(16).padStart(2,'0')).join('').toUpperCase();
   values=[fmt(u,5)+'   '+fmt(v,5),x+' , '+y,col];
 }
 ['uvValue','pixelValue','hex'].forEach((k,i)=>set(k,values[i]));
 $('swatch').style.background=col;
}
function uvZoom(r,x=uw/2,y=uw/2){
 const old=S.scale,next=clamp(old*r,1,80);
 S.cu+=(x/uw-.5)*(1/old-1/next);S.cv-=(y/uw-.5)*(1/old-1/next);
 S.scale=next;constrainUV();mapDraw();
}
function constrainUV(){
 const margin=.5/S.scale;
 S.cu=clamp(S.cu,margin,1-margin);S.cv=clamp(S.cv,margin,1-margin);
}
function fitUV(){S.scale=1;S.cu=S.cv=.5;mapDraw()}
function nearUV(){
 if(S.pin){S.cu=S.pin.u;S.cv=S.pin.v;S.scale=Math.min(S.scale<3?5:S.scale*2,80)}
 else{
    wirePath(S.choice);const [a,b,c,d]=S.choice.rect;
    S.cu=(a+c)*.5;S.cv=(b+d)*.5;S.scale=clamp(.88/Math.max(c-a,d-b),1,80)
 }
 constrainUV();mapDraw();
}
function isHair(p){return ['03','04','05','06'].includes(p.group.slice(0,2))}
function isCape(p){return p.group.startsWith('12')||p.title.includes('蝴蝶结')||p.title.includes('象牙扣')}
function hiddenSet(pred){return parts().filter(pred).every(p=>S.hidden.has(p.cid))}
function layer(pred){
 S.solo=false;const show=hiddenSet(pred);S.selection=false;
 for(const p of parts())if(pred(p)){if(show)S.hidden.delete(p.cid);else S.hidden.add(p.cid)}
 if(!visible(S.choice)){
   const next=parts().find(p=>p.group.startsWith(pred===isHair?'01':'10')&&visible(p))||parts().find(visible);
   if(next){choose(next);return}
   clearLayers()
 }
 sync()
}
function objectList(){
 const list=$('object');list.replaceChildren();
 const groups={};
 for(const p of parts()){
   const g=groups[p.group]??=document.createElement('optgroup');g.label=p.group;
   g.append(new Option(p.title,String(p.cid)));
 }
 for(const key of Object.keys(groups).sort())list.append(groups[key])
}
function sync(){
 const p=S.choice,raw=S.ver==='C',objs=parts(),shown=objs.filter(visible);
 if(review)for(let i=0;i<2;i++)$('dot'+(i?'B':'A')).style.background=S.mode===3?'rgb('+displayColor(review.objects[i]).join(',')+')':'#849c97';
 $('inspection').disabled=raw;$('inspection').title=raw?'跨物件检查用于两套精修版':'查看跨物件接触点与交线';
 let faces=0,tri=0;
 for(const x of shown){faces+=x.quads;tri+=x.tris}
 $('statusline').innerHTML='<b>'+num(shown.length)+'</b> 件<i></i><b>'+num(faces)+'</b> 四边面'+(tri?'<i></i><b>'+num(tri)+'</b> 三角面':'');
 set('count',num(p.quads)+' 个四边面'+(p.tris?' · '+num(p.tris)+' 三角面':''));
 $('objDot').style.background='rgb('+p.color.join(',')+')';$('object').value=String(p.cid);
 const solo=S.solo;press('solo',solo);set('hide',visible(p)?'隐藏':'显示');
 set('solo',solo?'退出':'独显');$('hide').disabled=visible(p)&&shown.length===1&&!solo;
 for(const [id,pred,title] of [['hairflag',isHair,'头发'],['capeflag',isCape,'披肩']]){
    const mask=!raw&&hiddenSet(pred);$(id).disabled=raw;
    press(id,mask);set(id,(mask?'显示':'隐藏')+title);
    $(id).title=raw?'原件为合并网格':title==='披肩'?'包含饰带和扣环':'包含马尾、发饰与碎发';
 }
 press('toggleUV',S.lines);press('orbit',S.spin);set('orbit',S.spin?'暂停旋转':'自动旋转');
 selectBtn('version','v',S.ver);selectBtn('mode','m',S.mode);selectBtn('looks','look',S.look);
 $('light').disabled=S.mode===1;set('degrees',S.mode===1?'—':S.light+'°');$('light').value=S.light;
 mapLabels();mapDraw();notify();
}

function choose(p,mark=null,{highlight=false,sameMap=false}={}){
 const keep=S.choice&&p.atlas===S.choice.atlas&&(sameMap||mark);
 S.choice=p;S.pin=mark;S.selection=highlight;S.hidden.delete(p.cid);
 if(!keep){S.scale=1;S.cu=S.cv=.5}
 if(mark&&!sameMap&&S.scale>1){S.cu=mark.u;S.cv=mark.v;constrainUV()}
 sync()
}
function surfaceClick(x,y,double=false){
 if(review){if(double)pairFocus(true);return}
 const hit=pick(x,y);
 if(!hit){S.selection=false;S.pin=null;sync();return}
 choose(hit.p,hit);
 if(double)focusPart();
}
function mapClick(x,y){
 const u=S.cu+(x/uw-.5)/S.scale,v=S.cv-(y/uw-.5)/S.scale;
 const where=fromMap(u,v);
 if(!where){message('此处在 UV 岛外');return}
 choose(where.p,where,{highlight:true,sameMap:true});
 const [sx,sy]=surface(...where.pos);
 if(sx<0||sx>W||sy<0||sy>H)focusPart();
}
function clearLayers(){S.solo=false;S.hidden.clear();S.selection=false}
function showAll(){clearLayers();sync()}
function focusPart(){
 const p=S.choice;S.hidden.delete(p.cid);
 const wh=add(p.bmax,p.bmin,-1),radius=Math.hypot(...wh);
 S.center=mix(p.bmin,p.bmax,.5);S.look=-1;
 S.span=clamp(1.11*radius*Math.max(1,H/W),.022,3.7);
 S.selection=!S.pin;sync()
}
function preset(i){
 if(review)leave();
 clearLayers();
 const [a,b,c,sx,clip,name]=presets[i];Object.assign(S,{a,b,center:c.slice(),base:sx,clip,look:i});fitScale();
 const p=parts().find(p=>p.title===name)||(S.ver==='B'?parts().find(p=>p.role==='B'):parts()[i<=2?0:1]);
 choose(p);
}
function reset(){
 if(review)leave();
 pause();S.light=32;S.mode=0;S.prevMode=0;S.lines=true;preset(0);
}
function hide(){
 const p=S.choice;
 if(S.solo){S.solo=false;S.hidden.clear()}
 if(S.hidden.has(p.cid))S.hidden.delete(p.cid);
 else if(parts().filter(visible).length>1)S.hidden.add(p.cid);
 S.selection=false;sync()
}
function toggleSolo(){S.solo=!S.solo;S.hidden.delete(S.choice.cid);S.selection=false;sync()}
let lastTime=0,spinReq=0;
function spin(t){
 if(!S.spin)return;
 if(lastTime)S.a=ang(S.a+Math.min(t-lastTime,60)*.022);
 lastTime=t;notify();spinReq=requestAnimationFrame(spin)
}
function pause(){
 if(S.spin){S.spin=false;cancelAnimationFrame(spinReq);press('orbit',false);set('orbit','自动旋转')}
}
function start(){
 if(S.spin){pause();return}
 S.spin=true;lastTime=0;sync();spinReq=requestAnimationFrame(spin)
}
function toggleWire(){S.mode=S.mode===2?(S.prevMode||0):2;sync()}
function pan(dx,dy){
 const [r,t]=basis(),f=S.span/H;
 S.center=add(add(S.center,r,-dx*f),t,dy*f);S.look=-1;notify()
}
function zoom(mult,x=W*.5,y=H*.5){
 const old=S.span,next=clamp(old/mult,.009,4.50);
 const [r,t]=basis();S.center=add(add(S.center,r,(x-W*.5)*(old-next)/H),t,(H*.5-y)*(old-next)/H);
 S.span=next;S.look=-1;selectBtn('looks','look',-1);notify();
}
async function version(v){
 if(v===S.ver)return;
 if(review)leave();
 pause();
 const prev=S.choice,wash=S.ver==='C'||v==='C',hairWasHidden=S.ver!=='C'&&hiddenSet(isHair);
 if(v==='C'&&!D.images.RawBody.texture){$('splash').hidden=false;set('loading','正在读取 Tripo 原件…');await Promise.all(['RawHead','RawBody'].map(imageFor));$('splash').hidden=true}
 S.ver=v;objectList();
 if(wash)clearLayers();
 let next=parts().find(p=>p.title===prev.title);
 if(!next){
   if(v==='C')next=parts()[Number(+prev.group.slice(0,2)>6)];
   else if(prev.role==='C')next=parts().find(p=>p.title===presets[Math.max(0,S.look)][5])||parts().find(p=>p.role===v);
   else next=parts().find(p=>p.role===v);
 }
 if(!wash){
   for(const p of parts().filter(p=>p.role===v)){
      if(hairWasHidden)S.hidden.add(p.cid);else S.hidden.delete(p.cid);
   }
 }
 S.choice=next||parts()[0];S.pin=null;S.selection=false;S.scale=1;S.cu=S.cv=.5;
 if(!S.solo&&parts().filter(visible).length===0)clearLayers();
 sync()
}

function gestures(canvas,map){
 const active=new Map();
 let suppress=false,previous=null;
 const local=e=>{const box=canvas.getBoundingClientRect();return [e.clientX-box.left,e.clientY-box.top]};
 const pinch=()=>{
   const [a,b]=Array.from(active.values()).map(p=>p.xy);
   return [Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1])),(a[0]+b[0])/2,(a[1]+b[1])/2]
 };
 const move=(dx,dy)=>{
   if(map){S.cu-=dx/(uw*S.scale);S.cv+=dy/(uw*S.scale);constrainUV();mapDraw()}
   else pan(dx,dy)
 };
 canvas.oncontextmenu=e=>e.preventDefault();
 canvas.onpointerdown=e=>{
   if(!loadDone)return;
   pause();canvas.setPointerCapture(e.pointerId);
   const xy=local(e);active.set(e.pointerId,{origin:xy,xy,rotate:e.button===0&&!e.shiftKey,click:e.button===0});
   if(active.size===1)suppress=false;
   if(active.size>=2){suppress=true;previous=pinch()}
   canvas.classList.add('active')
 };
 canvas.onpointermove=e=>{
   const it=active.get(e.pointerId);if(!it)return;
   const xy=local(e),dx=xy[0]-it.xy[0],dy=xy[1]-it.xy[1];
   if(!suppress&&Math.hypot(xy[0]-it.origin[0],xy[1]-it.origin[1])<3)return;
   it.xy=xy;suppress=true;
   if(active.size>=2){
     const now=pinch();
     if(previous){move(now[1]-previous[1],now[2]-previous[2]);(map?uvZoom:zoom)(now[0]/previous[0],now[1],now[2])}
     previous=now;return;
   }
   if(map||!it.rotate){move(dx,dy);if(!map)selectBtn('looks','look',-1)}
   else{S.a=ang(S.a-dx*.39);S.b=clamp(S.b+dy*.34,-88,88);notify()}
 };
 canvas.onpointerup=e=>{
   const it=active.get(e.pointerId);if(!it)return;
   active.delete(e.pointerId);previous=null;
   if(!active.size){canvas.classList.remove('active');if(!suppress&&it.click)(map?mapClick:surfaceClick)(...local(e))}
 };
 canvas.onlostpointercapture=canvas.onpointercancel=e=>{active.delete(e.pointerId);if(!active.size)canvas.classList.remove('active')};
 if(!map)canvas.ondblclick=e=>surfaceClick(...local(e),true);
 canvas.addEventListener('wheel',e=>{
   if(!loadDone)return;e.preventDefault();pause();
   const amount=clamp(e.deltaY*(e.deltaMode===1?16:1),-500,500);
   (map?uvZoom:zoom)(Math.exp(-amount*.00145),...local(e))
 },{passive:false});
}
function events(){
 contactsEvents();
 gestures(mesh,false);gestures(uv,true);
 all('#looks button').forEach(b=>b.onclick=()=>{pause();preset(+b.dataset.look)});
 all('#mode button').forEach(b=>b.onclick=()=>{S.mode=+b.dataset.m;if(S.mode!==2)S.prevMode=S.mode;S.selection=false;sync()});
 all('#views button').forEach(b=>b.onclick=()=>{pause();S.a=+b.dataset.view;S.b=0;notify()});
 all('#version button').forEach(b=>b.onclick=()=>version(b.dataset.v).catch(fail));
 $('object').onchange=()=>choose(D.parts[Number($('object').value)-1],null,{highlight:true});
 $('light').oninput=()=>{S.light=+$('light').value;set('degrees',S.light+'°');notify()};
 $('orbit').onclick=start;$('focus').onclick=focusPart;$('solo').onclick=toggleSolo;$('hide').onclick=hide;$('all').onclick=showAll;
 $('hairflag').onclick=()=>layer(isHair);$('capeflag').onclick=()=>layer(isCape);$('reset').onclick=reset;
 $('nearUV').onclick=nearUV;$('fitUV').onclick=fitUV;$('toggleUV').onclick=()=>{S.lines=!S.lines;press('toggleUV',S.lines);mapDraw()};
 $('openHelp').onclick=()=>{pause();$('help').showModal()};
 document.addEventListener('keydown',e=>{
   if($('help').open||e.ctrlKey||e.altKey||e.metaKey||!loadDone)return;
   const key=e.key.toLowerCase();
   if(['INPUT','SELECT'].includes(e.target.tagName)&&key!=='escape')return;
   if(key===' '&&e.target.tagName==='BUTTON')return;
   if(review&&['f','s','h','escape'].includes(key)){
     e.preventDefault();if(key==='escape')leave();else if(key==='f')pairFocus(true);else if(key==='s')$('pairOnly').click();return
   }
   const action=({'f':focusPart,'s':toggleSolo,'h':hide,'escape':showAll,' ':start,'w':toggleWire})[key];
   if(action){e.preventDefault();action()}
   if(/^[1-6]$/.test(key)){pause();preset(+key-1)}
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
 window.addEventListener('resize',resize);
 const ro=new ResizeObserver(resize);ro.observe($('viewport'));ro.observe($('atlas'));
}
function fail(err){console.error(err);$('splash').hidden=false;set('loading','无法载入审模视图。请使用支持 WebGL 2 的近期桌面浏览器，也可查看同目录预览。 '+String(err.message||err).slice(0,136))}
async function init(){
 if(!gl)throw Error('WebGL 2 不可用');
 if(!window.DecompressionStream)throw Error('缺少浏览器解压支持');
 D=JSON.parse($('resources').textContent);$('resources').remove();
 const decoded=atob($('geometry').textContent.trim());$('geometry').remove();
 const packed=new Uint8Array(decoded.length);
 for(let j=0;j<decoded.length;j++)packed[j]=decoded.charCodeAt(j);
 const stream=new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'));
 DATA=new Float32Array(await new Response(stream).arrayBuffer());
 const last=D.parts.at(-1);
 if(DATA.length!==(last.start+last.count)*14)throw Error('网格数据长度异常');
 bindGL();
 await Promise.all(Object.keys(D.images).filter(k=>!k.startsWith('Raw')).map(imageFor));
 loadDone=true;resize();objectList();events();preset(0);$('splash').hidden=true;
 document.body.dataset.ready='1';
}
mesh.addEventListener('webglcontextlost',e=>{e.preventDefault();pause();loadDone=false;$('splash').hidden=false;set('loading','图形上下文中断，正在等待恢复…')});
mesh.addEventListener('webglcontextrestored',()=>location.reload());
init().catch(fail);
