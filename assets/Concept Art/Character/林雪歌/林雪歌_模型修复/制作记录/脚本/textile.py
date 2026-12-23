from ink import *
from cuts import radial,elevation,gaussian_filter1d
def hem(p):
    if p.name=='Cape':ctr=(3.7,-8);r=(203.,106.);low=662.;high=814.;limit=None
    if p.name=='Jacket':ctr=(.7,-16);r=(126,97);low=596.;high=670.;limit=abs(p.v[:,0])<150.
    if p.name=='Skirt':ctr=(2.,-16.);r=(165.,108.);low=445.;high=504.;limit=None
    a,h=elevation(p,ctr,r,low,high,limit)
    f=h[:,2]
    if p.name=='Cape':
        ok=abs(np.degrees(a))>=19.
        f=np.interp(a,a[ok],f[ok])
        f=gaussian_filter1d(f,1.84,mode='wrap')
    if p.name=='Jacket':
        ok=abs(np.degrees(a))>=6.
        f=np.interp(a,a[ok],f[ok])
        f=gaussian_filter1d(f,1.58,mode='wrap')
    if p.name=='Skirt':f=gaussian_filter1d(f,.91,mode='wrap')
    f[0]=f[-1]=(f[-1]+f[0])*.5
    return a,f,ctr,r
def border(p,x,y,z):
    if 'edgecache' not in p.params:p.params['edgecache']=hem(p)
    a,f,ctr,r=p.params['edgecache']
    phi=np.arctan2((x-ctr[0])/r[0],(ctr[1]-y)/r[1])
    return (z-np.interp(phi,a,f)).astype('f'),phi
def fibers(c,h,t,w=1.):
    # Subtle woven grain and interrupted stitch. Frequencies are specified in model space.
    f=.54*sin(h*3.26+.27*sin(t*.12))+.35*cos(t*3.71)+.3*cos(h*2.86-t*2.32)
    return add(c,[1.1,1.42,1.35],f*w)
def smoothmin(a,b,r):return np.minimum(a,b)-.25*r*sat(1.-abs(a-b)/r)**2
def cape(a):
    p=a.p
    x,y,z=a.P.T;nx,ny,nz=a.N.T
    oc,ao,far=a.ao.T
    d=x-3.86
    X=abs(d)
    h,t=border(p,x,y,z)
    up=ease(800.,934.,z)
    ivory=ease(-.44,.44,d)
    # The two half panels exchange their colours above the ivory binding.
    green=layer([178,206,92],[210,227,135],.5+.25*sin(t*5.+.1)+.12*up)
    white=layer([255,239,218],[255,250,237],.49+.29*sin(.044*x+.024*z)+.2*up)
    base=layer(green,white,ivory)
    contrast=layer([250,243,219],[198,222,119],ivory)
    scale=1.+.16*(sin(t)**2)+.072*ease(.1,.83,nz)
    h0=h+.18*ease(.75,1.,abs(cos(t)))
    h1=19.7/scale+.75*sin(t)**2
    h2=50.9/scale+1.65*sin(2.*t)**2
    stripe=ease(h1-1.2,h1-.13,h0)*ease(h2+.48,h2-.48,h0)
    # Soft tension lines radiating from the clasp and side shoulder.
    face=ease(-6.,-66.,y)
    crest=X-107.5+.22*(z-807.)
    fwide=np.clip(7.2+.13*(877.-z),3.,29.)
    ridges=ease(886.,835.,z)*ease(723.,768.,z)*face
    joint=ease(871.,891.,z)*ease(936.,900.,z)
    valley=gauss((crest+5.2)/fwide)*ease(1.,-3.,crest)
    slope=gauss((crest-6.)/(fwide*1.33))
    base=add(base,[-13,-15,-9],valley*ridges)
    base=add(base,[12,11,9],slope*ridges)
    fine=X-(75.-.55*(z-818.))
    base=add(base,[-10.,-14.,-11.],gauss(fine/15.)*ridges*ease(776.,841.,z)*ease(-12.,-4.,fine))
    # Under the hood the cast shadow is broadest by the shoulder.
    yc=895.7+.116*X+.00123*X**2
    scallop=ease(5.,-1.,z-yc)*gauss((z-yc)/15.4)*face*ease(4.,38.,X)*ease(118.,80.,X)
    base=layer(base,layer([105,137,56],[200,174,139],ivory),scallop*.58)
    base=add(base,[8.,10.,8.],gauss((z-yc-8.2)/5.6)*face*joint)
    # Preserve binding and contrast band as they cross the same folds.
    contrast=add(contrast,[-10.,-9.,-7.],valley*ridges*.87)
    c=layer(base,contrast,stripe)
    c=add(c,[-35,-26,-23],gauss((h0-h2)/.51)*.78)
    c=add(c,[6.,6.,8.],gauss((h0-h2-1.15)/.84))
    c=add(c,[-15,-10,-11],gauss((h0-h1-2.3)/.88)*.21)
    # Front opening, sewn around the corner in a continuous rounded L.
    zz=np.array([700,734,749,761,782,804,824,847,861,880,896,918],float)
    bend=np.array([62.2,52.16,48.1,44.1,38.3,32.5,27.7,21.8,16.8,11.8,7.6,2.])
    edge=np.interp(z,zz,bend).astype('f')
    f0=(X-edge)*.942
    f0=np.where(y<-57.,f0,99.)
    f0=f0+ease(880.,896.,z)*56.
    clip=smoothmin(h0-h1,f0-11.95,5.2)
    side=smoothmin(h0,f0,7.3)
    tape=ease(.46,-.44,clip)
    ribs=(t*132.+.58*sin(t*2.)+.092*sin(t*5.))*(1./(2.*pi))
    orient=ease(17.,7.,f0)
    rib1=.56+.45*cos(2.*pi*ribs)
    rib2=.56+.45*cos(.762*z+.18*X)
    rib=mix(rib1,rib2,orient)
    rib=gauss((rib-.20)/.22)*.53+rib*.46
    # Ribs catch the light as they follow the edge.
    cream=layer([255,248,227],[226,217,185],.11+.84*rib)
    cream=add(cream,[-8,-10,-15],gauss((side-2.8)/1.6))
    cream=add(cream,[8,9,11],gauss((side-4.5)/1.9))
    c=layer(c,cream,tape)
    c=layer(c,[136,159,84],gauss((clip-.13)/.74)*.54)
    c=add(c,[9,10,8],gauss((clip+1.4)/.86))
    c=layer(c,[173,130,91],.72*gauss((side-.66)/1.18))
    c=layer(c,[251,232,189],gauss((side-2.12)/.71)*.93)
    # Centre back seam and the turn of the hood.
    back=ease(-38,48,y)
    c=add(c,[-35,-34,-29],gauss((d+.26)/.61)*.78*back*ease(18.,24.,h0))
    c=add(c,[15,15,12],gauss((d-1.)/1.1)*back)
    inner=np.isin(a.id,[25,27,35,50,52]).astype('f')
    lining=layer([174,199,95],[207,216,146],.31+.26*ivory+.09*sin(.045*y))
    lining=layer(lining,[225,222,178],.47*ease(25.,7.,h))
    lining=layer(lining,[132,164,78],.65*(a.id==35))
    c=layer(c,lining,inner)
    c=add(c,[-5,-5,-7],gauss((d+.6)/1.1)*back)
    c=add(c,[6,7,8],gauss((z-962)/3.3)*ease(81,67,X))
    c=add(c,[7.,5.,3.],nz*.63+.25*sin(.041*x+.018*z+.039*y))
    shadow=layer([119,143,69],[185,155,136],ivory*(1.-.91*inner))
    shade=.40*ease(.06,.69,ao)+.19*ease(.02,.28,oc)+.09*ease(.04,.67,far)
    c=layer(c,shadow,shade)
    c=add(c,[-8.,-6.,-3.],ease(.12,-.29,nz)*.52)
    return fibers(c,z,x+y*.82,.62)
def suit(a):
    p=a.p;x,y,z=a.P.T;nx,ny,nz=a.N.T
    U,V,S=a.attr('袖向').T
    oc,ao,far=a.ao.T;X=abs(x-.74)
    front=ease(-42,-75,y)
    h,t=border(p,x,y,z)
    sleeve=ease(110.,155.,X)*ease(22.,55.,105.-abs(U))
    ang=np.arctan2(U-2.,10.-V)
    d=np.sqrt((U-1.)**2+(V-10.)**2)
    # Palest on the lapels and cuffs, slightly bluer below the cape.
    c=ramp(z,[[599,136,205,192],[704,131,201,191],[810,127,197,188],[918,135,202,191],[966,145,208,196]])
    c=add(c,[7.,4.,3.],.77*sin(2.*t)+.59*sin(6.*t+.003*z))
    c=add(c,[9.,7.,10.],gauss((h-38.)/86.)*(1.-sleeve)*ease(129,103,X))
    c=layer(c,[123,195,183],.51*sleeve)
    # Sleeve lighting follows its own cuff-to-elbow frame. The main fold catches
    # light above the wrist and bends back toward the inside elbow.
    s=-S
    field=sleeve*ease(27.,42.,s)
    f=field*ease(17.,-12.,V)
    rr=ease(-44.,-1.,x)
    shift=(rr-.5)*3.
    q=s+shift
    ridge=np.interp(q,[30.,45.,52.,62.,77.,91.,110.,125.,150.],[.1,3.2,10.5,11.2,6.,-2.5,-13.5,-26.,-41.])
    width=np.interp(q,[30.,48.,58.,84.,111.,143.],[1.,10.,14.5,12.,6.,.93])
    d0=U-ridge
    bandlight=ease(width+4.3,width-1.75,abs(d0))
    crestf=ease(30.,54.,q)*ease(150.,125.,q)
    c=add(c,[18.,15.,12.],(bandlight*.79+.39*gauss(d0/(width+4.)))*crestf*f)
    c=layer(c,[82.,155.,144.],.38*gauss((d0+width+10.)/15.5)*ease(-width+3.,-width-4.,d0)*gauss((q-71.)/37.)*f)
    c=add(c,[-10.,-9.,-9.],(.93*gauss((d0-width-12.)/16.)+.4*gauss((d0+width+7.)/6.4))*crestf*f)
    c=add(c,[21.,19.,17.],area(U,s,20.,48.+shift,10.,14.,.73)*f)
    c=add(c,[11.,12.,8.],area(U,s,4.,115.,13.,32.,-1.5)*f)
    c=add(c,[-18.,-19.,-17.],area(U,s,-15.,44.,18.,4.4,-.13)*f)
    c=add(c,[14.,14.,12.],area(U,s,-14.,39.,15.,3.6,-.05)*f)
    # Diffuse falloff below cape. Match each side of the hem in the length frame.
    overhang=134.-.41*U-.0026*U**2
    distance=q-overhang
    c=layer(c,[68.,132.,133.],field*(.31*ease(-10.,3.,distance)+.16*ease(-29.,16.,distance)))
    c=layer(c,[62.,127.,120.],field*ease(-7.,-36.,U)*.205)
    # Reflected light and two slant folds across the back of the arm.
    back=field*ease(7.,31.,V)
    c=add(c,[14.,16.,13.],area(U,s,3.,83.,21.,29.,-.64)*back)
    c=add(c,[-23.,-23.,-17.],area(U,s,10.,55.,22.,7.,-.52)*back)
    c=add(c,[11.,15.,14.],area(U,s,10.,64.,23.,7.,-.6)*back)
    # Narrow dart down to the top of each welt and curved centre placket.
    waist=np.interp(z,[671.,697.,754.,845.],[71.,69.,63.,74.])
    dart=abs(X-waist)
    c=add(c,[-38,-36,-33],gauss(dart/.58)*front*ease(683.,694.,z)*ease(844.,804.,z)*.49)
    seam=np.interp(z,[615.,645.,671.,712.,752.,784.,800.],[-2.,-1.,5.12,9.4,9.7,6.85,1.5])
    V1=np.interp(z,[595.,608.,626.,640.,650.,655.,671.],[14.3,11.9,7.1,2.8,.28,1.86,5.12])
    V2=np.interp(z,[596.,610.,627.,641.,650.,661.],[-14.9,-12.4,-8.4,-4.2,-.72,2.45])
    turn=np.where(x<.08,x-V2,x-V1)
    dx=mix(x-seam,turn,ease(665.,651.,z))
    L=front*ease(809.,791.,z)
    c=layer(c,[46,129,126],L*gauss(dx/1.04)*.78)
    c=layer(c,[56,148,147],L*gauss((dx-1.5)/1.62)*.37)
    c=add(c,[16.,20.,20.],L*gauss((dx+2.0)/1.1))
    c=add(c,[-24,-22,-21],L*gauss((dx+4.)/.56)*.51)
    # Facing and V fold. The transition is under the cape at both shoulders.
    dist=z-798.
    fold=np.where(x>2.,.725,.684)
    outer=(abs(x-2.)-dist*fold)
    inner=abs(x-2.)-dist*.348
    w=front*ease(795.,817.,z)
    lapel=ease(-1.,.56,inner)*ease(1.2,-.72,outer)
    c=layer(c,[175,231,216],lapel*w*.71)
    c=layer(c,[46,113,113],w*gauss((outer-1.34)/2.12)*.53)
    c=layer(c,[215,244,219],w*gauss((outer+1.44)/1.34)*.51)
    c=layer(c,[67,144,141],w*gauss((inner-.8)/1.46)*.48)
    c=layer(c,[103,161,153],w*ease(1.,-3.,inner)*.53)
    # A double turn along the bottom of the jacket.
    body=(1.-sleeve)*ease(139.,123.,X)
    c=add(c,[-43,-46,-38],body*(.59*gauss((h-6.6)/.64)+.46*gauss((h-1.22)/1.28)))
    c=add(c,[13.,12.,11.],body*gauss((h-5.45)/.66))
    c=add(c,[-12,-15,-11],body*ease(659.,677.,z)*ease(694.,680.,z)*gauss((X-72.)/23.)*front)
    # Rib cuff follows each local forearm axis independently.
    cuff=ease(-29.5,-26.8,S)*sleeve
    ribs=cos(20*ang+.017*S)
    band=layer([148,213,201],[120,184,174],.56-.39*ribs+.12*cos(40*ang))
    band=add(band,[12.,13.,11.],gauss((S+24.)/1.18))
    band=add(band,[-34.,-41.,-35.],.61*gauss((S+.93)/.84))
    band=layer(band,[75.,151.,146.],ease(24.,18.8,d)*.47)
    c=layer(c,band,cuff)
    c=layer(c,[61.,130.,121.],gauss((S+28.)/1.3)*sleeve*.66)
    c=add(c,[7,8,6],gauss((S+31.)/2.6)*sleeve)
    c=add(c,[-36,-42,-38],gauss((abs(ang)-pi)/.033)*sleeve*.60)
    amb=layer([48.,117.,119.],[80.,144.,134.],sleeve)
    c=layer(c,amb,.36*ease(.068,.74,ao)+.17*ease(.04,.31,oc)+.087*ease(.1,.73,far))
    c=add(c,[8.,7.,8.],mix(nz,cos(ang+.4)*.26+nz*.37,sleeve))
    return fibers(c,z,x-.77*y,.66)
def skirt(a):
    p=a.p;x,y,z=a.P.T;nx,ny,nz=a.N.T
    h,t=border(p,x,y,z)
    oc,ao,far=a.ao.T
    # Match the fold valleys on five actual cross-sections.
    ang=np.rad2deg(np.arctan2(x-1.5,(-15.-y)/.665))
    bottom=np.array([-161.6,-136.,-114.4,-84.4,-42.4,-14.4,19.2,41.6,70.8,105.2,140.8,168.8])
    waist=np.array([-162.4,-139.6,-115.2,-78.,-35.6,-11.6,18.8,41.2,66.4,107.6,144.4,171.1])
    q=ease(483.,612.,z)
    k=np.searchsorted((bottom+waist)/2,ang)
    earlier=mix(bottom[k-1],waist[k-1],q)-360*(k==0)
    nxt=mix(bottom[k%12],waist[k%12],q)+360*(k==12)
    a1=ang-earlier;a2=nxt-ang
    dist=np.minimum(a1,a2)
    front=ease(.22,.89,cos(t))
    radius=np.sqrt((x-1.5)**2+((y+15.)/.665)**2)
    if 'rbase' not in p.params:
        Z=np.linspace(497.,604.,56)
        A,B=radial(p,[1.5,-15.],.665,Z,1080)
        bg=gaussian_filter1d(B,27,axis=1,mode='wrap')
        assert np.isfinite(bg).all()
        p.params['rbase']=bg
    bg=p.params['rbase'];i=np.clip(((z-497.)/(604.-497.)*55.+.5).astype(int),0,55)
    j=np.round((ang+180.)*3.).astype(int)%1080
    r=bg[i,j]+np.maximum(0.,497.-z)*.306-np.maximum(z-604.,0.)*.18
    val=radius-r
    fold=ease(-.8,-9.5,val)
    tube=np.sin(t)*nx-np.cos(t)*ny
    panel=np.cos(t)*nx+np.sin(t)*ny
    inner=ease(.13,-.62,tube)
    c=layer([81.,86.,74.],[100,101,90],.46+.26*cos(ang*.106+.4)+.12*front)
    c=add(c,[10.,8.,10.],.32*sin(2.*t)+.21*cos(5*t)+.47*np.sin(ang*.232))
    c=add(c,[16.,15.,14.],ease(.0,.63,panel)*.52+.34*gauss((a1-3.3)/1.27))
    c=layer(c,[42.,48.,41.],.54*fold+.34*ease(2.45,.08,dist)+.12*ease(-.05,-.34,panel))
    c=add(c,[-7.,-9.,-7.],gauss((h-3.6)/1.5)*.77)
    c=layer(c,[54,63,54],inner*.79)
    c=layer(c,[33.,39.,34.],.47*ease(.07,.65,ao)+.27*ease(.05,.44,oc)+.16*ease(.19,.66,far))
    c=add(c,[-7.,-7.,-6.],ease(532.,624.,z))
    pleat=ease(.43,.09,a1/np.maximum(3.,nxt-earlier))
    c=layer(c,[33.,45.,40.],.32*pleat*ease(.08,.5,tube)*ease(.1,1.8,dist))
    c=add(c,[8.,10.,9.],.81*gauss((a2-1.63)/1.57)*ease(.15,.41,tube))
    c=add(c,[-3.,1.,-1.],front)
    c=layer(c,[34.,43.,36.],.34*ease(562.,619.,z))
    return fibers(c,z,x+y,.56)


def details(a):
    p=a.p;x,y,z=a.P.T;mat=p.mat
    nx,ny,nz=a.N.T
    oc,ao,far=a.ao.T
    light=.66*nz+.25*nx-.45*ny
    shadow=[151.,120.,93.]
    if mat in ['Shirt','Stand','Collar']:
        c=layer([243,233,205],[255,252,235],.28+light*.49)
        if mat=='Collar':
            c=add(c,[11.,10.,8.],gauss((z-956.-.36*abs(x-3.))/1.6))
        if mat=='Stand':c=layer(c,[246,226,198],.19)
        if mat=='Shirt':c=layer(c,[199,226,207],.27)
        shadow=[173.,145.,129.]
    elif mat=='Tie':
        X=x-3.08
        c=layer([40.,135.,143.],[71.,179.,183.],.47+.35*light+.11*sin(X*.56+.02*z))
        c=add(c,[-19.,-30.,-25.],ease(6.,13.,abs(X))+.33*gauss((X+.9)/1.5))
        c=add(c,[33,39,33],gauss((X+4.68-.012*(z-851.))/2.15)*.51)
        c=add(c,[12,16,21],gauss((z-929.-.5*X)/5.)*.57)
        shadow=[29.,93.,112.]
    elif mat=='Pocket':
        X=np.where(x>0,x,abs(x)+4.8)
        v=abs(z-684.8-.047*(X-70))
        c=layer([115.,184.,180.],[162.,219.,204.],.58+light*.32+.1*sin(X*.16))
        bd=np.minimum(4.82-v,np.minimum(X-47.,98.8-X))
        c=layer(c,[61.,128.,122.],.84*ease(1.13,-.17,bd))
        c=add(c,[19,22,20],gauss((bd-1.43)/.71))
        shadow=[41.,89.,89.]
    elif mat=='Ribbon':
        X=abs(x-3.7);t=X*.787-(z-911.)*.617
        w=(z-917.)*.789+X*.619
        r=5.45+.11*t
        u=(w+.95)/np.maximum(2.,r)
        c=layer([239,234,193],[255,250,229],.55+.34*light)
        edge=np.minimum(1.-abs(u),.076*(83.-t))
        c=layer(c,[178,205,100],.85*ease(.36,.15,edge))
        c=layer(c,[116,155,79],.46*ease(.07,-.05,edge))
        c=add(c,[7.,14.,10.],gauss((edge-.38)/.13))
        c=add(c,[-10,-13,-12],gauss((u+.34)/.34)*ease(86,36,t))
        shadow=[115.,143.,60.]
    elif mat=='Buckle':
        c=layer([213,194,136],[255,252,217],.5+light*.56)
        c=add(c,[19.,24.,31.],gauss((light-.66)/.187))
        c=layer(c,[255.,255.,236.],.88*area(x,z,-9.,916.,9.5,1.35,.04))
        c=layer(c,[255,252,226],.73*area(x,z,29,895,4,2.5,1.2))
        c=layer(c,[149.,155.,73.],.47*ease(-.58,.33,ny)*ease(16,9,abs(z-913)))
        shadow=[144.,123.,68.]
    elif mat=='Brass':
        zz=772.53 if p.name=='Button15' else 717.31
        X=x+1.3;Y=z-zz
        r=np.sqrt(X**2+Y**2)/7.08
        c=layer([189.,133.,64.],[241.,210.,109.],.72+.22*nz+.32*nx)
        c=layer(c,[255,231,150],.91*gauss((r-.81)/.083))
        c=layer(c,[140,93,56],.92*ease(.945,1.034,r))
        c=layer(c,[254,247,191],.47*gauss((X+Y-2.)/1.58))
        c=add(c,[13.,22.,22.],.74*gauss((X+Y+5.)/1.04))
        c=layer(c,[255,255,227],spot(X,Y,-1.38,3.,1.94,1.09,.31,.51))
        shadow=[124.,84.,48.]
    else:raise ValueError(mat)
    return layer(c,shadow,.29*ease(.11,.71,ao)+.185*ease(.038,.47,oc))
def textile(a):
    if a.p.mat=='Cape':return cape(a)
    if a.p.mat=='Jacket':return suit(a)
    if a.p.mat=='Skirt':return skirt(a)
    return details(a)
def inspect(m,s='wear1'):
    frameset(m,s,[0,90,180,(-41,-13)],(792,722),(0,0,.727),.618,shade=.22)
    frameset(m,s+'top',[0,(-47,8),180,(43,-16)],(689,501),(0,-.038,.854),.325,shade=.22,subset=lambda p:sheet(p)=='Cloth')
    frameset(m,s+'nohood',[0,180],(780,650),(0.,0.,.73),.602,shade=.23,subset=lambda p:p.mat not in ['Cape','Buckle','Ribbon'] and sheet(p)=='Cloth')
if __name__=='__main__':
    m=Model.read('shapes');bake(m,'Cloth',textile);inspect(game_model(m=m))
