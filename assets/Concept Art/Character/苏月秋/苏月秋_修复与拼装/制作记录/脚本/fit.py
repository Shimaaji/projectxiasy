from lower import *
from head import basic
HM=.346
HZ=848.
HY=-12.
REAL=1.34
def adjust(p,shape=1):
    v=p.v;v[:,0]*=HM;v[:,1]=HY+v[:,1]*HM;v[:,2]=HZ+v[:,2]*HM
    if shape and p.params.get('zone')=='long':
        x,y,z=p.v.T
        guide=np.array([[850,68.,-119.],[865,63,-114],[880,60,-115],[895,59,-117],[910,58,-114],[924,57,-104],[940,57,-90],[960,57,-72],[982,59,-53],[1006,61,-40],[1020,63,-39],[1040,66,-41],[1052,69,-44],[1072,75,-51],[1092,76,-54],[1120,65,-42],[1144,63,-41.]])
        # Sweep a whole source cross-section into place with the same depth offset.
        target= PchipInterpolator(guide[:,0],guide[:,1:])(z+16.)
        mask=ease(1042,989,z)
        dy=target[:,1]-(-43.)+(12.65-4.75*gauss(z,920,29))*ease(991,945,z)
        y[:]+=mask*dy
        x[:]+=np.sign(x)*(target[:,0]-62.8)*mask
        z[:]-=4.6*ease(1004,842,z)
        improve(p,bound=.06,passes=2);finish(p,steps=3)
def draft(shape=1):
    n=Model.read('head');b=Model(Model.read('upper'),Model.read('lower'),Model.read('coat'))
    for p in n.parts:adjust(p,shape)
    p=b.get('01 | 颈部 · 埋入下颌')
    p.v[:,1]-=5.5*ease(962,1000,p.v[:,2])
    return Model(n,b)
def bas(p):
    if p.params.get('head'):return basic(p)
    return dict(Neck=(249,197,171),Knit=(224,201,171),Fleece=(247,222,193),Vest=(122,124,92),Placket=(243,228,204),Bow=(115,54,38),Knot=(89,42,26),Ribbon=(121,53,36),Rib=(124,126,93),Shirt=(251,235,204),ShirtTail=(244,229,199),Leather=(54,43,32),Leg=(240,187,164),Sock=(244,232,203),Hand=(247,192,169),Skirt=(86,84,61),Btn=(95,83,54),Stitch=(164,129,92),ShirtBtn=(211,177,139)).get(p.mat,(64,70,48))
def show(m,tag):
    pic(m,tag+'face',sz=(530,513),ctr=(0,0,1.015),sc=.437,angles=[(0,0),(90,0),(-55,14),(170,0)],mode=bas,red=False,shade=.62)
    pic(m,tag+'body',sz=(475,787),ctr=(0,0,.604),sc=1.26,angles=[(0,0),(90,0),(180,0)],mode=bas,red=False,shade=.52,cols=3)
def chk(m):
    hips=[p for p in m.parts if not p.params.get('head')]
    for p in m.parts:
        if not p.params.get('head'):continue
        for q in hips:
            if (p.v.min(0)>q.v.max(0)).any() or (q.v.min(0)>p.v.max(0)).any():continue
            hits=collisions(p,q)
            if len(hits):
                v=p.v[p.q[hits[:,0]]].mean(1)
                print(p.name,q.name,len(hits),np.rint(np.r_[v.min(0),v.max(0)]).astype(int))
if __name__=='__main__':
    for num in [0,1]:
        m=draft(num);chk(m);qcmodel(m,'fit'+str(num));show(m,'fit'+str(num))

