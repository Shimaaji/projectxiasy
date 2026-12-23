from backpack import *
from fit import bas
KS=.401
KY=149.;KZ=602.;KX=48.
def place(v):
    x,y,z=v.T
    return xy((KX-x)*KS,KY-(y+.108*(z-306.))*KS,KZ+z*KS)
def undo(v):
    x,y,z=v.T;z=(z-KZ)/KS
    return xy(KX-x/KS,(KY-y)/KS-.108*(z-306.),z)
def fitting(n,g,src,path,num=41,k=16,**kw):
    # Each control record includes a guide to the woven band's local width.
    a=resample(path,num,smooth=False)
    c=a[:,:3];w=a[:,3];h=a[:,4];r=a[:,5:]
    D,U,V=frames(c,r)
    t=ring_points(k,-pi/2)
    Q=c[:,None,:]+(w[:,None]*U)[:,None,:]*spow(cos(t),.43)[None,:,None]+(h[:,None]*V)[:,None,:]*spow(sin(t),.50)[None,:,None]
    p=gridpart(n,g,'Webbing',src,Q,True,False,True,vs=lengths(c),line=.49,**kw)
    p.val('StrapU',np.r_[np.tile(spow(cos(t),.43),num),0.,0.])
    p.val('StrapV',np.r_[np.repeat(lengths(c),k),0.,1.])
    return p
def bracket(m,n,ctr,A,U,w,h,r,key):
    u=unit(np.array(U,dtype=float));v=unit(np.array(A,dtype=float));v=unit(v-u*(u@v))
    z=np.cross(u,v)
    sh=perim(w,h,h*.56,4,3,2)
    a=ctr+sh@np.stack([u,v])
    sl=rail('11 | '+n,STR,'Buckle','k10/11/20/21 · 金属日字扣',a,r,normal=z,n=6,closed=True,line=.32,strap=key,density=1.5)
    m.add(sl)
    q=rail('11 | '+n+' · 横档',STR,'Buckle','k20/21 · 日字扣',ctr+np.linspace(-w,w,6)[:,None]*u,r*.89,normal=z,n=8,line=.23,strap=key,density=1.5)
    m.add(q)
def clearance(p,sig):
    from scipy.ndimage import gaussian_filter1d,maximum_filter1d
    human=Model.read('tailor')
    v=p.v[:992].reshape(62,16,3)
    a=np.arange(len(v),dtype=float)
    bias=10.9*ease(10,20,a)*ease(42,30,a)
    v[:,:,0]+=sig*bias[:,None]
    v[:,:,2]-=.80*bias[:,None]
    for z in [1,2]:
        N=unit(v[:,8]-v[:,0]);L=np.repeat(N,16,axis=0)
        out=[]
        for mat in ['Knit','Fleece']:
            accel=wire(next(i for i in human.parts if i.mat==mat))
            w,j,k=accel.intersects_location(v.reshape(-1,3)+42.*L,-L,multiple_hits=False)
            d=np.full(len(L),-50.);d[j]=((w-v.reshape(-1,3)[j])*L[j]).sum(1)
            out.append(d.reshape(len(v),16).max(1))
        poke=np.max(out,0)
        extra=1.15 if z==1 else .88
        need=np.maximum(poke+extra,0)
        need=gaussian_filter1d(maximum_filter1d(need,4),1.65)
        v+=N[:,None,:]*need[:,None,None]
    p.v[-2]=v[0].mean(0);p.v[-1]=v[-1].mean(0)
def followstrap(m):
    path=[
    [75,145,887,17,4.1,1,0,-.33],
    [82,118,901,17,4.6,1,0,-.43],
    [93,91,920,16,4.7,1,0,-.39],
    [102,68,932,15,4.8,1,0,-.54],
    [109,44,936,15,5.,1,0,-.64],
    [112,23,934,15,5.,1,0,-.68],
    [113,3,928,15,5.,1,0,-.65],
    [112,-14,913,15,4.7,1,.32,-.63],
    [110,-26,891,15,4.6,1,.61,-.44],
    [107,-37,862,15,4.5,1,.77,-.19],
    [106,-51,830,14,4.4,1,.77,-.09],
    [108,-54,801,13,4.,1,.67,.09],
    [112,-54,778,12,3.6,1,.54,.26],
    [117,-54,763,10,2.9,1,.60,.43],
    [120,-54,752,9.75,2.7,1,.64,.57]]
    narrow=[
    [118,-57,762,7.8,1.78,1,.58,.5],
    [124,-54,742,7.8,1.8,1,.73,.63],
    [134,-46,723,7.8,1.8,.65,.51,.92],
    [143,-30,711,7.8,1.8,.58,.29,.94],
    [148,-12,703,7.8,1.8,.29,.05,1.],
    [149,8,699,7.8,1.8,.19,0,1.],
    [148,31,694,7.8,1.8,.11,0.,1],
    [142,56,686,7.8,1.8,.04,0.,1],
    [130,80,675,7.8,1.8,.14,0.,1],
    [117,102,663,9.,1.8,.19,.0,1],
    [111,127,651,10.,2.3,.21,.0,1],
    [107,151,648,10.,2.8,.1,.0,1]]
    for sig in [1,-1]:
        for name,guide,n,d in [('贴肩衬带',path,62,1.13),('腋下调节织带',narrow,47,1.18)]:
            p=fitting('11 | '+name+side(sig),STR,'k4/5 · 按毛领与袖窿单独放样',guide,n,strap='wear',density=d)
            if sig<0:p=p.mirror(p.name)
            if n==62:clearance(p,sig)
            finish(p,steps=4)
            m.add(p)
        s=m.get('11 | 贴肩衬带'+side(sig)).v[:992].reshape(62,16,3)
        U=s[60,4]-s[60,12];A=s[61].mean(0)-s[59].mean(0);N=unit(s[60,8]-s[60,0])
        bracket(m,'胸前调节扣'+side(sig),s[60].mean(0)+N*3.19,A,U,11.25,6.5,1.37,'wear')
def spare(m):
    for sig in [1,-1]:
        def P(x,y,z):return np.array([48.+x*sig,y,z])
        ctrl=[[298,35,189,24,4.2,.51,0.,1.],[320,85,181,24,4.,.53,0.,1.],[318,123,161,23,4.,.91,0.,1.],[306,157,129,23,3.9,1.,.13,.68],[290,183,104,23,3.8,1.,.13,.41],[268,211,93,22,4.,1.,.1,.23],[260,227,109,21,4.,1.,.15,.23],[257,240,137,21,3.6,1.,.18,.14],[255,258,176,21,3.6,1.,.29,-.01],[257,280,209,21,3.5,1.,.21,-.08]]
        a=np.array(ctrl);a[:,0]=48.+sig*a[:,0];a[:,5]*=sig
        p=fitting('11 | 原调节带'+side(sig),STR,'k6/7/13/14 · 下固定点',a,36,k=12,strap='solo')
        m.add(p)
        bracket(m,'原调节扣'+side(sig),P(261.,224.,105.),[0.,.66,1.],[1.,.22*sig,-.1*sig],30.,17.,3.77,'solo')
    h=[[ -112,48,750,12.,6.],[-95,68,815,12.,6.],[-28,71,834,12.,6.],[63,71,838,12.,6.],[147,71,831,12.,6.],[196,68,817,12.,6.],[199,44,757,12.,6.]]
    h=np.asarray(h)-[0,24,0,0,0]
    m.add(tube('11 | 提手',STR,'Webbing','K · 横向提环',h,width=[0.,0.,1.],n=44,m=10,profile=.74,line=.36))
def placebag(m,carry=False,include=False):
    k=Model()
    for p in m.parts:
        key=p.params.get('strap')
        if not include and key==('solo' if carry else 'wear'):continue
        q=p.copy();q.val('PackCoord',q.v)
        q.params['sheet']='Bag'
        if carry:q.v=place(q.v)
        k.add(q)
    return k
def fitbag(bag,tag):
    human=Model.read('tailor')
    m=Model(human,placebag(bag,True));qcache(m,tag)
    def col(p):return basbag(p) if p.params.get('sheet')=='Bag' else bas(p)
    pic(m,tag,angles=[(0,0),(90,0),(165,2),(-39,12)],sz=(608,599),ctr=(0,.058,.788),sc=.62,mode=col,red=True)
    for p in m.parts[len(human.parts):]:
        for q in human.parts:
            if (p.v.max(0)<q.v.min(0)).any() or (q.v.max(0)<p.v.min(0)).any():continue
            h=collisions(p,q)
            if len(h):
                v=p.v[p.q[h[:,0]]].reshape(-1,3)
                print(p.name,q.name,len(h),np.rint(np.r_[v.min(0),v.max(0)]).astype(int))
def make():
    b=Model.read('pack1');spare(b)
    w=Model();followstrap(w)
    for p in w.parts:p.v=undo(p.v)
    m=Model(b,w)
    for p in m.parts:p.params['sheet']='Bag'
    return m
if __name__=='__main__':
    m=make()
    qcmodel(m,'packw')
    fitbag(m,'backfit')
    test(placebag(m),'pack2')

