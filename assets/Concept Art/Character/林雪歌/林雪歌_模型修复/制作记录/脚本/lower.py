from meshlib import *
from scipy.ndimage import gaussian_filter1d
L='07 · 腰腿与短袜'
S='08 · 乐福鞋'
K='09 · 百褶裙'
def slicepts(g,ids,z,k=2):
    v,f=cat(g,ids)
    v=v.astype(float)*1000.
    a=v[f]
    c=np.roll(a,1,axis=1)
    cross=(a[:,:,k]>=z)&(c[:,:,k]<z)
    lo=c[cross];hi=a[cross]
    return lo+(hi-lo)*((z-lo[:,k])/(hi[:,k]-lo[:,k]))[:,None]
def legs(model):
    g=load('b',[22,24])
    # Keep the original calf and knee on each side. Fit an ordered ring to both legs.
    z=np.r_[[148,154,162,167,170],np.arange(174,361,10),np.arange(368,416,6),np.arange(419,571,10),[575,582,588,593,597,601,605]]
    t=ring_points(40,-pi*.25)
    def ring(zz):
        a=slicepts(g,[22,24],np.clip(zz,171,580))
        halves=[]
        for s in [1,-1]:
            h=a[a[:,0]*s>0,:2]*[s,1]
            c=(h.min(0)+h.max(0))*.5
            p=h-c
            theta=np.arctan2(p[:,0],-p[:,1])
            rho=np.interp(t,theta,lens(p),period=pi*2)
            r=c+np.stack([sin(t),-cos(t)],-1)*gaussian_filter1d(rho,1.5,mode='wrap')[:,None]
            halves.append(r)
        uv=(halves[0]+halves[1])*.5
        if zz<170:
            a=ease(170,145,zz)
            uv=(uv-[96,10])*[1-.16*a,1-.15*a]+[96,10]
        return uv
    rs=np.array([ring(a) for a in z])
    rs=gaussian_filter1d(rs,.62,axis=0,mode='nearest')
    base=xy(rs[...,0],rs[...,1],z[:,None])
    # A U-shaped upper boundary on each leg. Weld the central bridge, then extend the waist.
    az=np.linspace(0,pi,31)
    top=xy(110*sin(az),-7-56*cos(az),605+5*cos(az))
    top[[0,-1],0]=0
    top[0]=[0,-59,609];top[-1]=[0,39,598]
    center=xy(np.zeros(11),np.linspace(39,-59,11),np.array([598,594,591,589,587,587,588,590,595,602,609.]))
    ring=np.vstack([top,center[1:-1]])
    mixw=ease(548,607,z[:,None])
    idx=np.arange(40)[None,:]
    w=ease(11,19,np.abs(idx-15))
    base[:,:,:2]=mix(base[:,:,:2],ring[None,:,:2],(mixw*(.77+.23*w**.82))[:,:,None])
    base[:,:,2]+=((ring[None,:,2]-605)*ease(550,605,z[:,None]))
    base[-1]=ring
    # Avoid forcing neighboring sheets onto one another.
    base[:-1,:,0]=np.maximum(base[:-1,:,0],1.4+(605-z[:-1,None])*.035)
    # Smooth in both directions except the final seam.
    base2=base.copy()
    for j in range(4):
        base2[1:-1]=.65*base2[1:-1]+.175*(base2[:-2]+base2[2:])
    base=base2
    a=gridpart('07 | 腰腿 · 连续环线',L,'Leg','b22,b24 · B2,B3',base,True,vs=(z-z[0])/np.ptp(z))
    b=a.mirror()
    nq=len(a.q);n=len(a.v)
    remap=np.arange(n)+n
    weld=np.r_[0,30:40]
    remap[n-40+weld]=np.arange(n-40,n)[weld]
    qr=remap[b.q]
    # Pelvis rings share the outer loops of both thighs.
    upper=[]
    for zz,rx,yf,yb in [[610,111,-65,45],[618,111.5,-67,49],[628,110.8,-69,52],[640,109,-70,53],[655,106,-72,51],[670,100,-71,48],[685,94,-68,42],[697,88,-65,36]]:
        th=ring_points(60)
        r=xy(rx*sin(th),mix(yf,yb,(1-cos(th))/2),zz)
        r[:,2]+=5*cos(th)*ease(632,601,zz)
        upper.append(r)
    upper=np.array(upper)
    upper[0]=upper[0]*.66+.34*np.vstack([base[-1,:31],base[-1,29:0:-1]*[-1,1,1]])
    ringix=np.r_[np.arange(n-40,n-9),remap[n-11:n-40:-1]]
    assert len(ringix)==60
    nq2=quads(len(upper)+1,60,True)
    qh=np.r_[ringix,np.arange(upper.size//3)+2*n][nq2]
    uh=uvgrid(seq(61),seq(len(upper)+1)).reshape(-1,2)[quads(len(upper)+1,61)]
    a.q=np.vstack([a.q,qr,qh])
    keep,new=np.unique(a.q,return_inverse=True)
    a.v=np.vstack([a.v,b.v,upper.reshape(-1,3)])[keep];a.q=new.reshape(a.q.shape)
    a.uv=np.concatenate([a.uv,b.uv,uh]);a.ids=np.r_[a.ids,b.ids+1,np.full(len(qh),2,int)]
    a.v[:,0]*=1-.033*ease(606,655,a.v[:,2])
    a.params=dict(line=.68)
    a.outside()
    model.add(a)
def socks(m):
    # Rolled lip and a soft compression fold. The sock continues inside the loafer.
    rows=np.array([[33,97,2,23.3,39.4],[45,97,3,23.9,38],[55,97,4.5,24,35.5],[65,97,6.2,23.6,33.],
        [75,97,8,21.6,29.5],[82,97,9.,21.8,28.6],[88,97,9.2,22.7,30.5],[92,97,10.2,23.6,30.9],
        [96,97,10.4,23.9,31.4],[100,97,10.6,21.9,30.4],[104,97,11,20.8,29.4],[110,96.6,12,20.7,28.7],[125,96.3,12.5,21.6,29.1],[140,96.3,12,23,29.4],[156,96,10.9,24.9,30.5],[163,95.8,10,25.8,31.2],[167,95.9,10,26.3,31.5],[169,95.9,10,26.2,31.3],[170,95.9,10,25.7,30.8],[169.8,95.9,10,24.2,29.5],[168.5,95.9,10,23.4,28.8],[165,95.9,10,23.3,28.6]])
    t=ring_points(48,-pi)[None,:]
    z,x,y,w,d=rows.T[:,:,None]
    h=ease(121,95,z)*ease(67,94,z)
    ridges=(cos(5*t+(z-65)*.25)+.43*cos(3*t+4))*h
    rib=(.24*cos(t*16))*ease(105,132,z)
    P=xy(x+(w+1.15*ridges+rib)*sin(t),y-(d+.83*ridges+rib)*cos(t),z+1.8*h*sin(2*t)-.83*cos(t))
    a=gridpart('07 | 粗针短袜.L',L,'Sock','b14,b15 · B9,B10',P,True,vs=lengths(rows[:,[0,3,4]]),line=.63)
    a.outside()
    m.add(a,a.mirror())
def skirt(m):
    # Measured azimuths of the scan panels, retained as UV bands on one clean pleated mesh.
    div=np.array([-180,-160,-138,-114,-91,-66,-43,-18,15,37,57,77,99,121,143,163,180.])
    div=div[1:];div=np.r_[div[-1]-360,div]
    a=[];d=[];fold=[];panels=[]
    for i,(s,e) in enumerate(zip(div[:-1],div[1:])):
        for t,depth,dark in [(0,-5.,.92),(.044,.9,.32),(.09,1.45,.13),(.28,1.1,0),(.55,.35,0),(.8,.23,.02),(.927,.46,.06),(.971,.05,.21),(.99,-1.1,.61)]:
            a.append(mix(s,e,t));d.append(depth);fold.append(dark);panels.append(i)
    a=np.deg2rad(a)[None,:]
    d=np.array(d)[None,:]
    # Keep open left and right leg clearance while matching the projected hem and waist.
    t=np.array([0,.008,.017,.037,.079,.16,.245,.33,.415,.5,.585,.67,.755,.84,.918,.985,1])[:,None]
    th=a+(.018*sin(a*2)+.013*sin(5*a))*t
    hemi=457.+24.8*abs(sin(th))**3.2+1.6*(1-cos(th))+np.sin(np.array(panels)[None,:]*1.35)*1.5-.3*d
    z=mix(hemi,678,t)
    amp=(1-.35*t)
    xr=168.-(z-489)*.345
    yr=108.-(z-469)*.16
    xc=np.sin(th)*xr
    yc=-8.-.015*(z-470)-np.cos(th)*yr
    # The lap of each pleat has a crisp outward ridge and a recessed valley.
    P=xy(xc+sin(th)*amp*d,yc-cos(th)*amp*d,z)
    p=gridpart('09 | 百褶裙 · 连续折线',K,'Pleat','b11,13,17,19,20,21,23,26,29,30,31,44',P,True,vs=t[:,0],line=.93,panels=len(div)-1)
    p.outside()
    # Separate, lighter inner edge return. The radius decreases at an unchanged azimuth.
    inner=P.copy();inner[:,:,0]-=sin(th)*1.42;inner[:,:,1]+=cos(th)*1.42
    # Stitch matching longitudinal edges with a 1.4-unit hem.
    layer(p,1.,side=(P-inner).reshape(-1,3))
    p.val('褶谷',np.tile(fold,len(P)*2))
    m.add(p)
def build():
    model=Model()
    legs(model);socks(model);skirt(model)
    if 'shoes' in globals():shoes(model)
    return model
def quick():
    m=build();m.save('lower');qcache(m,'lower')
    testmodel(m,'l00',(585,710),.73,(0,0,.349),angles=[(0,0),(90,0),(180,0),(34,5)],red=True)

def shoes(m):
    # Fit one coherent perimeter through the measured forefoot and heel sections.
    def put(p):
        m.add(p,p.mirror());return p
    sec=np.array([[-122,89,0],[-120,89,10],[-114,89,21],[-108,90,26],[-96,91,33],[-84,92.5,37.4],[-72,94,39.4],[-60,94.8,41],[-48,95.4,41.5],[-36,96,40.3],[-25,97,38.5],[-12,97.4,36],[6,98,33.2],[21,98,32.8],[32,98,32],[42,97.4,29.6],[50,96.8,25.5],[58,96.4,19.2],[64,96.1,11.3],[66,96,0]])
    angle=np.arccos(np.clip((-28-sec[:,0])/94,-1,1))
    fn=PchipInterpolator(angle,sec[:,1:])
    def foot(t):
        a=np.arccos(np.clip(cos(t),-1,1));center,w=fn(a).T
        return center+np.sign(sin(t))*w,-28-94*cos(t)
    bh=PchipInterpolator([-124,-112,-101,-67,-58,-38,-20,1,18,45,66],[2.7,.75,0,0,.17,4,10,15.5,18,19.1,19.4])
    steps=np.r_[-121.86,-121.35,-120.,-118.,-114.,-109.,np.arange(-104,0,6.),[1.,2.8,3.8,4.2,4.8,6.4,8.,12.,18.,28.,38.,45.,51.,55.,59.,62.,64.,65.2,65.83]]
    yc=steps[:,None]
    cf,r=fn(np.arccos((-28-steps)/94.)).T
    # Rounded bevels and a flat supporting plane. Heel and outsole share vertices.
    section=np.array([[0,0],[.52,0],[.88,0],[.965,.035],[.995,.1],[1,.2],[.99,.82],[.979,.94],[.955,1],[.86,1],[.45,1],[0,1],[-.45,1],[-.86,1],[-.955,1],[-.979,.94],[-.99,.82],[-1,.2],[-.995,.1],[-.965,.035],[-.88,0],[-.52,0]])
    h=section[:,1][None,:]
    bottom=bh(yc)*(1-ease(2.9,5.1,yc))
    z=mix(bottom,10.7+bh(yc),h)
    z[[0,-1],:]+=.48*section[:,0]**2*(1-2*h)
    P=xy(cf[:,None]+r[:,None]*section[None,:,0],yc,z)
    p=gridpart('08 | 曲底与后跟.L',S,'Sole','b5,9 · B12,13',P,True,cap=True,vs=lengths(np.column_stack([steps,bottom])),line=.78)
    put(p)
    n=72;t=ring_points(n)
    x,y=foot(t)
    h0=bh(y)+9.6
    frontside=ease(.28,.94,cos(t));rear=ease(.06,.96,-cos(t))
    rear2=ease(-.48,.88,-cos(t))
    topz=39.1+16.5*frontside+35.5*rear+8.8*rear2-3.*rear**2
    a2=t-.407*sin(t)
    mouthX=97+sin(a2)*27.1; mouthY=6.-cos(a2)*47.
    X=96+(x-96)*.951
    Y=-26+(y+26)*.964
    P=[]
    for factor,sv in [(0,0),(.001,.078),(.012,.22),(.045,.398),(.095,.54),(.157,.622),(.235,.684),(.365,.74),(.535,.796),(.7,.867),(.845,.939),(.96,.988),(1.,1.)]:
        weight=sv*(1-frontside)+factor*frontside
        # Convex leather toe, cupped sides, raised heel collar.
        t1=sv*(1-frontside)+frontside*(.71*sv+.29*factor)
        P.append(xy(mix(X,mouthX,weight),mix(Y,mouthY,weight),mix(h0,topz,t1)))
    P=np.array(P)
    # The top rolls inward and seats against the sock.
    for factor,h in [(.963,.2),(.918,-1.4),(.91,-6.5),(.9,-10.)]:
        P=np.vstack([P,xy(97+(mouthX-97)*factor,6+(mouthY-6)*factor,topz+h)[None]])
    for factor,z1 in [(.88,.8),(.805,.48),(.71,.18),(.62,.03)]:
        P=np.vstack([P,xy(97+(mouthX-97)*factor,6+(mouthY-6)*factor,mix(28.,topz-10.,z1))[None]])
    shoe=gridpart('08 | 乐福鞋面.L',S,'Leather','b5,9,27,36,37 · B14,18',P,True,line=.68)
    shoe.outside();put(shoe)
    # Piped vamp seam that follows the original toe profile.
    outline=[]
    for a in np.linspace(-1.21,1.21,45):
        k=5.0+2.1*ease(.2,1.21,abs(a))
        u=(a%(2*pi))*n/(2*pi)
        def sample(l):
            return mix(P[l,int(u)%n],P[l,(int(u)+1)%n],u%1)
        pt=mix(sample(int(k)),sample(int(k)+1),k%1)
        q=pt+np.array([.28*sin(a),-.48*cos(a),.49])
        outline.append([*q,1.19,1.14])
    put(tube('08 | 鞋头围缝.L',S,'Welt','b36,37',outline,[0,0,1],n=46,m=8,line=.27))
    # Tongue and keeper shaped across the instep.
    def tongue(x,s):
        y=-66+46.8*s+5.8*x**2-11.*x**2*s-2.8*s*x**2
        z=44.3+6.9*s+30.0*s*s-(6.+24*s)*x*x+4.2*s*x**4
        return xy(96.1+(.6*s)+(29.8-3.2*s)*x,y,z)
    s=seq(14)[:,None];a=seq(25)[None,:]*2-1
    pt=tongue(a,s)
    p=gridpart('08 | 鞋舌.L',S,'Tongue','b5,39',pt,line=.53)
    p.axis([0,0,1]);put(layer(p,2.15))
    s=(seq(8)[:,None]*.335+.347)
    a=seq(29)[None,:]*2-1
    pp=tongue(a,s)+xy(a*4.,-3.8-.4*a*a,2.9-3.*a*a)
    # Ends tuck into shoe sides.
    pp[...,0]-=2.7*a**5;pp[...,2]-=6.8*ease(.83,1,abs(a))
    keeper=gridpart('08 | 横皮带.L',S,'Keeper','b16,46',pp,line=.6)
    keeper.axis([0,0,1]);put(layer(keeper,2.45))
    # Small folded loop follows both Tripo versions. Shorten the lower insertion.
    pts=[[97,54,76,5.,1.],[97,49,88,5.,1.4],[97,47,97,5.,1.35],[97,49,102,5.,1.45],[97,52,101,5.,1.45],[97,56,93,5.,1.35],[97,58,81,5.,1.35],[97,59,68,5.,1.3],[97,58,57,5.,1.3]]
    put(tube('08 | 后提环.L',S,'Tongue','b32,33,40,41',pts,width=[1.,0,0],n=28,m=12,profile=.47,line=.45))
if __name__=='__main__':quick()
