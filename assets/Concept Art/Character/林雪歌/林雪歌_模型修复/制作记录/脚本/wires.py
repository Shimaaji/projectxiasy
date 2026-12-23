from artsuite import *
from render import ctx,gl
from PIL import ImageColor
import re
WIRE=D/'线框';WIRE.mkdir(exist_ok=True)
BACK=(244,248,247)
PALETTES={'Hair':'#73c8c1','Crown':'#77bbb9','Face':'#dfc8b8','Lips':'#d69e91','Iris':'#6fb6b0','Brow':'#97aeaa','Sclera':'#e1ece3','Ink':'#957a76','Lid':'#ce9288','Snow':'#ead8bd','SnowBase':'#b9bcca','Hand':'#e5c3a7','Jacket':'#81c5bf','Cape':'#bdcd88','Skirt':'#9da8a0','Legs':'#ecc7aa','Leather':'#c69973','Sole':'#9e8072','Keeper':'#dfa67e','Tongue':'#d8b896','Welt':'#f9d693','Ribbon':'#deddae','Tie':'#5ab5b5','Buckle':'#ded199'}
GUIDES=['#54b9ac','#96b3de','#d0ae70','#78a4c9','#bd8eae']
def name(p):return p.params.get('outname',p.name)
def rgb(col):
    return np.array(ImageColor.getrgb(col))/255.
def paint(p,i):
    if p.params.get('guided') and p.group.startswith('05'):return rgb(GUIDES[i-48])
    return rgb(PALETTES.get(p.mat,'#d7dfdd'))
def drawdata(p,i,offset=None):
    split=p.params['split']
    f=p.q.ravel()[split].ravel()
    pos=p.v[f]*.001
    if offset is not None:pos+=offset
    norm=p.attrs['法向'][f]
    bary=np.tile(np.eye(3),(len(split),1))
    mask=((np.roll(split,1,axis=1)-np.roll(split,-1,axis=1))%2).astype('f')
    assert (mask.sum(1)==2).all()
    palette=paint(p,i)
    return np.column_stack((pos,norm,bary,mask.repeat(3,axis=0),np.broadcast_to(palette,(len(pos),3)))).astype('f')
class Wire:
    def __init__(self,m,offset=None):
        self.m=m
        self.g={}
        self.r=[]
        self.pg=ctx.program(vertex_shader="""#version 330
        in vec3 P; in vec3 N; in vec3 B; in vec3 M; in vec3 Color;
        uniform vec3 origin; uniform mat3 project; uniform vec2 fp;
        out vec3 bar; flat out vec3 edge; out vec3 n; flat out vec3 color;
        void main(){
          vec3 p=project*(P-origin); gl_Position=vec4(p.xy*fp,-p.z*.45,1.);
          bar=B;edge=M;n=N;color=Color;
        }""",fragment_shader="""#version 330
        in vec3 bar; flat in vec3 edge; in vec3 n; flat in vec3 color;
        out vec4 fg; uniform mat3 project; uniform float width;
        void main(){
          vec3 dx=dFdx(bar);vec3 dy=dFdy(bar);
          vec3 d=bar/(sqrt(dx*dx+dy*dy)+vec3(1.e-7)) + (1.-edge)*1.e4;
          float dist=min(d.x,min(d.y,d.z));float wire=1.-smoothstep(width*.5-.61,width*.5+.61,dist);
          vec3 nn=normalize(n)*(gl_FrontFacing?1.:-1.);
          float l=dot(nn,normalize(vec3(-.45,-.63,1.)));
          float e=abs((project*nn).z);
          vec3 c=mix(color,vec3(.972,.979,.958),.58)*(.78+.135*l+.096*e);
          vec3 w=mix(color*color*.35,vec3(.018,.15,.16),.54);
          fg=vec4(mix(c,w,wire*.94),1.);
        }""")
        for i,p in enumerate(m.parts):
            buf=ctx.buffer(drawdata(p,i,offset.get(i) if offset else None).tobytes())
            vao=ctx.vertex_array(self.pg,[(buf,'3f 3f 3f 3f 3f','P','N','B','M','Color')])
            self.r.extend([vao,buf])
            self.g[i]=vao
    def draw(self,a,b,wh,scale,ctr,subset=None,lw=1.,aa=2):
        w,h=np.array(wh)*aa
        fb=ctx.simple_framebuffer((int(w),int(h)),components=4)
        fb.use();fb.clear(*[x/255 for x in BACK],1.,depth=1.)
        ctx.disable(gl.CULL_FACE);ctx.enable(gl.DEPTH_TEST)
        pg=self.pg
        pg['project'].write(view(a,b).T.astype('f').tobytes())
        pg['origin'].value=tuple(ctr)
        pg['fp'].value=(2*h/(scale*w),2/scale)
        pg['width'].value=float(lw*aa)
        for i,o in self.g.items():
            if subset is None or subset(self.m.parts[i],i):o.render()
        im=Image.frombytes('RGB',fb.size,fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        fb.release()
        return im.resize(wh,Image.Resampling.LANCZOS) if aa>1 else im
    def close(self):
        for r in self.r:r.release()
        self.pg.release()
def makewires():
    m=reopened()
    w=Wire(m)
    mats=[
      ('全身',-14.,0.,(1226,2336),1.294,(.0,-.004,.614),None,.86),
      ('全头',-16.,5.,(1320,1124),.328,(.032,-.015,1.08),None,1.21),
      ('面部',14.,4.,(1320,1124),.206,(.006,-.044,1.038),lambda p,i:i==0,1.31),
      ('马尾',44.,0.,(1320,1124),.191,(.117,.022,1.005),lambda p,i:47<=i<=52,1.34),
      ('手指',-12.,12.,(1320,1124),.153,(.276,.01,.602),None,1.34),
      ('披肩',-21.,5.,(1320,1124),.422,(.005,-.034,.806),None,1.22),
      ('鞋子',46.,14.,(1320,1124),.182,(.106,-.025,.078),lambda p,i:i in [59,71,73,75,77,79,81],1.23),
      ('刘海',-4.,-4.,(1320,1124),.167,(-.024,-.075,1.106),lambda p,i:p.group.startswith('03'),1.28),
      ('衣领',-19.,20.,(1320,1124),.315,(.0,-.036,.858),lambda p,i:p.mat in ['Jacket','Tie','Shirt','Stand','Collar','Brass','Pocket'],1.31),
      ('侧发',-49.,3.,(1320,1124),.207,(-.047,-.052,1.051),lambda p,i:p.group.startswith(('01','02','03','04')),1.22),
      ('裙子',-23.,-2.,(1320,1124),.315,(.0,-.014,.574),lambda p,i:p.mat in ['Skirt','Legs','Jacket','Pocket','Brass'],1.33),
      ('上衣',0.,10.,(1320,1124),.486,(.0,-.019,.788),lambda p,i:p.mat in ['Jacket','Tie','Shirt','Stand','Collar','Brass','Pocket'],1.19)]
    for key,*args in mats:
        if key=='鞋子':
            # Show only the matching leg. Both calves live on the same object.
            import copy
            leg=copy.deepcopy(m.parts[59])
            lp=leg.params['split']
            leg.params['split']=lp[leg.v[leg.q.ravel()[lp]][:,:,0].mean(1)>0]
            buf=ctx.buffer(drawdata(leg,59).tobytes())
            vao=ctx.vertex_array(w.pg,[(buf,'3f 3f 3f 3f 3f','P','N','B','M','Color')])
            w.r.extend([vao,buf]);other=w.g[59];w.g[59]=vao
        im=w.draw(*args)
        if key=='鞋子':w.g[59]=other
        im.save(WIRE/(key+'.png'),compress_level=2)
    w.close()
    grid([title(Image.open(WIRE/(k[0]+'.png')).resize((321,272)),k[0],16) for k in mats[1:]],4,gap=3).save(C/'wireproof.jpg',quality=98)
if __name__=='__main__':makewires()

def topology():
    im=Image.new('RGB',(3950,2386),'#FCFDFB')
    top(im,4,'主版四边面线框','从重开的 Blender 主场景读取 85 件网格。仅显示实际四边面边线，省去内部三角形的对角线和材质描边。',LABEL)
    d=ImageDraw.Draw(im)
    put(im,Image.open(WIRE/'全身.png'),(72,218,1098,2173),True)
    word(im,(585,2212),'90,779 顶点    /    89,475 四边面',31,TEAL,580,anchor='mm')
    for k,(key,desc) in enumerate([
       ('全头','发壳、前发与雪花'),
       ('面部','单独显示头型  ·  眼眶与颈部'),
       ('刘海','前发  ·  分缝与内外层'),
       ('马尾','高马尾  ·  分束卷梢'),
       ('披肩','披肩、兜帽与领结'),
       ('衣领','内层上衣  ·  立领与翻领'),
       ('裙子','裙褶与下摆'),
       ('手指','袖口、手掌与五指'),
       ('鞋子','乐福鞋  ·  鞋舌与沿条')]):
        x=1143+918*(k%3);y=218+688*(k//3)
        area=(x,y,x+897,y+579)
        d.rectangle(area,'#F4F8F7')
        put(im,Image.open(WIRE/(key+'.png')),area,crop=key in ['衣领','刘海','披肩','裙子'])
        word(im,(x+448,y+620),desc,30,DARK,525,anchor='mm')
    footer(im,'主版均为四边面。按原有外形保留部分密集布线，局部补面与极点可以在编辑模式中继续调整。','EDITABLE MESH    /    QUADS')
    save(im,'04_四边面线框.png',A)
if __name__=='__main__':topology()