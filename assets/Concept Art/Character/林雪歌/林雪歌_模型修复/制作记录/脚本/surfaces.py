from artsuite import *
import gc
def renderall():
    m=reopened()
    for mode,src in [('head',['j','H']),('body',['k','B'])]:
        size,scale,center=ms.sizer(mode)
        for s in src+['完成']:
            if s=='完成':
                v,f=ms.verts(m,mode)
                r=Preview({0:(v,f)})
            else:
                g=load(s)
                for v,idx,_ in g.values():
                    if mode=='head':v[:,0]+=.08549 if s=='j' else .075
                r=Preview({i:(v,f) for i,(v,f,u) in g.items()})
                del g
            for a in [0,330,90]:
                im=r.draw(a,0,size,scale,center,mode={i:(207,219,217) for i in r.g},shade=.87,red=False,bg=(245,247,248),aa=2)
                im.save(D/'原件对照'/f'clay_{mode}_{s}_{a}.png',compress_level=2)
            r.close();del r;gc.collect()
            print(mode,s,flush=True)
def display(im,pic,rect,scale):
    x,y,w,h=rect
    nw=round(scale*pic.width/pic.height*h)
    nh=round(h*scale)
    pic=pic.resize((nw,nh),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    d.rectangle((x,y,x+w,y+h),'#F5F7F8')
    if nw>w:pic=pic.crop(((nw-w)//2,0,(nw-w)//2+w,nh))
    if nh>h:pic=pic.crop((0,(nh-h)//2,pic.width,(nh-h)//2+h))
    im.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2))
def surfaces():
    im=Image.new('RGB',(3524,2380),'#FCFDFB');d=ImageDraw.Draw(im)
    top(im,3,'与四边面原件、高模比对','从保存后重开的主版取出头部和身体，分别对齐参考模型。灰模使用相同的光照，右侧依次叠放正面、斜侧和侧面。',LABEL)
    key(im,3480,168,'参照')
    for x,title1 in zip([532,1058,1620,2146,2672,3198],['参照模型','精修版','正面  0°','斜侧  −30°','侧面  90°','37 个角度均值']):
        word(im,(x,240),title1,29,LUX,535,anchor='mm')
    for k,(mode,s) in enumerate([('head','j'),('head','H'),('body','k'),('body','B')]):
        y=286+(478*k)+(46 if k>1 else 0)
        ishead=(mode=='head')
        js=datum(f'final_{mode}_cmp')[s]
        header='头部' if ishead else '身体'
        word(im,(72,y+114),header,43,DARK,620,'serif',spacing=7)
        d.line([(72,y+166),(223,y+166)],BAR,2)
        word(im,(72,y+216),'四边面原件' if s.islower() else '高模',28,TEAL,550)
        for j,source in enumerate((s,'完成')):
            file=D/'原件对照'/f'clay_{mode}_{source}_330.png'
            display(im,Image.open(file),(279+j*526,y,506,408),1.185 if ishead else 1.102)
            if j==0 and s.isupper():
                tri=sum(i['nt'] for i in datum(f'inputs_high_{s.lower()}'))
                word(im,(532,y+439),f'{tri:,}  三角面',26,MID,455,anchor='mm')
            else:
                word(im,(532+j*526,y+439),'斜侧  −30°',25,MID,440,anchor='mm')
        for j,a in enumerate([0,330,90]):
            pic=Image.open(C/'轮廓'/f'final_{s}_{a}.png')
            display(im,pic,(1367+j*526,y,506,408),1.185 if ishead else 1.102)
            val=next(i for i in js['views'] if i['az']==a and i['el']==0)
            word(im,(1620+j*526,y+440),format(val['iou_outer'],'.2%'),31,DARK,475,'number','mm')
        avg=js['silhouette_mean']
        word(im,(3198,y+176),format(avg,'.2%'),69,TEAL,560,'number','mm')
        word(im,(3198,y+260),'外轮廓交并比',29,MID,510,anchor='mm')
        d.line([(3052,y+312),(3344,y+312)],PALE,9)
        d.line([(3052,y+312),(3052+round(292*avg),y+312)],TEAL,9)
    d.line([(72,1260),(3452,1260)],PALE,2)
    footer(im,'每层水平旋转 12 个角度，仰俯分别为 0°、23°、−18°，另加顶视一张。叠影保留缝隙，数值按填孔后的外轮廓面积计算。','SILHOUETTE    /    37 VIEWS')
    save(im,'03_高模与原件轮廓.png',A)
if __name__=='__main__':
    if 'fast' not in sys.argv:renderall()
    surfaces()