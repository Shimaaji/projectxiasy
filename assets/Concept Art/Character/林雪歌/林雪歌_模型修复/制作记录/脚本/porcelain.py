from ink import *
tone={
 'Cap':(0,-2,3),'Fringe1':(-2,0,3),'Fringe2':(0,2,1),'Fringe3':(10,7,8),'Fringe4':(9,6,7),'Fringe6':(-9,-4,-3),'Fringe7':(-2,0,-2),
 'Wisp1':(8,4,9),'Wisp2':(16,8,9),'Wisp3':(-6,0,3),'SideL':(0,2,2),'SideR':(3,3,5),'N10':(3,0,6),'N8':(-12,-3,-3),'N13':(-5,-1,0),
 'Curl0':(4,2,4),'Curl1':(-4,-2,0),'Curl2':(-10,-6,-3),'Curl3':(-3,-1,1),'Curl4':(-11,-6,-5),'TieIn':(-10,-3,-2)}
def snow(a,x,y,z):
    nx,ny,nz=a.N.T
    c=ramp(z,[[708,252,234,211],[824,255,246,232],[908,255,249,238],[1000,255,241,228]])
    c=layer(c,[196,165,160],.62*ease(-.92,.0,ny)*ease(.34,-.62,nx))
    c=layer(c,[246,214,200],.88*ease(-.84,.44,ny))
    c=layer(c,[255,249,228],ease(.03,.82,nz)*.9)
    c=layer(c,[255,255,251],ease(-.3,-.91,ny)*(.21+.42*gauss((z-882+(.42*(x-215)))/30.)))
    c=layer(c,[196,145,138],ease(.045,.68,a.ao[:,1])*.52)
    if a.p.mat=='SnowBase':c=layer(c,[156,126,114],.52)
    return c
def brush(x,z,front,a):
    # Broken shell-pink sheen on three adjoining bangs, designed in head space.
    mid=619.+.093*x+.00112*x**2+4.*sin(.03*x)
    u=x+.35*(z-620.)+11.*sin(.021*x)
    k=z-mid
    m=ease(-112.,-50.,u)*ease(222.,162.,u)*front
    h=12.+10.*tri(.026*u+.1)+3.5*(tri(.079*u+.4)-.5)
    h+=10.*gauss((u-16.)/3.33)+7.*gauss((u-122.)/3.4)
    # Open intervals between pointed islands to let the cool undercolour show.
    j=1.-ease(.74,1.,tri(.024*u+.51))*.82
    j*=1.-.84*gauss((u-67.)/4.)-.56*gauss((u+39.)/3.)
    b=ease(h+2.,h-2.,abs(k-3.1*sin(u*.16)))*m
    strength=.50*j+.26
    glow=gauss(k/39.)*m*.36
    c=layer(a,[248,205,238],glow+b*strength*.69)
    c=layer(c,[255,239,248],(.26*gauss((k-4.)/10.)+.17*ease(12.,3.,abs(k+6.*tri(.076*u))))*b*j)
    small=(spot(u,k,98.,-22.,2.5,4.,.27)+spot(u,k,-6.,-23.,4.,4.5,.18)+spot(u,k,-68.,-10.,2.6,7.2,.3)+spot(u,k,158.,31.,2.6,6.2,.31))
    return layer(c,[255,233,251],.6*small*front)
def hair(a):
    p=a.p
    x,y,z=((a.P-col([.8,-15.,939.]))/.286).T
    if p.mat in ['Snow','SnowBase']:return snow(a,x,y,z)
    tag=p.params['tag']
    nx,ny,nz=a.NS.T;H=a.N
    ao0,ao,far=a.ao.T
    t=a.attr('发根到发梢')[:,0]
    angle=a.attr('绕轴');w=np.arctan2(angle[:,1],angle[:,0])
    radial=unit(a.attr('Radial'))
    fr=tag.startswith('Fringe') or tag=='Wisp2'
    tail=p.group.startswith('05')
    curl=tag.startswith('Curl')
    cw=ease(.5,.95,lens(angle))
    face=ease(-106.,-213.,y)*ease(.35,-.61,ny)
    # Icy turquoise, cool reflected warmth near the ends, light tips.
    c=ramp(z,[[0,156,204,202],[92,165,210,205],[254,154,205,201],[365,142,197,194],[491,144,202,198],[620,161,214,210],[790,177,223,220],[880,179,221,221],[980,191,226,227]])
    c+=col(tone.get(tag,(0,0,0)))
    c=layer(c,[201,230,229],(.33*ease(-42.,172.,x)+.17*ease(-.3,.87,nz))*ease(140,575,z))
    rim=ease(.76,.19,(a.N*radial).sum(-1))
    shape=(H*a.NS).sum(-1)
    valley=ease(.81,.97,shape)
    boost=.65*gauss((z-613.)/215.)+.39
    c=layer(c,[107,178,177],rim*.11*boost)
    if fr:
        c=layer(c,[247,206,178],.69*ease(567.,323.,z)*ease(214.,99.,abs(x))*ease(-148,-233,y))
        c=layer(c,[242,201,192],.19*ease(517.,312.,z)*ease(325.,257.,abs(x))*face)
        c=add(c,[12,7,10],gauss((z-657.)/171.)*ease(-.16,-.72,ny))
    elif tag=='Cap':
        c=layer(c,[114,176,178],.44*ease(460.,225.,z))
        c=layer(c,[191,190,219],.29*area(x,z,240.,588.,137.,127.,.41)*ease(67.,-122.,y))
    elif tail:
        c=layer(c,[122,181,180],.14*ease(.32,-.22,nz))
        c=layer(c,[203,225,235],.32*ease(378.,558.,x))
        c=layer(c,[130,181,179],.49*ease(390.,216.,x)*ease(815.,402.,z))
    # Silky texture follows the guide frame through bends.
    freq=21 if tag=='Cap' else 13 if tag in ['TailCore','EntireTail'] else 6 if fr or curl else 4
    fine=freq*w+.91*sin(3.*w+.3+t)
    v=.52*sin(fine)+.32*sin(2.*fine+1.8)+.26*sin(fine*3.-t)+.13*cos(fine*5.)
    hairshine=(.6+.4*gauss((z-640)/91.))*cw*ease(.18,.8,abs((radial*a.NS).sum(1)))
    c=add(c,[6.1,4.8,4.1],v*hairshine)
    glint=gauss((1.-cos(fine*1.-.31))/.08)*ease(.23,.79,sin(3*w+.75))*gauss((t-.39)/.21)
    c=add(c,[12.,11.,12.],glint*hairshine)
    # Violet-blue accents on a few outside crests and on individual hooks.
    if tag in ['Fringe1','Wisp1','Wisp3']:
        c=layer(c,[216,180,227],(.81*area(x,z,-288,760,132,182)+.59*area(x,z,-366,417,38,141))*ease(-.65,.0,nz))
    if tag=='Fringe7':c=layer(c,[237,218,212],.27*ease(.77,1.,t))
    if tag in ['SideL','SideR','N21','N22']:c=layer(c,[188,205,225],.49*ease(243.,69.,z))
    if tag in ['TailCore','EntireTail']:
        edge=ease(400,560,x)
        c=layer(c,[211,185,231],(.21+.58*ease(.16,.95,nx))*edge*gauss((z-547)/164.))
        c=layer(c,[216,204,232],.35*ease(470.,535.,x)*ease(420.,262.,z))
        c=layer(c,[211,187,223],.65*ease(128.,25.,z))
        c=layer(c,[140,198,195],.4*ease(131.,174.,y)*ease(160.,390.,z))
    if curl:
        accent={'Curl0':.46,'Curl1':.57,'Curl2':.68,'Curl3':.84,'Curl4':.77}[tag]
        c=layer(c,[217,188,229],accent*(.33*ease(.32,.91,t)+.67*ease(.67,.96,t)+.39*ease(.13,.81,-nz)*ease(.29,.78,t)))
        c=add(c,[19,14,20],.51*gauss((t-.65)/.19)*ease(-.23,.68,ny*-1))
    # Graded cavities under the part and folds, bounded to avoid dark pits.
    w0=ease(.032,.71,ao)*.41+ease(.08,.93,far)*.16+ease(.046,.45,ao0)*.17
    if '交接柔化' in p.attrs:
        link=a.attr('交接柔化')[:,0]
        if curl:link=np.maximum(link,ease(.61,.18,t))
        else:link=np.maximum(link,ease(185.,314.,z)*ease(482.,373.,z)*.77)
        w0=mix(w0,.155+w0*.205,link*.85)
        c=layer(c,[154,207,204],.38*link)
    c=layer(c,[85,154,160],w0)
    c=add(c,[-7,-11,-7],(1.-valley)*ease(.01,.29,ao))
    c=add(c,[7,8,9],np.maximum(0,-ny*.41+nz*.56+nx*.19)*ease(.49,.05,ao))
    if fr:
        band=face*ease(-193.,-284.,y)*ease(576.,606.,z)
        c=brush(x,z,band,c)
        if tag=='Wisp2':c=layer(c,[219,235,234],.44)
        if tag=='Fringe2':
            # Short broken highlight on the far side of the parting.
            bk=636.-.40*(x+194.)
            q=x-.53*(z-636.)
            c=layer(c,[239,228,239],.38*ease(1.,.17,abs((z-bk)/13.))*ease(-280.,-243.,q)*ease(-130.,-211.,q)*tri(q*.032))
    return c
if __name__=='__main__':
    m=Model.read('dressed')
    for tag in ['Hair','Pony','Extra']:bake(m,tag,hair)
    mm=game_model(m=m)
    frameset(mm,'hair1',[0,90,180,-32],(680,650),(.033,0.,1.078),.343)
    frameset(mm,'hair1front',[0],(1118,1070),(.033,0.,1.077),.326,aa=3,cols=1)
