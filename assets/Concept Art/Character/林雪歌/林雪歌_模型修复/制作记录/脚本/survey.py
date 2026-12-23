from render import *
from scipy.spatial import cKDTree
from collections import Counter
def measure(s):
    g=load(s); r=Preview(g)
    for i in g:
        v=g[i][0]
        if s=='h':v[:,0]+=.072
    if s=='h':
        r.close(); r=Preview(g)
        for a in [0,90,180,-90,-45,45,'top','neck']:
            ang,elev=(0,90) if a=='top' else (0,-60) if a=='neck' else (a,0)
            mode='id'
            size=(1100,1100);ctr=(0,0,.5)
            im,dep=r.draw(ang,elev,size,1.1,ctr,mode=mode,shade=.9,depth=True)
            ids=np.asarray(r.draw(ang,elev,size,1.1,ctr,mode='mask',shade=0,bg=(0,0,0)))[:,:,0].astype(int)-1
            np.savez(D/('depth_h'+str(a)+'.npz'),depth=dep,id=ids)
            d=ImageDraw.Draw(im)
            for x in range(50,1100,50):
                d.line((x,0,x,1100),fill=(96,108,140),width=1)
                d.line((0,x,1100,x),fill=(96,108,140),width=1)
                d.text((x,4),str(x-550),'black',cvfont(14))
                d.text((2,x),str(1050-x),'black',cvfont(14))
            for i in g:
                yy,xx=np.nonzero(ids==i)
                if len(yy)<180:continue
                sk=np.argmin((yy-np.median(yy))**2+(xx-np.median(xx))**2)
                d.text((int(xx[sk]),int(yy[sk])),str(i),'white',font=cvfont(17,True),stroke_width=2,stroke_fill='black',anchor='mm')
            im.save(C/('hgrid'+str(a)+'.png'))
        for pick,name in [([0,15,31,65,60,61,13,30,52,53,58,59],'face'),([4,8,18,19,21,24,25,40,45,48,51,36,39,2,32,33,47,63],'tail'),([1,3,5,9,10,11,12,14,16,17,20,22,26,27,29,37,43,44,56,57,67,69,74],'cap')]:
            grid([r.draw(x,y,(560,560),1.16,(0,0,.5),pick,mode='id',red=True,aa=2) for x,y in [(0,0),(90,0),(180,0),(0,90)]]).save(C/(name+'.jpg'),quality=95)
    if s=='b':
        for pick,name,ctr,sc in [([2,3],'cloak',(0,0,.84),.46),([6,7,10,12,4,45,18,8,25,28,34,48],'shirt',(0,0,.8),.6),([22,24,14,15,5,9,27,16,39,37,36,33,32,46],'leg',(0,0,.34),.74),([0,6],'hand',(.28,0,.59),.13)]:
            grid([r.draw(x,y,(560,560),sc,ctr,pick,mode='clay',red=True,aa=2) for x,y in [(0,0),(90,0),(180,0),(0,-70)]]).save(C/(name+'.jpg'),quality=95)
    r.close()
def topinfo():
    from scipy.spatial import cKDTree
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    rows={}
    for s in 'hb':
        g=load(s)
        points,ff=cat(g)
        uni,ix,inv=np.unique(points,axis=0,return_index=True,return_inverse=True)
        F=inv[ff]
        E=np.sort(np.column_stack((F.ravel(),np.roll(F,1,axis=1).ravel())))
        cnt=np.unique(E,axis=0,return_counts=True)[1]
        print(s,len(uni),'exact coincident',len(points)-len(uni),'same triangles',len(F)-len(np.unique(np.sort(F),axis=0)),'edges',Counter(cnt))
        for i,(v,f,u) in g.items():
            e=np.sort(np.column_stack((f.ravel(),np.roll(f,1,axis=1).ravel())),axis=1)
            ee,c=np.unique(e,axis=0,return_counts=True)
            nc,ind=connected_components(csr_matrix((np.ones(len(ee)),ee.T),shape=(len(v),len(v))),directed=False)
            rows[s+str(i)]=dict(nv=len(v),nt=len(f),boundary=int(np.count_nonzero(c==1)),nonmanifold=int(np.count_nonzero(c>2)),coincident=int(len(v)-len(np.unique(v,axis=0))),cc=nc,counts=np.bincount(ind).tolist())
            if nc>1:print(s,i,'cc',np.sort(np.bincount(ind))[::-1][:8])
    savejson(C/'02_source_topology.json',rows)
if __name__=='__main__':
    topinfo()
    measure('h');measure('b')