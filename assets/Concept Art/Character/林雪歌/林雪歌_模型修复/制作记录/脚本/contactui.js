let review=null;
function displayColor(p){
 if(review&&S.mode===3){
   if(review.objects[0]===p)return [84,181,172];
   if(review.objects[1]===p)return [240,195,123]
 }
 return p.color
}
function listContact(){
 return D.contacts[S.ver]
}
function reviewObject(p){
 return review&&review.objects.includes(p);
}
function contactData(){
 return review.list[review.pos];
}
function currentZone(cat,initial){
 const zone=$('zone'),list=listContact();
 const zones=new Map();
 list.forEach(p=>zones.set(p.category,(zones.get(p.category)||0)+1));
 zone.replaceChildren();
 for(const [k,n] of zones)zone.append(new Option(k+'   ·   '+n+' 组',k));
 if(!zones.has(cat))cat=zones.keys().next().value;
 zone.value=cat;review.list=list.filter(p=>p.category===cat);
 const pairs=$('pair');pairs.replaceChildren();
 const brief=x=>x.split(' | ').at(-1).replace(' · ',' ');
 review.list.forEach((p,i)=>pairs.append(new Option(p.objects.map(brief).join(' × '),String(i))));
 const idx=review.list.findIndex(p=>initial&&initial[0]===p.objects[0]&&initial[1]===p.objects[1]);
 pairSelect(Math.max(0,idx));
}
function pairSelect(i){
 if(!review)return;
 pause();
 review.pos=(i+review.list.length)%review.list.length;
 const p=contactData();
 review.objects=p.objects.map(t=>parts().find(x=>x.title===t));
 $('pair').value=String(review.pos);set('pairIndex',(review.pos+1)+' / '+review.list.length);
 set('pairTotal',listContact().length+' 组接触');
 $('prevContact').disabled=$('nextContact').disabled=review.list.length<2;
 for(const [j,k] of ['A','B'].entries()){
   set('c'+k,p.objects[j]);
   set('ct'+k,'涉及 '+p.quads[j]+' 个四边面');
   $('dot'+k).style.background='rgb('+displayColor(review.objects[j]).join(',')+')';
 }
 set('hitCount',num(p.hits)+' 对渲染三角形接触'+(p.tol_only?'（1 对仅容差命中）':''));
 press('pairFlag',review.line);press('pairOnly',review.only);
 const ctr=mix(p.bounds_mm[0],p.bounds_mm[1],.5);
 S.a=ctr[1]>30?153:(ctr[0]<-90?-35:ctr[0]>90?32:-13);
 if(p.category.includes('马尾'))S.a=43;
 if(p.category.includes('发根'))S.a=ctr[1]>0?142:-25;
 S.b=10;
 pairFocus(true);
}
function pairFocus(close){
 if(!review)return;
 let a,b;
 if(close)[a,b]=contactData().bounds_mm.map(v=>v.map(x=>x*.001));
 else{
   const [m,n]=review.objects;
   a=m.bmin.map((x,i)=>Math.min(x,n.bmin[i]));b=m.bmax.map((x,i)=>Math.max(x,n.bmax[i]));
 }
 S.center=mix(a,b,.5);S.span=clamp(Math.hypot(...add(a,b,-1))*(close?1.5:1.11)*Math.max(1,H/W),.027,2.65);
 S.look=-1;sync()
}
function inspection(){
 if(review){leave();return}
 if(S.ver==='C')return;
 pause();
 const save={mode:S.mode,center:S.center.slice(),span:S.span,a:S.a,b:S.b,look:S.look,pin:S.pin,hidden:new Set(S.hidden),solo:S.solo,selection:S.selection};
 review={save,only:true,line:true,objects:[],list:[],pos:0};
 clearLayers();S.pin=null;S.mode=3;
 $('uvpane').hidden=true;$('contactPane').hidden=false;press('inspection',true);
 const group=listContact().find(p=>S.choice&&p.objects.includes(S.choice.title)&&p.category.includes('马尾'))||
             listContact().find(p=>S.choice&&S.choice.group.slice(0,2)!=='01'&&p.objects.includes(S.choice.title))||
             listContact().find(p=>p.category.includes('马尾'))||listContact().find(p=>p.category.includes('发根'));
 currentZone(group.category,group.objects);
}
function leave(){
 if(!review)return;
 pause();Object.assign(S,review.save);review=null;
 $('uvpane').hidden=false;$('contactPane').hidden=true;press('inspection',false);
 resize();sync()
}
function markContact(){
 if(!review||!review.line)return;
 const ctx=marks,flat=contactData().segment_um,[r,t]=basis();
 ctx.save();ctx.lineCap='round';ctx.lineJoin='round';
 ctx.beginPath();
 const f=H/S.span,ox=W*.5-f*dot(S.center,r),oy=H*.5+f*dot(S.center,t),k=f*1.e-6;
 const project=(i,d)=>k*(flat[i]*d[0]+flat[i+1]*d[1]+flat[i+2]*d[2]);
 for(let i=0;i<flat.length;i+=6){
   const ax=ox+project(i,r),ay=oy-project(i,t),bx=ox+project(i+3,r),by=oy-project(i+3,t);
   ctx.moveTo(ax,ay);ctx.lineTo(bx===ax&&by===ay?ax+.025:bx,by);
 }
 ctx.lineWidth=4.15;ctx.strokeStyle='rgba(255,253,245,.94)';ctx.stroke();
 ctx.lineWidth=2.12;ctx.strokeStyle='#d74235';ctx.stroke();ctx.restore();
}
function contactsEvents(){
 $('inspection').onclick=inspection;$('endInspection').onclick=leave;
 $('zone').onchange=()=>currentZone($('zone').value);
 $('pair').onchange=()=>pairSelect(+$('pair').value);
 $('prevContact').onclick=()=>pairSelect(review.pos-1);$('nextContact').onclick=()=>pairSelect(review.pos+1);
 $('pairFrame').onclick=()=>pairFocus(true);$('pairWide').onclick=()=>pairFocus(false);
 $('pairFlag').onclick=()=>{review.line=!review.line;press('pairFlag',review.line);notify()};
 $('pairOnly').onclick=()=>{review.only=!review.only;press('pairOnly',review.only);sync()};
}