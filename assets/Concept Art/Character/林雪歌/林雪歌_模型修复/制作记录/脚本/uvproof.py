from wires import *
import csv
from charts import partition,edgepairs
from atlas import qa,det,overlaps
U=O/'UV参考';U.mkdir(exist_ok=True)
def uvpng(tag):
    return U/(sheets[tag][1]+'_UV.png')
def idpng(tag):
    return U/(sheets[tag][1]+'_ID.png')
def maps():
    main=reopened('main');alt=reopened('alt')
    ex=[p for p in alt.parts if sheet(p)=='Extra']
    assert len(ex)==1
    for p in alt.parts:
        if sheet(p)=='Extra':continue
        a=main.get(p.name)
        assert np.array_equal(a.uv,p.uv) and np.array_equal(a.q,p.q),name(p)
    out={}
    rows=[]
    for tag,(res,label) in sheets.items():
        items=[(i,p) for i,p in enumerate(main.parts+ex) if sheet(p)==tag]
        parts=[p for i,p in items]
        us=np.vstack([p.uv for p in parts])
        u=us*res
        px=u*[1.,-1.]+[0.,float(res)]-.5
        e=np.stack([px,np.roll(px,-1,1)],2).reshape(-1,2,2)
        sort=(e[:,:,0]*res+e[:,:,1]).argsort(axis=1)
        uns=np.take_along_axis(e,sort[:,:,None],axis=1)
        edges,counts=np.unique(uns,return_counts=True,axis=0)
        assert max(counts)<=2
        line=np.zeros((res,res),np.uint8)
        tagmask=np.zeros_like(line)
        xx=(edges*32).round().astype('i')
        cv2.polylines(line,xx[counts>1],False,221,1,cv2.LINE_AA,shift=5)
        cv2.polylines(tagmask,xx[counts==1],False,249,2,cv2.LINE_AA,shift=5)
        colors=np.array([[21,53,61],[195,61,69]],'u1')
        rgba=np.empty((res,res,4),'u1')
        rgba[:,:,:3]=colors[(tagmask>=line).astype('u1')]
        rgba[:,:,3]=np.maximum(line,tagmask)
        rgba[rgba[:,:,3]==0,:]=0
        Image.fromarray(rgba).save(uvpng(tag),compress_level=6)
        del rgba
        stamps=[partition(p.q,p.uv,np.zeros(len(p.q),int),limit=1.e-10) for p in parts]
        tri=[p.uv.reshape(-1,2)[p.params['split']] for p in parts]
        ut=np.vstack(tri)
        idx,bw=rasterize(ut*[res,-res]+[-.5,res-.5],res)
        del bw
        assert np.all(det(ut)>0.) and np.all(qa(us)>0.)
        assert us.min()>0. and us.max()<1.
        ar=det(ut)*.5
        pairs,aa=overlaps(u,1.e-9)
        assert not len(pairs)
        ids=np.r_[[0],np.repeat([i+1 for i,p in items],[len(t) for t in tri])]
        g=ids[idx].astype('u1')
        del idx
        from render import pal
        colors=[0,0,0]+[ch for i in range(255) for ch in pal(i)]
        ix=Image.fromarray(g);ix.putpalette(colors)
        ix.save(idpng(tag),transparency=0,compress_level=7)
        test=np.array(Image.open(idpng(tag)).convert('RGBA'))
        for (i,p),(n,k),t in zip(items,stamps,tri):
            col=pal(i)
            pixels=int((g==i+1).sum())
            assert pixels>0 and np.array_equal(test[g==i+1][0],np.r_[col,255])
            rows.append([idpng(tag).name,'#%02X%02X%02X'%col,*col,name(p),n,len(p.q),pixels])
        assert np.array_equal(test[:,:,3]>0,g>0)
        del test
        out[tag]=dict(name=label,path=texfile(tag).name,res=res,quads=len(us),parts=len(parts),charts=sum(n for n,k in stamps),coverage_fraction=float(ar.sum()),range=[float(us.min()),float(us.max())],overlap=len(pairs),wrong_winding=int((ar<=0).sum()),boundary_lines=int((counts==1).sum()),interior_lines=int((counts==2).sum()),texels=int((g>0).sum()),smallest_triangle_uv_area_px2=float((ar*res*res).min()),below_one_average_texel_triangles=int((ar*res*res<1).sum()))
        print(tag,'q',len(us),'coverage',round(ar.sum(),4),'islands',out[tag]['charts'],'tiny',out[tag]['below_one_average_texel_triangles'],flush=True)
    with (U/'部件色值.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f);writer.writerow(['分区图','十六进制色值','R','G','B','Blender 物件','UV 岛数','四边面数','像素中心落入数量']);writer.writerows(rows)
    savejson(C/'uv_paint.json',out)
if __name__=='__main__':maps()

def uvplates():
    summary=datum('uv_paint')
    im=Image.new('RGB',(3836,2450),'#FCFDFB');d=ImageDraw.Draw(im)
    top(im,6,'主 UV 与贴图','每组左图为基础色，右图显示相同坐标下的四边面。红色是 UV 岛边界，深青色是内部边。',LABEL)
    for i,tag in enumerate(['Face','Eye','Hair','Pony','Cloth','Lower']):
        data=summary[tag];n,label=sheets[tag]
        x=72+(i%3)*1239;y=238+(i//3)*785
        word(im,(x,y+18),label.replace('_','   '),37,DARK,580,'serif')
        word(im,(x+1200,y+21),f'{n} × {n}',31,TEAL,545,'number','rm')
        img=Image.open(texfile(tag));stroke=Image.open(uvpng(tag))
        d.rectangle((x+607,y+74,x+1200,y+667),'#EDF2F1')
        put(im,img,(x,y+74,x+593,y+667))
        put(im,stroke,(x+607,y+74,x+1200,y+667))
        word(im,(x,y+716),f"{data['parts']} 件网格   /   {data['charts']} 个岛   /   {data['quads']:,} 个四边面",28,MID,495)
        word(im,(x+1200,y+716),"面积占比  "+format(data['coverage_fraction'],'.1%'),28,TEAL,525,anchor='rm')
    d.line([(72,1795),(3764,1795)],PALE,2)
    for i,(tag,tit) in enumerate([('Hair','发型与雪花'),('Pony','高马尾'),('Cloth','校服')]):
        pic=Image.open(idpng(tag)).convert('RGBA');x=72+i*471
        d.rectangle((x,1840,x+437,2277),'#EDF2F0')
        put(im,pic,(x,1840,x+437,2277))
    d.line([(1530,1835),(1530,2282)],PALE,2)
    word(im,(1624,1899),'按物件选色',43,DARK,585,'serif')
    word(im,(1625,1994),'左侧依次为头发、马尾、校服的 ID 分区图。按同色选区，可以单独选中一件物体的所有 UV 岛。',31,DARK,480)
    word(im,(1625,2076),'用「UV参考」里的透明线稿叠在同名基础色上。分区色值与 Blender 名称的对应关系见同目录 CSV。',31,DARK,480)
    word(im,(1625,2158),'六张主 UV 分图均在 0 到 1 的范围内，未检出正面积重叠或翻转。04B 单供原马尾对照版使用。',31,TEAL,515)
    word(im,(1625,2240),'面部方向阴影和辅助展开各有用途，绘制基础色时请选择第一层 UVMap。',29,MID,475)
    footer(im,'线稿与 ID 图按原图分辨率导出。分区图的边界按像素中心采样，重绘时请留出接缝外扩的颜色。','UV MAP    /    BASE COLOR + ID')
    save(im,'06_UV与贴图.png',A)
if __name__=='__main__':uvplates()