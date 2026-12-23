from base import *
from PIL import ImageDraw,ImageFont,ImageOps,ImageChops,ImageFilter
from functools import lru_cache
import shutil
S=D/'stills'
VERIFY=P/'对照与检查'
BG='#F7F5F0';LIGHT='#FCFBF8';INK='#233e39';GOLD='#ac5b3c';PINE='#35574D';SAND='#e0c4a2';DIM='#665F54';LINE='#D8D2C6'
PAL=['#d7ad9b','#853c2a','#d2b493','#70724e','#324837','#246475','#e88c4e']
@lru_cache(100)
def face(size,weight=500,style=0):
    path='C:/Windows/Fonts/'
    if style==2:return ImageFont.truetype(path+'georgiai.ttf',size)
    if style==3:return ImageFont.truetype(path+'bahnSchrift.ttf',size)
    f=ImageFont.truetype(path+('NotoSerifSC-VF.ttf' if style==1 else 'NotoSansSC-VF.ttf'),size)
    f.set_variation_by_axes([weight])
    return f
def pic(key):
    return Image.open(S/(key+'.png')).convert('RGBA') if isinstance(key,str) else key
def put(im,src,x,y,w,h,how='inside',align=(.5,.5),scale=1.,matte=None):
    x,y,w,h=map(round,(x,y,w,h))
    a=pic(src).convert('RGBA')
    if how=='edges':a=a.crop(a.getbbox())
    r=(max if how=='cover' else min)(w/a.width,h/a.height)*scale
    shape=(max(1,round(a.width*r)),max(1,round(a.height*r)))
    a=a.resize(shape,Image.Resampling.LANCZOS)
    area=Image.new('RGBA',(w,h),matte or (255,255,255,0))
    area.alpha_composite(a,(round((w-a.width)*align[0]),round((h-a.height)*align[1])))
    im.paste(area,(x,y),area)
def lit(im,xy,s,px=32,weight=500,color=INK,style=0,align='lm'):
    ImageDraw.Draw(im).text(xy,s,fill=color,font=face(px,weight,style),anchor=align)
def rect(im,xy,color):
    ImageDraw.Draw(im).rectangle(xy,fill=color)
def line(im,x,y,w,h=2,c=LINE):
    ImageDraw.Draw(im).line((x,y,x+w,y),fill=c,width=h)
def spot(im,x,y,r,c):
    ImageDraw.Draw(im).ellipse((x-r,y-r,x+r,y+r),fill=c)
def guide(im,x,y,v,t,c=GOLD):
    lit(im,(x,y-1),v,28,600,c,3)
    lit(im,(x+59,y),t,31,550)
def page(title,no,section,caption='',size=(2700,1840),base=BG):
    w,h=size
    a=Image.new('RGB',(w,h),base)
    rect(a,(74,66,84,133),GOLD)
    lit(a,(116,95),title,62,720,INK,1)
    k=ImageDraw.Draw(a).textlength(title,font=face(62,720,1))
    lit(a,(151+k,110),section,28,520,GOLD,3)
    lit(a,(w-76,99),'苏月秋    /    校服与画具      ·      '+str(no),30,560,DIM,0,'rm')
    line(a,75,175,w-150)
    line(a,75,h-113,w-150)
    lit(a,(76,h-63),caption,28,460,DIM)
    for i,c in enumerate(PAL):spot(a,w-75-(len(PAL)-1-i)*35,h-63,10,c)
    return a
def save(a,n,file=P,quality=96,fmt='jpg'):
    file.mkdir(exist_ok=True)
    a.save(file/(n+'.'+fmt),quality=quality,subsampling=0,compress_level=4)
    c=a.copy();c.thumbnail((1140,780));c.save(D/(n[:2]+'check.jpg'),quality=94)
    print(n,flush=True)
def front():
    a=Image.new('RGB',(2800,1900),'#f8f5ef')
    rect(a,(0,0,1050,1900),'#ECE4D7')
    rect(a,(63,75,116,81),GOLD)
    lit(a,(140,77),'CHARACTER     /     SCHOOL UNIFORM',28,500,PINE,3)
    lit(a,(61,237),'苏 月 秋',148,700,INK,1)
    lit(a,(69,414),'Su Yueqiu',66,450,GOLD,2)
    lit(a,(70,542),'基础校服与随身画具',44,510,INK,1)
    for i,c in enumerate(PAL):spot(a,92+55*i,654,19,c)
    spot(a,508,1247,459,'#F6F0E8')
    put(a,'portrait',0,686,1050,1214,'cover',(.5,.22),1.06)
    put(a,'hero',987,32,1127,1834)
    line(a,2051,120,663)
    lit(a,(2059,184),'随身物件',43,630,INK,1)
    lit(a,(2714,187),'FIELD  KIT',26,500,GOLD,3,'rm')
    put(a,'bag3',2054,267,664,659,'edges')
    guide(a,2120,981,'01','墨绿书包与两只兔子')
    put(a,'folio3',2050,1088,336,468,'edges')
    put(a,'paint3',2394,1139,345,365,'edges')
    guide(a,2115,1636,'02','画夹')
    guide(a,2440,1636,'03','水彩盒')
    line(a,2051,1732,663)
    lit(a,(2054,1798),'A-POSE     /     QUAD MESH',28,500,GOLD,3)
    lit(a,(2715,1797),'模型修复',30,540,INK,0,'rm')
    save(a,'01_苏月秋_校服与画具')
    r=P/'透明底';r.mkdir(exist_ok=True)
    for n,k in [('front','正面'),('back','背面'),('side','侧面'),('portrait','近景'),('wear','试背正面'),('wearAngle','试背后侧'),('bag3','书包与兔子'),('folio3','画夹'),('paint3','水彩盒')]:
        shutil.copy2(S/(n+'.png'),r/(k+'.png'))
def orthos():
    a=page('全身正侧背','02','ORTHOGRAPHIC','正交相机，三面等比例。脚底位于同一平面，含发顶工作高度约 1.60 米。',(2730,1900))
    # Common height and baseline.
    scale=1500
    for u in [246,497,888,1103,1512,1649]:
        line(a,78,u,2575,1,'#e4ddd1')
    for i,(n,c,name) in enumerate([('front',559,'正面'),('side',1365,'角色左侧'),('back',2171,'背面')]):
        put(a,n,c-456,198,912,scale)
        lit(a,(c,1722),name,31,550,INK,0,'mm')
    save(a,'02_正侧背等比图')
def grid6(title,no,eng,caption,items,name,size=(2700,1940),where=P):
    a=page(title,no,eng,caption,size)
    width=(size[0]-194)//3;height=(size[1]-519)//2
    for j,element in enumerate(items):
        src,label,*params=element
        x=75+(j%3)*(width+22);y=211+(j//3)*(height+96)
        rect(a,(x,y,x+width,y+height),LIGHT)
        put(a,src,x,y,width,height,*(params or ['cover']))
        guide(a,x+3,y+height+39,str(j+1).zfill(2),label)
    save(a,name,where)
def heads():
    grid6('表情与发型','03','PORTRAIT','前额、两束长鬓发、后发与小辫分件保留。左右兔夹、眼白、虹膜、眉睫与笑容可单独编辑。',
      [('head0','正面','cover',(.5,.38)),('head1','眼尾与颊发','cover',(.5,.37)),('head2','左侧小辫','cover',(.5,.31)),('head3','右侧翘梢','cover',(.5,.33)),('head4','后发层次','cover',(.5,.33)),('head7','前额分缝','cover',(.5,.35))],
      '03_头发与五官',(2520,2050))
    grid6('校服与细节','04','UNIFORM','保留直出开衫的衣褶、口袋和颜料痕。领下衬衣、V 领、门襟、袖口和袜口分层处理。',[
      ('bow','蝴蝶结与罗纹 V 领'),('backknit','绒毛领与后肩补面'),('pocket','颜料与开衫口袋','cover',(.5,.46)),
      ('cuff','手指和袖口','cover',(.54,.61)),('hem','衬衣双摆与百褶裙'),('shoe','短袜与乐福鞋','cover',(.5,.57))],'04_校服和细节',(2730,1910))
    grid6('面部光向','09','LIGHT RESPONSE','同一正交镜头，仅移动光向空物体。颊面和鼻影按方向阈值着色，发丝高光按发束流向变化。',[
      ('light'+str(i),k,'cover',(.5,.45)) for i,k in enumerate(['左后','左侧','左前','正面','右侧','右后'])],'09_面部光向',size=(2500,1960),where=VERIFY)
def pack():
    a=page('书包试背','05','FITTING','下部织带从腋下绕回包底，试背版与单独展示版采用不同肩带，共用包身、拉链和兔子挂件。',(2700,1930))
    for j,(n,label) in enumerate([('packfront','正面 · 双侧调节扣'),('packside','侧面 · 肩带与毛领'),('backfit','后侧 · 书包高度')]):
        x=71+864*j
        rect(a,(x,215,x+835,1149),LIGHT)
        put(a,n,x,215,835,934,'cover',(.5,.53))
        guide(a,x+3,1190,str(j+1).zfill(2),label)
    for j,(n,label,align) in enumerate([('shoulder','贴肩织带',(.4,.55)),('rabbit','趴趴兔',(.5,.58)),('chain','白兔与链节',(.49,.65))]):
        x=71+j*864
        put(a,n,x,1260,835,463,'cover',align,1.,LIGHT)
        guide(a,x+3,1765,str(j+4).zfill(2),label)
    save(a,'05_书包试背')
    grid6('书包与兔子','06','BACKPACK','保留兔子与原肩带网格。主仓按剖面和书包高模重建，前袋、侧插袋、拉片、木尺和链节分别成件。',[
        ('bag0','正面','inside'),('bag1','侧面','inside'),('bag2','背部与原肩带','inside'),
        ('bag3','前袋与拉片','inside'),('bag4','侧插袋与滚边','inside'),('bag5','背带固定点','inside')],'06_书包与兔子')
def tools():
    a=page('画夹与速写纸','07','SKETCHBOOK','保留封面的蓝绿色笔触，按三视图重新控制厚度。封面、封底、衬板、七张纸、两圈松紧带和扣眼可单选。',(2610,1660))
    for j,(x,w,key,txt) in enumerate([(75,761,'folio0','蓝绿封绘'),(854,218,'folio1','侧面'),(1091,761,'folio2','背板')]):
        rect(a,(x,218,x+w,1419),LIGHT)
        put(a,key,x+7,252,w-14,1128,'edges')
        lit(a,(x+w/2,1479),txt,31,550,INK,0,'mm')
    rect(a,(1877,218,2535,878),LIGHT)
    put(a,'folio3',1877,244,658,606,'edges')
    put(a,'edge',1877,899,658,520,'cover',(.79,.47),1.01,LIGHT)
    lit(a,(2203,1479),'铜扣与纸页',31,550,INK,0,'mm')
    save(a,'07_画夹与速写纸')
    a=page('二十色水彩盒','08','WATERCOLOUR','盖子以黄铜合页为轴，盒盖、调色区和上合页同步转动。下排标注的是开盖角度，0° 为合盖。',(2740,1760))
    rect(a,(75,212,1617,1007),LIGHT)
    put(a,'paint3',94,226,1500,767,'edges')
    put(a,'hinge',1640,212,1023,795,'cover',(.48,.48),1.,LIGHT)
    for j,(name,txt) in enumerate([('open0','0°  合盖'),('open1','56°'),('open2','123.96°  默认'),('open3','180°  摊平')]):
        x=75+654*j
        rect(a,(x,1032,x+627,1546),LIGHT)
        put(a,name,x+11,1055,605,465,'inside')
        lit(a,(x+312,1593),txt,31,520,INK,0,'mm')
    save(a,'08_水彩盒与开合')
if __name__=='__main__':
    for k in sys.argv[1:]:globals()[k]()
