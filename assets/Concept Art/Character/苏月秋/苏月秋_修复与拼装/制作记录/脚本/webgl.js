'use strict';
// WebGL 2 inspection shader. No external files, servers or scripts.
const vertex = `#version 300 es
precision highp float;
layout(location=0) in vec3 pos;
layout(location=1) in vec3 norm;
layout(location=2) in vec2 coord;
layout(location=3) in vec4 extra;
layout(location=4) in float bits;
uniform vec3 xaxis,yaxis,eye,center;
uniform vec2 scale;
uniform int place;
uniform float pivot;
out vec3 N,B;
out vec2 uv;
out vec4 detail;
flat out int diagonal;
flat out int repair;
void main(){
    vec3 p=pos, n=norm;
    if(place==1){
        p=vec3(-p.x,0.00134*(149.+.108*306.*.401)-p.y-.108*p.z,0.00134*602.+p.z);
        n=vec3(-n.x,-n.y,n.z-.108*n.y);
    }
    if(place==2){
        mat2 r=mat2(cos(pivot),sin(pivot),-sin(pivot),cos(pivot));
        vec2 hinge=vec2(0.,84.*.000207);
        p.yz=r*(p.yz-hinge)+hinge;
        n.yz=r*n.yz;
    }
    B=vec3(0.);
    B[gl_VertexID%3]=1.;
    diagonal=int(bits)&3;
    repair=int(bits)/4;
    N=n;uv=coord;detail=extra;
    p-=center;
    gl_Position=vec4(dot(p,xaxis)*scale.x,dot(p,yaxis)*scale.y,-dot(p,eye)*.31,1.);
}`;
const fragment = `#version 300 es
precision highp float;
precision highp int;
in vec3 N,B;
in vec2 uv;
in vec4 detail;
flat in int diagonal;
flat in int repair;
uniform sampler2D atlas,faceMask;
uniform vec3 xaxis,yaxis,eye,lightDir,chip;
uniform int family,display,source,pick;
uniform float wire,selected;
out vec4 result;
vec3 linearRGB(vec3 c){
    return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
}
vec3 srgb(vec3 c){
    return mix(c*12.92,1.055*pow(max(vec3(0.),c),vec3(1./2.4))-.055,step(vec3(.0031308),c));
}
vec3 shade(vec3 color,vec3 n){
    if(family==7)return color;
    vec3 base=linearRGB(color);
    vec3 dark=vec3(.742,.71,.702);
    if(family==1)dark=vec3(.88,.715,.687);
    if(family==2)dark=vec3(.86,.718,.683);
    if(family==3)dark=vec3(.787,.663,.644);
    if(family==4)dark=vec3(.66,.673,.774);
    if(family==5)dark=vec3(.89,.798,.782);
    if(family==6)dark=vec3(.72,.742,.676);
    float nl=dot(n,lightDir),nv=abs(dot(n,eye));
    float sh=.87*(1.-smoothstep(.018,.187,nl))+.15*(1.-smoothstep(-.72,.87,nl));
    if(family==1){
        vec2 side=normalize(lightDir.xy);
        float angle=acos(clamp(-side.y,-1.,1.))/3.14159265;
        vec2 q=vec2(side.x<0.?1.-detail.x:detail.x,detail.y);
        float face=.9*smoothstep(-.035,.035,angle-texture(faceMask,q).r);
        sh=mix(sh,face,detail.z);
    }
    vec3 rgb=mix(base,base*dark,min(1.,sh));
    if(family>=3 && family<=6){
        vec3 h=normalize(eye+lightDir);
        float nh=dot(h,n),spec;
        vec3 tint;
        if(family==3){
            float a=abs(dot(h,normalize(detail.xyz)));
            spec=(1.-smoothstep(.038,.228,a))*.114*smoothstep(.29,.95,nh)+.053*smoothstep(.84,.996,nh);
            spec*=mix(.33,1.,smoothstep(.01,.19,detail.w));
            tint=vec3(1.,.933,.796);
        }else if(family==4){
            spec=.049*smoothstep(.88,.985,nh)+.102*smoothstep(.972,.998,nh);
            tint=vec3(1.,.795,.58);
        }else{
            spec=.134*smoothstep(.636,.99,nh)+.32*smoothstep(.89,.99,nh);
            tint=family==6?vec3(1.,.958,.784):vec3(1.,.984,.956);
        }
        rgb=mix(rgb,tint,.82*spec);
    }
    vec3 border=family==1||family==2?vec3(.65,.453,.41):family==3?vec3(.625,.455,.424):vec3(.57,.6,.6);
    return srgb(mix(rgb,base*border,.76*.71*(1.-smoothstep(.035,.30,nv))));
}
void main(){
    if(pick>0){result=vec4(float(pick)/255.,0.,0.,1.);return;}
    vec3 n=normalize(N)*(gl_FrontFacing?1.:-1.);
    float rim=abs(dot(eye,n));
    vec3 col=source==2?detail.rgb:texture(atlas,uv).rgb;
    if(display==2 || source==3 || (source>0 && display>=3)){
        vec3 key=normalize(-.51*xaxis+.73*yaxis+.84*eye);
        float diffuse=.71+.242*dot(n,key)+.058*rim;
        float shine=.055*smoothstep(.86,.998,dot(n,normalize(eye+key)));
        col=vec3(1.,.972,.916)*diffuse+shine;
    }else if(display==3){
        col=chip;
    }else if(display==4){
        col=repair==0?vec3(.68,.79,.75):repair==1?vec3(.44,.53,.86):repair==2?vec3(.20,.56,.49):repair==3?vec3(.97,.54,.26):vec3(.75,.42,.49);
        col*=.79+.21*rim;
    }else if(display==0){
        col=shade(col,n);
    }
    if(selected>0.)col=mix(col,vec3(1.,.45,.12),.09+.40*(1.-smoothstep(.0,.4,rim)));
    if(wire>0. && source!=2){
        vec3 px=B/max(vec3(.0000001),fwidth(B));
        if(diagonal<3)px[diagonal]=10.;
        float d=min(px.x,min(px.y,px.z));
        float a=1.-smoothstep(.035,wire,d);
        col=mix(col,vec3(.058,.156,.15),a*.79);
    }
    result=vec4(clamp(col,0.,1.),1.);
}`;

const rad=d=>d*Math.PI/180;
function axes(az,el){
    let a=rad(az),b=rad(el),s=Math.sin(a),c=Math.cos(a),t=Math.sin(b),h=Math.cos(b);
    return [[c,s,0],[-s*t,c*t,h],[s*h,-c*h,t]];
}
const hexRGB=hex=>[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255);
function assetImage(name){return 'data:image/'+(name==='sdf'?'png':'webp')+';base64,'+assets[name]}
async function readData(key){
    if(!('DecompressionStream' in window))throw Error('浏览器缺少 gzip 解压支持，请使用近期版本的 Edge 或 Chrome。');
    let src=assets[key], bytes;
    if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(src);
    else{
        let raw=atob(src); bytes=new Uint8Array(raw.length);
        for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
    }
    let flow=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Uint8Array(await new Response(flow).arrayBuffer());
}
function unplane(data,columns){
    let n=data.length/columns,ans=new Uint8Array(data.length);
    for(let c=0;c<columns;c++){
        let j=c*n;
        for(let i=c;i<ans.length;i+=columns)ans[i]=data[j++];
    }
    return ans;
}
function expand(data){
    const [n,m]=new Uint32Array(data.buffer,0,2),end=8+m*32;
    if(end+2*n+n/3!==data.length)throw Error('顶点包校验失败');
    const entries=new Uint32Array(unplane(data.subarray(8,end),32).buffer);
    const tri=new Uint32Array(n*8);
    let j=0;
    for(let i=0;i<n;i++){
        const d=data[end+i]+data[end+n+i]*256;
        j+=(d>>>1)^-(d&1);
        const o=j*8, dst=i*8;
        for(let c=0;c<7;c++)tri[dst+c]=entries[o+c];
        tri[dst+7]=entries[o+7]|data[end+2*n+Math.floor(i/3)]<<16;
    }
    return tri;
}
function elements(data){
    let arr=new Uint32Array(unplane(data,4).buffer),v=0;
    for(let i=0;i<arr.length;i++){
        let d=arr[i];v+=(d>>>1)^-(d&1);arr[i]=v;
    }
    return arr;
}
class Studio {
    constructor(canvas){
        const gl=this.gl=canvas.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
        if(!gl)throw Error('浏览器未启用 WebGL 2。可先浏览右上角的实拍图册，再检查硬件加速设置。');
        this.canvas=canvas;
        this.batches={};this.ready={};this.tex={};this.fetching={};
        let pg=this.program=gl.createProgram();
        for(const [kind,code] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
            let sh=gl.createShader(kind);gl.shaderSource(sh,code);gl.compileShader(sh);
            if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
            gl.attachShader(pg,sh);gl.deleteShader(sh);
        }
        gl.linkProgram(pg);
        if(!gl.getProgramParameter(pg,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pg));
        gl.useProgram(pg);this.u={};
        for(const name of 'xaxis yaxis eye center lightDir scale place pivot family chip selected pick display source wire atlas faceMask'.split(' '))this.u[name]=gl.getUniformLocation(pg,name);
        gl.uniform1i(this.u.atlas,0);gl.uniform1i(this.u.faceMask,1);
        gl.enable(gl.DEPTH_TEST);gl.disable(gl.DITHER);gl.depthFunc(gl.LESS);gl.clearColor(0,0,0,0);
        const fb=this.fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
        for(const [fmt,attach] of [[gl.RGBA8,gl.COLOR_ATTACHMENT0],[gl.DEPTH_COMPONENT24,gl.DEPTH_ATTACHMENT]]){
            let storage=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,storage);
            gl.renderbufferStorage(gl.RENDERBUFFER,fmt,1,1);
            gl.framebufferRenderbuffer(gl.FRAMEBUFFER,attach,gl.RENDERBUFFER,storage);
        }
        if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('无法创建点选缓冲区');
        gl.bindFramebuffer(gl.FRAMEBUFFER,null);
        this.aniso=gl.getExtension('EXT_texture_filter_anisotropic');
        this.lastMeshes=[];
    }
    batch(name,objects){
        if(!this.ready[name])this.ready[name]=(async()=>{
            const gl=this.gl,hi=name.startsWith('proxy');
            let stream=await readData(name);
            const v=hi?unplane(stream,32):expand(stream);
            stream=null;
            if(!hi && v.length/8!==objects.reduce((n,a)=>n+a.count,0))throw Error('角点数与模型索引不一致');
            if(name==='model'){
                this.corners=new Float32Array(v.buffer);
                this.words=new Uint16Array(v.buffer);
            }
            const vao=gl.createVertexArray();gl.bindVertexArray(vao);
            gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
            gl.bufferData(gl.ARRAY_BUFFER,v,gl.STATIC_DRAW);
            for(let [i,n,type,unit,off] of [[0,3,gl.FLOAT,false,0],[1,3,gl.SHORT,true,12],[2,2,gl.UNSIGNED_SHORT,true,18],[3,4,gl.SHORT,true,22],[4,1,gl.UNSIGNED_SHORT,false,30]]){
                gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,type,unit,32,off);
            }
            gl.bindVertexArray(null);
            if(hi){
                const idx=elements(await readData('index'+name.slice(5)));
                if(idx.length!==objects[0].count||idx.some(x=>x>=v.byteLength/32))throw Error('高模参考索引异常');
                gl.bindVertexArray(vao);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,idx,gl.STATIC_DRAW);gl.bindVertexArray(null);
            }
            this.batches[name]=vao;
        })();
        return this.ready[name];
    }
    map(id){
        if(!this.fetching[id])this.fetching[id]=(async()=>{
            const im=new Image();
            im.src=assetImage(id===-1?'sdf':'t'+id);await im.decode();
            const gl=this.gl,t=gl.createTexture();
            gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t);
            gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
            gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
            gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
            gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
            if(this.aniso)gl.texParameterf(gl.TEXTURE_2D,this.aniso.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(this.aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
            gl.generateMipmap(gl.TEXTURE_2D);this.tex[id]=t;
        })();
        return this.fetching[id];
    }
    async load(group,before,high){
        let work=[this.batch('model',[...meta.objects,...meta.natural]),this.map(1),this.map(-1)];
        let ids=[...new Set(group.map(p=>p.atlas).concat(before.map(p=>p.atlas)).filter(Boolean))];
        if(before.length)work.push(this.batch('before',meta.low));
        if(high)work.push(this.batch('proxy'+high.type.toUpperCase(),[high]));
        await Promise.all(work.concat(ids.map(i=>this.map(i))));
    }

    draw(st,group,before,high,where=null){
        let gl=this.gl,u=this.u,cv=this.canvas;
        const W=cv.width,H=cv.height,cols=st.compare==='one'?1:2;
        const [X,Y,Z]=axes(st.az,st.el);
        const ratio=H/Math.max(1,cv.clientHeight),ww=Math.floor(W/cols);
        let pick=!!where;
        gl.bindFramebuffer(gl.FRAMEBUFFER,pick?this.fb:null);
        gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
        gl.useProgram(this.program);
        gl.uniform3fv(u.xaxis,X);gl.uniform3fv(u.yaxis,Y);gl.uniform3fv(u.eye,Z);
        gl.uniform3fv(u.center,st.center);
        gl.uniform3fv(u.lightDir,axes(st.light,33.38)[2]);
        gl.uniform2f(u.scale,2*H/(ww*st.span),2/st.span);
        gl.uniform1f(u.pivot,rad(123.96-st.open));
        gl.uniform1i(u.display,st.mode);
        gl.uniform1f(u.wire,st.wire?Math.max(1.,ratio*.94):0.);
        gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,this.tex[-1]);
        gl.activeTexture(gl.TEXTURE0);
        let layerId=0;
        const setMap=i=>{
            if(i===layerId)return;
            gl.bindTexture(gl.TEXTURE_2D,this.tex[i]);layerId=i;
        };
        setMap(1);
        gl.uniform1i(u.pick,0);
        if(cols===2&&!pick&&st.compare!=='paper'){
            gl.viewport(0,0,ww,H);
            gl.uniform1f(u.selected,0);gl.uniform1i(u.place,0);gl.uniform1i(u.family,0);
            if(high){
                const key='proxy'+high.type.toUpperCase();
                gl.bindVertexArray(this.batches[key]);
                gl.uniform1i(u.source,2);
                gl.drawElements(gl.TRIANGLES,high.count,gl.UNSIGNED_INT,0);
            }else{
                gl.bindVertexArray(this.batches.before);
                for(const p of before){
                    setMap(p.atlas||1);
                    gl.uniform1i(u.source,p.atlas?1:3);
                    gl.drawArrays(gl.TRIANGLES,p.off,p.count);
                }
            }
        }
        gl.bindVertexArray(this.batches.model);
        gl.viewport(W-ww-(pick?where[0]:0),pick?-where[1]:0,ww,H);
        gl.uniform1i(u.source,0);
        for(const p of group){
            setMap(p.atlas);
            gl.uniform1i(u.family,p.family);
            gl.uniform1i(u.place,st.scene==='wear'&&p.type==='k'?1:p.hinge?2:0);
            gl.uniform1i(u.pick,pick?p.id:0);
            gl.uniform1f(u.selected,st.sel===p.id?1:0);
            gl.uniform3fv(u.chip,p.tone);
            gl.drawArrays(gl.TRIANGLES,p.off,p.count);
        }
        gl.bindVertexArray(null);
        if(pick){
            let r=new Uint8Array(4);
            gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,r);
            gl.bindFramebuffer(gl.FRAMEBUFFER,null);
            return r[0];
        }
        this.lastMeshes=group;
    }
    forPoints(p,op,step=1){
        const a=this.corners;
        for(let j=p.off*8,end=(p.off+p.count)*8;j<end;j+=step*8)op(a[j],a[j+1],a[j+2]);
    }
    uvPath(p,size){
        const a=this.words,path=new Path2D(),fill=new Path2D(),factor=size/65535;
        for(let i=p.off*16,end=(p.off+p.count)*16;i<end;i+=48){
            const skip=a[i+15]&3;
            for(let e=0;e<3;e++){
                let k=i+e*16,t=i+(e+1)%3*16;
                let x=a[k+9]*factor,y=size-a[k+10]*factor;
                if(!e)fill.moveTo(x,y);else fill.lineTo(x,y);
                if((e+2)%3===skip)continue;
                path.moveTo(x,y);path.lineTo(a[t+9]*factor,size-a[t+10]*factor);
            }
            fill.closePath();
        }
        return [path,fill];
    }
}

