"""Compose frame-accurate, sRGB Blender plates as indexed 1080p reviews."""
from folio import *
from concurrent.futures import ThreadPoolExecutor
import subprocess,imageio_ffmpeg
LABEL=['呼吸站立','原地走','原地跑','坐下','回身招手','查看回放']
K=['idle','walk','run','sit','greet','review']
SPANS=[1,91,187,275,367,464,621]
DETAIL=[('刘海、眼神与披肩','马尾、兜帽与肩带'),('膝盖与鞋底落点','裙褶、袖口与卡套'),('抬腿与脚踝弯曲','披肩与裙摆回弹'),('裙摆与坐垫间距','屈肘与相机落位'),('手指、袖口与领结','马尾与披肩转动'),('视线与双手托举','握持与背带折返')]
FILES={'main':'05_三视角动作检查.mp4','detail':'06_关节与挂带_半速.mp4'}
W0,H0=1920,1080
@lru_cache(4)
def surface(key):
    im=Image.new('RGB',(W0,H0),white)
    a='main'==key
    snow(im,67,51,22,'#4a8783',3,math.pi/6.)
    put(im,(111,47),'林雪歌',39,INK,'serif',650,3)
    line(im,273,32,273,71,RULE,2)
    put(im,(301,51),'三视角动作检查'if a else'关节与挂带',26,SUB,'zh',480,2)
    put(im,(962,52),'LIN XUEGE    /    MOTION STUDIES',17,GILT,'latin',500,4,'mm')
    put(im,(1875,52),'1.0 ×    /    30 FPS'if a else'0.5 ×    /    30 FPS',23,SUB,'num',anchor='rm')
    line(im,1647,35,1647,69,RULE,2)
    if a:
        for x,txt in zip((39,655,1271),('正面','侧面','背面')):
            g=bg(610,875,'#d0eae6'if x!=655 else'#e1ece1','#fffef8',(.51,.35),.925)
            im.paste(g,(x,100))
            put(im,(x+25,135),txt,23,SUB,'zh',500,3)
    else:
        for i in range(2):
            x=39+i*928
            b=bg(914,849,'#d0eae6'if i==0 else'#e0ece4','#fffef8',(.49,.42),1.02)
            im.paste(b,(x,125))
    return im
@lru_cache(6)
def layout(key,i):
    a=key=='main'
    im=surface(key).copy()
    put(im,(1615,49),LABEL[i],33,DARK,'serif',670,2,'rm')
    put(im,(1433,52),'0'+str(i+1),26,GILT,'roman',500,1,'rm')
    if not a:
        for j in range(2):
            x=39+j*928
            line(im,x,102,x+914,102,RULE)
            wh=27*len(DETAIL[i][j])+45
            ImageDraw.Draw(im).rectangle((x+457-wh/2,82,x+457+wh/2,122),fill=white)
            put(im,(x+457,99),DETAIL[i][j],24,SUB,'zh',485,1,'mm')
    for j,(left,right)in enumerate(zip(SPANS,SPANS[1:])):
        x=39+round(1548*(left-1)/620)
        r=39+round(1548*(right-1)/620)-6
        y=1039
        line(im,x,1001,r,1001,RULE,5)
        if j==i:pin(im,(r+x)/2-18-len(LABEL[j])*12,y,5,GILT)
        put(im,((x+r)/2,y),LABEL[j],24 if i==j else 23,DARK if i==j else FAINT,'zh',640 if i==j else 440,2,'mm')
    line(im,1610,1004,1610,1054,RULE)
    put(im,(1879,1029),'/ 620',26,SUB,'mono',500,1,'rm')
    put(im,(1641,1029),'F',28,SUB,'mono')
    return im
@lru_cache(None)
def digit(text):
    im=Image.new('L',(117,50))
    put(im,(114,22),text,35,255,'mono',500,1,'rm')
    return im
def stage(side,key,t,meta,i,bx,by,w,h):
    az,el,c,sc,sz=meta['shots'][i]
    ax=max(w,h)/sc
    center=np.array([bx+.5*w,by+.5*h])
    rot=view(az,el)
    def pt(x,y,z=0):return center+((np.array((x,y,z))-c)@rot.T)[:2]*[ax,-ax]
    k=meta['segment'][0]
    p,q=pt(0,0)
    if key=='main':
        line(side,p-231,q,p+231,q,'#d4e3da',1)
        if i==1 and k in ('walk','run'):
            offset=t*(.0318 if k=='walk'else .074)
            for j in range(-5,6):
                mark=(j*.15+(offset%.15))
                x,y=pt(0,mark)
                if abs(x-p)>230:continue
                shade=tone('#e4efea','#89b4aa',ease(230,166,abs(x-p)))
                line(side,x,y-4,x,y+4,shade,2)
        shadow(side,p,q+3,96,12,.13)
    for x,y,z,xx,yy in meta['feet']:
        depth=max(0.,float(z))
        gain=(1.-ease(.0,.20,depth))
        if gain<.009:continue
        a,b=pt(x,y)
        sx=ax*(.057+.04*abs(rot[0,1])+.065*depth)
        shadow(side,a,b+4,sx,.012*ax,.187*gain)
        a,b=pt(xx,yy)
        if depth<.035:shadow(side,a,b+1,.66*sx,.005*ax,.30*(1.-ease(0,.035,depth)))
    if k=='sit'and key=='main':
        for x in (-.121,.121):
            for y in (.159,.401):
                q,r=pt(x,y)
                shadow(side,q,r,14,4,.30)
def shot(item):
    key,index=item
    d=D/('finished_'+key)
    meta=js(d/('%04d.json'%index))
    f=meta['f'];k,t,x,y=meta['segment'];i=K.index(k)
    assert meta['index']==index and meta['key']==key and f==1+index*(1. if key=='main'else .5)
    im=layout(key,i).copy()
    text=f'{int(f):03d}'if f%1==0 else f'{f:05.1f}'
    im.paste(DARK,(1668,1007,1785,1057),digit(text))
    for j in range(i+1):
        left=39+round(1548*(SPANS[j]-1)/620)
        right=39+round(1548*(SPANS[j+1]-1)/620)-6
        ratio=sat((f+(.0 if key=='main'else-.5)-SPANS[j]+1.)/(SPANS[j+1]-SPANS[j]))
        end=left+round(ratio*(right-left))
        line(im,left,1001,end,1001,green if j==i else '#85aca7',5)
        if j==i:pin(im,end,1001,7,GILT)
    margins=[]
    for j,defn in enumerate(meta['shots']):
        with Image.open(d/('%04d_%d.png'%(index,j)))as png:
            art=png.convert('RGBA');box=art.getbbox()
            assert list(art.size)==defn[-1]and box
        margins.append([box[0],box[1],art.width-box[2],art.height-box[3]])
        if key=='main':
            ht=875;wt=round(ht*art.width/art.height)
            orig=round(344+j*616-wt*.5);top=100
            stage(im,key,t,meta,j,orig,top,wt,ht)
        else:
            orig=39+j*928;top=125;ht=849;wt=914
            if j==0 and k in ('walk','run'):stage(im,key,t,meta,j,orig,top,wt,ht)
        a=art.resize((wt,ht),Image.Resampling.LANCZOS)
        im.paste(a,(orig,top),a.getchannel('A'))
    return im,margins
def encode(key):
    file=P/FILES[key]
    n={'main':620,'detail':1240}[key]
    for i in range(6):layout(key,i)
    for i in range(n):
        f=1+i*(1. if key=='main'else .5);digit(f'{int(f):03d}'if f%1==0 else f'{f:05.1f}')
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-framerate','30','-i','pipe:0','-c:v','libx264','-crf','15','-preset','fast','-threads','5','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-g','30','-an',str(file)]
    ff=subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=0x08000000 if os.name=='nt'else 0)
    results=[];st=time.perf_counter()
    try:
        with ThreadPoolExecutor(4)as pool:
            for start in range(0,n,20):
                for im,edges in pool.map(shot,[(key,i)for i in range(start,min(n,start+20))]):
                    ff.stdin.write(im.tobytes());results.append(edges)
                if len(results)%100==0:print(key,len(results),round(time.perf_counter()-st,2),flush=True)
    finally:
        ff.stdin.close();rc=ff.wait()
    assert len(results)==n and rc==0
    savejson(D/(key+'_margins.json'),results)
    print('encoded',file,n,np.min(results,axis=0),file.stat().st_size,flush=True)
if __name__=='__main__':
    for k in ['main','detail']:
        if k in sys.argv[1:]:
            if 'test'in sys.argv[1:]:
                for f in [1,115,194.5 if k=='detail'else 194,348,415,537]:
                    ix=int((f-1)*(1 if k=='main'else 2))
                    if (D/('finished_'+k)/('%04d.json'%ix)).exists():
                        im,edges=shot((k,ix));im.save(D/f'clip_{k}{int(f)}.jpg',quality=94,subsampling=0)
            else:encode(k)
