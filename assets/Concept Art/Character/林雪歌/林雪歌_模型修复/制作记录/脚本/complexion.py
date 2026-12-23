from ink import *
def skin(a):
    p=a.p;mat=p.mat
    V=(a.P-[.8,-15.,939.])/.286
    x,y,z=V.T;x=x.astype('f');y=y.astype('f');z=z.astype('f')
    l=abs(x)
    nx,ny,nz=a.NS.T
    oc,ao,ambient=a.ao.T
    if mat=='Mouth':
        c=layer([116,60,60],[191,97,76],ease(227.,214.,z))
        return c
    if mat=='Lips':
        c=layer([181,103,87],[153,84,72],ease(2,17,l))
        c=add(c,[15,17,12],area(x,z,4,220.4,4,1.7))
        return c
    front=ease(-50,-152,y)
    cheek=area(l,z,147,295,89,55,-.11)*front
    top=area(x,z,0,384,225,168)*front
    lower=area(x,z,0,228,139,107)*front
    c=layer([250,205,176],[255,220,194],.69*front+.26*lower)
    c=layer(c,[255,177,149],.38*cheek)
    c=layer(c,[252,174,156],.175*area(l,z,137,318,38,28,-.13)*front)
    c=add(c,[1.,5.,7.],lower*.61)
    jaw=ease(.04,-.59,nz)*ease(304.,198.,z)
    c=layer(c,[230,161,133],.34*jaw)
    # A soft warm contour where hair shades the upper face.
    contour=(.38*ease(.095,.54,ao)+.34*ease(.03,.56,oc))*(.74+.26*top)
    c=layer(c,[229,146,125],contour)
    c=layer(c,[250,173,147],.19*area(l,z,156,440,83,29,.035)*front)
    u=(l-128.)/65.8
    dz=z-378.4-3.2*u
    v=dz/np.where(dz>0,41.7-2.5*u,45.5+.86*u)
    radius=np.sqrt(u*u+v*v)
    c=layer(c,[218,140,121],.30*gauss((radius-1.)/.134)*front)
    c=layer(c,[222,151,124],.137*gauss((radius-1.02)/.34)*front*ease(0.,.9,v))
    # Three quiet oblique blush strokes, interrupted at the lower lash.
    for j in range(3):
        pos=131+j*8
        mark=area(l,z,pos,298+j*1.55,2.75,7.2,2.1)
        c=layer(c,[249,141,127],mark*.26*front)
    c=add(c,[4.,11.,12.],(spot(l,z,178.,303.,4.1,1.9,.31)*.84+spot(l,z,166.,299.,1.45,1.18,.45))*front)
    # Nose and bridge, a small stylized light plane, no photographic shadows.
    c=layer(c,[249,166,146],area(x,z,0.,292,47,32)*front*.37)
    c=layer(c,[223,143,124],front*area(x,z,-1.,278,12,7,-.2)*.19)
    c=layer(c,[255,238,230],front*(area(x,z,6.,305,24,28)*.4+spot(x,z,6,303,16.4,14.7,.185,-.31)*.48))
    c=layer(c,[255,245,229],front*spot(x,z,4.8,309.,5.9,3.35,.37,-.34)*.72)
    c=layer(c,[200,115,95],area(x,z,-.6,276,.94,4.0)*front*.83)
    c=layer(c,[242,150,135],area(x,z,0.,218.,28.,6.8)*front*.34)
    c=layer(c,[245,156,143],area(x,z,0.,211.,17.,4.3)*front*.27)
    c=layer(c,[255,236,216],area(x,z,3.,210.5,7.8,1.28)*front*.85)
    c=layer(c,[235,156,138],area(x,z,0.,203.,10.,2.55)*front*.22)
    c=add(c,[0.,3.,6.],area(x,z,0.,167.,65.,26.)*front)
    ear=(~np.isin(a.id,[2,899,872,873])).astype('f')
    earc=layer([255,211,179],[243,165,127],.26*area(l,z,247,337,54,92)+.65*ease(.1,.7,ao))
    earc=layer(earc,[218,122,101],(.52*ease(.14,.67,oc)+.12)*ease(-16,-46,y))
    earc=add(earc,[1.,11.,8.],area(l,z,277.,302.,30,21)*.7)
    # Concha and antihelix wrap with the actual ear rather than crossing the cheek.
    view=ease(1.,-9.,y-(l-286.)*.36)
    ax=(l-250.-.201*(z-334.))/28.25
    az=(z-334.)/34.
    r=np.sqrt(ax*ax+az*az)
    earc=layer(earc,[238,140,101],.33*view*ease(1.23,.776,r))
    earc=layer(earc,[203,112,78],.52*view*gauss((r-.969)/.054)*ease(-.8,.35,az+.23*ax))
    earc=layer(earc,[224,134,93],.28*view*area(l,z,242,343,14,26,-.58))
    ridge=( (l-243.+.17*(z-328.))/16.5 )**2 + ((z-328.)/24.5)**2
    earc=add(earc,[9.,20.,16.],view*gauss((ridge-.96)/.34)*ease(237.,259.,l))
    earc=layer(earc,[218,124,90],view*.39*area(l,z,240,306,13,1.95,.14))
    earc=add(earc,[6.,16.,22.],view*area(l,z,279,364,9,4,-.67)*.87)
    neck=layer([250,199,163],[210,138,109],.31*ease(-8,175,z)+.52*ease(.12,.69,ao)+.11*ease(-125.,70.,y))
    c=layer(c,earc,ear)
    fall=ease(161.,41.,z)*ease(-174.,-73.,y)*(a.id==899).astype('f')
    c=layer(c,neck,fall)
    c=layer(c,[222,147,125],np.isin(a.id,[872,873]).astype('f')*.46)
    return c
def eye(a):
    p=a.p;mat=p.mat
    x,y,z=((a.P-[.8,-15.,939.])/.286).T
    x=x.astype('f');z=z.astype('f');l=abs(x)
    u=(l-128.)/65.8;dz=z-378.4-3.2*u
    v=dz/np.where(dz>0,41.7-2.5*u,45.5+.86*u)
    rad=np.sqrt(u*u+v*v)
    if mat=='Iris':
        X=(a.u-.5)*2.;Y=(a.v-.5)*2.
        r=np.sqrt(X**2+Y**2)
        ang=np.arctan2(X,-Y)
        c=ramp(Y,[[-1,211,222,194],[-.84,184,209,187],[-.42,146,189,178],[.01,131,173,166],[.47,111,151,150],[.74,86,123,125],[1,71,99,103]])
        band=gauss((r-.69)/.23)*ease(.5,-.25,Y)
        fl=(sin(ang*27+.8*sin(ang*16))+.6*cos(ang*48+.6)+.5*cos(ang*17+1.85))
        c=add(c,[4.7,5.4,4.8],fl*band)
        c=layer(c,[80,121,119],.21*gauss((r-.49)/.06))
        c=layer(c,[219,235,204],.41*area(X,Y,-.1,-.66,.52,.19))
        pupil=np.sqrt(((Y-.06)/.389)**2+((X+.015)/.357)**2)
        pupilcol=layer([70,103,105],[109,151,145],ease(.49,-.3,Y))
        c=layer(c,pupilcol,ease(1.073,.941,pupil))
        c=layer(c,[68,102,103],gauss((pupil-1.)/.059)*.36)
        c=layer(c,[174,211,193],area(X,Y,-.04,-.31,.24,.112)*.36)
        rim=layer([73,93,94],[140,168,143],ease(.6,-.94,Y))
        c=layer(c,rim,ease(.877,.987,r))
        c=layer(c,[71,92,92],.46*ease(.941,.979,r)*ease(-1.,-.48,Y))
        c=layer(c,[74,85,90],.46*ease(.38,.74,v))
        c=layer(c,[232,236,220],.115*area(X,Y,.33,.48,.45,.31))
        c=layer(c,[251,251,242],.99*spot(X,Y,.301,.572,.154,.131,.055))
        c=layer(c,[255,255,246],.94*spot(X,Y,.453,.415,.047,.038,.14))
        c=layer(c,[246,251,219],.66*spot(X,Y,-.585,-.448,.088,.061,.12,.29)+.68*spot(X,Y,-.423,-.58,.035,.029,.21))
        c=layer(c,[243,250,224],.32*area(X,Y,.44,-.58,.15,.074,.29))
        c=add(c,[22,21,14],gauss((r-.793)/.023)*area(X,Y,-.10,-.79,.39,.16))
        return c
    if mat=='Sclera':
        c=layer([255,248,232],[247,217,202],ease(.65,1.03,rad)*.56)
        c=layer(c,[205,171,160],(.48*ease(.06,.9,v)+.22*ease(.864,1.08,rad)))
        c=layer(c,[174,132,119],.33*ease(.37,.66,v+.33*abs(u)))
        c=layer(c,[237,157,130],area(u,v,-1.,-.11,.18,.335)*.58)
        return c
    if mat=='Brow':
        return layer([113,167,165],[144,191,183],ease(32.,190.,l))
    if mat=='Lid':
        if '双眼皮' in p.name:return layer([202,136,108],[230,165,128],ease(82.,160.,l))
        if '下睫' in p.name:return layer([148,93,78],[203,128,102],ease(359.,332.,z))
        return layer([204,137,104],[143,92,77],ease(147.,188.,l))
    c=layer([91,67,61],[123,90,75],ease(390.,420.,z))
    c=layer(c,[122,86,69],ease(168.,213.,l)*.65)
    c=add(c,[25,25,19],area(l,z,134,420,24,7,.13))
    c=add(c,[13.,14.,12.],area(l,z,79,405,6,4,.36))
    return c
def shadowmap():
    # Symmetric front-space directional mask. Sample reflected U for light from -X.
    n=1024
    x,z=np.meshgrid((np.arange(n)+.5)/n*660.-330.,(1.-(np.arange(n)+.5)/n)*718.+100.)
    curve=(x/243.)*(.305+.12*gauss((z-179.)/61.))
    angle=.492+np.arcsin(np.clip(curve*1.84,-.991,.991))*.455
    angle-=.057*area(x,z,-137,389,99,62)
    angle+=.056*area(x,z,-110,303,70,45,.2)
    angle-=.094*area(x,z,-24,298,25,34,.04)
    angle+=.102*area(x,z,19,310,24,36,.24)
    angle-=.071*area(x,z,0.,256.,48.,23.)
    angle-=.033*area(x,z,-42.,211.,44.,11.)
    angle+=.03*area(x,z,4,165,41,21)
    angle-=.03*ease(421.,536.,z)
    t=np.clip(angle,0.,1.)
    Image.fromarray(np.round(t*65535.).astype('uint16')).save(T/'07_面部方向阴影_SDF.png')
if __name__=='__main__':
    m=Model.read('shapes')
    bake(m,'Face',skin);bake(m,'Eye',eye);shadowmap()
    frameset(game_model(m=m),'face1',[0,32,90,-22],(680,644),(.001,-.036,1.055),.221)
