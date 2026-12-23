from meshlib import *
from rails import strip
GUIDED=True
from scipy import ndimage as ndi
from scipy.interpolate import RegularGridInterpolator
from scipy.signal import savgol_filter
A='03 · 前发与鬓发'
B='04 · 后发与发旋'
P='05 · 左侧高马尾'
S='06 · 雪花发饰'
def hair(p,flow,shade=.0,hue=0,light=1,edge=1):
    p.val('Flow',flow)
    p.val('Radial',unit((p.v-[0,-5,517])/[340,330,352]))
    p.params.update(shade=shade,hue=hue,light=light,line=edge)
    uv=p.uv.copy()
    uv[:,:,1]=1-uv[:,:,1];uv[p.ids!=0]*=.002
    p.uv2['矩形']=uv
    return p
def lock(model,name,source,ctrl,group=A,N=(0,-1,0),m=14,n=None,shade=0,hue=0,light=1,edge=.95,sharp=.97,restrict=True):
    pts=np.array(ctrl,dtype=float)
    l=lens(np.diff(pts[:,:3],axis=0)).sum()
    if n is None:n=int(np.clip(5+len(pts)*.8+l/17,12,68))
    t=lengths(pts[:,:3])
    f=CubicSpline(t,pts[:,:3],bc_type='natural')
    arc=lengths(f(seq(201)))
    x=np.interp(seq(n),arc,seq(201))
    C=f(x)
    tan=unit(f(x,1))
    w,d=PchipInterpolator(t,pts[:,3:5])(x).T
    if isinstance(N,str) and N=='radial':
        u0=unit(C-[0.,0.,535.])
        U=unit(np.cross(u0,tan));V=np.cross(tan,U)
    elif isinstance(N,str) and N=='transport':
        _,U,V=frames(C,np.array([1.,0,0]))
    else:
        U=unit(np.cross(np.array(N),tan));V=np.cross(tan,U)
    if pts.shape[1]==6:
        theta=np.deg2rad(PchipInterpolator(t,pts[:,5])(x))[:,None]
        U=rollvec(U,tan,theta);V=np.cross(tan,U)
    # Offset neighboring rings only while the normal-section radius remains positive.
    scale=np.ones_like(w)
    if restrict:
        dt=np.gradient(tan,axis=0)/lens(np.gradient(C,axis=0))[:,None]
        e=lens(np.column_stack([w*np.sum(dt*U,-1),d*np.sum(dt*V,-1)]))
        scale=np.minimum(1,.78/np.maximum(e,1e-6))
        for i in range(5):
            scale=np.minimum(scale,ndi.gaussian_filter1d(scale,1.)+.037)
        w*=scale;d*=scale
    guided=GUIDED and m>=12 and (group!=B or m>=14)
    if guided:m=4*round(m/4)
    a=ring_points(m,-pi/2)[None,:]
    # Rounded lenticular sections. The seam is on the hidden side.
    side=sin(a)*(1-.12*cos(a)**2)
    Pts=C[:,None,:]+(w[:,None,None]*spow(cos(a),sharp)[:,:,None])*U[:,None,:]+(d[:,None,None]*side[:,:,None])*V[:,None,:]
    if isinstance(N,str) and N=='radial':
        Pts-=( (w[:,None]*cos(a))**2/665 )[...,None]*V[:,None,:]
    if guided:
        sag= (w*w/665)/d if N=='radial' else 0.
        Pts,guide,keyt=strip(C,U,V,w,d,soft=(1 if group==A else .94),m=m,flat=sag)
        C=np.mean(guide,axis=1)
        tan=unit(np.gradient(C,axis=0))
    if group==A and name in ('左额 · 颊侧','右额 · 月弧主束','中分 · 扫眉','左额 · 外翻主束'):
        dx,dy,dz=Pts.transpose(2,0,1)
        frontband=ease(301,366,dz)*ease(610,520,dz)
        if name=='右额 · 月弧主束':
            dy-=47*frontband*ease(-279,-208,dx)
        if name=='左额 · 颊侧':
            dy-=(52*ease(279,193,dx))*ease(270,358,dz)*ease(606,496,dz)
        if name=='左额 · 外翻主束':
            dy-=47*frontband*ease(250,175,dx)
        if name=='中分 · 扫眉':
            dy-=26*frontband*ease(11,-67,dx)
    if name=='右额 · 轻挑':
        dx,dy,dz=Pts.transpose(2,0,1)
        dy-=ease(762,603,dz)*ease(359,520,dz)*28.
    p=gridpart(group[:2]+' | '+name,group,'Hair',source,Pts,True,False,True,vs=lengths(C),curve_min=float(np.min(scale)),guided=guided)
    flow=np.vstack([np.repeat(tan,m,axis=0),tan[0],tan[-1]])
    return model.add(hair(p,flow,shade,hue,light,edge))
def capdata():
    path=D/'crown_rho.npz'
    if path.exists():return np.load(path)['rho']
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    g=load('h')
    v,f=cat(g,[1,3,9,10,12,16,26,27,28,38,43,44,46,56,62,63,69,74])
    v=v*1000;v[:,0]+=72
    az=np.deg2rad(np.arange(-180,180,2))[None,:]
    el=np.deg2rad(np.arange(-86,91,2))[:,None]
    d=xy(sin(az)*cos(el),-cos(az)*cos(el),sin(el)).reshape(-1,3)
    ctr=[0,0,535]
    ob=RayMeshIntersector(trimesh.Trimesh(v,f,process=False))
    pt,idx,tf=ob.intersects_location(np.broadcast_to(ctr,d.shape).copy(),d,multiple_hits=True)
    rho=np.zeros(len(d))
    dist=lens(pt-ctr)
    ok=(dist>265)&(dist<369)
    np.maximum.at(rho,idx[ok],dist[ok])
    rho=rho.reshape(len(el),-1)
    rho2=ndi.median_filter(np.tile(rho,(1,3)),size=3)
    # Extend the measured field across internal scan cuts only.
    miss=rho2<251
    inds=ndi.distance_transform_edt(miss,return_distances=False,return_indices=True)
    f=rho2[tuple(inds)]
    f=ndi.gaussian_filter(f,(1.32,1.62))[:,180:360]
    np.savez(path,rho=f)
    return f
def crown(model):
    core=capdata()
    table=RegularGridInterpolator((np.arange(-86,91,2),np.arange(-180,181,2)),np.c_[core,core[:,0]],bounds_error=False,fill_value=None)
    n=180
    # Measured edge of the hairline at front, temples, around the ears and nape.
    border=np.array([[-180,-74],[-160,-73],[-140,-69],[-123,-63],[-107,-54],[-98,-42],[-89,-26],[-79,-19],[-70,-21],[-61,-17],[-50,-2],[-40,8],[-30,17],[-15,24],[0,26],[14,24],[24,17],[36,7],[46,-2],[55,-13],[68,-20],[76,-19],[85,-24],[93,-31],[102,-47],[112,-58],[134,-68],[160,-73],[180,-74]])
    a=np.rad2deg(ring_points(n,-pi))[None,:]
    u=np.r_[.015,np.linspace(.04,.96,33),.985,1.,1.007,1.,.992, .98, .95][:,None]
    vb=PchipInterpolator(border[:,0],border[:,1])(a)
    # Narrow, asymmetric channels in one continuous quad shell, plus overlapping outer locks.
    phase=13*(a+180)/360+.20*sin(np.deg2rad(a*3)+.4)+.18*sin(np.deg2rad(a*4)-1.5)
    shift=ease(.82,.1,u)*10+sin(u*2*pi)*4.9
    taper=ease(75,140,np.abs(a))
    ang=np.deg2rad(a+shift+sin(np.deg2rad(a))*10*(1-u))
    ele=np.deg2rad(90-(90-vb)*u+ease(.86,1,u)*taper*(1.2*cos(phase*2*pi)-.5))
    vec=xy(sin(ang)*cos(ele),-cos(ang)*cos(ele),sin(ele))
    knot=xy(94.,51.,0.)*(ease(.74,0,u)**1.8)[...,None]
    vec=unit(vec+knot/338.)
    el=np.rad2deg(np.arcsin(np.clip(vec[...,2],-1,1)))
    az=np.rad2deg(np.arctan2(vec[...,0],-vec[...,1]))
    r=table((el,az))
    groove=(.5+.5*cos(phase*2*pi))**4
    r-=(5.5+7.8*groove)*ease(.06,.51,u)
    r-=ease(35,60,-az)*ease(122,84,-az)*ease(50,5,el)*13
    r-=ease(43,15,abs(az))*4.
    r[-5:]-=np.array([5,16,36,60,83])[:,None]
    grid=vec*r[...,None]+[0.,0.,535.]
    pole=grid[0].mean(0)
    # A planar, regular small pole ring hidden at the whorl.
    grid[0]=pole+xy(8*sin(ang[0]),-8*cos(ang[0]),0)
    p=gridpart('04 | 分缝 · 后枕发根',B,'Crown','h1,3,9,10,12,26,27,28,43,46,56,62,69,74',grid,True,False,cap=(True,False))
    p.outside()
    flow=unit(np.gradient(grid,axis=0))
    hair(p,np.vstack([flow.reshape(-1,3),[0,0,-1]]),-.028,0,.8,.8)
    model.add(p)
    p.val('分束遮罩',np.r_[np.broadcast_to(groove,grid.shape[:2]).ravel(),0])
def fringe(m):
    def l(*a,**kw):return lock(m,*a,**kw)
    l('右额 · 月弧主束','h14,20,29',[
    [44,-171,720,19,19,-9],[11,-233,735,38,29,-10],[-45,-252,748,50,31,-10],[-109,-265,711,65,40,-12],[-180,-256,629,78,51,-25],[-228,-232,525,66,58,-28],[-242,-209,412,47,46,-26],[-211,-221,338,28,29,-17],[-177,-252,305,12,12,-12],[-143,-268,285,.65,.6,-5]],m=20,shade=-.007,hue=.12)
    l('右额 · 内层分叉','h20',[
    [12,-151,693,19,19],[-41,-197,715,41,29],[-139,-220,679,72,34],[-231,-181,586,63,48],[-276,-154,475,49,42],[-288,-158,399,25,21],[-276,-180,350,.6,.46]],m=16,shade=-.06)
    l('右额 · 额角收尖','h20',[
    [-75,-255,704,13,8],[-138,-272,634,47,30],[-177,-254,550,40,24],[-205,-231,471,20,15],[-219,-202,393,.6,.55]],m=12,shade=-.047)
    l('右额 · 轻挑','h29',[
    [15,-240,744,3,4],[-30,-267,771,9,7],[-89,-281,763,13,11],[-151,-300,698,13,10],[-194,-301,599,11,8],[-209,-297,487,5,4],[-210,-253,379,.42,.37]],m=12,shade=.048)
    l('右额 · 短光束','h37',[
    [40,-138,717,6,6],[12,-211,746,7,7],[-32,-249,789,10,7],[-107,-248,792,8,6],[-174,-241,758,4.5,4],[-228,-238,708,.54,.52]],m=10,shade=.041)
    l('右额 · 细须','h57',[
    [-146,-254,656,6,5],[-112,-293,597,4,3],[-148,-288,530,5,4],[-163,-293,471,2.8,2],[-166,-282,396,.4,.37]],m=10,edge=.55)
    l('中分 · 扫眉','h11',[
    [-1,-184,703,8,8],[-10,-237,719,24,21],[-29,-287,706,47,36],[-51,-308,624,50,52],[-48,-314,537,51,53],[-24,-312,445,36,33],[4,-305,391,16,18],[32,-301,358,.58,.48]],m=18,shade=.003)
    l('中分 · 右尖','h11',[
    [-28,-268,695,9,7],[-65,-309,634,28,30],[-77,-326,550,23,36],[-65,-324,462,15,27],[-40,-316,401,8,12],[-3,-304,359,.6,.52]],m=14,shade=-.005)
    l('中分 · 左尖','h5,11',[
    [2,-264,751,10,9],[-15,-304,711,38,32],[-15,-332,636,52,44],[-1,-335,545,56,43],[16,-321,455,39,37],[33,-309,399,19,19],[51,-303,370,.6,.56]],m=18,shade=.024)
    l('中分 · 轻翘','h17',[
    [-13,-276,718,4,4],[-36,-339,688,7,6],[-43,-366,645,7,5],[-28,-389,568,8,5],[7,-384,516,7,4],[50,-366,488,4.4,3],[110,-334,472,.39,.38]],m=10,shade=.062)
    l('中分 · 细梢','h17',[
    [2,-370,583,2,2],[14,-375,531,5,3],[42,-360,487,4,3],[88,-330,464,1.8,1.5],[130,-295,454,.38,.37]],m=10,shade=.043)
    l('左额 · 外翻主束','h5',[
    [-21,-193,713,11,12,0],[11,-224,743,32,31,0],[55,-260,729,46,42,-6],[112,-278,678,64,59,-9],[152,-279,606,76,66,3],[191,-257,520,73,62,9],[230,-231,465,55,55,18],[277,-190,421,29,32,22],[312,-141,405,12,15,19],[346,-73,424,.75,.64,0]],m=20,shade=.026)
    l('左额 · 掠眼','h5,67',[
    [10,-233,751,8,9],[34,-297,694,31,38],[75,-320,607,44,39],[118,-317,529,38,34],[173,-289,473,26,24],[235,-245,432,14,14],[304,-169,410,.49,.46]],m=16,shade=.049)
    l('左额 · 颊侧','h5',[
    [167,-148,618,13,12],[196,-179,551,23,21],[220,-163,482,35,27],[229,-178,414,26,24],[214,-196,355,17,15],[185,-223,310,10,10],[138,-233,279,.64,.6]],m=14,shade=-.037)
    for s,suffix,source,end in [(1,'.L','h7',105),(-1,'.R','h6',-144)]:
        l('耳前 · 主鬓'+suffix,source,[
        [s*202,-136,552,12,9],[s*211,-142,500,22,21],[s*221,-145,450,25,31],[s*228,-135,362,26,28],[s*(216 if s>0 else 231),-137,262,28,26],[s*(202 if s>0 else 222),-148,178,24,23],[s*(168 if s>0 else 190),-176,114,14,13],[end,-198,79,.6,.55]],m=16,shade=-.016)
        l('耳前 · 内鬓'+suffix,source,[
        [s*232,-120,362,10,9],[s*209,-122,287,15,12],[s*(181 if s>0 else 190),-160,222,10,9],[s*154,-179,175,6.5,6],[s*131,-191,164,.38,.38]],m=12,shade=-.057)
        l('耳前 · 游丝'+suffix,source,[
        [s*226,-122,360,5,5],[s*244,-118,302,8,7],[s*(242 if s>0 else 261),-114,240,6.5,6],[s*(237 if s>0 else 269),-115,188,4,4],[s*(221 if s>0 else 254),-121,148,.36,.4]],m=10,shade=-.021)
    l('右 · 侧鬓外翘','h22',[
    [-105,-133,757,9,9],[-175,-169,746,25,25],[-237,-160,688,31,31],[-295,-144,588,30,28],[-337,-115,494,21,25],[-359,-105,396,13,15],[-354,-110,330,6,7],[-326,-116,296,.47,.5]],m=14,hue=.98)
    l('右 · 细挑','h1,51',[
    [-133,-51,809,3,3],[-178,-59,819,5,5],[-274,-41,752,6,7],[-346,-14,655,6,6.5],[-397,23,535,5,5],[-411,65,442,4.5,5],[-402,87,397,2.8,2.9],[-371,120,352,.42,.42]],m=10,shade=-.011)

def sweep(m):
    rho=capdata()
    table=RegularGridInterpolator((np.arange(-86,91,2),np.arange(-180,181,2)),np.c_[rho,rho[:,0]],bounds_error=False,fill_value=None)
    def sw(name,src,s,**kw):
        # Author curves on the measured scalp, allowing a negative offset at buried roots.
        z=np.array(s,float);az,el,w,d,off=z.T
        v=xy(sin(np.radians(az))*cos(np.radians(el)),-cos(np.radians(az))*cos(np.radians(el)),sin(np.radians(el)))
        r=table((el,(az+180)%360-180))+off
        if name.startswith(('左额','左耳','右后','后枕','左后')):
            w=w*1.10;d=d*.64
            r-=ease(.24,.0,seq(len(z)))*7
        lock(m,name,src,np.column_stack([v*r[:,None]+[0,0,535],w,d]),B,N='radial',**kw)
    sw('额上 · 向左收束','h3',[(88,59,12,15,-37),(64,57,58,31,-18),(48,52,76,35,-21),(30,46,80,38,-18),(13,42,62,34,-19),(1,37,31,18,-15),(-5,33,1,.9,-27)],m=18,shade=.034)
    sw('左额 · 上绺','h44',[(99,57,6,3,-18),(82,53,24,15,-5),(66,43,33,17,-5),(51,30,29,18,-7),(39,21,19,12,-5),(27,15,1,1,-14)],shade=.036)
    sw('左额 · 中绺','h16',[(103,55,8,6,-22),(89,49,22,16,-7),(76,35,33,23,-10),(61,20,35,26,-9),(50,10,27,14,-4),(36,4,2,1,-22)],shade=.004,m=16)
    sw('左额 · 下绺','h16,3',[(107,52,8,6,-26),(98,42,19,14,-10),(84,24,32,20,-13),(72,9,40,23,-11),(59,0,34,21,-11),(46,-6,4,3,-29)],m=16,hue=.3,shade=-.022)
    sw('左耳 · 上掠','h3',[(105,56,8,6,-25),(104,37,26,18,-11),(98,18,35,20,-14),(87,1,32,20,-13),(76,-10,26,18,-13),(62,-18,3,2,-29)],m=14,hue=.34,shade=-.036)
    sw('左耳 · 后掠','h3,12',[(114,48,14,14,-35),(113,32,33,23,-17),(108,11,46,25,-15),(101,-8,50,24,-11),(97,-21,38,18,-9),(97,-32,20,10,-8),(102,-40,.7,.7,-15)],m=16,shade=-.04)
    sw('右顶 · 旋出','h1',[(10,52,16,14,-48),(-2,51,39,22,-18),(-22,53,53,27,-17),(-46,52,62,27,-19),(-59,42,58,29,-22),(-66,31,25,14,-15),(-68,22,1,.9,-22)],m=16,shade=.033)
    sw('右顶 · 外鬓','h1,9',[(14,60,19,14,-44),(-22,65,50,24,-15),(-59,60,56,33,-24),(-72,47,62,37,-29),(-78,28,56,29,-25),(-80,6,39,21,-20),(-82,-11,23,16,-12),(-80,-24,.6,.56,-10)],m=18,shade=-.013,hue=.8)
    sw('右顶 · 收耳','h9,46', [(-117,72,13,11,-60),(-98,55,41,30,-27),(-92,32,49,28,-20),(-92,7,51,27,-20),(-97,-16,32,19,-16),(-97,-33,14,13,-9),(-93,-38,.56,.6,-11)],m=16,shade=-.025)
    sw('右后 · 弧片','h27,9',[(-155,70,15,12,-40),(-127,54,44,30,-25),(-119,30,62,32,-30),(-120,9,71,34,-28),(-124,-14,58,30,-27),(-127,-28,39,23,-18),(-128,-46,17,15,-9),(-126,-61,.62,.61,-7)],m=18,shade=-.006)
    sw('后枕 · 右','h10,9',[(-178,70,12,12,-29),(-161,52,44,28,-14),(-153,28,65,34,-25),(-152,8,67,33,-26),(-154,-17,61,29,-24),(-155,-43,39,27,-20),(-151,-61,22,17,-13),(-144,-71,.71,.64,-5)],m=18,shade=.012)
    sw('后枕 · 中','h10,26,43',[(146,68,12,9,-32),(166,54,36,23,-12),(174,32,51,32,-22),(177,9,58,35,-19),(176,-18,55,32,-19),(174,-42,43,28,-17),(169,-60,21,17,-11),(170,-75,.52,.5,-1)],m=18,shade=.02)
    sw('后枕 · 左','h12,26,43',[(135,55,12,10,-38),(143,36,41,27,-17),(146,14,55,33,-22),(146,-13,56,35,-18),(148,-34,46,31,-17),(151,-52,33,21,-9),(148,-66,.62,.66,-6)],m=16,shade=-.012)
    sw('左后 · 弧片','h12',[(118,54,12,10,-48),(122,38,31,21,-17),(123,10,49,28,-21),(122,-14,46,26,-15),(119,-35,36,28,-12),(119,-50,.55,.58,-6)],m=16,hue=.34,shade=-.021)
    for side in (-1,1):
        for j in range(4):
            a=(180-4-j*8.5)*side
            sw('后颈 · 碎梢 %d.%s'%(j+1,'L' if side==1 else 'R'),'h28,38,62,68',[(a-7,-50,5,6,-28),(a-5,-60,14,13,-17),(a-1,-69+j*1.5,11,9,-7),(a+2,-76+j*2,.4,.38,3+j*.2)],m=10,n=14,shade=-.053,edge=.57)
    for name,src,ctrl in [
      ('发结 · 上翘','h32',[[151,1,808,12,9],[121,12,872,35,29],[91,30,909,22,19],[40,74,936,.8,.65]]),
      ('发结 · 额前','h47',[[155,-12,818,14,14],[107,-51,854,28,27],[49,-78,889,23,29],[0,-99,895,11,12],[-26,-116,883,.6,.5]]),
      ('发结 · 左尖','h2',[[131,2,813,8,6],[155,-24,834,23,16],[169,-49,814,22,17],[154,-61,791,.46,.48]]),
      ('发结 · 后翘','h33,63',[[169,76,789,19,19],[104,119,843,31,29],[44,174,823,22,22],[-8,201,762,.67,.69]]),
      ('发结 · 右尖','h39',[[110,66,816,11,13],[181,135,838,22,19],[214,178,796,20,20],[224,213,738,.65,.62]])]:
        lock(m,name,src,ctrl,B,m=14,shade=.012)

def tail(model):
    def p(*a,**kw):return lock(model,*a,group=P,**kw)
    p('01 · 流瀑主束','h4,8,24 · H4,11,46',[
       [121,55,812,36,44,-6],[173,83,861,77,81,-7],[230,107,886,86,101,-9],
       [314,152,855,79,103,-15],[385,190,764,82,103,-15],[412,226,643,72,96,-8],
       [428,237,510,61,84,8],[413,210,392,60,80,10],[386,173,295,57,69,8],
       [384,159,214,42,59,7],[418,163,133,38,46,5],[480,179,94,30,38,0],[536,206,104,16,18,0],[558,227,161,.53,.56,0]],m=22,n=76,light=.94)
    p('02 · 下弦卷','h18,8,24 · H46,72',[
       [182,121,819,33,45],[275,192,765,62,71],[358,251,634,68,71],[392,259,505,51,66],
       [394,211,382,49,65],[370,188,263,52,55],[373,191,158,41,43],[384,205,81,38,38],
       [420,229,29,28,33],[470,264,13,13,15],[495,283,31,.55,.6]],m=20,n=74,shade=-.02,hue=.96)
    p('03 · 内卷尖','h40,24 · H23,78',[
       [234,135,820,30,47],[318,199,733,54,58],[391,202,615,56,59],[410,199,469,46,60],
       [386,183,360,46,46],[329,171,258,41,42],[308,166,159,43,35],[312,172,86,30,24],[358,184,46,.65,.55]],m=18,shade=.013,hue=.56)
    p('04 · 内掠','h19,24',[
       [166,66,813,18,18,0],[235,66,800,41,48,0],[333,101,725,50,40,10],[405,130,622,57,39,11],[444,135,501,51,41,7],
       [422,105,397,49,36,0],[365,68,310,36,32,-7],[289,62,235,21,22,-8],[259,96,151,.6,.6,0]],m=18,shade=-.067,light=.6)
    p('05 · 肩前细卷','h19,8,24',[
       [288,102,738,9,11],[411,131,640,33,34],[432,143,499,33,38],[392,123,361,29,34],[316,102,270,17,18],
       [274,86,204,6,8],[262,101,158,.55,.52]],m=14,shade=.014)
    p('06 · 朝光面','h21,4',[
       [135,36,828,19,21,-6],[192,43,879,40,56,-5],[249,43,888,30,51,4],[342,71,858,40,53,12],[413,94,764,38,44,9],
       [453,103,638,37,30,0],[458,92,523,29,25,-10],[425,64,430,16,16,-7],[377,36,372,.5,.5,1]],m=18,shade=.057)
    p('07 · 高挑','h4,8',[
       [135,75,838,21,23],[165,90,916,30,47],[214,124,941,29,61],[317,146,903,28,58],
       [408,177,802,31,54],[471,190,696,25,37],[522,212,560,15,27],[542,249,438,8,13],[532,273,364,6,6],[488,297,332,.53,.47]],m=14,n=60,shade=.04,hue=.94)
    p('08 · 外缘碎发','h4',[
       [343,190,846,8,9],[432,205,793,10,11],[495,209,683,9,10],[530,223,572,8,8],[544,240,472,4,4],[531,271,379,3,3],[509,292,346,.41,.46]],m=10,shade=.035,hue=.73)
    p('09 · 小回钩','h45,24 · H77,79',[
       [420,245,501,31,32],[417,235,387,45,46],[388,222,275,36,32],[417,278,191,34,34],
       [459,294,155,17,21],[484,305,163,11,14],[495,309,196,6,8],[492,309,215,.51,.5]],m=16,shade=.018,hue=.91)
    p('10 · 后绺','h25',[
       [172,78,784,15,18],[213,168,836,29,33],[278,234,821,47,45],[339,288,745,52,47],[370,337,624,54,49],
       [379,342,515,51,54],[368,347,419,46,44],[329,325,336,30,36],[274,258,274,.66,.61]],N=(.15,1,.8),m=18,shade=-.021)
    p('11 · 后绺次梢','h25,48',[
       [267,230,810,11,13],[314,279,745,39,34],[326,319,638,44,33],[323,334,522,39,30],
       [313,324,424,25,30],[277,308,351,15,17],[233,287,323,.52,.51]],N=(.36,1,0),m=14,shade=.013)
    p('11b · 内后翘','h24,8',[
       [330,258,758,20,27],[346,280,608,54,57],[346,290,497,52,51],[347,263,386,49,46],
       [329,224,305,47,34],[288,221,235,48,37],[270,248,161,42,39],[303,285,99,26,25],[343,302,62,.61,.58]],N=(.1,1,0),m=16,shade=-.033,hue=.41)
    p('12 · 后缘飞丝','h48',[
       [310,296,727,7,8],[281,329,625,13,12],[273,340,503,9,10],[264,329,397,6,7],[247,303,330,.46,.49]],N=(.5,1,0),m=10,shade=-.012,hue=1)
    p('13 · 结上挑丝','h36',[
       [123,118,826,8,8],[185,192,881,16,14],[252,241,888,12,15],[304,278,844,6,8],[330,310,796,.52,.48]],N=(.2,1,.15),m=12,shade=.041)

def pin(m):
    # Measured principal plane of the original h23. Surface shares all branch vertices.
    x=unit(np.array([.879,.477,0]))
    f=unit(np.cross(x,[0,.355,1]))
    z=unit(np.cross(f,x))
    c=np.array([228.,-128.,857.])
    v=[];q=[];indices={}
    def ix(a,b):
        k=tuple(np.round([a,b],5))
        if k not in indices:
            indices[k]=len(v);v.append(k)
        return indices[k]
    def plane(i,a,b):
        t=np.deg2rad(i*60.)
        return ix(a*cos(t)+b*sin(t),b*cos(t)-a*sin(t))
    h=9.2; y0=np.sqrt(3)*h
    center=ix(0,0)
    for i in range(6):
        left,right=plane(i,-h,y0),plane(i,h,y0)
        if i%2==0:q.append([center,plane(i+1,h,y0),right,left])
        for y,w in [(39,9.15),(59,9.1),(77,9.4),(99,9.7),(125,10.4),(135,10.2),(141,4.3)]:
            a,b=plane(i,-w,y),plane(i,w,y)
            q.append([left,right,b,a])
            left,right=a,b
        for s in [-1,1]:
            for k,(a,b,wa,wb,dx) in enumerate([(39,59,9.15,9.1,20.),(77,99,9.4,9.7,29.)]):
                ids=[plane(i,s*wa,a),plane(i,s*wb,b)]
                for off,za,zb in [(dx-5,a+dx-4,b+dx-7),(dx,a+dx+1,b+dx-5),(dx+1.5,a+dx+5.8,b+dx-6.3)]:
                    r=[plane(i,s*(wa+off),za),plane(i,s*(wb+off),zb)]
                    face=[ids[0],r[0],r[1],ids[1]]
                    q.append(face if s>0 else face[::-1])
                    ids=r
    v=np.array(v);q=np.array(q)
    e=np.column_stack((q.ravel(),np.roll(q,-1,axis=1).ravel()))
    _,ie,cc=np.unique(np.sort(e,axis=1),axis=0,return_counts=True,return_index=True)
    e=e[ie[cc==1]]
    follow=dict(e)
    cycle=[next(iter(follow))]
    while follow:cycle.append(follow.pop(cycle[-1]))
    outline=np.array(cycle[:-1])
    assert cycle[0]==cycle[-1]
    n=len(v)
    edge=unit(v[np.roll(outline,-1)]-v[outline])
    norm=xy(-edge[:,1],edge[:,0],0)[:,:2]
    av=unit(norm+np.roll(norm,1,axis=0))
    ofs=av/np.maximum(.57,(av*norm).sum(1))[:,None]
    # Back and front planar patches and four bevel rings.
    vi=v.copy();vi[outline]+=ofs*1.18
    vv=[xy(vi[:,0],vi[:,1],6),xy(vi[:,0],vi[:,1],-6)]
    qq=[q,flip(q+n)];u=vi/300+.5
    uu=[u[q],u[flip(q)]];ids=[np.zeros(len(q),int),np.ones(len(q),int)]
    prev=outline
    for j,(a,b) in enumerate([(.3,5.58),(0,4.7),(0,-4.7),(.3,-5.58),(1.18,-6)]):
        if j==4:ex=outline+n
        else:
            pos=v[outline]+a*ofs
            ex=np.arange(len(pos))+sum(len(t) for t in vv)
            vv.append(xy(pos[:,0],pos[:,1],b))
        qq.append(np.stack([np.roll(prev,-1),prev,ex,np.roll(ex,-1)],-1))
        tx=uvgrid(lengths(v[cycle]),[j/5,(j+1)/5]).reshape(-1,2)
        uu.append(tx[quads(2,len(cycle))[:,[1,0,3,2]]]);ids.append(np.full(len(ex),2,int))
        prev=ex
    xyz=np.vstack(vv)@np.array([x,z,f])+c
    snow=Part('06 | 雪花 · 六枝一体',S,'Snow','h23',xyz,np.vstack(qq),np.vstack(uu),np.concatenate(ids),params=dict(line=1.05))
    snow.outside()
    m.add(snow)
    lock(m,'扎口 · 结心','h2,4,8',[[116,102,795,17,18],[151,31,827,57,63],[179,-30,842,57,55],[202,-76,852,38,38],[211,-91,854,17,16]],B,N=(.1,.05,1.),m=16,n=18,shade=-.056)
    m.add(tube('06 | 发夹 · 根座',S,'SnowBase','h23 · 隐藏根座',np.array([np.r_[c-f*y,r] for y,r in [(3,12),(8,15),(13,16),(25,12),(60,10),(105,11),(122,10)]]),width=x,n=12,m=12))
