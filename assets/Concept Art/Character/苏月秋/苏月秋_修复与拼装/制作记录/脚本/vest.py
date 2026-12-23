from cardigan import *
from wisps import wire
# Front measurements from body / UV patch 4. Back and sides interpolated beneath the coat.
PROFILE=np.array([
[610,119,82,94],[615,119.2,83.,94.],[625,117.,83.4,92.5],[642,113.,81.8,91.],[648,111.,81.7,90.5],[656,110.,84.,90.],
[669,105.,83,88.],[689,97.,82,87.],[719,89.,83,85.],[744,87.,85,82.5],[767,89.,87,80.],
[782,93.,86,79.],[797,98.,84.,78.],[808,101.,83.4,77.],[819,102.,81.2,76.],[840,102.,76.,75.],
[852,101.6,70.8,74.],[870,100.6,60,72.],[890,101.,47.8,69.],[908,92.,33.,65.],
[918,86.,26.,61.],[925,81.,21.5,58.],[932,72.,18.,55.],[938,55.,16.5,53.],[944,38.,15.5,50.],[949,29.,13.,46.]])
sections=PchipInterpolator(PROFILE[:,0],PROFILE[:,1:])
def front(x,z):
    x,z=np.broadcast_arrays(x,z)
    w,dep,back=np.moveaxis(sections(z),-1,0)
    c=(back-dep)/2;r=(back+dep)/2
    exp=2.18+.63*ease(947,835,z)
    s=np.clip(np.abs(x)/w,0.,1.)
    return c-r*(np.maximum(1-s**exp,0)**(1./exp))
def vest(m,lib):
    from scipy.interpolate import RegularGridInterpolator
    # The intact scan provides a depth field for the folds, even under the cardigan.
    o=lib.get('b4')
    acc=wire(o)
    zz=np.arange(614.,943.,1.);xx=np.arange(-121.,122.,1.);X,Z=np.meshgrid(xx,zz)
    O=xy(X,-201.,Z).reshape(-1,3)
    pts,ids,idx=acc.intersects_location(O,np.tile([0.,1.,0.],(len(O),1)),multiple_hits=False)
    h=np.full(len(O),np.nan);h[ids]=pts[:,1]
    dep=h.reshape(len(zz),len(xx))
    deviation=dep-front(X,Z)
    use=(X**2<np.interp(Z,[610,745,771,784,802,900,943],[101,71,69,56,44,40,21])**2)&(abs(deviation)<12)
    from scipy.ndimage import gaussian_filter
    delta=gaussian_filter(np.where(use,deviation,0.),1.5)
    sm=RegularGridInterpolator((zz,xx),delta,bounds_error=False,fill_value=0.)
    z=np.unique(np.r_[PROFILE[1:-1,0],np.arange(658,833,6),[616,619,644,646,650,652,654,850,880,898,941,946,948]])
    t=ring_points(72)[None,:];z=z[:,None]
    w,dep,back=np.moveaxis(sections(z),-1,0)
    c=(back-dep)/2;r=(back+dep)/2
    exp=2.18+.63*ease(947,835,z)
    x=w*sin(t)
    y=np.where(cos(t)>0,front(x,z),c-r*cos(t))
    d=sm(xy(x,z,0.)[:,:,:2])
    # Smoothly retain hand-painted scan folds while keeping the neckline stable.
    y+=d*ease(.24,.67,cos(t))*ease(826,786,z)*.85
    y+=cos(t)*.82*ease(616,625,z)*ease(650,641,z)
    y+=ease(630,697,z)*ease(889,833,z)*ease(-.32,-.84,cos(t))*(1.1*sin(t*9+.012*z)+.8*sin(19*t-.021*z))
    P=xy(x,y,z+ease(682,613,z)*(1.6-2.2*cos(t)**2))
    p=gridpart('06 | V领背心 · 肩背补全',G,'Vest','b4 · 正身断面与衣褶采样，后身续接',P,True,vs=lengths(P[:,0]),line=.65)
    p.outside()
    # Rounded sleeveless arm openings, tucked under knit sleeves.
    C=p.v[p.q].mean(1);x,y,z=C.T
    cut=((np.abs(x)>49)&(((y-3.-.15*(z-816))/41.)**2+((z-856.)/66.)**2<1))
    q=p.q[~cut];kept,inv=np.unique(q,return_inverse=True)
    p.q=inv.reshape(-1,4);p.uv=p.uv[~cut];p.ids=p.ids[~cut];p.v=p.v[kept]
    for j,rim in enumerate(rimloops(p.q)):
        q=p.v[rim];mean=q.mean(0)
        if mean[2]<670:
            base=q.copy();base[:,:2]*=.995;base[:,2]-=1.
            inward=q.copy();inward[:,:2]*=.974;inward[:,2]-=1.5
            turn=inward.copy();turn[:,2]+=6.
            append_band(p,rim,[base,inward,turn],120)
        elif mean[2]<931:
            q=p.v[rim].copy()
            for _ in range(7):q=.5*q+.25*(np.roll(q,1,0)+np.roll(q,-1,0))
            p.v[rim]=q
    finish(p);resmooth(p,5)
    m.add(p)
    # Separate pressed V ribbing, raised placket and visible ivory shirt front.
    Z=np.linspace(843,946,25)[:,None];S=seq(25)[None,:]*2-1
    X=(2.2+(Z-843)*.555-23*ease(927,947,Z))*S
    Y=front(X,Z)-2.15-2.6*ease(920,938,Z)
    p=gridpart('06 | 象牙白衬衣 · 领下',G,'Shirt','03 · V口内层',xy(X,Y,Z),line=.15)
    p.axis([0,-1,0]);m.add(p)
    X=seq(7)[None,:]*10-5;Z=np.linspace(849,946,25)[:,None]
    p=gridpart('06 | 衬衣门襟',G,'Placket','03 · 白色明线',xy(X,front(X,Z)-3.35-.45*cos(X*.5)-2.6*ease(920,938,Z),Z),line=.14)
    p.axis([0,-1,0]);m.add(p)
    for sig in [1,-1]:
        t=seq(32)[:,None];u=seq(7)[None,:]
        X=t*(56.-9.*u);Z=826+95*t+u*(18.5-9.8*t)
        Y=front(X,Z)-3.4-1.25*sin(u*pi)-.8*ease(.75,1,t)
        # At the shoulder, the binding turns under the collar.
        Y+=ease(.925,1.,t)*4.5
        p=gridpart('06 | 罗纹V领'+side(sig),G,'Rib','03 · 橄榄罗纹滚条',xy(X*sig,Y,Z),line=.26)
        p.axis([0,-1,0]);finish(p);m.add(p)
    for j,z in enumerate([860,882,925]):
        m.add(ellipsoid('06 | 衬衫扣 '+str(j+1),G,'ShirtBtn','03 · 小衣扣',[0,float(front(0,z))-4.25,z],[3.,1.55,3.25],m=10,n=6,line=.14))
def shirt(m,s):
    # The upper collar was a separate UV island. Open the tiny collapsed throat bridge.
    ids=(s.labels==14)
    p=part(s,14,'06 | 衬衫翻领',G,'Shirt',mask=ids,ml=.55,params={'line':.46})
    resmooth(p,26,5,6)
    x,y,z=p.v.T;p.v[:,1]-=1.4
    m.add(p)
def tails(m):
    # two distinct folded shirttails below the vest
    for sig in [1,-1]:
        U,VV=np.meshgrid(seq(20),seq(9));X=(22.5-21.85*VV)*(1-U)+U*(102.-11.*VV)
        Z=581.2+31.8*U+VV*(45.-22.5*U)
        Y=-78.2+21*(X/95)**2-1.15*sin(U*2*pi)-1.1*(1-VV)**2 +1.75*gauss(U,.78,.073)
        Y+=5.*ease(.85,1.,U)+2.*ease(.72,1.,VV)-5.*ease(0,.58,U)
        p=gridpart('06 | 衬衫下摆'+side(sig),G,'ShirtTail','b11 · 两片独立压边',xy(X*sig,Y,Z),line=.58)
        p.axis([0,-1,0]);m.add(p)
def ribbon(m,lib):
    for j,n,mat in [(10,'蝴蝶结 · 双翼','Bow'),(15,'蝴蝶结 · 垂带.L','Ribbon'),(16,'蝴蝶结 · 垂带.R','Ribbon'),(22,'蝴蝶结 · 束芯','Knot')]:
        p=rawpart(lib,'b'+str(j),'06 | '+n,G,mat,.53)
        x,y,z=p.v.T
        x-=3.17 if j in (10,22) else 0.
        y-=5.6
        if j==22:y-=2.45
        if j==10:y-=2*ease(12,37,abs(x))
        if j in (15,16):y-=2*ease(908,870,z)
        m.add(p)
def neck(m):
    z=np.array([926,936,944,951,959,968,976,986,996,1007,1017,1029,1044,1050])[:,None]
    t=ring_points(40)[None,:]
    w,cy,r=np.moveaxis(PchipInterpolator([926,938,950,963,980,994,1014,1033,1050],np.array([[35,14,30],[31,13,29],[26.3,12,26.6],[24.85,10.3,25.9],[25.2,7.,26.5],[25.8,4.2,27.1],[26,1.,27],[25.,-1.,25.8],[23.,-2.,24.]]))(z),-1,0)
    Q=xy(w*sin(t),cy-r*cos(t),z+ease(1014,1044,z)*(6-10*cos(t)))
    p=gridpart('01 | 颈部 · 埋入下颌', '01 · 头颈','Neck','b28 · 领口接至耳后',Q,True,cap=(False,True),vs=lengths(Q[:,0]),line=.54)
    p.outside();m.add(p)
def upper():
    m=Model();lib=Model.read('b1');s=components('b')
    vest(m,lib);shirt(m,s);tails(m);ribbon(m,lib);neck(m)
    return m
if __name__=='__main__':
    m=upper();qcmodel(m,'upper')
    pic(m,'upper',ctr=(0,0,.809),sc=.525,sz=(344,530),red=True)
    m=Model(m,Model.read('coat'));qcache(m,'clothes')
    pic(m,'clothes',ctr=(0,-.03,.849),sc=.37,sz=(533,420),angles=[(0,0),(45,0),(180,15),(-55,34)],red=True)

