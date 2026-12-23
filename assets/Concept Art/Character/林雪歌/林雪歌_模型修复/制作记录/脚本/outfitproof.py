from artsuite import *
def stage():
    base=load('C')
    lo=np.min([t[0].min(0) for t in base.values()],0);hi=np.max([t[0].max(0) for t in base.values()],0)
    r=Preview(base,ctex)
    m=reopened();itm=[p for p in m.parts if sheet(p)=='Cloth']
    v=np.vstack([p.v for p in itm])/1000
    mn=v.min(0);mx=v.max(0)
    final=preview(m,subset=lambda p:sheet(p)=='Cloth')
    print('reference',lo,hi,'final',mn,mx,flush=True)
    for az,side in [(0,'正面'),(90,'侧面'),(180,'背面')]:
        ref=bodyref(4,side);_,(x,y,w,h)=ms.viewarts(4,side)
        src=ref.crop((x,y,x+w,y+h))
        w2=round(1340*1.03)
        h2=1120
        orig=r.draw(az,0,(w2,h2),(hi-lo)[2]*1.04,(lo+hi)/2,mode='tex',shade=.2,red=False,bg=(255,255,255),aa=2)
        ret=final.draw(az,0,(w2,h2),(mx-mn)[2]*1.04,(mn+mx)/2,mode='tex',shade=.2,red=False,bg=(255,255,255),aa=2)
        for i,k in enumerate([src,orig,ret]):
            if i>0:
                a=np.array(k);ys,xs=np.where(a.min(2)<250);k=k.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
            k.save(D/'原件对照'/f'outfit_{side}_{i}.png',compress_level=2)
    final.close();r.close()
def page():
    im=Image.new('RGB',(3424,2272),'#FCFDFB');d=ImageDraw.Draw(im)
    top(im,7,'披肩、外套与百褶裙','只显示校服部件，按服装总高度等比例排列。单校服高模和成套身体由 Tripo 分别生成，衣长和肩宽存在差异。',LABEL)
    for j,(x,tit) in enumerate([(386,'整套校服设定'),(1370,'单校服高模'),(2354,'精修版 · 隐藏身体和头发')]):
        word(im,(x+457,244),tit,33,LUX,580,'serif','mm')
    for j,(side,short) in enumerate([('正面',['肩线与扣饰','纸白与嫩绿分色']),('侧面',['兜帽和后领','袖口宽度']),('背面',['兜帽中缝','裙褶和下摆'])]):
        y=298+j*611
        word(im,(75,y+184),side,42,LUX,605,'serif',spacing=6)
        d.line([(76,y+236),(280,y+236)],BAR,2)
        for k,v in enumerate(short):word(im,(76,y+291+51*k),v,27,MID,465)
        for i in range(3):
            x=386+984*i
            d.rectangle((x,y,x+915,y+583),'white')
            pic=Image.open(D/'原件对照'/f'outfit_{side}_{i}.png')
            put(im,pic,(x+15,y+16,x+900,y+567))
    footer(im,'单校服高模只作版型与分区参考。精修以穿着状态为准，保留身体四边面原件的外套后摆和袖子走向。','UNIFORM    /    REFERENCE CHECK')
    save(im,'07_单校服对照.png',A)
if __name__=='__main__':
    if 'fast' not in sys.argv:stage()
    page()