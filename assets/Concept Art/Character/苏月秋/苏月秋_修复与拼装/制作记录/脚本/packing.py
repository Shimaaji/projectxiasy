from atlas import *
def pack(charts,res,tag):
    pad=11 if res>3000 else 6
    wh=np.array([u.max((0,1)) for p,f,u in charts])
    mx=(res-pad*2.25)/wh.max()
    hi=min(mx,res/np.sqrt(np.prod(wh,1).sum()))
    lo=0.;best=None
    do_rotate=tag not in ['Face','Eye','Hair']
    for step in range(13):
        s=(lo+hi)*.5 if step else hi
        size=np.ceil(wh*s).astype(int)
        size=np.maximum(size,9)+2*pad
        packer=rp.newPacker(pack_algo=rp.MaxRectsBssf,sort_algo=rp.SORT_LSIDE,rotation=do_rotate)
        packer.add_bin(res,res,count=1)
        for idx,(x,y) in enumerate(size):packer.add_rect(int(x),int(y),rid=idx)
        packer.pack()
        done=packer.rect_list()
        if len(done)==len(size):
            best=done;lo=s;ori=size
            if step==0:break
        else:hi=s
    assert best is not None
    used=0
    for _,X,Y,w,h,i in best:
        p,f,u=charts[i]
        u=u*lo
        if ori[i,0]!=w:
            u=u[...,[1,0]]*[1.,-1.];u-=u.min((0,1))
        whs=u.max((0,1))
        scale=np.maximum(1.,9./np.maximum(whs,1.e-12))
        u*=scale
        uv=(u+np.array([X+w*.5,Y+h*.5])-u.max((0,1))*.5)/res
        p.uv[f]=uv.astype('f')
        p.params['chart'][f]=i
        used+=qa(uv).sum()/4
    print(tag,len(charts),'density',round(lo,3),'coverage',round(used,3),'min px',round(min(qa(p.uv[f]).min()*res*res for p,f,u in charts),5))
    return dict(scale=lo,pad=pad,n=len(charts),coverage=used)

