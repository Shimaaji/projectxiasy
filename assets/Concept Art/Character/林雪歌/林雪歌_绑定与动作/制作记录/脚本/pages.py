"""Camera, ID and movement proof sheets."""
from folio import *
def equipment():
    im=Image.new('RGB',(3200,2020),white)
    top(im,'随身道具','CAMERA   &   ID',2,'按原件与设定图修整   ·   10 个部件   /   14,620 个四边面   /   两张 2K 彩色贴图')
    left=1036
    # A close look at the three layers in the assembled pose.
    piece=bg(932,1490,'#c5e5e0','#fafbf0')
    halo(piece,455,718,423,'#fcfffa',60)
    a=plate('formal')
    place(piece,a,(0,0,932,1490),.46,.65)
    im.paste(piece,(96,282))
    put(im,(97,217),'佩戴位置',36,INK,'zh',610,3)
    put(im,(98,1847),'背带斜跨左肩，机身停在右腰。',37,INK,'serif',580)
    put(im,(99,1914),'证件从领结下方垂下，位于皮带外侧。',31,SUB,'zh',460)
    cols=[(1102,536,'Tripo  原件'),(1668,773,'修整后'),(2471,627,'背面与连接件')]
    boxes=[(278,644),(1110,618)]
    for x,w,t in cols:
        put(im,(x,219),t,34,INK,'zh',610,2)
    for j,(top0,h) in enumerate(boxes):
        tr=Image.open(C/('camori.jpg'if j==0 else'idori.jpg')).crop((0,0,595,543))
        x,w,_=cols[0]
        place(im,tr,(x,top0,w,h),.50,.61)
        x,w,_=cols[1]
        if not j:
            place(im,'frontq',(x,top0,w,h),.84,.5,'#e4f1ef')
            x,w,_=cols[2]
            panel=Image.new("RGB",(w,h),'#edf1ed')
            paste(panel,'screen',w//2+18,539,h=539,trim=False)
            put(panel,(w*.5,h-65),'机背   /   取景窗与屏幕',30,SUB,'zh',470,1,'mm')
            im.paste(panel,(x,top0))
        else:
            q=bg(w,h,'#bbd9d9','#f1f3ea',(.5,.5))
            for c,n in [(w*.268,'card'),(w*.737,'back')]:
                paste(q,n,c,h+1,h=h+3,w=w*.48,trim=False)
            im.paste(q,(x,top0))
            x,w,_=cols[2]
            place(im,'holes',(x,top0,w,305),.52,.94,'#e5edeb')
            place(im,'brass',(x,top0+318,w,300),.47,.286,'#e5edeb')
    put(im,(1103,989),'相机',40,INK,'serif',650,4)
    put(im,(1321,993),'重做镜筒、取景窗、拨轮和背屏。机身与吊环保持刚性，皮背带可分段弯曲。',31,SUB,'zh',450)
    line(im,1103,1058,3096,1058)
    put(im,(1103,1817),'证件',40,INK,'serif',650,4)
    put(im,(1321,1821),'按设定保留象牙白空白卡面。五个小孔、左下缺口与顶部穿带槽均有实际开口。',31,SUB,'zh',450)
    put(im,(1321,1907),'卡套正面可替换证件内容。背面保留皮质底色与缝线。',31,SUB,'zh',450)
    finish(im,'02_道具修整对照.png')
def motion():
    w,h=3456,2070
    im=Image.new('RGB',(w,h),white)
    top(im,'动作检查','MOTION   STUDIES',4,'30 帧 / 秒    ·    620 帧连播    ·    站立、走跑、坐下、招手和查看回放')
    names=['呼吸站立','原地走','原地跑','坐下','回身招手','查看回放']
    spans=['001 – 090','091 – 186','187 – 274','275 – 366','367 – 463','464 – 620']
    take=[4,119,204,356,413,537]
    # Neutrals share the same orthographic height and sole datum.
    x0=94;ww=532;g=15
    for j in range(6):
        x=x0+(ww+g)*j
        bb=bg(ww,1114,'#d5ece9'if j%2==0 else'#e5eee5','#fffef7',(.57,.32),.92)
        art=plate('action'+str(j))
        ratio=.579;H=art.height*ratio
        p=art.getbbox()
        shadow(bb,ww*.5,1057,84,15,.14);shadow(bb,ww*.5,1058,61,8,.13)
        r=round(art.width*ratio);hh=round(H)
        a=art.resize((r,hh),Image.Resampling.LANCZOS)
        bb.paste(a,(round(ww/2-(p[0]+p[2])*.5*ratio),round(1054-p[3]*ratio)),a.getchannel('A'))
        put(bb,(24,39),f'{j+1:02d}',34,GILT,'roman')
        put(bb,(ww-27,39),'F '+str(take[j]).zfill(3),25,SUB,'mono',anchor='rm')
        im.paste(bb,(x,237))
        put(im,(x+8,1404),names[j],39,INK,'serif',630,3)
        put(im,(x+ww-10,1409),spans[j],30,SUB,'num',anchor='rm')
    line(im,94,1479,w-94,1479)
    for j,(box,txt) in enumerate([('heel','跑步腾空与脚踝弯曲'),('knee','裙褶与坐垫间距'),('tail','发梢与兜帽间距'),('hands','双手握持与背带折返')]):
        aw=805;x=94+j*821
        place(im,box,(x,1532,aw,369),.51,(.997,.984,.62,.56)[j],'#e4eeec')
        pin(im,x+13,1975,8,GILT)
        put(im,(x+46,1972),txt,34,SUB,'zh',510,2)
    finish(im,'04_六段动作与局部.png')
if __name__=='__main__':
    equipment();motion()
