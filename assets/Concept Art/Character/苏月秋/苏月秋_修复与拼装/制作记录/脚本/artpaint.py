from fabric import *
from waterbox import SWATCH
@lru_cache(6)
def image(name):
    if isinstance(name,int):return np.asarray(ref(name))
    return np.asarray(Image.open(D/(name+'UV.png')).convert('RGB'))
def folio(a):
    p=a.p;m=p.mat;x,y,z=a.P.T
    ao,am,al=a.ao.T
    if m=='Elastic':
        v=a.attr('ElasticV')[:,0]
        c=full(a.P,[39,36,31])
        c=add(c,[6,6,5],cos(.78*x+.9*z)*sin(.96*x-.71*z))
        c=add(c,[18,16,12],gauss((abs(v)-.81)/.055))
        c=add(c,[-11,-12,-10],ease(.85,1.,abs(v)))
        return add(c,[-9,-9,-9],ao)
    if m=='Grommet':
        t=a.N@np.array([-.34,-.25,.53])
        return ramp(t,[(-.7,84,56,26),(-.32,150,104,52),(-.1,219,176,107),(.14,159,106,59),(.21,197,151,95),(.42,251,216,154),(.69,151,93,45)])
    if m=='DarkSnap':return full(a.P,[27,26,23])
    u,v,h=a.attr('Local').T
    w,d,t=p.params['half']
    if m=='Artwork':
        src=lookup(image('Folio'),.5+x/(1050.*2330./3130.),.5+(z-500.)/1050.)
        art=lookup(image(7),(.5+u/(2*w))*(510./750.)+125./750.,(.5+v/(2*d))*.765+.116)
        valid=(src.mean(1)>13)&(src[:,0]<185)
        c=layer(art,src,.56*valid)
        recordpass(a,'封面笔触',c)
        # The straps themselves are solid geometry. Remove the scanned strap shadows beneath them.
        skip=ease(32.,17.,np.minimum(abs(z-171.),abs(z-818.)))
        c=layer(c,[33,65,72],skip)
        c=layer(c,[32,59,61],ease(.89,.24,h/t))
        c=add(c,[3,4,4],sin(.092*x+.071*z)*.31)
        return add(c,[-19,-22,-18],am*.55+ao*.47)
    if m=='BackBoard':
        c=add(full(a.P,[58,89,77]),[4.,4.,3.],sin(.074*u+.061*v)+.38*sin(.22*v-.37*u))
        c=add(c,[-12,-13,-12],gauss((np.maximum(abs(u)/w,abs(v)/d)-.978)/.011))
        return add(c,[-16,-19,-17],am*.55+ao*.5)
    h0=p.params['index']
    base=[[232,207,173],[230,206,178],[252,238,206],[228,187,140],[164,116,82],[232,221,191],[241,212,165],[172,135,101]][h0]
    c=full(a.P,base)
    r=np.minimum(w-abs(u),d-abs(v))
    c=add(c,[21,18,15],.27*sin(.013*u+.024*v+1.4*h0)+.2*sin(.023*u-.017*v)+.21*cos(.09*u+.05*v))
    c=layer(c,[163,122,82],ease(8,0,r)*.46)
    c=add(c,[14,14,13],gauss((h-t*.5)/.54))
    return add(c,[-42,-41,-37],ao*.31+am*.39)
def wooden(a):
    m=a.p.mat
    x,y,z=a.attr('PaintCoord').T;ao,am,al=a.ao.T
    if m in ('Hinge','Barrel','Rivet'):
        n=a.N
        k=-.23*n[:,0]-.5*n[:,1]+n[:,2]*.78
        c=ramp(k,[(-1,102,50,19),(-.64,155,95,35),(-.47,201,133,44),(-.27,233,177,81),(.06,157,85,22),(.27,195,119,36),(.45,251,195,103),(.58,245,178,76),(.72,167,105,34),(1,242,186,83)])
        if m=='Rivet':c=add(c,[27,34,32],1.)
        return add(c,[-33,-27,-18],ao*.9)
    if m=='Mixing':
        u=x/778.+.5;v=(y-44.)/264.
        tripo=lookup(image('paletteLid'),.075+u*.841,1.-.82+v*.694)
        art=lookup(image(8),(158.+u*482.)/800.,1.-(250.-v*137.)/533.)
        c=layer(tripo,art,.47)
        recordpass(a,'调色区混色',c)
        return add(c,[-30,-32,-29],ao*.55)
    if m=='Porcelain':
        c=full(a.P,[232,211,184])
        src=lookup(image('palette'),.5+x/900.,.5+(y+170.)/405.)
        c=layer(c,src,ease(-274,-293,y)*.85)
        return add(c,[-29,-27,-24],ao*.55)
    if m=='PaintWell':
        j=a.p.params['index'];xx,yy=a.p.params['center']
        u=(x-xx)/65.;v=(y-yy)/103.
        p,q=j%10,j//10
        # Scan and drawing are registered per pan: Tripo merged two adjacent troughs.
        sx=[95,161,225,289,353,415,476,537,600,665] if q==0 else [94,162,229,293,355,416,478,539,601,667]
        src=lookup(image('palette'),(sx[p]+u*53.)/750.,1.-((94. if not q else 206.)-v*75.)/338.)
        art=lookup(image(8),(177.7+p*49.1+u*41.)/800.,1.-(320.2+q*55.8-v*38.7)/533.)
        c=full(a.P,SWATCH[j])
        c=layer(c,src,.38 if j!=11 else 0.)
        c=layer(c,art,.69 if j!=11 else .86)
        c=add(c,[15,14,9],gauss((v+.33)/.16)*.61+sin(u*11+v*18.)*.24)
        recordpass(a,'颜料与混色纹理',c)
        ring=ease(64.8,68.1,z)
        c=layer(c,[235,207,169],ring*.58)
        c=layer(c,[254,247,215],ease(68.,70.55,z)*.48)
        c=layer(c,[235,209,180],ease(64.5,64.2,z))
        c=add(c,[-38,-41,-39],gauss((z-65.7)/.9)*.56)
        return add(c,[-25,-23,-19],ao*.44)
    front=not a.p.params.get('hinge',False)
    v=y+176 if front else y-176
    w=.61*sin(v*.36+sin(.012*x)+z*.44)+.37*sin(.26*z-.24*v+.027*x)+.34*sin(1.02*v-.043*x+.69*z)
    c=add(full(a.P,[134,67,32]),[16,13,10],w)
    c=add(c,[20,17,12],.53*sin(.024*x+.043*v)+.3*sin(x*.032+z*.072))
    up=ease(60,77,z) if front else ease(-20,-7,z)
    diff=np.minimum(426.-abs(x),169.-abs(v))
    lip=gauss((diff-9.)/4.21)+gauss((diff-27.)/3.8)
    c=add(c,[40,33,16],up*(.53+.43*lip))
    c=add(c,[-49,-38,-24],ease(25,38,diff)*up)
    if front:
        c=layer(c,[235,132,41],area(x,v,125,-155.,31.,7.)*up*.95)
        c=layer(c,[167,164,133],area(x,v,-189,-158.,22.,8.)*up*.95)
    else:
        wood=lookup(image('paletteWood'),.5+x/900.,.5-(y-170.)/405.)
        c=layer(c,wood,ease(-53,-67,z)*ease(11.,18.,diff)*.73)
    if m=='LipWood':c=layer(c,[118,60,32],.6)
    return add(c,[-39,-31,-23],ao*.48+.45*am)
if __name__=='__main__':
    if 'F' in sys.argv:
        m=Model.read('canvases')
        bake(m,'Folio',folio)
        frameset(m,'folio3',angles=[0,90,180,(-32,12)],size=(449,554),center=(0,0,.502),scale=1.09,shade=.23)
    if 'A' in sys.argv:
        m=Model.read('watercolor')
        bake(m,'Paint',wooden)
        frameset(m,'water3',angles=[(0,45),(90,9),(180,18),(-31,32)],size=(649,469),center=(0,-.04,.139),scale=.756,shade=.29)

