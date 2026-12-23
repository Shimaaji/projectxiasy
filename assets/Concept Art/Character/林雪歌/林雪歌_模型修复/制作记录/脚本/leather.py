from ink import *
def legs(a):
    x,y,z=a.P.T;N=a.N;nx,ny,nz=N.T;X=abs(x)
    occ,ao,far=a.ao.T
    # Painted kneecap and a thin warm transition along the top of the sock.
    center=np.interp(z,[100,181,225,263,306,350,369,398,459,510],[95.,94.,91.,88.,83.,72.,68.,66.,65.,63.])
    side=X-center
    front=ease(.31,-.82,ny)
    c=ramp(z,[[120,238,183,143],[181,249,200,160],[238,250,204,169],[332,253,208,176],[380,250,198,163],[416,254,207,173],[467,246,197,156],[519,241,184,150],[580,236,179,146]])
    c=layer(c,[255,221,198],.54*gauss((side+3.4)/24.)*front)
    c=layer(c,[234,155,137],.24*area(side,z,-17.,392.,38.,42.)*front)
    c=layer(c,[254,225,204],.76*area(side,z,1.,394.,16.,23.,-.36)*front)
    c=layer(c,[255,230,218],.48*area(side,z,6.,390.,11.,13.,.41)*front)
    c=add(c,[1.,10.,12.],spot(side,z,5.,398.,6.2,3.8,.56,.52)*front)
    c=layer(c,[239,163,132],.26*area(side,z,3.,365.,19.,6.6,.24)*front)
    c=layer(c,[224,144,120],.21*area(side,z,2.,385.,31.,13.)*ease(.09,.8,ny))
    c=add(c,[9.,7.,11.],gauss((side+.11*(z-246.)-5.)/8.)*gauss((z-272.)/85.)*front*.58)
    c=layer(c,[216,133,105],.42*ease(188.,178.,z))
    c=layer(c,[184,132,99],.24*ease(-.46,-.92,ny)*ease(427,510,z)+.46*ease(.16,.82,ao))
    # The limited visible strip inside the closed school skirt is backed by a dark lining.
    short=layer([57,62,57],[70,80,71],.35+.31*nz)
    short=add(short,[-9,-9,-6],gauss((z-536.)/1.17))
    c=layer(c,short,ease(528.,529.,z))
    # The rolled band follows the native upper ring rather than a plane through the calf.
    sockmask=np.isin(a.id,[22,23,711,713]).astype('f')
    u=np.arctan2((X-95.)/23.,(13.1-y)/29.)
    st=(z-94.)+.81*cos(u*2.)
    top=178.+.85*sin(u)+.82*cos(3.*u+.5)
    rib=cos(u*28.+.41*sin(u*3.)+.016*st)
    rib2=cos(u*56.+.82*sin(u*3.)+.032*st)
    sock=layer([243,237,217],[255,251,237],.42-.39*ny+.18*nz)
    sock=add(sock,[6.,6.,5.],(.66*rib-.24*rib2)*ease(91,131,z)*(.77+.47*ease(148,167,z)))
    sock=layer(sock,[199,180,155],.37*gauss((top-z-6.8)/.9)+.23*gauss((top-z+.14)/1.5))
    sock=add(sock,[3.,5.,6.],gauss((top-z-4.9)/1.7))
    crease=gauss((st-3.1*sin(3*u+.77))/3.6)+.7*gauss((st-15.+2.6*sin(2.*u))/3.2)
    sock=layer(sock,[215,202,184],.32*crease)
    sock=add(sock,[12.,11.,9.],nz*.66)
    sock=layer(sock,[164,136,112],.38*ease(.08,.67,ao)+.24*ease(.014,.33,occ))
    return layer(c,sock,sockmask)
def hand(a):
    U,V,S=a.attr('掌坐标').T
    x,y,z=a.P.T
    oc,ao,far=a.ao.T
    c=layer([250,199,163],[255,220,187],ease(8.,-11.,V)*.76)
    c=layer(c,[251,166,139],.18*area(U,S,-15,24,12,23)+.12*area(U,S,23,42,15,9))
    c=layer(c,[226.,153.,126.],.42*ease(.06,.56,ao)+.18*ease(.03,.36,oc))
    c=layer(c,[248,159,137],.09*ease(60,75,S))
    u=a.u;v=a.v
    f=np.isin(a.id,[2,5,8,11,14])
    tip=np.isin(a.id,[4,7,10,13,16])
    j=np.clip((a.id-2)//3,0,4)
    center=np.where(j==0,.045,.125)
    t=(u-center+.5)%1.-.5
    end=np.array([55.2,90.36,97.52,88.91,78.88])[j]
    k=end-S
    c=layer(c,[248,175,154],.38*ease(11.,1.,k)*(f|tip))
    c=layer(c,[231,145,128],.20*(gauss((v-.363)/.036)+.57*gauss((v-.614)/.039))*f*ease(.12,.38,abs(t)))
    c=add(c,[4.,6.,5.],f*gauss((v-.39)/.076)*gauss(t/.21))
    # Small translucent nail beds on the dorsal side, separate at each fingertip.
    w=np.where(j==4,.094,.1)
    h=np.where(j==4,2.84,3.35)
    R=((abs(t)/w)**2.7+(abs(k-4.64)/h)**2.7)**(1./2.7)
    nail=ease(1.06,.9,R)*f
    c=layer(c,[214,134,112],.56*gauss((R-.958)/.128)*f)
    nailc=layer([246,179,167],[255,215,196],ease(8.,2.,k)*.65)
    nailc=layer(nailc,[255,235,215],ease(3.06,1.87,k)*.81)
    nailc=add(nailc,[12,21,19],area(t,k,-.04,4.2,.023,1.22))
    c=layer(c,nailc,nail)
    return c
def shoe(a):
    p=a.p;mat=p.mat;U,V=a.u,a.v
    x,y,z=a.P.T;X=abs(x)
    nx,ny,nz=a.N.T
    nx=nx*np.sign(x)
    oc,ao,far=a.ao.T
    light=nx*.34-ny*.53+nz*.72
    if mat=='Sole':
        roof=10.7+np.interp(y,[-124,-112,-101,-67,-58,-38,-20,1,18,45,66],[2.7,.75,0,0,.17,4,10,15.5,18,19.1,19.4])
        h=roof-z
        c=layer([68,52,45],[103,78,59],.47+.32*light)
        c=add(c,[14.,12.,8.],.74*gauss((h-2.3)/.67))
        c=add(c,[-24,-19,-13],gauss((h-3.7)/.72)+.42*gauss((h-9)/1.1))
        c=layer(c,[58.,48.,44.],.73*ease(-.37,-.82,nz))
        c=add(c,[5.,4.,3.],(sin(h*3.4)*.4+.51*cos(y*1.77))*ease(2.,7.,h))
    elif mat=='Welt':
        c=layer([104,68,43],[188,140,92],.47+.28*light+.19*nz)
        c=layer(c,[219,182,127],.82*ease(.61,1.,nz)*ease(.58,.75,cos(2*pi*V*39.)))
    else:
        c=layer([126,83,53],[163,114,73],sat(.49+light*.49))
        c=add(c,[10.,11.,9.],gauss((z-39.)/16.)*.39+.33*sin(2.*pi*U))
        if mat=='Leather':
            c=add(c,[-17.,-14.,-12.],gauss((V-.564)/.028)+.8*gauss((V-.092)/.023))
            c=layer(c,[68.,51.,42.],.81*ease(.64,.8,V))
            c=add(c,[14.,12.,9.],gauss((V-.525)/.019))
            c=add(c,[39.,32.,25.],gauss((V-.12)/.012)*ease(.1,.31,cos(U*pi*2*93)))
            # Broken broad reflections over the toe, with a small hot centre.
            highlight=area(X,y,102.,-96.,18.,5.1,.26)+.66*area(X,y,80.,-93.,5.1,9.1,.45)
            c=layer(c,[229,176,122],highlight*ease(23.,36.,z)*.66)
            c=add(c,[42.,42.,37.],area(X,y,105.,-94.6,5.2,1.43,.42)*ease(23.,36.,z))
            c=add(c,[15.,14.,9.],gauss((x-np.sign(x)*112.)/9.)*ease(-46.,35.,y))
            c=add(c,[-20.,-16.,-12.],.83*gauss((abs(U-.5)-.101)/.0035)*ease(.13,.25,V))
        elif mat=='Keeper':
            L=np.minimum(V,1.-V)
            c=add(c,[9.,7.,5.],gauss((V-.68)/.18))
            c=layer(c,[86,55,38],ease(.133,.036,L)*.81)
            c=add(c,[32.,29.,25.],gauss((L-.18)/.027)*ease(-.54,.34,cos(2*pi*U*18)))
            c=add(c,[19.,21.,16.],area(U,V,.694,.51,.114,.29))
            c=layer(c,[91,60,44],.64*spot(U,V,.5,.51,.133,.123,.22))
            c=layer(c,[76,48,37],.71*spot(U,V,.5,.563,.118,.064,.22))
        elif mat=='Tongue':
            c=layer(c,[124,78,50],.19)
            if '鞋舌' in p.name:
                c=add(c,[26.,23.,18.],gauss((V-.931)/.017)*ease(-.45,.23,cos(2*pi*U*14)))
                c=add(c,[-31.,-22.,-16.],gauss((V-.977)/.026))
                c=add(c,[23.,23.,18.],area(U,V,.56,.798,.203,.061))
            else:c=add(c,[16.,14.,12.],sin(U*2*pi*4)*.62)
        c=add(c,[-4,-2,-2],sin(x*2.6+z*3.2)*cos(y*1.42)*.62)
    c=layer(c,[59.,39.,35.],.48*ease(.08,.71,ao)+.24*ease(.02,.31,oc))
    return c
def lower(a):
    if a.p.mat=='Hand':return hand(a)
    if a.p.mat=='Legs':return legs(a)
    return shoe(a)
def inspect(m):
    frameset(m,'shoes2',[0,90,(-29,26),(155,4)],(520,482),(.095,-.022,.089),.218,shade=.21,subset=lambda p:sheet(p)=='Lower')
    frameset(m,'hands2',[0,70,(-57,-24),(153,13)],(475,420),(.275,.006,.583),.152,shade=.27)
    frameset(m,'cast2',[0,90,180,-32],(668,1194),(0.,0.,.612),1.313,shade=.24)
if __name__=='__main__':
    m=Model.read('shapes')
    bake(m,'Lower',lower)
    inspect(game_model(m=m))