from propslib import *
FOL='14 · 画夹与速写纸';EL='15 · 松紧带与铜扣'
def band(m,idx,z):
    a=perim(362.6,38.57,12.,8,12,4)
    # Rounded elastic, following both covers across the two edges.
    n=16;t=ring_points(n)
    ta=unit(np.roll(a,-1,axis=0)-np.roll(a,1,axis=0))
    ang=xy(ta[:,1],-ta[:,0],0.)
    c=xy(a[:,0],a[:,1],z+1.7*cos(.006*a[:,0])+.003*a[:,0])
    P=c[:,None]+ang[:,None]*spow(cos(t),.42)[None,:,None]*5.2+spow(sin(t),.41)[None,:,None]*[0,0,18.9]
    p=gridpart('15 | 弹力带 '+str(idx),EL,'Elastic','p1/2 · 弹力束带',P,True,True,line=.33,density=1.27,vs=lengths(np.vstack([c,c[0]])))
    p.val('ElasticV',np.tile(spow(sin(t),.41),len(c)))
    m.add(p)
    for side,name in [(-1,'正'),(1,'反')]:
        x=286 if side<0 else 279
        ctr=[x,side*43.77,z+1.]
        m.add(link('15 | 黄铜鸡眼扣 '+name+str(idx),EL,'Grommet','p9/10/11 · 金属圈',ctr,13.4,13.4,3.4,n=32,k=8,line=.23,density=1.62))
        m.add(ellipsoid('15 | 鸡眼底 '+name+str(idx),EL,'DarkSnap','p9/10/11 · 黑底',[x,43.97*side,z+1.],[11.8,1.65,11.8],m=16,n=8,line=.06))
def folio():
    m=Model()
    def add(n,mat,ctr,w,h,t,r,b,rot=0,src='p3',i=0,d=1.,line=.38):
        p=slab('14 | '+n,FOL,mat,src,ctr,[w/2,h/2,t/2],r,b,n=4 if mat!='Paper' else 2,nu=7,nv=11,axes=XZ@matrix(1,rot),line=line,density=d,index=i,upright=True)
        x,y,z=p.v.T
        if mat=='Paper':
            d0=(.33*sin(.019*x+.011*z+i)+.28*sin(.017*z-.023*x+2*i))
            outside=ease(797.,965.,z)+ease(186.,24.,z)
            y+=d0+.31*sin(i+.65)*outside+.38*outside*sin(.016*z+i)
            x+=1.8*sin(.009*z+i/2.)+.73*cos(.018*z+3.6*i)
            z+=1.25*sin(.008*x-i)
        m.add(p);return p
    # Front hardcover, coloured core, individual uneven folios, and rear board.
    add('蓝绿封绘','Artwork',[9.,-27.6,493.],628.,916.,10.,13.,1.65,0,'p5/6 · 封面原绘深度投影',d=2.25,line=.78)
    add('象牙衬边','Lining',[7.,-20.05,492.],657.,943.,4.4,6.,.85,0,'p3 · 卡纸内衬',d=.72)
    spec=[[-3,-15,489,670,948,1.14],[12,-10,501,672,940,-1.17],[-2,-5,500,680,952,.3],[-2,0,489,683,923,1.93],[1,5,482,680,914,-1.88],[-7,10,508,663,932,-1.96],[9,15,508,658,957,.95]]
    for j,(x,y,z,w,h,r) in enumerate(spec):add('素描纸 %02d'%(j+1),'Paper',[x,y,z],w,h,3.1,2.4,.63,r,'p0/3/4/7/8 · 分层',j+1,d=.398,line=.24)
    add('后衬','Lining',[0.,19.6,505.],661.,967.,3.6,4.8,.68,-1.03,'p12 · 衬板',d=.56)
    add('墨绿背板','BackBoard',[-5.,27.3,507.],648.,958.,11.4,8.,1.6,-.86,'p0/13 · 背板',d=.94,line=.78)
    for i,z in enumerate([171.,817.]):band(m,i+1,z)
    for p in m.parts:p.params['sheet']='Folio'
    return m
def temp(p):
    return dict(Artwork=(32,71,76),Lining=(223,192,158),Paper=(236,219,198),BackBoard=(58,92,74),Elastic=(52,48,41),Grommet=(201,148,95),DarkSnap=(28,27,24))[p.mat]
if __name__=='__main__':
    m=folio();qcmodel(m,'folio')
    pic(m,'folio',angles=[(0,0),(84,19),(180,0),(-40,19)],sz=(400,500),ctr=(0,0,.5),sc=1.09,mode=temp,red=True)

