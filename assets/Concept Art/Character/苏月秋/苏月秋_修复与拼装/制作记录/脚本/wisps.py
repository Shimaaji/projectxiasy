from locks import *
from trimesh import Trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
def wire(p):
    return RayMeshIntersector(Trimesh(p.v,tris(p.q),process=False))
def surface(Q,acc,O,soft=1):
    direction=unit(Q-O)
    roots=O+direction*560.
    hits,idx,f=acc.intersects_location(roots,-direction,multiple_hits=False)
    R=Q.copy();R[idx]=hits
    radius=lens(R-O)
    for _ in range(soft):
        radius[1:-1]=(radius[:-2]+2*radius[1:-1]+radius[2:])*.25
    return O+direction*radius[:,None]
def hairs(m):
    a=m.get('03 | 后发与右翘梢');cap=wire(a);front=wire(m.get('03 | 分缝刘海与颊发'))
    def add(key,name,path,w,d,zone='cap',which=None,lift=0.,n=31,metal=.25,free=0.,s=1):
        C=resample(np.array(path)*[s,1,1],n)
        O=np.array([0.,0.,700.])
        U=unit(C-O);t=seq(n)
        if which:
            R=surface(C,which,O,2)
            # follow just this supporting shell and taper into the root
            bias=lift*np.sin(pi*t)**.64-3.2*ease(.13,0.,t)
            C=mix(R+U*bias[:,None],C,ease(1.-free,1.,t)[:,None] if free else 0.)
        wid=PchipInterpolator([0,.12,.43,.71,.87,.96,1.],[.14,.68,1.,.78,.44,.15,.035])(t)
        tan=unit(np.gradient(C,axis=0))
        U=unit(C-O)
        V=unit(np.cross(U,tan))
        ctrl=np.c_[C,w*wid+.12,d*wid**.78+.095]
        p=tube('03 | '+name,H,'Hair','h'+str(key)+' · 按原细束走向放样',ctrl,width=V,n=0,m=8,line=metal,zone=zone,detail=True)
        finish(p,steps=3)
        if any(len(x) for x in info(p)):resmooth(p,5)
        m.add(p)
    add(8,'后发 · 中缝左缘',[[-5,112,976],[-40,205,931],[-46,290,788],[-38,309,628],[-24,305,561],[8,266,511]],7.8,2.1,which=cap,lift=3.)
    add(16,'后发 · 中缝右缘',[[21,136,975],[83,202,922],[126,260,842],[134,293,742],[118,305,639],[50,291,548]],6.8,2,which=cap,lift=3.2)
    for s in [-1,1]:
        add(9 if s<0 else 12,'后发 · 外轮廓'+side(s),[[104,119,985],[195,190,885],[235,228,750],[246,246,643],[223,241,553],[191,225,502],[130,188,466]],8.7,2.55,which=cap,lift=6.2,s=s)
        add(24 if s>0 else '1/27','后发 · 内层回卷'+side(s),[[34,143,976],[117,194,907],[176,239,794],[196,263,710],[180,274,597],[147,264,537],[89,242,491]],13,3.6,which=cap,lift=1.15,s=s,metal=.32)
        add(25 if s<0 else 27,'耳后碎发'+side(s),[[199,128,900],[254,145,806],[281,168,670],[277,176,565],[252,174,510],[210,170,481]],6.8,2.,which=cap,lift=5,s=s,free=.19)
    add(13,'飞丝 · 右侧弧线.R',[[-42,-64,990],[-140,-45,967],[-225,-2,894],[-281,36,813],[-313,67,737],[-320,87,665],[-300,86,601]],6.7,1.95,which=cap,lift=5.2,free=.58)
    add(10,'飞丝 · 小辫上缘.L',[[57,-56,990],[169,6,944],[232,61,875],[267,95,801],[279,104,752],[275,108,701]],7.4,2.,which=cap,lift=3.5)
    add(23,'小辫 · 上分束.L',[[181,-143,816],[207,-127,794],[240,-88,755],[265,-30,718],[273,15,702],[267,79,682]],11,2.5,which=cap,lift=3.,free=.22)
    add(28,'小辫 · 下分束.L',[[240,-77,661],[260,-47,670],[271,-6,681],[271,48,685],[263,85,686]],5.4,1.65,which=cap,lift=2.7,free=.31)
    add(14,'刘海 · 中心左弯',[[0,-236,890],[24,-274,853],[35,-295,804],[35,-306,750],[27,-305,703],[14,-295,667],[-10,-275,628]],5.4,1.9,'front',front,2.,metal=.12)
    add(15,'刘海 · 中心右弯',[[-4,-235,892],[-29,-279,855],[-49,-300,801],[-54,-311,762],[-46,-313,713],[-29,-307,672],[6,-287,627]],6.35,2.4,'front',front,3.8,metal=.14)
    add(26,'刘海 · 斜分.L',[[72,-274,784],[94,-270,720],[116,-248,676],[150,-225,634],[184,-211,605]],4.9,1.76,'front',None,metal=.16)
    return m
def buildall():
    m=build();hairs(m)
    for p in m.parts:
        p.params['head']=True
        p.val('HeadCoord',p.v)
    return m
if __name__=='__main__':
    m=buildall();qcmodel(m,'head')
    shot(m,'heada',ctr=(0,0,.691),sc=.68,sz=(592,475),angles=[(0,0),(75,0),(-48,15),(158,20)])

