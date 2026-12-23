from fabric import *
from wear import placebag
def felt(a):
    p=a.p;m=p.mat;ao,am,al=a.ao.T
    x,y,z=a.P.T
    if m=='BunEye':
        return add(full(a.P,[62,43,23]),[34,30,24],ease(.25,.93,a.N[:,2])*.64)
    if m=='BunNose':return add(full(a.P,[251,102,22]),[18,21,12],a.N[:,2])
    raw=lookup(rgb('k'),a.u,a.v)
    r,g,b=raw.T
    keep=(a.id<500)&(r>g+1)&(g>b-8)&(r>98)
    if m=='BunCharm':
        c=ramp(z,[(125,224,203,173),(167,249,235,210),(211,227,202,178),(289,251,239,223),(377,255,244,226),(456,246,233,215)])
        c=layer(c,raw,.25*keep)
        recordpass(a,'绒球底色',c)
        c=layer(c,[248,148,134],sat((r-g-25.)*.028)*keep*ease(308,351,z))
        c=layer(c,[234,201,179],.62*area(x,z,-329,245,26,17,-.47)*ease(-326,-359,y))
    else:
        c=ramp(z,[(740,135,85,55),(797,162,105,65),(852,173,114,71),(915,166,105,61),(987,170,113,69)])
        c=layer(c,raw,.19*keep)
        recordpass(a,'棕色绒布',c)
        # Transfer the orange pigment and the original insets on the two ear meshes.
        orange=ease(165.,207.,r)*ease(85,21,b)*ease(44,82,r-g)*keep
        if m=='BunFace':
            orange=np.maximum(orange,area(x,z,57,853,8,13,.15)*ease(-111,-160,y))
            pink=ease(162,194,r)*ease(77,111,b)*keep*ease(874,911,z)
            c=layer(c,[248,153,121],pink)
            c=layer(c,[103,59,36],stroke(x,z,(136,804),(131,798),.91,.93)*ease(-141.,-165.,y))
            c=layer(c,[103,59,36],stroke(x,z,(136,804),(142,798),.91,.93)*ease(-141.,-159.,y))
        c=layer(c,[255,107,15],orange)
    recordpass(a,'耳朵与颜料',c)
    fuzz=.36*sin(x*.54+sin(y*.491)*2+z*.46)+.37*sin(y*.553+cos(z*.54+.38*x)-x*.45)+.39*sin(z*.48+sin(x*.53+y*.39)*1.54)
    c=add(c,[9.,9.,8.],.82*fuzz+a.N[:,2]*.82)
    c=add(c,[-43,-40,-35],ao*.35+am*.48+al*.27)
    return c
@lru_cache(4)
def highcolor(az=0):return np.asarray(Image.open(D/('high_k-col'+str(az)+'.png')).convert('RGB'))
def canvas(a):
    p=a.p;x,y,z=a.P.T
    ao,am,al=a.ao.T
    nx,ny,nz=a.N.T
    m=p.mat
    c=ramp(z,[(0,38,56,38),(220,44,66,45),(483,42,63,44),(735,48,69,48),(947,61,78,57)])
    if m in ('BagMain','BagPocket'):
        u=x*.76+z*.79+3.5*cos(.036*x+y*.01)+y*.5
        v=x*.83-z*.73
        az=cos(u*.047+sin(v*.018))+cos(u*.16-.067*v)*.38+sin(u*.36+cos(.022*v))*.27
        c=add(c,[3.1,2.8,2.5],az)
        c=layer(c,[112,114,51],ease(.52,1.28,az)*.124*ease(-.85,.11,cos(.043*v+.016*u)))
        c=layer(c,[35,70,66],gauss((u%128-90.)/17.)*.28)
        recordpass(a,'绿帆布斜纹',c)
        # Calibrated high scan samples on the green cloth only.
        q=lookup(highcolor(),.5+(x-10.)/1080.,.5+(z-500.)/1080.)
        valid=(q[:,1]>q[:,0]+7)&(q[:,1]>q[:,2]+5)&(q[:,1]<108)
        c=layer(c,q,sat(-ny)*valid*.17)
        recordpass(a,'高模颜色与笔触',c)
        if m=='BagPocket':
            a0,b0,h=a.attr('Local').T
            c=add(c,[7,8,9],.44+gauss((z-361.)/53)*.52)
            c=add(c,[-15,-19,-14],gauss((z-307.)/14.)*ease(-.58,-.95,ny))
            c=add(c,[12,12,8],gauss((abs(a0)-246.)/3.)+gauss((abs(b0)-163.)/3.))
        if m=='BagMain':
            c=add(c,[-7,-9,-6],ease(.44,.96,ny))
            c=add(c,[9,11,7],ease(668,782,z))
    if m=='BagSide':
        h=p.params['lip']
        c=add(c,[9,13,10],gauss((z-h+14)/17))
        c=add(c,[-10,-13,-12],gauss((z-h+34)/3))
        c=add(c,[-14,-17,-12],ease(.7,.84,a.v))
    if m=='Piping':c=add(c,[18,18,11],.72+nz*.18)
    if m in ('BagStrap','Webbing'):
        if 'StrapU' in p.attrs:
            u=abs(a.attr('StrapU')[:,0]);v=a.attr('StrapV')[:,0]
            c=add(c,[12,13,9],ease(.68,.83,u))
            c=add(c,[-18,-19,-14],gauss((u-.65)/.083))
            c=add(c,[19,20,13],gauss((u-.71)/.041)*ease(.2,.57,sin(300.*v)))
            c=add(c,[-6,-8,-6],ease(.05,-.4,nz))
        elif m=='BagStrap':
            raw=lookup(rgb('k'),a.u,a.v)
            c=layer(c,raw,(raw[:,1]>raw[:,0]+9)*(a.id<500)*.35)
            c=add(c,[11,13,10],ease(.56,.9,abs(nx)))
        else:c=add(c,[-9,-11,-9],.6)
    if m=='ZipBed':c=full(a.P,[23,36,21])
    if m=='TeethZip':
        c=add(full(a.P,[53,72,51]),[21,23,18],sin(a.v*(144 if '前袋' in p.name else 560)*pi)*.49)
    c=add(c,[1.,1.,1.],cloth_grain(a)*1.21)
    return add(c,[-19,-23,-19],ao*.41+am*.75+al*.33)

def paint(a):
    p=a.p;m=p.mat
    if m.startswith('Bun'):return felt(a)
    if m in ['Nickel','Pull','Buckle']:
        n=a.N
        h=n[:,0]*.56-n[:,1]*.29+n[:,2]*.78
        c=ramp(h,[(-1.,129,106,91),(-.64,218,197,171),(-.26,143,121,98),(-.08,223,205,185),(.08,250,239,217),(.3,183,166,150),(.44,164,146,121),(.61,228,213,188),(.78,255,243,222),(1.,193,175,159)])
        if m=='Pull':
            x,y,z=a.attr('Local').T
            r=np.sqrt((x/8.1)**2+((y+1)/p.params['half'][1])**2)
            c=add(c,[54,51,46],gauss((r-.81)/.105))
            c=add(c,[-28,-29,-26],gauss((r-.68)/.083))
        return add(c,[-50,-47,-42],a.ao[:,1])
    if m=='Ruler':
        x,y,z=a.attr('Local').T
        c=full(a.P,[209,194,171])
        c=add(c,[5.,5.,5.],sin(y*1.6+x*2+sin(z*.022))+.4*cos(x*.16+y*.48))
        k=z-156.
        lines=(gauss((((k+3)%6.)-3)/.68)*ease(44.,47.,abs(y))+gauss((((k+15)%30.)-15)/.8)*ease(37.,40.,abs(y)))
        c=layer(c,[102,85,70],lines*.72*ease(16.,19.,abs(x)))
        c=layer(c,[142,112,79],gauss((abs(y)-53)/1.2))
        return add(c,[-40,-41,-37],a.ao[:,1])
    return canvas(a)
if __name__=='__main__':
    m=Model.read('bag3')
    bake(m,'Bag',paint)
    w=placebag(m,False)
    w.save('bagview')
    frameset(w,'ktex3',angles=[0,90,180,(-27,11)],size=(584,622),center=(0,0,.5),scale=1.081,shade=.38)
    x=Model(Model.read('skin'),placebag(m,True));x.save('carryview')
    frameset(x,'bagfit3',angles=[0,90,180,(-32,5)],size=(577,580),center=(0,.041,.807),scale=.633,shade=.19)

