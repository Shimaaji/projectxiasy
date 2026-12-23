from ink import *
# All motifs below are drawn on the local surface, no decals in screen space.
def stroke(x,y,a,b,w,soft=.35):
    dx=b[0]-a[0];dy=b[1]-a[1]
    t=sat(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy))
    return ease(w+soft,w-soft,np.sqrt((x-a[0]-dx*t)**2+(y-a[1]-dy*t)**2))
def skin(a):
    p=a.p;N=a.N;x,y,z=a.P.T
    ao,am,al=a.ao.T
    if p.mat=='Neck':
        c=ramp(z,[(927,216,139,117),(945,242,177,149),(961,247,183,155),(980,233,155,136),(1003,205,123,109)])
        c=add(c,[-13,-22,-20],sat(am*1.28))
        return c
    x,y,z=a.attr('HeadCoord').T
    r=abs(x);fg=ease(-22,-150,y)
    c=ramp(z,[(400,243,172,145),(435,255,207,186),(515,255,212,190),(567,255,207,185),(611,255,205,184),(695,251,193,168),(745,242,176,156),(930,228,152,131)])
    c=layer(c,[249,178,154],sat(ao*1.1+am*.48)*.44)
    c=layer(c,[224,144,119],.52*ease(645,830,z)+.33*ease(185,225,r))
    recordpass(a,'肤色与下颌过渡',c)
    ear=ease(175,205,r)*ease(-91,-34,y)*area(r,z,231,568,66,87)
    c=layer(c,[250,157,130],ear)
    c=add(c,[10,24,27],ear*(N[:,1]*-.7+N[:,2]*.2)-ear*ao)
    recordpass(a,'耳朵与耳廓',c)
    c=layer(c,[244,136,109],area(r,z,145,595,48,50)*fg*.43)
    c=layer(c,[244,143,123],area(r,z,100,629,64,19)*fg*.52)
    c=layer(c,[206,106,81],area(r,z,111,616,73,13)*fg*.38)
    c=layer(c,[255,159,142],area(r,z,105,567,70,15)*fg*.26)
    recordpass(a,'上眼影与下睑',c)
    c=layer(c,[255,136,127],area(r,z,105,541,60,38,skew=.084)*fg*.36)
    recordpass(a,'双颊红晕',c)
    for j in range(6):
        x0=80+j*9.15+sin(j*2)*1.2
        z0=541+3.3*cos(j*5.1)
        m=stroke(r,z,(x0-3.8,z0-9+j%3),(x0+4.8,z0+10-j%2),.51,.64)
        c=layer(c,[251,139,119],m*fg*(.37-.019*j))
    recordpass(a,'腮红排线',c)
    # Fine crescent along lower eyelid and a warm lid return.
    arc=569+.0021*(r-102)**2
    c=layer(c,[199,97,74],fg*gauss((z-arc)/1.36)*area(r,z,107,570,52,13)*.64)
    c=layer(c,[255,235,201],area(r,z,107,564,21,2.)*fg*.60)
    recordpass(a,'下眼缘与反光',c)
    c=layer(c,[246,149,116],area(x,z,0,529,18,13)*fg*.36)
    c=layer(c,[216,105,79],area(x,z,-2.4,522,2.2,5.4)*fg*.86)
    c=layer(c,[255,226,202],spot(x,z,6.9,540,7.,9.,.32)*fg*.41)
    c=layer(c,[255,251,233],spot(x,z,5.4,535,1.6,1.15,.26)*fg*.62)
    recordpass(a,'鼻尖与高光',c)
    c=layer(c,[239,147,125],area(x,z,0,471,46,12)*fg*.31)
    c=layer(c,[255,232,211],area(x,z,2,458,13,1.9)*fg*.73)
    c=layer(c,[255,251,239],spot(x,z,2,458,4.6,.92,.36)*fg)
    c=layer(c,[175,69,50],area(r,z,40,482,5.4,3.2)*fg*.93)
    recordpass(a,'唇色与映光',c)
    # Oral occlusion continues into the original deep cavity.
    floor=468+.0092*r*r
    ceil=483+.0014*r*r
    oral=(p.params['chart'][a.idx[:,0]//4])
    inner=np.isin(oral,[6,7]).astype('f')
    lip=fg*ease(45,38,r)*ease(floor-2.,floor+.3,z)*ease(ceil+2.,ceil,z)
    c=layer(c,[199,87,64],lip*.89)
    c=layer(c,[126,53,40],np.maximum(inner,lip*ease(-218,-207,y)))
    c=layer(c,[241,138,120],inner*ease(34,17,r)*ease(481,477.5,z)*ease(469,471,z)*.84)
    return c
def rabbit_pin(a):
    p=a.p;x,y,z=a.attr('PinLocal').T
    if p.mat=='PinMetal':return add(full(a.P,[148,99,71]),[60,71,64],a.N[:,2]*.6)
    d=p.params;ear=d['pin']=='ear'
    c=ramp(y, [(-14,255,240,215),(-8,255,234,208),(0,245,216,185),(8,225,178,148),(19,206,158,135)])
    X=x-d['pinx'];Z=z-d['pinz'];b=d['pinrot']
    u=(X*cos(b)-Z*sin(b))/d['rx'];v=(X*sin(b)+Z*cos(b))/d['rz']
    r=np.sqrt(u*u+v*v)
    front=ease(5.,-4.,y-(7 if ear else 0))
    c=layer(c,[255,247,225],front*.66*gauss((r-.86)/.082))
    c=layer(c,[211,158,122],front*.6*gauss((r-.979)/.025))
    recordpass(a,'象牙白与滚边',c)
    if ear:
        pink=ramp(v,[(-.76,247,145,114),(-.03,255,173,144),(.52,255,183,150),(.72,245,144,115)])
        oval=spot(u,v,0.,-.09,.434,.72,.052)*front
        c=layer(c,pink,oval)
        c=layer(c,[250,146,119],spot(u,v,-.19,.2,.157,.4,.17)*oval*.5)
        return c
    u=abs(x)
    c=layer(c,[242,170,135],front*area(u,z,31,-6,10,7)*.4)
    c=layer(c,[172,106,69],front*spot(u,z,20,4.35,3.43,5.54,.10))
    c=layer(c,[255,199,147],front*spot(u,z,20.,7.1,1.4,1.27,.24)*.46)
    recordpass(a,'眼睛与脸颊',c)
    for a0,b0 in [((-4,-6),(6,-17)),((5.6,-5.5),(-5.1,-16.4))]:
        c=layer(c,[240,128,97],front*stroke(x,z,a0,b0,1.04,.46))
    for a0,b0 in [((24,-6),(36,-3)),((24,-10),(34,-13))]:
        c=layer(c,[251,154,119],front*stroke(u,z,a0,b0,1.15,.44))
    return c

def eyes(a):
    m=a.p.mat
    if m.startswith('Pin'):return rabbit_pin(a)
    x0,y,z=a.attr('HeadCoord').T
    x=abs(x0);ao,am,al=a.ao.T
    if m=='Iris':
        u=(x-95)/30.5;v=(z-597.8)/32.6
        r=np.sqrt(u*u+v*v)
        theta=np.arctan2(v,u)
        c=ramp(v,[(-1.,213,163,106),(-.79,190,150,92),(-.54,166,139,87),(-.21,129,113,69),(.0,104,98,54),(.23,89,84,45),(.42,64,61,33),(.7,49,40,25),(1.,57,39,28)])
        c=add(c,[18.,17.,7.],gauss((r-.77)/.2)*gauss((v+.34)/.63)*.74)
        edge=ease(.818,1.,r)
        c=layer(c,[88,60,34],edge*(.89-.42*ease(-.4,-.88,v)))
        c=layer(c,[72,46,34],ease(.952,.992,r)*.88)
        c=layer(c,[216,173,105],area(u,v,-.26,-.52,.29,.47)*.43)
        c=layer(c,[203,168,102],area(u,v,.41,-.47,.28,.34)*.27)
        radial=ease(.19,.48,r)*ease(.92,.72,r)*ease(.25,-.35,v)
        fibril=(sin(39*theta+2.*r)+sin(63*theta-r*3.)+sin(22.*theta+3.0)+sin(14*theta-r*2.5))*.25
        c=add(c,[19,17,12],fibril*radial)
        recordpass(a,'榛绿渐变与虹膜纹',c)
        c=layer(c,[68,56,31],spot(u,v,0,.059,.39,.425,.21)*.77)
        c=layer(c,[54,44,28],spot(u,v,0,.057,.308,.33,.056)*.97)
        c=layer(c,[112,88,43],area(u,v,0,-.235,.22,.1)*.25)
        recordpass(a,'瞳孔与下缘',c)
        # Both lenses catch the same softbox to the upper right.
        u=u*np.sign(x0)
        c=layer(c,[250,204,169],area(u,v,.208,.45,.17,.17)*.32)
        c=layer(c,[255,215,190],spot(u,v,.21,.445,.117,.106,.067))
        c=layer(c,[255,242,218],spot(u,v,.198,.465,.072,.067,.15)*.88)
        c=layer(c,[248,198,146],spot(u,v,-.476,-.453,.052,.039,.19)*.82)
        c=layer(c,[244,201,141],spot(u,v,-.585,-.362,.026,.022,.27)*.56)
        return c
    if m=='Sclera':
        c=ramp(z,[(550,255,227,201),(574,255,242,222),(591,255,241,225),(605,241,216,196),(620,199,160,142),(640,202,156,140)])
        return layer(c,[221,154,137],sat(ease(66,48,x)+ease(137,163,x)+am*.62)*.71)
    if m=='Lash':
        c=ramp(z,[(565,132,63,45),(587,76,40,33),(607,66,39,29),(625,72,43,32),(639,112,64,39)])
        return layer(c,[164,92,56],area(x,z,143,621,21,4.3,-.45)*.68+area(x,z,125,629,5,1.6,-.34)*.88)
    if m=='Lid':return layer(full(a.P,[190,97,76]),[232,143,121],.48+ease(107,151,x)*.27)
    if m=='Brow':return layer(full(a.P,[150,93,62]),[207,148,112],.3+ease(113,158,x)*.48)
    if m=='Tongue':return ramp(z,[(445,182,66,51),(461,252,164,137),(473,254,188,160),(492,138,53,44)])
    if m=='Teeth':
        c=ramp(z,[(458,239,184,158),(471,255,229,210),(474,255,242,231),(478,255,242,227),(483,248,205,187),(491,175,86,67)])
        return layer(c,[165,77,57],sat(ao*.235+ease(27,43,x)*.69))
    if m=='LipLine':return layer(full(a.P,[156,61,38]),[203,111,81],ease(42,16,x)*.69)
    raise KeyError(m)
if __name__=='__main__':
    m=Model.read('glaze')
    for tag in sys.argv[1:]:bake(m,tag,skin if tag=='Face' else eyes)
    frameset(m,'syq_eyes',angles=[0,32,70,(-23,12)],center=(0,-.043,1.047),size=(626,534),scale=.228,shade=.23)

