from head import *
def mainlocks(m,lib):
    specs=[('h1','后发与右翘梢','cap',1.),('h2','分缝刘海与颊发','front',.82),('h3','长鬓发.L','long',.78),('h4','长鬓发.R','long',.78),('h5','小辫 · 外卷.L','tuft',.7),('h5b','小辫 · 贴耳卷.L','tuft',.6),('h16','小辫 · 飞翘.L','tuft',.52),('h8','右侧分缝.R','cap',.39)]
    for i,n,zone,line in specs:
        p=rawpart(lib,i,'03 | '+n,H,'Hair',line,zone=zone)
        p.v[:,0]+=MID;recordraw(p)
        x,y,z=p.v.copy().T;sig=np.sign(x);a=abs(x)
        if zone=='long':
            # Preserve the original curl and taper below the ears. Sweep the roots around the temple.
            k=ease(394,595,z)*ease(822,695,z)
            xx=(a-181); yy=(y+90)
            dx=212+8*ease(571,669,z)+.57*xx+.48*yy
            dy=-124-11*ease(552,674,z)-.35*xx+.83*yy
            p.v[:,0]=sig*mix(a,dx,k)
            p.v[:,1]=mix(y,dy,k)
        if zone=='front':
            # Free the outer eyelashes and the fronts of the ears.
            w=gauss(z,616,97)*ease(130,172,a)
            p.v[:,0]+=sig*10.*w
            p.v[:,1]-=w*(23+12*ease(-215,-164,y))
            # Shift only free ends of central bangs, keep the valley at the parting.
            w=ease(838,645,z)*ease(110,58,a)
            p.v[:,1]+=4.8*w
            p.v[:,2]+=w*(2.2-3.8*gauss(a,0,18))
        if i=='h1':
            w=ease(161,209,a)*ease(725,636,z)*ease(476,583,z)*ease(115,51,y)
            p.v[:,1]+=17.5*w
        if i=='h8':
            p.v+=unit(p.v-[0,3,702])*(5.9-12*ease(83,27,a))[:,None]
        if zone=='tuft':
            p.v[:,1]-=8*ease(269,310,x)
        improve(p,bound=.052,passes=2)
        m.add(p)
def pin(m,sig):
    # Artwork pins tilt with the side hair; the spring sits behind the bunny.
    suf=side(sig)
    t=np.deg2rad(sig*29.);a=np.deg2rad(4 if sig==1 else -5)
    axes=np.array([[cos(t),sin(t),0],[-sin(t),cos(t),0],[0,0,1.]])
    ax=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])@axes
    ctr=np.array([sig*(214 if sig==1 else 219),-218. if sig==1 else -222.,668.])
    def place(p):
        p.val('PinLocal',p.v)
        p.v=p.v@ax+ctr;p.params['side']=sig
        return m.add(p)
    def charm(n,x,z,rx,rz,tilt=0,ear=False):
        theta=ring_points(36)[None,:]
        rr=np.array([.085,.48,.81,.931,.986,1,.984,.93,.76,.35,.075])[:,None]
        y=np.array([-14.,-13.55,-12.5,-10.8,-7.8,-2.,4.,8.,10.,11.,11.15])[:,None]
        u=rr*cos(theta);v=rr*sin(theta)
        X=u*rx*(1-.048*v);Z=v*rz
        b=math.radians(tilt)
        Q=xy(x+X*cos(b)+Z*sin(b),y+(7 if ear else 0.),z-X*sin(b)+Z*cos(b))
        p=gridpart('04 | '+n+suf,A,'PinIvory','h6/7/18 · 兔夹正面与高模侧深',Q,True,cap=True,line=.67,pin='ear' if ear else 'face',pinrot=b,pinx=x,pinz=z,rx=rx,rz=rz)
        place(p)
    charm('奶油兔 · 圆脸',0,0,54.5,43.)
    for j in [-1,1]:charm('奶油兔 · '+('内耳' if sig*j==-1 else '外耳'),24*j,67,18.7,46.4,13*j,True)
    p=tube('04 | 发夹弹簧片'+suf,A,'PinMetal','h6/7 · 补发夹底座',[[-29,7,-6,4.0,2.4],[-20,16,-7,6,2.7],[-8,25,-4,6,2.4],[10,32,1,5.6,2.4],[26,37,6,3.5,1.7]],width=(0,0,1),n=14,m=8,line=.2)
    place(p)
def tie(m):
    p=ellipsoid('03 | 小辫扎口.L',H,'HairTie','h5 · 扎口',[276,87,683],[17,46,40],m=24,n=14,line=.48)
    m.add(p)
    for j in range(2):
        t=ring_points(28)
        ctrl=xy(278+6*j+3*cos(t),87+44*cos(t),683+38*sin(t))
        m.add(tube('03 | 绕绳 '+str(j+1)+'.L',H,'Band','h5 · 扎口环',np.c_[ctrl,np.full(28,3.6)],width=(1,0,0),n=0,m=8,closed=True,line=.23))
def build():
    m=Model.read('face');lib=Model.read('h2')
    mainlocks(m,lib);tie(m)
    for j in [1,-1]:pin(m,j)
    return m
if __name__=='__main__':
    m=build();qcmodel(m,'locks')
    shot(m,'locks',ctr=(0.,0.,.69),sc=.665,sz=(670,543),angles=[(0,0),(75,0),(-45,8),(135,0)])

