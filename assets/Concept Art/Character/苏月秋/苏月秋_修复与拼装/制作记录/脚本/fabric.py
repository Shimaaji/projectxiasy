from portrait import *
@lru_cache(4)
def rgb(src):return np.asarray(tex(src))
def lookup(arr,u,v):
    h,w=arr.shape[:2]
    return cv2.remap(arr,np.ascontiguousarray(np.column_stack([u*w-.5,(1.-v)*h-.5]).astype('f').reshape(-1,1,2)[:32760]),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0].astype('f') if len(u)<=32760 else np.vstack([lookup(arr,u[k:k+32000],v[k:k+32000]) for k in range(0,len(u),32000)])
def cloth_grain(a):
    x,y,z=a.P.T
    return ((sin(x*2.65+y*1.65+sin(z*4.2))*.43+sin(y*3.4-x*1.55+cos(z*3.8))*.28)+.33*sin(3.65*z+cos(4.76*x+2.97*y)*1.32))*1.85
def fleece(a):
    x,y,z=a.P.T;ao,am,al=a.ao.T
    # Scalloped shearling with short tufts following the underlying fur surface.
    n=a.N;ns=a.NS
    c=full(a.P,[249,223,193])
    tuft=.36*sin(x*.72+sin(y*.622)*2+z*.42)+.36*sin(y*.69+cos(z*.54+1.1*x)-x*.49)+.38*sin(z*.93+sin(x*.73+y*.68)*1.7)
    c=add(c,[21,21,18],(n[:,2]-ns[:,2])*.94+tuft*.31+.19*ns[:,2])
    c=layer(c,[255,237,210],ease(.16,.49,tuft)*.46)
    c=layer(c,[229,195,163],ease(-.33,-.68,tuft)*.34)
    recordpass(a,'绒粒与毛领边缘',c)
    c=add(c,[-23,-34,-32],am*.75+ao*.47+ease(879,735,z)*.2)
    return c
def knit(a):
    x,y,z=a.P.T;ax=abs(x);q=a.id
    ao,am,al=a.ao.T
    raw=lookup(rgb('b'),a.u,a.v)
    I=raw.mean(1)
    # Reject UV remainders inside the repaired underarm, neck and cuffs.
    keep=(q<500)&(I>114)&(raw[:,2]>36)&(np.ptp(raw,1)<185)
    keep&=~((z>839)&(y>50)&(ax<86)&((raw[:,0]-raw[:,1]>44)|(I<151)))
    keep|=(q<500)&(ax>97)&(z<733)&(I>90)
    color=raw-I[:,None]
    base=col([211.,187.,161.])
    c=base+(I[:,None]-182.)*1.18+(color-col([22.,0.,-22.]))*1.28
    c+=col([7.2,6.6,4.])
    rib=(-x-1.1+.42*sin(z*.052+x*.13))*.459
    repeat=gauss((cos(rib)-1)/.346)
    plain=add(full(a.P,[213.,185.,151.]),[-15,-15,-15],repeat)
    plain=add(plain,[4.6,4.2,4.1],sin(rib-.39)*.61+.65*cos(.095*x+y*.17))
    # Rejoin to the surrounding stripes. The cuff and opening return to the inside.
    plain=layer(plain,[175,146,122],(q==620)*.91)
    plain=layer(plain,[207,180,157],np.isin(q,[500,501,502,503])*.65)
    back=ease(824,868,z)*ease(16,48,y)*ease(110,75,ax)
    c=layer(plain,c,keep.astype('f')*(1.-back))
    # Increase definition on the original dabs of paint.
    change=np.max(abs(color-col([22.,0.,-22.])),axis=1)
    paint=ease(7,42,change)*keep.astype('f')*ease(839,745,z)
    if hasattr(a,'sink'):
        # Separating the original stains needs a local estimate of yarn value, not just desaturation.
        # Estimate it on the actual folded surface so UV borders do not interrupt the clean pass.
        from scipy.spatial import cKDTree
        if not hasattr(a.p,'knit_support'):
            tri=np.repeat(a.p.params['split'],6,axis=0)
            bary=np.tile([[.1,.1],[.1,.8],[.8,.1],[.45,.45],[.1,.45],[.45,.1]],(len(tri)//6,1))
            sample=Point(a.p,tri,bary)
            cloth=lookup(rgb('b'),sample.u,sample.v)
            val=cloth.mean(1)
            valid=(sample.id<500)&(val>114)&(np.max(np.abs(cloth-val[:,None]-col([27.5,.5,-28.])),axis=1)<5.7)
            tree=cKDTree(np.c_[sample.P[valid],sample.NS[valid]*4])
            a.p.knit_support=tree,val[valid]
        tree,vals=a.p.knit_support
        diff=np.max(abs(color-col([27.5,.5,-28.])),axis=1)
        clean=ease(841.,757.,z)*keep.astype('f')*ease(1.6,5.5,diff)
        mask=clean>.0005
        d,idx=tree.query(np.c_[a.P[mask],a.NS[mask]*4],k=12,workers=6)
        w=1./(.5+d*d)
        light=(vals[idx]*w).sum(1)/w.sum(1)
        tone=I.copy()
        tone[mask]+=((light-I[mask])*ease(3.,9.,diff[mask]))
        cleanbase=full(a.P,[225.3,194.2,157.3])
        cleanbase=add(cleanbase,[1.,1.,1.],(tone-182.)*1.18+.48*sin(z*.096+x*.59))
        cleanbase=add(cleanbase,[5.,4.5,6.],paint)
        recordpass(a,'原针织纹理与折面',layer(c,cleanbase,clean))
    # Dry edges on the irregular flecks, retaining the positions in the source.
    fleck=sin(.6*z+.8*x+.3*y)+.55*sin(1.42*z-2.44*x)+.26*sin(5.9*x-3.54*z+y*.43)
    c=add(c,color-col([22.,0.,-22.]),paint*(.32+.12*fleck))
    c=add(c,[-7.,-7.,-6.],paint*gauss((change-27.+3.5*fleck)/8.))
    c=add(c,[9.,9.,10.],paint*gauss((change-38.-3.*fleck)/8.))
    # Ribbed knit continues through the center seams and the newly fitted shoulder.
    c=add(c,[-6.6,-6.4,-5.8],(1.-paint)*gauss((cos(rib+sin(z*.51)*.095)+1)/.19)*ease(141,115,ax)*ease(770,910,z)*ease(20,57,y))
    recordpass(a,'颜料笔触与干笔边缘',c)
    c=layer(c,[229,206,182],ease(821,912,z)*.11)
    c=add(c,[1,1,1],cloth_grain(a))
    # Stitches in the ribbing and pocket binding.
    h=sin(z*1.5-x*.7+sin(y*.4))
    c=add(c,[3.2,3.4,3.2],h*gauss((z-558.)/15))
    recordpass(a,'针织纹理与缝线',c)
    c=add(c,[-26,-31,-27],am*.69+ao*.52)
    c=add(c,[5.,4.5,6.],1.-paint)
    return c
def vest(a):
    x,y,z=a.P.T;ax=abs(x);m=a.p.mat;ao,am,al=a.ao.T
    s=(x*.87+y*.39)*.7+.28*sin(z*.044)
    c=ramp(z,[(610,112,114,82),(643,119,121,88),(653,96,99,73),(728,116,120,94),(803,131,135,103),(861,127,128,95),(914,118,116,87)])
    c=add(c,[13,13,12],.29*cos(.076*x+.019*z)+.23*sin(.05*y+.086*z)+.34*sin(x*.102-sin(z*.066))+a.N[:,2]*.42)
    c=add(c,[5,5,5],sin(x*.41+.065*z+sin(y*.1))*.23)
    # Subtle diagonal changes of tone and knit direction along the vest folds.
    warp=x+.28*(z-701.)+2.3*cos(z*.045+x*.061)
    shading=.42*sin(.11*warp)+.29*cos(.067*warp-.086*z)+.29*cos(.115*warp+.032*z)
    c=add(c,[10.,11.,10.],np.tanh(1.48*shading)*ease(638.,679.,z)*ease(890.,835.,z))
    c=add(c,[1.8,1.9,1.65],sin(x*2.24+sin(z*2.7))*ease(642,660,z))
    recordpass(a,'橄榄底纹与褶皱',c)
    brim=gauss((z-643.)/1.15)+gauss((z-614.)/1.65)
    c=add(c,[-32,-31,-24],brim)
    t0=np.arctan2(x*1.5,-y)
    b=gauss((cos(t0*50+.62)+1)/.24)
    c=add(c,[-29,-26,-21],b*ease(644,639,z))
    c=add(c,[12,13,11],gauss((cos(t0*50+1.41)+1)/.37)*ease(643,638,z))
    if m=='Rib':
        r=(ax*.49+z*.127)
        c=full(a.P,[133,133,99])
        c=add(c,[10.,10.,8.],sin(r+.97))
        c=add(c,[-25,-22,-17],gauss((cos(r)+1)/.2))
        c=add(c,[-28,-29,-20],ease(.22,.04,a.u)+ease(.76,.99,a.u))
    recordpass(a,'罗纹领与底摆',c)
    if m=='Vest':
        # Under the fold of the collar the inside binding is made of shirt fabric.
        c=layer(c,[244,221,189],ease(931,934,z)*ease(41,36,ax)*ease(16,9,y))
    c=add(c,[1,1,1],cloth_grain(a)*.8)
    return add(c,[-28,-29,-21],(ao*.3+am*.6+al*.71))

def uniform(a):
    m=a.p.mat;x,y,z=a.P.T;ao,am,al=a.ao.T
    ax=abs(x)
    if m=='Knit':return knit(a)
    if m=='Fleece':return fleece(a)
    if m in ('Rib','Vest'):return vest(a)
    if m in ('Shirt','ShirtTail','Placket','ShirtBtn'):
        c=full(a.P,[254,237,209])
        if m=='ShirtBtn':c=full(a.P,[222,192,155])
        if m=='Placket':
            c=add(c,[-26,-24,-22],.51*ease(.23,.01,a.u)+.51*ease(.76,.99,a.u))
            c=add(c,[-24,-22,-18],gauss((ax-3.9)/.31))
        if m=='ShirtTail':
            c=add(c,[-19,-19,-17],gauss((a.v-.067)/.018)*.64)
            c=add(c,[12,12,11],cos(11.*a.u))
        c=add(c,[-21,-27,-26],am*.62+al*.43+ao*.43)
        return c
    if m in ('Bow','Knot','Ribbon'):
        raw=lookup(rgb('b'),a.u,a.v)
        c=full(a.P,[119,48,34] if m=='Bow' else [111,48,35] if m=='Ribbon' else [96,43,32])
        keep=(raw[:,0]>46)&(raw[:,1]<80)&(raw[:,2]<68)
        c=add(c,[.82,.52,.48],np.where(keep,raw[:,0]-115.,-8.)*.82)
        c=add(c,[26,19,16],a.N[:,2]*.68-.28*am-.53*ao)
        if m=='Bow':
            c=layer(c,[74,29,23],area(ax,z,18,914,13,2.7,.33)*.81)
            c=layer(c,[157,77,54],area(ax,z,23,920,9,2.5,.37)*.81)
            c=layer(c,[80,29,22],area(ax,z,23,904,14,4.1,-.63)*.66)
        if m=='Ribbon':c=add(c,[17,11,8],sin(x*.25+z*np.sign(x)*.16))
        return c
    if m=='Skirt':
        raw=lookup(rgb('b'),a.u,a.v);I=raw.mean(1)
        c=full(a.P,[90,91,67])
        c=add(c,[1.,.94,.91],np.where((a.id<500)&(I<120.),I-75.,0.)*.92)
        c=add(c,[13.,13.,10.],z*.002-.92+.44*sin((np.arctan2(x,-1.5*y)) *13.)-.8*ease(474,550,z))
        c=add(c,[-25,-24,-18],ao*.34+am*.41+al*.43)
        c=add(c,[1,1,1],cloth_grain(a)*.67)
        c=add(c,[-16,-16,-13],gauss((z-472.-.00072*x*x)/1.05)*.43)
        return c
    if m=='Btn':
        u,v,w=a.attr('LocalButton').T;r=np.sqrt(u*u+w*w)
        c=full(a.P,[122,115,80])
        c=layer(c,[146,143,105],ease(.55,.72,r))
        c=layer(c,[74,72,47],ease(.82,.95,r))
        c=layer(c,[219,193,133],spot(u,w,-.37,.52,.22,.068,.38,.47)*.85)
        c=layer(c,[63,53,39],spot(abs(u),w,.255,0,.14,.18,.19))
        return add(c,[22.,21.,16.],w-.66*am)
    if m=='Stitch':return add(full(a.P,[160,132,98]),[20,19,17],a.N[:,2]-am)
    raise KeyError(m)
def previewcostume(m):
    frameset(m,'p_cloth',angles=[0,180,(-37,2)],size=(685,626),center=(0,0,.735),scale=.533,shade=.25,cols=3)
if __name__=='__main__':
    m=Model.read('model')
    bake(m,'Cloth',uniform)
    previewcostume(m)

