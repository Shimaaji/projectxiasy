"""Technical plate from the two mesh states, with the cut positioned at the closest pair."""
from boards import *
from earstudy import use
def crosslines(d,idx,center,basis):
    t=(d[f'{idx}v'].astype(float)-center)@basis.T
    xyz=t[d[f'{idx}f']]
    buf=[]
    for v in xyz[(xyz[:,:,2].min(1)<0)&(xyz[:,:,2].max(1)>=0)]:
        edges=[]
        for p,q in zip(v,np.roll(v,-1,axis=0)):
            if (p[2]>=0)!=(q[2]>=0):edges.append((p+(q-p)*(p[2]/(p[2]-q[2])))[:2])
        if len(edges)==2:buf.append(edges)
    return np.asarray(buf)
def segment(d,center,basis,pair,after):
    w,h,fac=1250,606,88.
    aa=2;im=Image.new('RGB',(w*aa,h*aa),LIGHT)
    x0=np.array([w*.51,h*.54])
    def screen(p):return (x0+np.asarray(p)*[fac,-fac])*aa
    draw=ImageDraw.Draw(im)
    for i in range(-9,10):
        x,y=screen([i,i]);draw.line((x,0,x,h*aa),fill='#ede9e1',width=2);draw.line((0,y,w*aa,y),fill='#ede9e1',width=2)
    for i,color in [(1,'#c47761'),(17,'#275e54')]:
        data=crosslines(d,i,center,basis)
        for row in screen(data):
            draw.line(row.ravel().tolist(),fill=color,width=aa*6)
            for a,b in row:draw.ellipse((a-5,b-5,a+5,b+5),fill=color)
    if after:
        a,b=screen(((np.asarray(pair)-center)@basis.T)[:,:2])
        draw.line((*a,*b),fill='#9c3e1f',width=aa*4)
        for x,y in (a,b):
            draw.ellipse((x-14,y-14,x+14,y+14),fill='#9c3e1f',outline='#fffbf4',width=3)
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    if after:
        rect(im,(x0[0]+17,x0[1]-26,x0[0]+164,x0[1]+24),'#fcfaf5')
        lit(im,(x0[0]+28,x0[1]-1),'1.44 mm',31,640,GOLD,3)
    else:
        from shapely.geometry import MultiLineString
        L=MultiLineString(crosslines(d,1,center,basis).tolist());H=MultiLineString(crosslines(d,17,center,basis).tolist())
        print('Section points',L.intersection(H))
        for p in getattr(L.intersection(H),'geoms',[L.intersection(H)]):
            if p.is_empty or not hasattr(p,'x'):continue
            x,y=screen((p.x,p.y))/aa
            ImageDraw.Draw(im).ellipse((x-16,y-16,x+16,y+16),fill='#f1b454',outline='#a24f2d',width=4)
    rect(im,(25,20,381,76),'#faf8f3')
    for j,(color,text) in enumerate([('#275e54','后发'),('#c47761','耳廓')]):
        x=48+j*156
        line(im,x,48,45,7,color)
        lit(im,(x+58,48),text,28,560,INK)
    rect(im,(w-207,h-72,w-16,h-12),'#faf8f3')
    x=w-193;y=h-42
    line(im,x,y,int(fac),4,INK)
    for k in (x,x+int(fac)):rect(im,(k-1,y-9,k+1,y+9),INK)
    lit(im,(x+101,y+1),'1 mm',25,550,DIM,3)
    return im
def make():
    log=json.loads((C/'耳廓避让.json').read_text('utf8'))
    measure=log['after']['L']['closest']
    pair=np.array([measure['start_mm'],measure['end_mm']])
    c=pair.mean(0)
    Y=unit(pair[1]-pair[0])
    N=unit(np.cross([1.,0.,0.],Y))
    X=unit(np.cross(Y,N))
    basis=np.array([X,Y,N])
    a=page('耳廓与后发间距','21','MESH SECTION','下排切面通过左耳外缘和后发最近的两个点。两侧使用同一切面与比例，距离按静态工作尺度计算。',(2700,1900))
    pr=use(range(1,51))
    for i,(angle,el,title,only) in enumerate([(82,7,'左耳与小辫',False),(75,-8,'单看左耳与后发',True),(-89,6,'右耳与翘梢',False)]):
        x=75+858*i
        im=pr.draw(angle,el,(836,651),.172,(.106*np.sign(angle),-.022,1.405),pick=[1,17] if only else list(range(1,51)),mode='tex',shade=.33,aa=3,bg=(250,247,240))
        a.paste(im,(x,210))
        guide(a,x+3,906,'0'+str(i+1),title)
    pr.close()
    for j,(source,title) in enumerate([(D/'ear-before','调整前   ·   左耳上缘有局部交线'),(D,'调整后   ·   后发向上、向后避开耳廓')]):
        data=dict(np.load(source/'contacts1.npz'))
        img=segment(data,c,basis,pair,j)
        x=75+j*1300
        a.paste(img,(x,988))
        guide(a,x+4,1646,'0'+str(j+4),title)
    lit(a,(82,1730),'耳廓外缘与头发的相交三角面对数      左侧   17 → 0      右侧   0 → 0         /         最小间距      左侧   1.442 mm      右侧   1.442 mm',33,540,PINE)
    save(a,'21_耳廓与后发间距',VERIFY,quality=98)
if __name__=='__main__':make()
