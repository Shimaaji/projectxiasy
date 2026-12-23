from sidebyside import *
import native as n
import measure as ms
PLAIN='#F2F5F5'
LABEL='林雪歌   /   修复记录'
def isolates():
    v,f,u,sizes,faces,_=n.Q('k')
    charts=n.islands('k',False).repeat(sizes-2)
    comp=n.comp('k')[f[:,0]]
    inc=((comp==0)&~np.isin(charts,[2,25,27,35,50,52]))|np.isin(comp,[10,13,14,15,16])
    base=Preview({0:(v/1000.,f[inc],u[inc])},lambda i:tex('k'))
    final=preview(reopened(),subset=lambda p:p.mat in ['Jacket','Tie','Brass','Shirt','Stand','Collar','Pocket'])
    samples=[]
    directory=D/'原件对照'
    for name,a,b,wh,scale,ctr in [
      ('上衣',0,0,(1280,988),.448,(0.,-.008,.782)),
      ('背片',182,0,(1280,988),.448,(0.,-.008,.782)),
      ('翻领',-27,16,(1280,988),.217,(-.022,-.051,.887)),
      ('后肩',147,12,(1280,988),.241,(.062,.025,.864)),
      ('衣摆',-26,-18,(1280,988),.254,(-.03,-.040,.682)),
      ('袖背',166,8,(1280,988),.260,(.186,.006,.784))]:
        for j,r in enumerate([base,final]):
            im=r.draw(a,b,wh,scale,ctr,mode='tex',shade=.2,red=False,bg=(242,245,245),aa=2)
            im.save(directory/(str(j)+'_'+name+'.png'),compress_level=2)
            im.thumbnail((350,243));samples.append(title(im,name,15))
    base.close();final.close()
    grid(samples,4,gap=3).save(C/'isolates.jpg',quality=96)
def pairlabels(im,cx,cy,j,title=''):
    d=ImageDraw.Draw(im)
    col=TEAL if j else MID
    word(im,(cx,cy),title or ['Tripo 四边面原件','四边面精修'][j],32,col,590,anchor='mm')
def before():
    im=Image.new('RGB',(3336,2232),'#FCFDFB')
    d=ImageDraw.Draw(im)
    top(im,7,'修复前后','两组模型按同一正交机位拍摄，使用各自的基础色贴图和相同的弱光照，关闭描边与方向阴影。')
    for i,x in enumerate([72,1114,2261]):
        width=[1023,1023,1003][i]
        if i<2:
            pairlabels(im,x+width//2,239,i)
            put(im,getpair('全身',i),(x,287,x+width,2070),True)
        else:
            for j in [0,1]:
                pairlabels(im,x+247+j*507,239,j,('原件','精修')[j])
            for k,(name,caption) in enumerate([('头像','前发、发夹和面部'),('眼睛','眉睫、虹膜与鼻尖'),('马尾','扎发与卷梢'),('袖子','袖口和手指')]):
                y=287+449*k
                for j in [0,1]:
                    left=x+507*j
                    put(im,getpair(name,j),(left,y,left+496,y+389),True,(.5,.43 if k==0 else .5))
                word(im,(x+width*.5,y+414),caption,27,MID,475,anchor='mm')
    d.line([(2193,226),(2193,2068)],PALE,2)
    footer(im,'原件取自后补的头部和身体四边面压缩包。两件原模型只做装配和比例对齐，保留原有纹理。','BASE COLOR    /    BEFORE + AFTER')
    save(im,'07_修复前后.png')
def pairedsheet(name,num,title,sub,rows,foot,lat):
    im=Image.new('RGB',(3264,1826),'#FCFDFB');d=ImageDraw.Draw(im)
    top(im,num,title,sub,LABEL)
    for k,(key,note) in enumerate(rows):
        left=72+(k%2)*1586
        y=228+(k//2)*744
        for j in range(2):
            x=left+j*776
            put(im,getpair(key,j),(x,y+48,x+762,y+640),True,(.5,.5))
            word(im,(x,y+12),['原件','精修'][j],28,[MID,TEAL][j],530)
            d.line([(x+88,y+12),(x+762,y+12)],PALE if j==0 else BAR,2)
        word(im,(left,y+679),note,31,DARK,510)
    footer(im,foot,lat)
    save(im,name,A)
if __name__=='__main__':
    isolates()
    before()

    pairedsheet('01_披肩下的上衣.png',1,'披肩下的上衣','隐藏头发、披肩和饰带，直接核对被遮住的翻领、后肩和衣摆。每组左边为原件，右边为精修版。',[
       ('上衣','湖青外套  ·  清理肩线和翻领上残留的黄绿色块'),
       ('翻领','领带与领口  ·  分开领带、奶白衬衣和翻领，补齐内领座'),
       ('后肩','后领与肩背  ·  去掉后颈、肩缝附近的黑点和帽沿投色'),
       ('衣摆','衣摆内侧  ·  打开原来的封片，整理内翻结构和包边')],
       '原件颈部与外套相连。精修版已把颈部接入头部，此处随头部隐藏。','LAYER CHECK    /    JACKET')