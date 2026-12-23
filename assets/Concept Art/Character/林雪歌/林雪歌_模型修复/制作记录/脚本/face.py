from meshlib import *
# Section depths taken at the shared X=0, .5, .8, .95 and cheek-edge landmarks.
table=np.array([
[134.9,3, -214,-213,-212,-211,-209,-206],
[137,11, -221,-219,-216,-212,-207,-199],
[142,23,-228,-226,-221,-215,-207,-180],
[150,41,-233,-228,-221,-211,-199,-151],
[160,61,-238,-232,-223,-211,-193,-124],
[175,91,-244,-237,-221,-201,-176,-88],
[190,115,-251,-240,-224,-195,-154,-49],
[205,137,-259,-245,-226,-198,-139,-12],
[215,147,-263,-246,-227,-195,-130,10],
[224,154,-268,-247,-227,-194,-122,32],
[237,163,-273,-249,-226,-192,-109,57],
[245,168,-275,-250,-226,-192,-103,75],
[263,176,-276,-251,-226,-191,-95,98],
[285,185,-276,-251,-226,-192,-88,115],
[300,191,-274,-249,-224,-191,-83,122],
[320,198,-271,-247,-221,-187,-78,135],
[340,205,-267,-244,-218,-184,-75,152],
[360,211,-266,-245,-218,-181,-72,171],
[380,216,-267,-247,-220,-181,-70,187],
[405,221,-272,-251,-223,-179,-65,207],
[430,224,-279,-258,-223,-176,-59,219],
[460,226,-286,-264,-222,-167,-53,226],
[500,227,-290,-268,-223,-163,-47,229],
[540,225,-286,-265,-218,-158,-41,228],
[580,218,-278,-256,-210,-150,-36,219],
[620,207,-268,-243,-199,-145,-33,202],
[660,186,-248,-221,-176,-125,-35,179],
[700,152,-220,-194,-150,-100,-42,140],
[730,113,-181,-166,-127,-95,-48,96],
[750,76,-143,-132,-106,-81,-54,46],
[762,35,-102,-96,-82,-71,-61,-10],
[765,12,-80,-78,-74,-68,-64,-46]],float)
sections=PchipInterpolator(table[:,0],table[:,1:])
pr=CubicSpline(np.arcsin([0,.5,.8,.95,1]),np.eye(5),bc_type=((1,np.zeros(5)),'natural'))
nose=PchipInterpolator([190,205,214,220,225,235,250,265,280,291,297,303,312,322,337,354,385,420],[0,1.5,.5,2,2.5,5,10,15,24,33,35,32,23,14,7,4,2,0],extrapolate=False)
def front(x,z):
    x,z=np.broadcast_arrays(x,z)
    w=sections(z)
    an=np.arcsin(np.clip(np.abs(x)/w[...,0],0.,1.))
    y=(w[...,1:-1]*pr(an)).sum(-1)
    # Localized depth. Keep softer eyelid wells to avoid hard shading.
    y-=np.nan_to_num(nose(z))*np.exp(-(x/(20+8*np.exp(-((z-361)/40)**2)))**2)
    y+=7.5*np.exp(-((np.abs(x)-124)/62)**4-((z-378)/39)**4)
    return y
F='01 · 头脸'
E='02 · 眼睛与眉睫'
def shell(model):
    z=np.unique(np.r_[table[:,0],np.arange(165.,721.,14.),[298,303,311,335,350,365,375,390,400,413,419,440,470]])
    z=z[np.r_[True,np.diff(z)>3.5]]
    z=np.unique(np.r_[134.9,137,142,z,765])
    # Back seam. Extra vertical lines near the lip and nasal ridge.
    theta=np.r_[np.arange(-180,-89,6),np.arange(-85.5,-26,4.5),np.arange(-25,-10,3),np.arange(-10,11,2),np.arange(13,26,3),np.arange(27,89,4.5),np.arange(90,180,6)]
    t=np.deg2rad(theta)[None,:]
    Z=z[:,None]
    scl=sections(Z)
    x=scl[...,0]*sin(t)
    back=scl[...,-2]+np.abs(cos(t))*(scl[...,-1]-scl[...,-2])
    y=np.where(cos(t)>0,front(x,Z),back)
    P=xy(x,y,Z)
    assert P.shape[1]%2==0,P.shape
    m=gridpart('01 | 头型 · 下颌与头壳',F,'Face','h0 · H1',P,True,cap=True,us=np.r_[(theta+180)/360,1],vs=(z-z.min())/np.ptp(z))
    m.val('头部坐标',m.v)
    uv=m.uv.copy();uv[m.ids!=0]=np.array([[.01,.01],[.015,.01],[.015,.015],[.01,.015]])
    m.uv2['Face_SDF']=uv
    m.params['line']=1.25
    model.add(m)
def ears(model):
    t=ring_points(32)
    params=[[.04,2],[.22,4],[.46,7],[.52,5],[.64,-4],[.7,-6],[.8,-14],[.91,-14],[.98,-9],[1,0],[.95,10],[.73,17],[.43,21],[.05,22]]
    P=[]
    for a,h in params:
        xx=58*sin(t)*a*(1+.14*cos(t))+13*cos(t)*a
        zz=66*cos(t)*a-4*sin(t)*a
        y=h-4.*a*sin(2*t)+7.*cos(t)*a
        P.append(xy(234+.805*xx+.593*y,-49+.593*xx-.805*(-y),332+zz))
    o=gridpart('01 | 耳廓.L',F,'Ear','h31,h15',P,True,cap=True,line=1.2)
    model.add(o,o.mirror())
    ctr=np.array([[215,-62,310,1.5],[226,-57,313,3.3],[237,-50,319,4],[246,-43,336,4.6],[243,-47,355,4.4],[236,-53,362,2.2],[230,-58,365,.6]])
    k=tube('01 | 对耳轮.L',F,'EarIn','h31,h15',ctr,(0,-1,0),18,8)
    model.add(k,k.mirror())
def eyelims(x):
    v=np.clip((x-59)/133,0,1)
    q=(2*v-1)
    a=np.sqrt(np.maximum(1.-q*q,0.))
    m=382+2*q
    return m+(38-2*q)*a, m-(48+2*q)*a
def eyey(x,z):
    # Slightly convex white over the fitted orbit, with depth under the outer corner.
    fx=np.abs(x)
    return front(x,z)-2.-12*np.exp(-((fx-124)/50)**2-((z-376)/47)**2)
def linepart(name,src,coords,mat='Ink',offset=1.8,eye=False,n=24,scale=.72):
    vals=np.array(coords,dtype=float)
    path=resample(vals,n,dim=2,smooth=False)
    x,z,w=path.T
    y=(eyey(x,z) if eye else front(x,z))-offset
    if eye:
        # Do not run the wing all the way to the temple in profile.
        y=np.minimum(y,-192.+.14*(x-193.))
    return tube(name,E if '嘴' not in name else F,mat,src,xyzt(x,y,z,w*scale,w),width=(0,-1,0),n=None,m=10)
def xyzt(*a):return np.column_stack(a)
def eyes(model):
    x=125.5+66.45*sin(np.linspace(-1.54,1.54,39))
    top,bot=eyelims(x)
    z=bot[None,:]+np.outer(seq(19),top-bot)
    P=xy(x,eyey(x,z),z)
    o=gridpart('02 | 眼白.L',E,'Sclera','h0,h60,h61',P,us=(x-59)/133,vs=seq(len(z)))
    o.axis((0,-1,0));o.uv2['draw']=o.uv.copy()
    model.add(o,o.mirror())
    # Iris and the limbus in a second, very shallow layer trimmed to the eye contour.
    t=ring_points(48)
    rs=np.r_[.05,np.linspace(.14,.9,10),.967,1][:,None]
    X=116.5+38.7*rs*sin(t)
    Z=377-46.8*rs*cos(t)
    top,bot=eyelims(X)
    z=np.clip(Z,bot+.5,top-.2)
    # Smooth compression in the last 5 units keeps rings well separated.
    z=Z-2.6*np.logaddexp(0,(Z-top+.55)/2.6)+2.6*np.logaddexp(0,(bot-Z+.55)/2.6)
    P=xy(X,eyey(X,z)-1.02-(1-rs**2)*1.3,z)
    o=gridpart('02 | 虹膜.L',E,'Iris','h61,h60,h83,h82',P,True,cap=(True,False))
    o.axis((0,-1,0))
    coords=o.v[o.q]
    o.uv=(coords[...,[0,2]]-[116.5,377])/[80,97]+.5
    o.ids[:]=0
    hi,lo=eyelims(coords[...,0]);o.uv2['draw']=np.stack([(coords[...,0]-59)/133,(coords[...,2]-lo)/(hi-lo)],-1)
    other=o.mirror()
    # Catchlight is on the same side in both eyes.
    other.uv[...,0]=1-other.uv[...,0]
    model.add(o,other)
    q=[[50,379,.25],[57,391,2],[67,403,4.8],[87,415,6.4],[110,421,7.7],[135,422,8.1],[156,417,8.6],[174,408,9.4],[188,398,10.1],[198,389,7.5],[211,386,3.2],[218,387,.32]]
    eyelid=linepart('02 | 上睫线.L','h13,h30',q,eye=True,n=38,offset=3.5,scale=.55)
    model.add(eyelid,eyelid.mirror())
    for nm,ctrl,mat,d,sc in [
        ('外眼角',[[156,337,.26],[174,347,1.6],[186,364,3.8],[192,380,6.3],[196,388,6.4],[205,388,2.8],[211,388,.35]],'Ink',3.6,.6),
        ('外睫',[[169,404,.55],[184,401,2.8],[195,402,1.65],[202,406,.14]],'Ink',3.85,.56),
        ('眼睑',[[50,396,.2],[67,416,1.2],[90,430,1.9],[116,436,1.95],[141,435,1.5],[164,430,.21]],'Lid',1.55,.5),
        ('眉梢',[[45,488,.3],[61,497,3.1],[90,503,5.2],[123,500,5.2],[155,490,3],[182,475,.32]],'Brow',2.7,.65),
        ('下眼线',[[90,337,.14],[111,335,.55],[130,334,.8],[151,336,.72],[161,339,.66],[167,341,.12]],'Lid',2.7,.48)]:
        ob=linepart('02 | '+nm+'.L','h49–59,h75',ctrl,mat,d,nm in ['外眼角','外睫','下眼线'],n=26,scale=sc)
        model.add(ob,ob.mirror())
    for i in range(4):
        x=144+7*i;top,bot=eyelims(x)
        z=float(bot)
        line=linepart('02 | 下睫 %d.L'%(i+1),'h70–81',[[x-1,z+.4,.4],[x,z-.2,1.16],[x+3,z-2.1,.86],[x+4.9,z-3,.12]],'Lid',2.7,True,7)
        model.add(line,line.mirror())
    ob=linepart('01 | 嘴线','h65,h85,h86',[[-15,218,.22],[-10,219,1.15],[-4,220,1.15],[4,220,1.22],[10,219,1.1],[15,218,.22]],'Lips',1.18,n=18)
    model.add(ob)
def build():
    m=Model()
    shell(m);ears(m);eyes(m)
    return m
palette={'Face':(255,221,192),'Ear':(255,209,174),'EarIn':(239,167,129),'Sclera':(255,245,235),'Iris':(124,162,158),'Lips':(161,81,56),'Ink':(79,57,54),'Lid':(170,107,85),'Brow':(99,144,138)}
if __name__=='__main__':
    m=build()
    m.save('face')
    testmodel(m,'f00',size=(720,680),scale=.64,center=(0,-.11,.403),modes=['color','clay'],color=lambda p:palette[p.mat],angles=[(0,0),(47,0),(90,0),(-25,-15)])
