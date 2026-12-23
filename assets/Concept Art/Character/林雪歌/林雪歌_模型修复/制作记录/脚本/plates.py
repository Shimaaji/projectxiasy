from base import *
from PIL import ImageFilter,ImageOps
from functools import lru_cache
import math
S=D/'静帧'; TURN=D/'周转';P=O/'预览';A=W/'验收'
for f in (P,A):f.mkdir(exist_ok=True)
FONT='C:/Windows/Fonts/'
LUX='#204749';DARK='#223E43';MID='#527473';SOFT='#6B8484';TEAL='#287D7A';PALE='#D5E5E1';LEAF='#C1D577';RICE='#F8F9F6';MINT='#DBEDE9';ROSE='#D38C80';WHITE='#FFFFFF';BAR='#ABCAC2'
@lru_cache(None)
def font(size,weight=450,family='sans'):
    files={'sans':'NotoSansSC-VF.ttf','serif':'NotoSerifSC-VF.ttf','roman':'georgia.ttf','latin':'segoeuib.ttf' if weight>550 else 'segoeui.ttf','number':'bahnschrift.ttf'}
    f=ImageFont.truetype(FONT+files[family],int(size))
    if family in ('sans','serif'):f.set_variation_by_axes([int(weight)])
    return f
def word(im,xy,t,size=27,col=DARK,weight=460,family='sans',anchor='lm',spacing=0):
    d=ImageDraw.Draw(im);f=font(size,weight,family)
    if not spacing:d.text(xy,t,font=f,fill=col,anchor=anchor);return
    x,y=xy
    adv=[d.textlength(a,font=f) for a in t]
    total=sum(adv)+spacing*(len(adv)-1)
    if anchor[0]=='m':x-=total/2
    if anchor[0]=='r':x-=total
    for a,k in zip(t,adv):d.text((round(x),round(y)),a,font=f,fill=col,anchor='l'+anchor[1]);x+=k+spacing
def flake(im,center,r,color,th=None):
    d=ImageDraw.Draw(im);cx,cy=center
    if th is None:th=max(1,round(r*.079))
    def rod(start,vec,length):
        a=np.array(start);b=a+np.array(vec)*length
        d.line([tuple(a),tuple(b)],color,th)
        if th>3:
            w=th*.49
            for x,y in (a,b):d.ellipse((x-w,y-w,x+w,y+w),color)
    for i in range(6):
        ang=np.pi*i/3-np.pi*.5;t=lambda k:np.array([np.cos(k),np.sin(k)])
        rod((cx,cy),t(ang),r)
        for k in (-1,1):
            for offset,length in [(.36,.324),(.626,.21)]:
                rod((cx,cy)+t(ang)*r*offset,t(ang+k*.882),r*length)
def still(k,alt=False):
    return Image.open(S/(('alt_' if alt else 'main_')+k+'.png')).convert('RGBA')
def put(im,fg,box,crop=False,anchor=(.5,.5)):
    if isinstance(fg,str):fg=still(fg)
    x0,y0,x1,y1=map(round,box);w,h=x1-x0,y1-y0
    if crop:
        fg=ImageOps.fit(fg,(w,h),method=Image.Resampling.LANCZOS,centering=anchor)
    else:
        s=min(w/fg.width,h/fg.height)
        fg=fg.resize((round(fg.width*s),round(fg.height*s)),Image.Resampling.LANCZOS)
    org=(x0+round((w-fg.width)*anchor[0]),y0+round((h-fg.height)*anchor[1]))
    im.paste(fg,org,fg.getchannel('A') if 'A' in fg.getbands() else None)
    return org[0],org[1],fg.width,fg.height
def shadow(im,x,y,r,alpha=33):
    w,h=round(r*3),round(r*.80)
    X=np.linspace(-1.5,1.5,w)[None,:];Y=np.linspace(-.4,.4,h)[:,None]
    gaussian=alpha*np.exp(-X*X*2.-(Y/.091)**2)+alpha*.36*np.exp(-X*X*3.-(Y/.04)**2)
    layer=Image.new('RGB',(w,h),'#557674')
    im.paste(layer,(round(x-w*.5),round(y-h*.5)),Image.fromarray(gaussian.astype('u1')))
def figure(im,k,cx,top,height,shade=True):
    img=still(k)
    width=round(height*img.width/img.height)
    x=cx-width*.5
    if shade:shadow(im,cx,top+height*.9605,height*.17)
    return put(im,img,(x,top,x+width,top+height))
def top(im,no,title,sub='',label='林雪歌   /   基础校服',tech=False):
    d=ImageDraw.Draw(im);w,h=im.size
    flake(im,(102,86),32,TEAL,4)
    word(im,(169,82),title,53,DARK,640,'serif')
    if sub:word(im,(73,167),sub,27,MID,440)
    word(im,(w-189,81),label,26,MID,500,anchor='rm')
    d.line([(w-152,62),(w-152,108)],BAR,2)
    word(im,(w-68,84),f'{no:02}',38,TEAL,600,'number','rm')
    d.line([(71,127),(w-71,127)],PALE,2)
def footer(im,left,right='BLENDER    /    5.3.1'):
    w,h=im.size;d=ImageDraw.Draw(im)
    d.line([(72,h-94),(w-72,h-94)],PALE,2)
    word(im,(72,h-50),left,23,MID,430)
    word(im,(w-72,h-49),right,22,MID,570,'latin','rm',1)
def save(im,name,folder=P,web=False):
    file=folder/name
    if file.suffix=='.png':im.save(file,compress_level=5)
    else:im.save(file,quality=96,subsampling=0,optimize=True)
    print(file.name,im.size,flush=True)


def panel(size):
    w,h=size;Y,X=np.mgrid[0:h,0:w].astype('f');Y/=h;X/=w
    spot=np.exp(-((X-.54)**2+.56*(Y-.47)**2)*3.9)
    field=(np.array([211,233,228],'f')+np.array([30,13,8],'f')*spot[:,:,None]+np.array([4.,7.,10.],'f')*(1.-Y[:,:,None]))
    noise=np.random.default_rng(1591).normal(0,.48,(h,w)).astype('f')
    return Image.fromarray(np.clip(field+noise[:,:,None],0.,255.).astype('u1'))
def hero():
    w,h=2832,1692
    im=Image.new('RGB',(w,h),'#FBFBF8')
    d=ImageDraw.Draw(im)
    split=1214
    left=panel((split,h))
    u=ImageDraw.Draw(left)
    cx,cy=598,920
    for r,c,sw in [(575,'#EFF8F1',3),(554,'#FDFDF6',4),(745,'#EAF3E9',3)]:
        u.ellipse((cx-r,cy-r,cx+r,cy+r),outline=c,width=sw)
    flake(left,(1058,173),235,'#EDF6F0',5)
    flake(left,(66,1174),97,'#F6FAF2',4)
    flake(left,(1134,1333),67,'#F6FAF2',3)
    word(left,(89,125),'林雪歌',106,LUX,560,'serif',spacing=15)
    word(left,(98,227),'LIN XUEGE',32,TEAL,450,'roman',spacing=7)
    u.line([(443,222),(593,222)],'#7EACA3',2)
    word(left,(629,222),'基础校服',32,MID,530,'sans',spacing=7)
    # Unmodified RGBA Eevee render, placed at native image proportions.
    face=still('形象')
    fh=h-262;fw=round(fh*face.width/face.height)
    left.paste(face.resize((fw,fh),Image.Resampling.LANCZOS),((split-fw)//2,262),face.resize((fw,fh),Image.Resampling.LANCZOS).getchannel('A'))
    im.paste(left,(0,0));del left
    d.line([(split,52),(split,h-52)],'#C4DAD7',2)
    marks=['#A3D2D1','#E6CFDE','#FFDEBD','#C7D978','#F5EBCF','#7BC4BC','#505548','#9A7656']
    # The centre registration ticks stay behind the silhouettes.
    center=(w+split)//2
    for y in range(141,1510,43):
        length=20 if (y-141)%215==0 else 8
        d.line([(center-length,y),(center+length,y)],'#C7D8D2',2)
    for i in range(2):
        x=split+410+i*796
        figure(im,['正面','背面'][i],x,36,1535)
        d.line([(x-170,1593),(x-101,1593)],BAR,2);d.line([(x+101,1593),(x+170,1593)],BAR,2)
        word(im,(x,1592),['正面','背面'][i],33,MID,540,'sans','mm',8)
    save(im,'01_林雪歌_基础校服.png')
    small=im.resize((1516,906),Image.Resampling.LANCZOS)
    save(small,'林雪歌_预览.jpg',C)
def ortho():
    im=Image.new('RGB',(3312,2216),RICE);d=ImageDraw.Draw(im)
    top(im,2,'四面正交','含发饰高度约 1.654 米。四个视角共用同一比例，左右以角色自身为准。')
    for y in [290,590,889,1184,1492,1979]:
        d.line([(72,y),(3240,y)],'#E9EFEB',2)
    for i,(x,k,t,a) in enumerate([(583,'正面','正面','0°'),(1412,'侧面','左侧','90°'),(1930,'左面','右侧','270°'),(2734,'背面','背面','180°')]):
        figure(im,k,x,213,1835)
        word(im,(x-17,2050),t,34,LUX,570,'sans','rm')
        word(im,(x+18,2053),a,32,TEAL,460,'number')
    footer(im,'林雪歌    ·    雪花发夹 / 高马尾 / 校服披肩 / 百褶裙 / 乐福鞋','ORTHOGRAPHIC    /    A-POSE')
    save(im,'02_全身正侧背.png')
if __name__=='__main__':
    hero();ortho()
