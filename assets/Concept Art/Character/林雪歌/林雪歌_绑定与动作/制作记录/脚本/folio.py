"""Print and video layout for the approved rig; artwork and motion come from Blender renders."""
from base import *
from PIL import ImageFilter,ImageChops
from functools import lru_cache
from fractions import Fraction
INK='#193f43';SUB='#456a6e';FAINT='#779694';GILT='#a17a44';DARK='#134648';green='#287675';frost='#e6f4f2';white='#fbfbf7';RULE='#bed4cd'
FF=Path('C:/Windows/Fonts')
@lru_cache(None)
def fnt(sty,size,weight=500):
    path={'serif':'NotoSerifSC-VF.ttf','zh':'NotoSansSC-VF.ttf','latin':'georgia.ttf','roman':'georgiai.ttf','bold':'georgiab.ttf','num':'bahnschrift.ttf','mono':'consola.ttf'}[sty]
    f=ImageFont.truetype(str(FF/path),int(size))
    if sty in ('serif','zh'):f.set_variation_by_axes([int(weight)])
    return f
def put(im,pt,txt,size,col=INK,sty='zh',weight=500,spacing=0,anchor='lm'):
    d=ImageDraw.Draw(im);f=fnt(sty,size,weight)
    x,y=pt
    if not spacing:
        d.text((round(x),round(y)),txt,fill=col,font=f,anchor=anchor)
    else:
        w=sum(f.getlength(s)for s in txt)+spacing*(len(txt)-1)
        x-={'l':0,'m':.5,'r':1}[anchor[0]]*w
        for s in txt:
            d.text((round(x),round(y)),s,fill=col,font=f,anchor='l'+anchor[1])
            x+=f.getlength(s)+spacing
def rgb(c):return tuple(bytes.fromhex(c.lstrip('#'))) if isinstance(c,str)else c
def tone(a,b,f):return tuple(mix(rgb(a),rgb(b),f).round().astype(int))
def bg(w,h,a='#d5efec',b='#f9fbf1',m=(.53,.405),st=.985):
    yy,xx=np.ogrid[0:h,0:w]
    r=np.sqrt(((xx.astype('f')/w-m[0])*.82)**2+((yy.astype('f')/h-m[1])*.89)**2)
    mask=Image.fromarray((sat(1.-r*st)*255).astype('uint8'))
    return Image.composite(Image.new('RGB',(w,h),b),Image.new('RGB',(w,h),a),mask)
def line(im,x0,y0,x1,y1,col=RULE,t=2):
    ImageDraw.Draw(im).line((round(x0),round(y0),round(x1),round(y1)),fill=col,width=t)
def pin(im,x,y,r=8,col=GILT):
    ImageDraw.Draw(im).polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],fill=col)
def rule(im,x,y,w,col=RULE):
    line(im,x,y,x+w,y,col,2);pin(im,x,y,5,col);pin(im,x+w,y,5,col)
def snow(im,x,y,r,col='#fafffd',t=2,rot=0):
    for a in range(6):
        theta=math.pi*a/3.+rot
        u=math.sin(theta);v=math.cos(theta)
        line(im,x,y,x+u*r,y+v*r,col,t)
        for n,k in [(.68,.24),(.46,.17)]:
            for s in [-1,1]:
                line(im,x+u*n*r,y+v*n*r,x+(u*(n+k*.81)+s*v*k)*r,y+(v*(n+k*.81)-s*u*k)*r,col,t)
    ImageDraw.Draw(im).ellipse((x-r*.07,y-r*.07,x+r*.07,y+r*.07),fill=col)
def halo(im,x,y,r,col='#fdfff8',ticks=72):
    d=ImageDraw.Draw(im)
    for q in [r,r+14]:d.ellipse((x-q,y-q,x+q,y+q),width=2,outline=col)
    for j in range(ticks):
        u=math.cos(j*math.tau/ticks);v=math.sin(j*math.tau/ticks)
        a=r+26;b=r+(57 if not j%6 else 39)
        line(im,x+u*a,y+v*a,x+u*b,y+v*b,col,3 if j%6==0 else 2)
def plate(k):return Image.open(D/'plates'/(k+'.png')).convert('RGBA')
def paste(im,art,cx,bottom,h=None,w=None,trim=True):
    if isinstance(art,str):art=plate(art)
    if trim:art=art.crop(art.getbbox())
    ratio=min((w or 1e7)/art.width,(h or 1e7)/art.height)if w or h else 1.
    target=art.resize((round(art.width*ratio),round(art.height*ratio)),Image.Resampling.LANCZOS)
    x=round(cx-target.width/2);y=round(bottom-target.height)
    im.paste(target,(x,y),target.getchannel('A')if target.mode=='RGBA'else None)
    return (x,y,target.width,target.height)
def place(im,art,box,dx=.5,dy=.5,tint=None):
    if isinstance(art,str):art=plate(art)
    x,y,w,h=box
    a=ImageOps.fit(art,(w,h),method=Image.Resampling.LANCZOS,centering=(dx,dy))
    if tint:ImageDraw.Draw(im).rectangle((x,y,x+w-1,y+h-1),fill=tint)
    im.paste(a,(x,y),a.getchannel('A')if a.mode=='RGBA'else None)
def shadow(im,x,y,sx,sy,density=.16,c='#3e4038'):
    left=round(x-sx*3);top=round(y-sy*3);w=round(6*sx);h=round(6*sy)
    yy,xx=np.ogrid[0:h,0:w];a=np.exp(-.5*(((xx-w/2)/sx)**2+((yy-h/2)/sy)**2))
    patch=Image.new('RGB',(w,h),c)
    mask=Image.fromarray((a*(255.*density)).clip(0,255).astype(np.uint8))
    im.paste(patch,(left,top),mask)
def caption(im,cx,y,k,w=265):
    put(im,(cx,y-3),k,34,SUB,'zh',530,6,'mm')
    line(im,cx-w,y,cx-93,y,RULE,2);line(im,cx+w,y,cx+93,y,RULE,2)
def top(im,title,slug,n,sub='',left=98):
    w,h=im.size
    snow(im,left+36,99,39,'#5f9b97',4,math.pi/6.)
    put(im,(left+106,92),title,62,INK,'serif',635,6)
    put(im,(w-left,65),slug,27,SUB,'latin',500,4,'rm')
    put(im,(w-left,121),'LIN XUEGE    /    '+str(n).zfill(2),25,GILT,'num',500,3,'rm')
    line(im,left,179,w-left,179,RULE,2)
    if sub:put(im,(left+780,103),sub,28,SUB,'zh',460,1)
def finish(im,name):
    im.save(P/name,compress_level=5)
    print(name,im.size,flush=True)
def cover():
    w,h=3200,1920;left=1392
    im=Image.new('RGB',(w,h),white)
    g=bg(left,h,'#c1e7e4','#fffdf2',(.51,.43),1.11)
    halo(g,708,973,595,'#f8fff8',84)
    snow(g,1320,151,195,'#edf9f4',3,math.pi/6)
    snow(g,78,1241,147,'#f5fdf8',3)
    snow(g,1241,986,67,'#fdfff8',3)
    snow(g,255,558,50,'#fffef6',3)
    put(g,(92,109),'林雪歌',110,INK,'serif',700,15)
    put(g,(101,228),'LIN XUEGE',33,green,'latin',500,7)
    rule(g,416,230,134,'#7ca6a1')
    put(g,(592,226),'基础校服   /   绑定与动作',33,SUB,'zh',520,3)
    paste(g,'portrait1',692,h,h=1574,w=1384)
    im.paste(g,(0,0))
    line(im,left,0,left,h,'#c4dbd4')
    centre=2296
    for i in range(33):
        z=119+49*i;wx=21 if i%8==0 else 12 if i%4==0 else 6
        line(im,centre-wx,z,centre+wx,z,'#cbdfd8',2)
    for x,art,title in [(1853,'standing1','正面'),(2737,'reverse1','背面')]:
        shadow(im,x,1714,162,23,.14)
        for a in [-1,1]:shadow(im,x+102*a,1710,49,8,.22)
        paste(im,art,x,1711,h=1606)
        caption(im,x,1815,title,196)
    finish(im,'01_林雪歌_相机与证件.png')
if __name__=='__main__':cover()
