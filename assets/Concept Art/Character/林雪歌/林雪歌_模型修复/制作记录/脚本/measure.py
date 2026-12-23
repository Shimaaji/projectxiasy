from ink import *
from compare import compare,iou,outer
from render import ctx,gl
def viewarts(a,s):
    im=np.array(bodyref(a,s));raw=im.min(2)<236
    l,c,stats,ctr=cv2.connectedComponentsWithStats(raw.astype('uint8'))
    k=1+np.argmax(stats[1:,4]);mask=c==k;x,y,w,h=stats[k,:4].tolist()
    mask=cv2.morphologyEx(mask.astype('u1'),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,h//240)|1,)*2))
    mask=outer(mask)
    return mask,(x,y,w,h)
class Mask:
    def __init__(self,v,f):
        self.v=v;self.f=f
        self.pg=ctx.program(vertex_shader="""#version 330
        in vec3 pos;
        uniform mat3 project;uniform vec3 ctr;uniform vec2 k;
        void main(){vec3 p=project*(pos-ctr);gl_Position=vec4(p.xy*k,p.z*.56,1.);}""",fragment_shader="""#version 330
        out vec4 rgb;void main(){rgb=vec4(1.);}""")
        self.buf=ctx.buffer(v.astype('f').tobytes())
        self.idx=ctx.buffer(f.astype('i').tobytes())
        self.va=ctx.vertex_array(self.pg,[(self.buf,'3f','pos')],index_buffer=self.idx)
    def draw(self,a,b,size,scale,center,shift=0.):
        rot=view(a,b)
        pg=self.pg
        pg['project'].write(rot.T.astype('f').tobytes())
        pg['ctr'].value=tuple(np.asarray(center)+rot[0]*shift)
        w,h=size;pg['k'].value=(2.*h/w/scale,2./scale)
        fb=ctx.simple_framebuffer((int(w),int(h)),components=1)
        fb.use();fb.clear(0.,0.,0.,0.,depth=1.);ctx.disable(gl.CULL_FACE|gl.DEPTH_TEST)
        self.va.render()
        out=np.frombuffer(fb.read(components=1),np.uint8).reshape(h,w)[::-1]>0
        fb.release()
        return out
    def close(self):
        for r in [self.va,self.buf,self.idx,self.pg]:r.release()
def verts(m,mode):
    vs=[];qs=[];n=0
    for p in m.parts:
        head=p.params.get('headpart',False)
        if (mode=='body' and head and p.mat!='Face') or (mode=='head' and not head):continue
        if mode=='head':V=(p.v-[.8,-15,939])/286.
        else:V=p.v*.001
        f=p.q.ravel()[p.params['split']]
        if p.mat=='Face' and mode!='full':
            mask=np.repeat(p.ids==899,2)
            if mode=='head':f=f[~mask]
            else:f=f[mask]
        vs.append(V);qs.append(f+n);n+=len(V)
    return np.vstack(vs),np.vstack(qs)
def original(s):
    v,f=cat(load(s))
    v=v.astype(float)
    if s in ['H','h','j']:v[:,0]+={'H':.075,'h':.0696,'j':.08549}[s]
    return v,f
def sizer(mode):
    if mode=='head':return (1284,1260),1.321,(.086,0,.50)
    if mode=='body':return (1072,1410),1.151,(0.,0.,.50)
    if mode=='full':return (1124,1790),1.372,(0.,0.,.612)
def stats(a,b):
    ca=outer(a);cb=outer(b)
    na=int(a.sum());nb=int(b.sum())
    return dict(iou=iou(a,b),iou_outer=iou(ca,cb),ref_pixels=na,model_pixels=nb,added=int((b&~a).sum()),removed=int((a&~b).sum()))
def measure(m,tag,mode,refset=None,detail=True):
    r=Mask(*verts(m,mode))
    res,scale,center=sizer(mode)
    if refset is None:refset=['j','H','h'] if mode=='head' else ['k','B','b']
    out={}
    for s in refset:
        P=Mask(*original(s))
        ss=[];samples=[]
        for a,b in [(i,j) for j in [0,23,-18] for i in range(0,360,30)]+[(0,90)]:
            a1=P.draw(a,b,res,scale,center)
            a2=r.draw(a,b,res,scale,center)
            border=any(z[0].any() or z[-1].any() or z[:,0].any() or z[:,-1].any() for z in [a1,a2])
            val=stats(a1,a2)
            val.update(az=a,el=b,clipped=bool(border));ss.append(val)
            if detail and (a,b) in [(0,0),(30,0),(90,0),(180,0),(270,0),(330,0),(120,23),(0,90)]:
                im=compare(a1,a2);im.thumbnail((542,577),Image.Resampling.LANCZOS)
                samples.append(title(im,'%s° / %s°    %.2f%%'%(a,b,val['iou_outer']*100),16))
            if detail and b==0 and a in [0,90,180,330] and s in ['H','j','k','B']:
                (C/'轮廓').mkdir(exist_ok=True)
                compare(a1,a2).save(C/'轮廓'/(tag+'_'+s+'_'+str(a)+'.png'))
        if samples:grid(samples,4,gap=2).save(C/(tag+('_high_' if s.isupper() else '_low_')+s+'_outlined.jpg'),quality=95)
        P.close()
        out[s]=dict(silhouette_mean=np.mean([q['iou_outer'] for q in ss]),all_mean=np.mean([q['iou'] for q in ss]),views=ss)
        print(tag,s,round(out[s]['silhouette_mean'],4),round(out[s]['all_mean'],4),[round(q['iou_outer'],4) for q in ss if q['el']==0 and q['az']%90==0],sum(q['clipped'] for q in ss),flush=True)
    r.close()
    savejson(C/(tag+'_'+mode+'_cmp.json'),out)
    return out
def artistic(m,tag,category=1):
    mode='full' if category==1 else 'head';r=Mask(*verts(m,mode))
    results={}
    ims=[]
    for a,side in [(0,'正面'),(90,'侧面'),(180,'背面')]:
        b,box=viewarts(category,side)
        x,y,w,h=box
        W,H=b.shape[1],b.shape[0]
        height=1.225 if category==1 else 1.
        mid={'正面':470.,'侧面':173.,'背面':173.}[side] if category==1 else {'正面':550.,'侧面':271.,'背面':277.}[side]
        ctr=(0.,0.,height*.5+(y+h*.5-H*.5)*height/h)
        scale=H*height/h
        up=3 if h<820 else 1
        reg=(W*.5-mid)*height/h
        ref=cv2.resize(b.astype('u1'),(W*up,H*up),interpolation=cv2.INTER_NEAREST)>0
        cur=r.draw(a,0,(W*up,H*up),scale,ctr,reg)
        # Report direct alignment. The orthographic side reference has a different body axis.
        val=stats(ref,cur);val.update(art_box=box,alignment=mid,canvas=[W,H])
        print('art',mode,side,round(val['iou_outer'],4),flush=True)
        im=compare(ref,cur)
        im.save(C/('arts_'+tag+'_'+mode+'_'+side+'.png'))
        im.thumbnail((529,884),Image.Resampling.LANCZOS);ims.append(im)
        results[side]=val
    grid(ims,3,gap=3).save(C/('art_'+tag+'_'+mode+'.jpg'),quality=96)
    r.close();savejson(C/('arts_'+tag+'_'+mode+'.json'),results)
if __name__=='__main__':
    from seamscheck import reopened
    m=reopened('main');n=reopened('alt')
    for mode in ['head','body']:measure(m,'final',mode)
    measure(n,'native', 'head',['j','H'],True)
    artistic(m,'final',1);artistic(m,'final',2)