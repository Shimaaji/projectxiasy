'use strict';
// Intersection traces and minimum-distance pins are derived from the saved rest meshes.
const checkView={on:false,mode:0,buf:null,list:[],row:null,base:null,key:'*'};
function releasePair(){
    if(checkView.base){
        hidden=checkView.base;
        checkView.base=null;
    }
}
async function checkToggle(enable=!checkView.on){
    if(!st.ready&&enable)return;
    if(enable&&!checkView.buf){
        let data=await readData('cuts');
        checkView.buf=new Float32Array(data.buffer);
        if(checkView.buf.length!==meta.cuts.reduce((n,r)=>n+r.n*6,0))throw Error('交线记录不完整');
    }
    spin(false);releasePair();
    checkView.on=enable;checkView.key='*';checkView.mode=0;
    $('tracecanvas').hidden=$('tracebar').hidden=!enable;press($('trace'),enable);
    refresh();resize();
}
function syncChecks(){
    const c=checkView;
    if(!c.on)return;
    const ids=new Set(visible().map(p=>p.id));
    const accepts=r=>ids.has(r.a)&&ids.has(r.b)&&(!st.sel||r.a===st.sel||r.b===st.sel);
    const cuts=meta.cuts.filter(r=>accepts(r)&&(r.scene==='body'||r.scene==='wear'&&st.scene==='wear'||r.scene==='props'&&st.scene!=='wear'));
    const gaps=meta.gaps.filter(accepts);
    if(!gaps.length)c.mode=0;
    const rows=c.mode?gaps:cuts;
    const k=r=>c.mode?'g'+r.test:'c'+r.a+'_'+r.b;
    const select=$('pair');
    c.row=rows.find(r=>k(r)===c.key)||(c.mode?rows[0]:null);
    c.key=c.row?k(c.row):'*';
    let options=c.mode?[]:[new Option(cuts.length?'全部可见交线 · '+cuts.length+' 对':'当前无可见配对','*')];
    for(const r of rows){
        const label=c.mode?r.test:all[r.a-1].label+' × '+all[r.b-1].label;
        options.push(new Option(label,k(r)));
    }
    select.replaceChildren(...options);
    select.value=c.key;select.disabled=!rows.length;
    press($('intersecting'),!c.mode);press($('apart'),c.mode===1);
    $('apart').hidden=!gaps.length;
    c.list=c.row?[c.row]:rows;
    $('tracenote').textContent=c.mode?c.row.distance_mm.toFixed(3)+' mm':c.row?fmt(c.row.tested)+' 对三角面':(cuts.length?'红线穿透显示':'选别的部件或取消选择');
    $('framepair').disabled=$('justpair').disabled=!c.row;
    $('justpair').textContent=c.base?'恢复可见':'仅这两件';
}
function tracePoint(r,x,y,z){
    const p=all[r.a-1];
    return p.hinge||st.scene==='wear'&&p.type==='k'?transformPoint(p,x,y,z):[x,y,z];
}
function traceData(row){
    const raw=checkView.buf.subarray(row.start*3,(row.start+row.n*2)*3);
    let pts=[];
    for(let i=0;i<raw.length;i+=3)pts.push(tracePoint(row,raw[i],raw[i+1],raw[i+2]));
    return pts;
}
function activatePair(){
    const s=checkView,r=s.row;if(!r)return;
    spin(false);
    const bounds=s.mode?[r.start_mm.map(v=>v*.001),r.end_mm.map(v=>v*.001)]:traceData(r);
    let lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x);
    for(let p of bounds)for(let j=0;j<3;j++){lo[j]=Math.min(lo[j],p[j]);hi[j]=Math.max(hi[j],p[j])}
    st.center=lo.map((x,i)=>(x+hi[i])*.5);
    const dia=Math.hypot(...hi.map((x,i)=>x-lo[i]));
    st.frameH=st.frameW=s.mode?clamp(dia*15,.045,.59):Math.max(.042,dia*1.37);
    st.span=autoSpan();st.zoom=1;st.angleTag=null;st.follow=false;
    if(s.mode){
        const [x,y,z]=st.center;
        const v=r.start_mm.map((n,i)=>r.end_mm[i]-n);
        const side=x>0?1:-1;
        const ang=Math.atan2(v[1],v[0])*180/Math.PI;
        let ideal=y>.09?164*side:y<-.06?31*side:74*side;
        let a=wrap(ang);
        if(Math.abs(wrap(a-ideal))>90)a=wrap(a+180);
        st.az=Math.hypot(v[0],v[1])>r.distance_mm*.15?a:ideal;
        st.el=0;
    }
    controls();requestDraw();
}
function overlay(){
    const c=checkView;if(!c.on||!c.buf)return;
    let cv=$('tracecanvas');
    if(cv.width!==cam.width)cv.width=cam.width;
    if(cv.height!==cam.height)cv.height=cam.height;
    const g=cv.getContext('2d'),w=cv.width,h=cv.height,dual=st.compare!=='one',cx=dual?w*.75:w*.5,scale=h/st.span;
    const a=st.center,[X,Y]=axes(st.az,st.el);
    const pixel=(x,y,z)=>[cx+((x-a[0])*X[0]+(y-a[1])*X[1])*scale,h*.5-((x-a[0])*Y[0]+(y-a[1])*Y[1]+(z-a[2])*Y[2])*scale];
    const dpr=h/Math.max(1,cam.clientHeight);
    g.clearRect(0,0,w,h);g.save();g.beginPath();g.rect(dual?w/2:0,0,dual?w/2:w,h);g.clip();g.lineCap='round';
    const path=new Path2D();
    for(const r of c.list){
        if(c.mode){
            const u=pixel(...r.start_mm.map(v=>v*.001)),v=pixel(...r.end_mm.map(v=>v*.001));
            path.moveTo(...u);path.lineTo(...v);
            for(let point of [u,v]){
                g.beginPath();g.arc(point[0],point[1],4.8*dpr,0,Math.PI*2);
                g.fillStyle='#087d87';g.fill();g.strokeStyle='#fffee9';g.lineWidth=1.7*dpr;g.stroke();
            }
        }else{
            let pts=traceData(r);
            for(let j=0;j<pts.length;j+=2){
                path.moveTo(...pixel(...pts[j]));path.lineTo(...pixel(...pts[j+1]));
            }
        }
    }
    g.strokeStyle=c.mode?'#f8fbfc':'#fffbe77a';
    g.lineWidth=dpr*(c.mode?5:c.row?4:2.7);
    g.stroke(path);
    g.strokeStyle=c.mode?'#027784':'#cd372b';
    g.lineWidth=dpr*(c.row?2.35:1.45);g.stroke(path);g.restore();
}
function listenChecks(){
    on('trace','click',()=>checkToggle());
    on('endcheck','click',()=>checkToggle(false));
    on('pair','change',e=>{checkView.key=e.currentTarget.value;refresh()});
    for(const [i,id] of ['intersecting','apart'].entries())on(id,'click',()=>{releasePair();checkView.mode=i;checkView.key='*';refresh()});
    on('framepair','click',activatePair);
    on('justpair','click',()=>{
        const r=checkView.row;if(!r)return;
        if(checkView.base)releasePair();
        else{
            checkView.base=new Set(hidden);
            hidden=new Set(group.filter(p=>p.id!==r.a&&p.id!==r.b).map(p=>p.id));
        }
        refresh();
    });
}

