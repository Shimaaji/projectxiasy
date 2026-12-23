from base import *
import moderngl as gl, colorsys
ctx=gl.create_standalone_context()
pg=ctx.program(vertex_shader="""#version 330
in vec3 pos; in vec3 normal; in vec2 uv;
uniform vec3 center; uniform mat3 projection; uniform vec3 factor;
out vec3 N; out vec2 UV;
void main(){
    gl_Position=vec4((projection*(pos-center))*factor,1.);
    N=normal;
    UV=uv;
}""",fragment_shader="""#version 330
in vec3 N; in vec2 UV;
out vec4 F;
uniform vec3 rgb; uniform sampler2D img; uniform bool uvtex; uniform float shade; uniform bool redback;
uniform mat3 projection;
void main(){
    vec3 c=uvtex?texture(img,UV).rgb : rgb;
    vec3 n=normalize(N);
    if(!gl_FrontFacing){n=-n; if(redback)c=vec3(1,.18,.1);}
    float nl=dot(n,normalize(vec3(-.4,-.65,.73)));
    float ao=abs((projection*n).z);
    F=vec4(c*mix(1.,.715+.27*nl+.11*ao,shade),1.);
}""")
def pal(i):
    return tuple(round(x*255) for x in colorsys.hsv_to_rgb((.13+i*.61803399)%1,.5+.18*(i%2),1-.08*(i%4)))
class Preview:
    def __init__(self,g,texture=None):
        self.g=g
        self.verts={}
        self.res=[]
        for i,(v,q,*args) in g.items():
            uv=args[0] if args else None
            f=tris(q)
            if uv is not None and uv.ndim==3 and uv.shape[1]==4:uv=tris(uv)
            n=args[1] if len(args)>1 and args[1] is not None else norm(v,f)
            tex=None
            if texture is not None and uv is not None:
                im=texture(i)
                if im is not None:
                    im=im.convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                    tex=ctx.texture(im.size,3,im.tobytes())
                    tex.build_mipmaps()
                    self.res.append(tex)
            if tex is not None:
                buf=ctx.buffer(np.column_stack([v[f.ravel()],n[f.ravel()],uv.reshape(-1,2)]).astype('f').tobytes())
                idx=None
            else:
                buf=ctx.buffer(np.column_stack([v,n,np.zeros((len(v),2),'f')]).astype('f').tobytes())
                idx=ctx.buffer(f.astype('i').tobytes())
                self.res.append(idx)
            vao=ctx.vertex_array(pg,[(buf,'3f 3f 2f','pos','normal','uv')],index_buffer=idx)
            self.res.extend([buf,vao])
            self.verts[i]=(vao,tex)
    def draw(self,az=0,el=0,size=(760,760),scale=1.06,center=(0,0,.5),pick=None,mode='clay',shade=.9,bg=(246,247,249),red=False,depth=False,wire=False,aa=1):
        w,h=np.array(size)*aa
        fb=ctx.simple_framebuffer((int(w),int(h)),components=4)
        fb.use();fb.clear(*[x/255 for x in bg],0.,depth=1.)
        ctx.enable(gl.DEPTH_TEST)
        rot=view(az,el)
        pg['projection'].write(rot.T.astype('f').tobytes())
        pg['center'].value=tuple(center)
        pg['factor'].value=(2*h/(scale*w),2/scale,-.32)
        pg['redback'].value=red
        pg['shade'].value=float(shade)
        ctx.wireframe=wire
        for i in self.g if pick is None else pick:
            vao,tex=self.verts[i]
            if mode=='tex' and tex:tex.use()
            pg['uvtex'].value=bool(tex and mode=='tex')
            c=pal(i) if mode=='id' else (i+1,0,0) if mode=='mask' else mode[i] if isinstance(mode,dict) else (197,204,209)
            pg['rgb'].value=tuple(t/255 for t in c)
            vao.render()
        ctx.wireframe=False
        im=Image.frombytes('RGB',fb.size,fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if depth:
            dep=np.frombuffer(fb.read(attachment=-1,components=1,dtype='f4'),np.float32).reshape(h,w)[::-1].copy()
            dep=(.5-dep)/.16
        fb.release()
        if aa!=1:im=im.resize(size,Image.Resampling.LANCZOS)
        return (im,dep) if depth else im
    def close(self):
        for r in self.res:r.release()
        self.res=[]
def run(s):
    g=load(s)
    r=Preview(g,texture=btex if s=='b' else ctex if s=='C' else None)
    center=(0,0,0 if s=='C' else .5)
    sz=(570,850) if s.lower()=='b' else (620,620)
    for mode in (['tex','id'] if s=='b' else ['tex'] if s=='C' else ['clay','id'] if s=='h' else ['clay']):
        ims=[r.draw(az,0,sz,center=center,mode=mode,shade=.14 if mode=='tex' else 1.,aa=2) for az in [0,90,180,-40]]
        grid(ims,2).save(C/(('low_' if s.islower() else 'high_')+s.lower()+mode+'.jpg'),quality=95)
    if s in 'hb':
        ims=[]
        for i,(v,f,u) in g.items():
            mi,ma=v.min(0),v.max(0)
            ctr=(mi+ma)*.5
            sc=(ma-mi).max()*1.24
            im=grid([r.draw(az,12,(145,145),sc,ctr,[i],mode='id' if s=='h' else 'tex',aa=2) for az in [0,80]],2)
            ims.append(title(im,i,16))
        for i in range(0,len(ims),40):grid(ims[i:i+40],5,gap=2).save(C/(s+'parts'+str(i)+'.jpg'),quality=94)
    r.close()
if __name__=='__main__':
    for s in sys.argv[1:]:run(s)