from plates import *
from painttest import HOME,DEST,OUT,off,digest,texfile,altDir,sheets
import shutil
def split_sheet():
    im=Image.new('RGB',(3264,2388),RICE);d=ImageDraw.Draw(im)
    top(im,1,'分层贴图 · 开关对照','每组左图为默认效果，右图关闭标出的图层。使用同一模型、机位和光向，检查脸图时临时隐藏头发。','林雪歌   /   PSD 源文件')
    labels=['脸颈    /    刘海暖影','眼睛    /    主高光和下缘星点','前发    /    樱粉反光与碎光','马尾    /    薰衣草色挑染','披肩    /    撞色横带与缝线','手部    /    指甲与甲面光点']
    for i,label in enumerate(labels):
        x=76+(i%2)*1582;y=210+(i//2)*691
        word(im,(x,y+35),str(i+1).zfill(2),37,TEAL,570,'number')
        word(im,(x+67,y+30),label,35,LUX,600)
        for k,mode in enumerate(('on','off')):
            xi=x+770*k
            word(im,(xi+751,y+32),('开启','关闭')[k],28,[TEAL,MID][k],520,anchor='rm')
            shot=Image.open(HOME/'近景'/(str(i+1).zfill(2)+'_'+mode+'.png')).convert('RGB')
            put(im,shot,(xi,y+77,xi+760,y+663))
    footer(im,'浅黄色标记常用细节，红色标记 UV 和部件 ID 参考。04B 用于连续马尾版。','PAINT    /    LAYER VISIBILITY')
    save(im,'00_图层开关对照.png',DEST)
def install():
    DEST.mkdir(exist_ok=True)
    for tag in sheets:
        path=OUT/(sheets[tag][1]+'_BaseColor.psd')
        dst=DEST/path.name
        if dst.exists():assert digest(dst)==digest(path)
        else:shutil.copyfile(path,dst)
    alt=DEST/'备用PNG';alt.mkdir(exist_ok=True)
    files={'Face':'01_脸与颈_去刘海暖影.png','Eye':'02_眼睛与眉睫_去高光点.png','Hair':'03_发型与雪花_去樱粉反光.png','Pony':'04_高马尾_去紫色挑染.png','Extra':'04B_原马尾对照_去紫色挑染.png','Cloth':'05_校服_去披肩撞色带.png','Lower':'06_手腿与鞋袜_去指甲细节.png'}
    for key,name in files.items():
        p=texfile(key,altDir)
        if (alt/name).exists():assert digest(alt/name)==digest(p)
        else:shutil.copyfile(p,alt/name)
    shutil.copyfile(O/'UV参考'/'部件色值.csv',DEST/'部件色值.csv')
if __name__=='__main__':
    install()
    split_sheet()
