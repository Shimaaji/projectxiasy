from ink import *
def locks(a):
    p=a.p;m=p.mat
    ao,am,al=a.ao.T
    if m in ('Band','HairTie'):
        return add(full(a.P,[130,75,53] if m=='Band' else [177,110,87]),[50,38,24],a.N[:,2]-.85*am)
    x,y,z=a.attr('HeadCoord').T
    t=a.attr('RootTip')[:,0]
    n=a.N;ns=a.NS
    flow=a.attr('Flow')
    ax=abs(x)
    zone=p.params['zone'];detail=p.params.get('detail')
    front=ease(-14,-177,y)
    c=ramp(z,[(0,232,183,157),(113,239,201,179),(235,245,211,189),(352,231,192,172),(440,205,161,142),(508,220,175,154),(608,232,190,169),(714,239,202,180),(835,238,202,182),(940,226,185,166),(990,218,176,153),(1000,230,189,166)])
    if zone=='cap':
        q=np.arctan2(x,y+29.)
        q+=.16*cos(3*q+.4)*ease(726,455,z)+.04*sin(4*q+2.4*t)
        q+=.035*sin(z/133.)+.064*cos(5*q)*ease(795,526,z)
        phase=q*22.+.6*sin(q*9)
        shell=ease(890,982,z)
        c=add(c,[3,7,9],cos(3*q+1.3)*.6)
        c=add(c,[-9,-14,-12],ease(573,480,z))
        bandz=902.+27*cos(q)+9*cos(3*q)-5*cos(q*11.)+15*sin(q)**2
        bandw=12.6
    elif zone=='front':
        q=np.arctan2(x,1064.-z)
        q+=.096*sin(4.*q+.07)*ease(644,909,z)-.13*sin(4*q)*ease(704,494,z)
        phase=31*q+.57*sin(11*q)+.9*sin(4*q+.3)
        phase+=1.5*sin(z*.019)*ease(711,573,z)*ease(106,153,ax)
        c=add(c,[3.,1.,.6],front)
        c=layer(c,[255,211,182],.68*ease(716,550,z)*ease(221,126,ax))
        bandz=761.+119.*(np.maximum(ax,3.)/172)**1.69-5.*cos(.034*x)
        bandw=16.7
    elif zone=='tuft':
        q=np.sqrt((z-591.)**2+(x-273.)**2*.98)+.17*(y-79.)
        phase=q*.211+sin(.087*q)*.46+.26*sin(t*8.9)
        c=add(c,[3.,4.,2.],(n[:,2]+.4)*.53)
        c=add(c,[-13.,-19.,-14.],gauss((x-291)/25))
        bandz=700.-.66*(x-340.);bandw=6.8
    else:
        cx=183.+36*ease(439,592,z)+11.*gauss((z-153.)/78)
        cy=-93.-37*ease(440,595,z)-28.*gauss((z-16.)/71)
        q=np.arctan2(ax-cx,-(y-cy))+.39*sin(z*.0126-.8)+.002*z+.16*cos(z*.016)+1.5
        phase=12.*q+1.25*sin(3*q)+.5*sin(2*q+.006*z)
        c=layer(c,[190,152,134],.52*ease(255,497,z)*ease(822,688,z))
        c=layer(c,[218,148,150],(.52+.36*sin(.013*z))*gauss((sin(q)-.37)/.314)*.58)
        c=layer(c,[255,222,193],.32*gauss((sin(q-.13)-.68)/.44)*ease(558,203,z))
        bandz=188.+.81*(ax-216.);bandw=27.
    if detail:
        phase=10.8*a.u+2.6*t+sin(t*pi*3)
        c=add(c,[8,6,4],.67)
    recordpass(a,'色块与发梢过渡',c)
    # Broad sections with thin irregular warm edge strokes.
    wobble=sin(phase*2.79+1.3)*.22+cos(phase*.75+t*2)*.36
    s=phase+wobble+.15*sin(phase*5.15+t*6.2)
    d=np.cos(s)
    factor=.86-.57*ease(697,572,z)*ease(79,156,ax) if zone=='front' else .84 if zone=='tuft' else 1.
    broad=.59*cos(s)+.22*cos(phase*.55+1.4)+.19*sin(2*phase+.75)
    element=gauss((1+d)/.078)
    pencil=gauss((1+cos(s+.26))/.052)
    c=add(c,[10.,10.6,10.],broad*factor)
    c=add(c,[-13.,-16.,-13.],element*factor*(.35+.27*cos(s*.39+5*t)))
    c=add(c,[8.,8.,7.],pencil*factor*(.73+.27*sin(.55*s+t*9)))
    c=add(c,[2.6,2.5,2.6],sin(phase*5.37+.4*cos(phase*1.8))*.6+sin(phase*8.71+t*8.)*.4)
    recordpass(a,'深浅发丝与细笔触',c)
    # Fan-shaped crown glow, warm beige with a pink band crossing the locks.
    if zone in ('cap','front'):
        c=layer(c,[207,137,153],.19*gauss((z-941-38*cos(x*.011))/31))
        if zone=='front':
            c=add(c,[-16,-17,-11],gauss(x/38.)*ease(838,918,z))
    recordpass(a,'发根和分缝',c)
    k=(bandz-z+3.5*sin(s*.75)+2.6*sin(phase*1.85+1.1)+1.9*sin(3.32*phase))/bandw
    st=ease(1.28,.67,abs(k+.19*sin(s*1.3)))+gauss(k*.67)*.47
    shine=st*(.27+.22*ease(-.73,.41,cos(s+.55))+.06*cos(3*phase+1.4))
    if zone=='long':shine*=.27
    if zone=='tuft':shine*=.54
    c=layer(c,[255,192,191],shine)
    c=layer(c,[255,227,189],.31*st*gauss((k+.33)/.66)*ease(.36,.93,sin(.56*phase)))
    c=layer(c,[255,225,195],gauss((k-.68)/.33)*ease(.68,.94,sin(3*phase+.27))*.38)
    recordpass(a,'粉金高光',c)
    # The soft color break also follows the actual sculpted ridges.
    lateral=unit(np.cross(ns,flow))
    diff=((n-ns)*lateral).sum(1)
    c=add(c,[13.,14.,13.],np.clip(diff*1.6,-1.,1.))
    c=add(c,[-21.,-23.,-22.],ease(.05,.68,ao))
    c=add(c,[-24.,-27.,-24.],ease(.06,.62,am))
    c=add(c,[-11.,-11.,-12.],ease(.24,.78,al))
    c=layer(c,[227,144,151],.14*ease(.62,.93,abs(ns[:,0]))*ease(645,819,z))
    # Small color steps follow the underlying hair planes.
    c=add(c,[-6.,-6.,-4.],.34+.68*ease(125,260,ax)*ease(468,648,z))
    if zone in ('cap','long'):
        c=add(c,[11.,9.,5.],ease(612,771,z)*ease(158,213,ax)*ease(31,-43,y))
    if zone=='cap':
        c=layer(c,[151,119,90],.19*ease(747,978,z)*ease(-88,31,y))
        c=layer(c,[253,178,164],.115*ease(711,468,z))
    if zone=='front' and not detail:
        c=layer(c,[189,150,117],.37*ease(847,918,z)*gauss((ax-40)/57.)*ease(-214,-276,y))
    return c
if __name__=='__main__':
    m=Model.read('glaze')
    bake(m,'Hair',locks)
    frameset(m,'syq_head',angles=[0,90,180,(-29,6)],center=(0,-.015,1.021),size=(678,653),scale=.397,shade=.26)

