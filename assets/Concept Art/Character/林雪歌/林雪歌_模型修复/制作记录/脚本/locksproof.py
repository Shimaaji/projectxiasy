from wires import *
import copy
REDS=['#e56547','#387fc9','#2d9273','#9761aa']
def project(pts,a,b,wh,scale,ctr):
    pp=(pts/1.35-ctr)@view(a,b).T
    return pp[:,:,:2]*(np.array([1,-1])*wh[1]/scale)+np.array(wh)/2
def guides(im,screen,labels=True):
    w,h=im.size
    lay=Image.new('RGBA',(2*w,2*h))
    d=ImageDraw.Draw(lay)
    def dot(x,y,rad,c):
        d.ellipse((x-rad,y-rad,x+rad,y+rad),c)
    for j,s in enumerate(screen):
        xy=[(round(2*x),round(2*y)) for x,y in s]
        d.line(xy,'#FEFFFA',13,joint='curve')
        d.line(xy,REDS[j],7,joint='curve')
        for i,(x,y) in enumerate(xy):
            if i%3==0 or i in [0,len(s)-1]:
                dot(x,y,12,'#FFFFFF');dot(x,y,9,REDS[j])
    im.paste(lay.resize((w,h),Image.Resampling.LANCZOS),(0,0),lay.getchannel('A').resize((w,h),Image.Resampling.LANCZOS))
def plate():
    img=Image.new('RGB',(3484,2160),'#FCFDFB')
    top(img,5,'马尾分束与引导线','保留原马尾上段，沿原来的卷曲方向分出五束发梢。每一束都有内沿、外沿、前脊、后脊四条线控制截面。',LABEL)
    d=ImageDraw.Draw(img)
    m=reopened();w=Wire(m);npz=np.load(D/'package_main.npz')
    for i in range(5):
        j=48+i;p=m.parts[j];left=72+i*672
        a,b=[(12,2),(24,2),(32,0),(31,0),(-19,0)][i]
        v=p.v*.001;center=(v.max(0)+v.min(0))*.5
        # Matching orthographic scales. Centre the projected bounds.
        start=(v-center)@view(a,b).T
        center+=view(a,b).T@((start.max(0)+start.min(0))*.5)
        args=(a,b,(651,647),.156,center)
        im=w.draw(*args,lambda p,idx:idx==j,1.16,aa=3)
        img.paste(im,(left,227))
        x=left+323
        d.line([(x-235,912),(x-188,912)],GUIDES[i],11)
        word(img,(x+8,911),name(p).split('| ')[1],33,LUX,590,'serif','mm')
        dims=p.params['shape']
        word(img,(x,966),f'{len(p.q):,} 个四边面   /   每条线 {dims[0]} 个点',26,MID,495,anchor='mm')
    d.line([(72,1019),(3409,1019)],PALE,2)
    demo=np.load(D/'guideprobe.npz')
    info=datum('guideprobe')
    args=(17.,3.,(707,855),.145,(.130,.0,1.016))
    based=copy.deepcopy(m);p=based.parts[48];p.v=demo['V'].astype(float)/.00135
    p.params['split']=demo['split'];p.attrs['法向']=norm(p.v,p.q.ravel()[p.params['split']])
    changed=Wire(based)
    for j,(opt,capt,tit) in enumerate([(w,'rest','原始位置'),(changed,'changed','引导点平滑移位')]):
        pic=opt.draw(*args,lambda p,idx:idx==48,1.02,aa=3)
        guides(pic,project(demo[capt],*args))
        img.paste(pic,(72+j*730,1084))
        word(img,(426+j*730,1987),tit,29,LUX,525,anchor='mm')
    w.close();changed.close()
    d.line([(1573,1085),(1573,2010)],PALE,2)
    x=1664
    word(img,(x,1123),'在 Blender 里调整前卷',47,LUX,610,'serif')
    for i,l in enumerate(['内沿','外沿','前脊','后脊']):
        xx=x+i*273;yy=1221
        d.line([(xx,yy),(xx+64,yy)],REDS[i],6)
        d.ellipse((xx+25,yy-7,xx+39,yy+7),REDS[i])
        word(img,(xx+88,yy),l,30,MID,515)
    for i,line in enumerate(['在大纲视图展开「90 · 发束引导线」，显示「引导 | 前卷 · 向外」。','选中曲线，按 Tab 进入编辑模式。按 O 启用衰减编辑，按 G 移动选点。','保留控制点数量和顺序。修改器「影响」调到 0 可以查看原网格。']):
        yy=1338+83*i
        word(img,(x,yy),f'{i+1:02}',34,TEAL,535,'number')
        word(img,(x+78,yy),line,32,DARK,485)
    d.line([(x,1580),(3388,1580)],BAR,2)
    word(img,(x,1664),'实际测试    /    仅在后台副本中变形',30,TEAL,540)
    for i,(stat,desc) in enumerate([('13 mm','发梢最大移动量'),(str(info['moved_vertices']),'这一束移动的顶点'),(str(info['unchanged_other_meshes']),'位置不变的其他网格'),('0 mm','复位后最大偏差')]):
        xx=x+i*436
        word(img,(xx,1777),stat,66,LUX,560,'number')
        word(img,(xx,1859),desc,29,MID,475)
    word(img,(x,1985),'测试中四边面连接和主 UV 不变，未增加跨物件接触组合。主文件仍在原位。',29,MID,480)
    footer(img,'上排按各自的方向单独展示发束。下排用彩线投影显示四条实际引导线，控制点隔点标注。扎口另有一组引导线。','GUIDE CURVES    /    EDIT TEST')
    save(img,'05_马尾引导线与编辑测试.png',A)
if __name__=='__main__':plate()