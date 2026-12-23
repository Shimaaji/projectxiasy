from comparisons import *
def datum(name):
    return json.loads((C/(name+'.json')).read_text('utf8'))
def object_ref(m,mode):
    import copy
    sub=copy.deepcopy(m)
    if mode=='head':
        sub.parts=[p for p in sub.parts if p.params.get('headpart')]
        for p in sub.parts:
            if p.mat=='Face':
                keep=p.ids!=899
                split=p.params['split'].copy().reshape(-1,2,3)
                assert np.all(split//4==np.arange(len(p.q))[:,None,None])
                p.q=p.q[keep]
                p.uv=p.uv[keep]
                p.params['split']=((split[keep]%4)+4*np.arange(len(p.q))[:,None,None]).reshape(-1,3)
            p.v=(p.v-[.8,-15,939])/286.*1000
    return preview(sub)
def artcheck(m,category):
    mode='full' if category==1 else 'head'
    r=ms.Mask(*ms.verts(m,mode))
    tex=object_ref(m,mode)
    results={}
    for az,side in [(0,'正面'),(90,'侧面'),(180,'背面')]:
        b,box=ms.viewarts(category,side);x,y,w,h=box
        W,H=b.shape[1],b.shape[0]
        p=max(60,round(.118*h))
        height=1.225 if category==1 else 1.
        mid=datum('arts_final_'+mode)[side]['alignment']
        ctr=np.array((0.,0.,height*.5+(y+h*.5-H*.5)*height/h))
        scale=(H+2*p)*height/h
        up=3 if h<820 else 1
        reg=(W*.5-mid)*height/h
        ref=cv2.resize(np.pad(b.astype('u1'),p),((W+2*p)*up,(H+2*p)*up),interpolation=cv2.INTER_NEAREST)>0
        sz=(ref.shape[1],ref.shape[0])
        cur=r.draw(az,0,sz,scale,ctr,reg)
        val=ms.stats(ref,cur)
        off=int(.12*h*up)
        a=ms.outer(ref)
        c=ms.outer(cur)
        scores=cv2.matchTemplate(np.pad(a.astype('f'),((0,0),(off,off))),c.astype('f'),cv2.TM_CCORR)[0]
        optimum=int(np.argmax(scores))-off
        check=ms.iou(a,np.roll(c,optimum,axis=1))
        val.update(art_box=box,axis_original=mid,canvas_orig=[W,H],pixel_margin=p,upscale=up,clipped=bool(cur[0].any() or cur[-1].any() or cur[:,0].any() or cur[:,-1].any()),best_x_move_px=optimum/up,best_x_iou=float(check))
        print(mode,side,round(val['iou_outer'],4),val['clipped'],val['best_x_move_px'],round(val['best_x_iou'],4))
        assert not val['clipped']
        results[side]=val
        im=ms.compare(ref,cur)
        edit=tex.draw(az,0,sz,scale,ctr+view(az,0)[0]*reg,mode='tex',shade=.22,red=False,bg=(255,255,255),aa=2)
        ref_pic=ImageOps.expand(bodyref(category,side),p,'white')
        y0,x0=np.where(ref|cur)
        left,right=int(x0.min()),int(x0.max()+1)
        top,bottom=int(y0.min()),int(y0.max()+1)
        extra=round(.027*(bottom-top))
        for j,out in enumerate([ref_pic,edit,im]):
            rect=tuple(round(v/(up if j==0 else 1)) for v in (left-extra,top-extra,right+extra,bottom+extra))
            pic=out.crop(rect)
            pic.save(D/'原件对照'/f'{mode}_{side}_{j}.png',compress_level=2)
    tex.close();r.close()
    savejson(C/('artcheck_'+mode+'.json'),results)
def key(im,right,y,term='参照'):
    d=ImageDraw.Draw(im)
    for j,(col,name) in enumerate([('#445460','共有区域'),('#D56F39','仅'+term),('#0BB5AA','仅精修版')]):
        x=right-(3-j)*195
        d.rounded_rectangle((x,y-13,x+27,y+14),4,col)
        word(im,(x+41,y),name,25,MID,510)
def artplate():
    w,h=3988,1952
    im=Image.new('RGB',(w,h),'#FCFDFB');d=ImageDraw.Draw(im)
    top(im,2,'三视图核对','每组三列依次为设定图、主版基础色和叠影。全身与头部分开对齐，各自在正侧背三个角度按相同高度检查。',LABEL)
    key(im,w-41,169,'设定图')
    for j,side in enumerate(['正面','侧面','背面']):
        x=72+j*1295
        word(im,(x+626,240),side,37,LUX,595,'serif','mm',6)
        if j>0:d.line([(x-23,233),(x-23,1817)],PALE,2)
        for row,mode in enumerate(['full','head']):
            score=datum('artcheck_'+mode)[side]['iou_outer']
            y0,y1=(282,1031) if row==0 else (1157,1565)
            for i in range(3):
                left=x+420*i
                d.rectangle((left,y0,left+409,y1),fill=['white','white','#F5F7F8'][i])
                pic=Image.open(D/'原件对照'/f'{mode}_{side}_{i}.png')
                put(im,pic,(left+2,y0+3,left+408,y1-3))
                typ=['设定图','精修版','轮廓交并比  '+format(score,'.1%')][i]
                word(im,(left+204,y1+39),typ,29,TEAL if i==2 else MID,530,anchor='mm')
        a,b=[('保留额前分缝、侧高马尾和原有头身比例。','发卡、手指和鞋口做了局部修整。'),('全身侧视设定的两脚错开，头发也偏后。','模型保持原站姿，没有为对齐画稿强行移位。'),('后发收束到耳后，保留兜帽的双拼分界。','发结和披肩边沿随原模型的弧线过渡。')][j]
        d.line([(x+14,1683),(x+1235,1683)],BAR,2)
        word(im,(x+628,1732),a,32,DARK,535,anchor='mm')
        word(im,(x+628,1788),b,28,MID,465,anchor='mm')
    footer(im,'外轮廓取自画稿中的主体和模型正交投影。差异也包含画稿的视角、姿态和画法，数值仅用于核对轮廓。','ART GUIDE    /    ORTHOGRAPHIC')
    save(im,'02_三视图与精修版.png',A)
if __name__=='__main__':
    if 'quick' not in sys.argv:
        m=reopened()
        for n in [1,2]:artcheck(m,n)
    artplate()