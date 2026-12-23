from fabric import *
def limbs(a):
    p=a.p;m=p.mat;ao,am,al=a.ao.T
    x,y,z=a.P.T;x=abs(x)
    c=lookup(rgb('b'),a.u,a.v);I=c.mean(1)
    if m=='Leg':
        front=ease(.05,-.8,a.N[:,1])
        r=ramp(z,[(155,246,180,154),(195,247,193,169),(282,250,201,179),(341,251,193,171),(369,250,184,161),(403,255,202,179),(441,249,195,172),(470,241,179,155),(521,205,137,119),(660,236,175,149)])
        use=(I>128.)&(c[:,0]-c[:,1]>21.)
        r=layer(r,c,.37*use)
        recordpass(a,'肤色与纵向渐变',r)
        r=layer(r,[245,138,121],area(x,z,74,361,32,23)*front*.34)
        r=layer(r,[255,220,193],area(x,z,64,382,11,13)*front*.34)
        r=layer(r,[245,155,125],gauss((z-362.)/13.)*ease(0.,.83,a.N[:,1])*.52)
        r=layer(r,[231,148,127],.24*gauss((z-271.)/41.)*ease(.15,.89,a.N[:,1]))
        r=layer(r,[193,118,101],ease(447.,462.,z+.16*(x-62.))*.39)
        r=layer(r,[188,107,91],ease(190,179,z)*.54)
        return add(r,[-21,-28,-22],am*.38+ao*.51)
    if m=='Hand':
        r=full(a.P,[254,198,174])
        use=(I>130)&(a.id==2)&(c[:,0]-c[:,1]>24.)
        r=layer(r,c,.34*use)
        r=layer(r,[247,149,128],ease(635,552,z)*.57)
        r=layer(r,[233,142,119],ease(616,648,z)*.63)
        r=layer(r,[247,137,119],gauss((z-596.-.46*(x-282.))/6.)*.19)
        recordpass(a,'指尖与指节暖色',r)
        for x0,z0,sk in [(266,576,-.045),(302,562,-.42),(318,565,-.50),(329,576,-.64),(330,598,-.94)]:
            X=x-sk*(z-z0)
            r=layer(r,[247,132,112],area(X,z,x0,z0,6.6,9.3)*.57)
            n=spot(X,z,x0,z0,3.15,4.6,.22)*ease(-.16,-.78,a.N[:,1])
            r=layer(r,[255,211,190],n*.86)
            r=layer(r,[255,242,216],n*area(X,z,x0-1,z0+.6,.8,2.4))
        return add(r,[-15,-28,-26],.81*ao+.58*am)
    if m=='Sock':
        r=full(a.P,[248,235,210])
        u=np.arctan2(x-94,-y+45);s=u*25
        r=layer(r,c,ease(150.,195.,I)*(a.id==9)*.43*ease(77.,40.,y)*ease(172.,155.,z))
        r=add(r,[-7.,-6.,-5.],ease(50,87,y)*ease(152,108,z))
        r=add(r,[-8,-8,-7],cos(s-.5)*.36)
        recordpass(a,'袜子底色与织纹',r)
        r=add(r,[-40,-35,-28],gauss((cos(s)+1)/.26)*ease(144,181,z)*.68)
        r=add(r,[-38,-38,-28],gauss((z-179.-1.4*cos(u*3.))/1.55)*.61)
        r=add(r,[-31,-28,-23],ease(117,76,z)*.47-.52*a.N[:,2])
        r=add(r,[-22,-23,-21],ao*.75+am*.66)
        return r

    if m=='Leather':
        u=x-91.
        sole=13.1+14.6*ease(-42,87,y)
        r=full(a.P,[54,45,35])
        r=add(r,[1.,.89,.82],np.where((I<116.)&(I>9.)&(a.id<500),I-38.,0.)*(.83-.49*ease(3.,66.,y)))
        inside=(I>115.)&(y>10)&(a.N[:,2]>.02)&(a.id<500)
        r=layer(r,[133,100,76],inside*.56*ease(70.,85.,z))
        r=layer(r,[47,39,31],ease(sole+.67,sole-.82,z)*.86)
        r=add(r,[-22,-17,-13],gauss((z-sole-.65)/.83))
        r=add(r,[29,26,16],gauss((z-sole+1.4)/.85)*.61)
        r=layer(r,[37,32,25],ease(5.,1.,z))
        recordpass(a,'鞋底与外沿',r)
        q=ease(-31.,-40.,y)*ease(20.,34.,z)
        r=layer(r,[145,93,52],q*gauss((z-38.-.19*(y+68)+.012*u*u)/1.38)*.38)
        r=layer(r,[231,166,102],q*area(u,z,-14.,37.,9.,1.4,.22)*.75)
        r=layer(r,[128,85,58],q*area(u,z,15.,37.,6.,1.,-.21)*.49)
        r=add(r,[46,34,27],gauss((u+11.)/13.)*gauss((y+45.)/9.)*ease(.54,.89,a.N[:,2])*.6)
        r=add(r,[41,28,20],ease(.68,.97,abs(a.N[:,0]))*gauss((z-37.-.18*y)/6.)*.42)
        r=add(r,[33.,26.,17.],gauss((z-48.-.09*(y-34.))/1.7)*ease(.69,.87,abs(a.N[:,0]))*ease(71.,13.,y)*.36)
        recordpass(a,'鞋面金色映光',r)
        strap=y+.014*u*u
        r=add(r,[-28,-23,-16],ease(48,59,z)*(gauss((strap+26.6)/.82)+gauss((strap+8.3)/.76)))
        r=add(r,[26,21,13],ease(52,64,z)*(gauss((strap+24.7)/.93)+gauss((strap+10.2)/.94)))
        r=add(r,[35,23,14],area(u,strap,11.,-19.,6.,6.)*.76)
        return add(r,[-18,-13,-10],ao+am*.51)
    raise KeyError(m)
if __name__=='__main__':
    m=Model.read('model')
    bake(m,'Lower',limbs)
    frameset(m,'body5',angles=[0,90,180],size=(611,1010),center=(0,0,.596),scale=1.244,cols=3,shade=.2)
    frameset(m,'shoe5',angles=[(0,10),(85,8),(-40,26)],size=(508,352),center=(0,0,.095),scale=.219,cols=3,shade=.25)

