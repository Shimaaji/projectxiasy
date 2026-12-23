from bunnies import *
from propslib import *
from align import field,sample
# Raw k1 cross sections: height / lateral centre / radius / front / back.
SECTIONS=np.array([
 [0.,49.,269.,-232.,49.],[2.,49.,292.,-254.,60.],[8.,49.,316.,-271.,74.],[20.,49.,333.,-282.,82.],[38.,49.,342.,-286.,87.],
 [66.,49.,346.,-285.,92.],[134.,49.,346.,-283.,101.],[210.,49.,346.,-281.,105.],[281.,49.,346.,-277.,105.],
 [332.,50.,345.,-271.,104.],[380.,50.,344.,-265.,103.],[410.,50.,343.,-260.,102.],[450.,49.,342.,-251.,100.],
 [495.,49.,340.,-240.,97.],[550.,49.,335.,-227.,93.],[610.,48.,323.,-211.,88.],[644.,45.,314.,-202.,84.],
 [675.,42.,302.,-194.,81.],[705.,41.,284.,-185.,77.],[730.,40.,260.,-176.,72.],[750.,39.,238.,-168.,68.],
 [765.,39.,215.,-155.,64.],[777.,38.,188.,-127.,61.],[787.,37.,157.,-91.,59.],[794.,37.,126.,-58.,55.],
 [800.,37.,90.,-24.,49.],[804.,37.,51.,3.,43.],[805.4,37.,23.,16.,36.]
])
sec=PchipInterpolator(SECTIONS[:,0],SECTIONS[:,1:])
def mainpack(m):
    # Compare both meshes in depth, allowing different longitudinal origins.
    Z=np.unique(np.r_[SECTIONS[:,0],np.arange(88,556,35)])
    Z=Z[(Z<88)|(Z>556)|(~np.isin(Z,[134.,210.,281.,332.,380.,410.,450.,495.,550.]))]
    cx,w,f,b=sec(Z).T
    # Pointwise section depth comes from the high scan where the pocket, rabbit and straps do not mask it.
    high_front=-sample(field('K',0),np.full_like(Z,34.),Z)
    high_back=sample(field('K',180),np.full_like(Z,-34.),Z)
    adj=np.clip(high_back-high_front-(b-f),-14.,14.)*.23*ease(388,463,Z)*ease(770,715,Z)
    f-=adj*.5;b+=adj*.5
    rows=[]
    for z,x,r,front,back in zip(Z,cx,w,f,b):
        R=(back-front)*.5;Y=(front+back)*.5
        pts=perim(r,R,min(R*.75,r*.46,79.),6,14,6)
        X,U=pts.T
        # Mild padding to retain the soft silhouette between the piped borders.
        V=U/R;u=X/r
        v=U*(1-.102*u**2)
        v+=.06*R*sin(u*pi*1.1)*ease(.1,.95,abs(V))*.34
        rows.append(xy(x+X,Y+v,z))
    p=closed_grid('10 | 主仓 · 弧顶与背垫',BAG,'BagMain','k1 · 直出剖面、K 高模深度',np.stack(rows),grid=(3,20),line=.88)
    # Cuts at the middle of the side piping isolate front and back panels.
    j=len(rows[0]);ids=p.ids==0
    p.ids[ids]=np.repeat(np.arange(len(rows)-1)*0,j)+np.tile((np.arange(j)+9)%j>=j//2,len(rows)-1)
    p.uv[ids]=0
    m.add(p)
    record=np.round(np.c_[Z,sec(Z)[:,3]-sec(Z)[:,2],high_back-high_front,b-f],3).tolist()
    for index,row in enumerate(record):
        if row[2]<0:
            assert abs(adj[index])<1.e-7
            row[2]=None
    savejson(C/'书包_包体校准.json',dict(columns=['原件高度','直出截面厚度','高模可见厚度','修补中心厚度'],units='单件总高1000',sections=record,注='null 表示高模图像底边没有有效的前后深度。最下行保留直出值。高模修正仅用于高度 388 至 770 范围内，避开下方前袋与上方兔子的遮蔽。'))
    return p
def frontpocket(m):
    p=slab('10 | 前袋 · 独立布层',BAG,'BagPocket','k1 · 55/71/74/91/93 分袋',[73.,-296.,213.],[261.,178.,53.],42,16,n=6,nu=14,nv=10,axes=XZ,line=.9)
    X,Y,Z=p.v.T;Y+=.00036*(X-52.)**2+ease(237,405,Z)*14.
    p.v[:,0]-=5.*ease(180,390,Z)
    m.add(p)
    # Raised lip of the pocket. One unbroken strip follows the curvature.
    E=perim(253.,170.,35.,8,14,12)
    x=73.+E[:,0];z=213.+E[:,1]
    y=-346.+.00036*(x-52.)**2+14*ease(237,405,z)
    x-=5.*ease(180,390,z)
    q=rail('10 | 前袋滚边',BAG,'Piping','k1 · 包边',xy(x,y,z),4.6,5.9,n=8,closed=True,line=.16)
    m.add(q)
    # Make a shallow recessed dark zipper bed, following the original slant.
    x=np.linspace(-169.,311.,34)
    z=308.+.008*(x-67.)
    y=-349.6+.00036*(x-49.)**2+ease(237,405,z)*14.
    path=xy(x,y,z)
    m.add(rail('10 | 前袋拉链',BAG,'ZipBed','k24 · 前袋拉链',path,3.3,9.,n=10,line=.17))
    m.add(rail('10 | 前袋链牙',BAG,'TeethZip','k24 · 细齿',path+[0,-2.6,0],1.9,3.1,n=8,line=.11))
    pt=path[-2]
    pull(m,1,pt+[0,-8.,2.],80.)
def pull(m,i,ctr,length):
    x,y,z=ctr
    m.add(slab('10 | 拉头底座 '+str(i),BAG,'Nickel','k15/23 · 拉头',ctr,[13.,8.,7.6],4.1,2.4,n=2,nu=2,nv=2,axes=XZ,line=.32,density=1.55))
    p=slab('10 | 银色拉片 '+str(i),BAG,'Pull','k27/28 · 水滴拉片',[x,y-11.,z-length*.51],[11.,length*.424,5.2],9.,2.,n=4,nu=2,nv=4,axes=XZ,line=.43,density=1.8)
    X,Y,Z=p.v.T;X[:]=x+(X-x)*(1.-.24*ease(z-length,z,Z));Y-=(19. if i==2 else 2.8)*ease(z,z-length,Z)
    m.add(p)
    m.add(link('10 | 拉片环 '+str(i),BAG,'Nickel','k15/23 · 拉环',[x,y-6.,z-6],6.6,10.5,2.15,axes=YZ,line=.25))

def sidepockets(m):
    for sig in [-1,1]:
        x=-282. if sig<0 else 365.
        top=467. if sig<0 else 396.
        rows=[]
        for z,wx,wy in [(35,37,111),(39,46,126),(51,55,137),(75,59,142),(180,61,143),(308,60,143),(top-40,59,142),(top-13,60,144),(top-4,59,144),(top,55,141),(top+1,51,137),(top-3,48,134),(top-18,47,133),(top-63,46,132),(185,45,130),(92,42,124),(70,37,118)]:
            d=perim(wx,wy,min(36,wx*.77),4,4,10)
            rows.append(xy(x+d[:,0],-78.+d[:,1],z-.031*d[:,1]))
        p=closed_grid('10 | 侧插袋'+side(sig),BAG,'BagSide','k12/28 · 独立翻边内袋',np.stack(rows),grid=(2,8),line=.51)
        p.params['lip']=top;m.add(p)
        path=perim(60.,144.,36.,5,4,8)
        q=rail('10 | 插袋包边'+side(sig),BAG,'Piping','k · 侧袋缝边',xy(x+path[:,0],-78+path[:,1],top-34.-.031*path[:,1]),2.5,2.2,normal=(0,0,1),n=6,closed=True,line=.12)
        m.add(q)
    angle=-21.6
    p=slab('10 | 侧袋 · 木尺',BAG,'Ruler','k46 · 侧袋插尺',[-316.,-107.,453.],[20.,58.,164.],3.8,2.6,n=4,nu=3,nv=6,axes=matrix(1,angle),line=.54,density=1.42)
    m.add(p)
def mainzip(m,p):
    U=[]
    # Two seam lines are sampled back onto k1. Round the top into a shallow arch.
    for sig in [-1,1]:
        z=np.linspace(53.,712.,39)
        cx,w,f,b=sec(z).T
        xx=cx+sig*(w-31.-ease(618.,717.,z)*23)
        u=xy(xx,0,z)
        U.append(u)
    L,R=U
    s=np.linspace(0,1,29)[1:-1]
    arc=xy(mix(L[-1,0],R[-1,0],s),0.,712.+49.*np.maximum(0.,1.-(s*2.-1.)**4)**.69)
    G=np.vstack([L,arc,R[::-1]])
    path=resample(G,129)
    path[:,1]=surface_sample(p,path[:,0],path[:,2])
    assert np.isfinite(path).all()
    dt=unit(np.gradient(path,axis=0))
    xx,yy,z=path.T
    eps=.81
    n=unit(xy((surface_sample(p,xx+eps,z)-surface_sample(p,xx-eps,z))/(2*eps),-1.,(surface_sample(p,xx,z+eps)-surface_sample(p,xx,z-eps))/(2*eps)))
    for i in range(4):
        n[1:-1]=unit(n[1:-1]*.5+.25*n[2:]+.25*n[:-2])
        path[1:-1]=.5*path[1:-1]+.25*(path[2:]+path[:-2])
    t=unit(np.cross(n,dt))
    path+=n*1.8
    m.add(rail('10 | 主仓齿带',BAG,'ZipBed','k11/12 · 沿包体采线',path,7.6,18.,normal=n,n=12,line=.22))
    for sig in [-1,1]:
        m.add(rail('10 | 织带滚边'+side(sig),BAG,'Piping','k11/12 · 滚边',path+t*(13.*sig)+n*1.7,7.8,7.8,normal=n,n=8,line=.14))
    m.add(rail('10 | 主仓链牙',BAG,'TeethZip','k11/12 · 拉链',path+n*6.2,3.9,4.3,normal=n,n=8,line=.15))
    root=path[np.argmin(abs(path[:64,2]-600))]
    return root
def rabbits(m,bun,root):
    b=m.add(rawcopy(bun,'k2','12 | 趴趴兔 · 躯干与前爪',TAN,'BunBody',.58))
    h=m.add(rawcopy(bun,'k3','12 | 趴趴兔 · 垂耳与脸',TAN,'BunFace',.67))
    m.add(rawcopy(bun,'k29','12 | 趴趴兔 · 后爪',TAN,'BunPaw',.48))
    # Use surviving native eyes and nose centres to position the button details.
    for i,pos in enumerate([[84.,-175.,835.],[174.,-138.,831.]]):
        y=surface_sample(h,np.array([pos[0]]),np.array([pos[2]]))[0]
        N=unit(np.array([.02 if i==0 else .66,-1.,.08]))
        U=unit(np.cross([0.,0.,1.],N));V=unit(np.cross(N,U))
        p=ellipsoid('12 | 咖啡眼珠'+side(2*i-1),TAN,'BunEye','k54/55 · 黑豆眼',np.array([pos[0],y,pos[2]])+N*1,[7.15,4.85,9.83],m=12,n=8,axes=[U,-N,V],line=.17,density=2.)
        m.add(p)
    nose=np.array([137.,-164.,810.])
    y=surface_sample(h,np.array([137.]),np.array([810.]))[0];nose[1]=y-.75
    m.add(ellipsoid('12 | 橙色小鼻子',TAN,'BunNose','k31 · 软鼻',nose,[9.3,5.8,6.2],m=12,n=8,axes=matrix(2,21.),line=.19,density=2.))
    w=rawcopy(bun,'k0','13 | 白绒团子与兔耳',WHT,'BunCharm',.64)
    w.shift([0,-45.,0]);m.add(w)
    pull(m,2,root+[0,-15.,0.],62.)
    # Alternate the eyelets; the last lies on the charm's tiny attachment loop.
    first=root+[-1.,-53.,-71.]
    last=np.array([-254.,-311.,367.])
    controls=np.array([first,first+[-1,-15,-42],[-254.,-269.,437.],last])
    chain=resample(controls,7)
    tang,side1,side2=frames(chain,[1.,0.,0.])
    for i,c in enumerate(chain):
        u=(side1 if i%2==0 else side2)[i]
        a=tang[i];axes=np.stack([u,a,np.cross(u,a)])
        d=link('13 | 链节 %02d'%(i+1),WHT,'Nickel','k8/19/22/25/26 · 相扣',c,10.8,18.9,3.,axes=axes,n=20,k=8,line=.18,density=1.93)
        m.add(d)
    m.add(link('13 | 穿绳环',WHT,'Nickel','k18 · 吊坠环',[-250.,-311.,348.],15.,18.,3.7,axes=YZ,n=16,k=6,line=.18))

def basbag(p):
    return dict(BunBody=(163,104,63),BunFace=(159,99,58),BunPaw=(153,96,61),BunEye=(51,34,22),BunNose=(255,110,41),BunCharm=(249,232,198),Ruler=(199,181,151),Piping=(62,83,53),ZipBed=(20,34,21),TeethZip=(51,64,40),Nickel=(197,177,146),Pull=(214,187,148),BagPocket=(49,77,48),BagSide=(54,72,49),BagStrap=(57,82,57),Buckle=(179,147,129)).get(p.mat,(46,74,49))
def bag():
    bun=Model.read('buns')
    m=Model()
    p=mainpack(m);frontpocket(m);sidepockets(m)
    pivot=mainzip(m,p)
    print('root',pivot)
    rabbits(m,bun,pivot)
    for sig in [-1,1]:
        q=rawcopy(bun,'k4' if sig>0 else 'k5','11 | 原肩带'+side(sig),STR,'BagStrap',.66)
        q.params['strap']='solo';m.add(q)
    return m
def test(m,tag):
    qcmodel(m,tag)
    pic(m,tag,angles=[(0,0),(90,0),(180,0),(-33,17)],sz=(522,548),ctr=(0,0,.5),sc=1.09,mode=basbag,red=True)
if __name__=='__main__':test(bag(),'pack1')

