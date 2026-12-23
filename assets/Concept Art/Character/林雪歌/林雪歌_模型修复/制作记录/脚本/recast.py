from artsuite import *
from textile import textile
import ink,dense
ALTERNATE=D/'独立衣装';ALTERNATE.mkdir(exist_ok=True)
def cast():
    m=Model.read('dressed')
    s=Model();s.parts=[p for p in m.parts if sheet(p)=='Cloth']
    dense.D=ALTERNATE
    dense.pertexel(s,'Cloth',194)
def recompute():
    m=Model.read('dressed')
    ink.D=ALTERNATE
    bake(m,'Cloth',textile,where=ALTERNATE)
def views():
    m=reopened()
    ab=[]
    for path in [T,ALTERNATE]:
        pr=preview(m,folder=path,subset=lambda p:sheet(p)=='Cloth')
        ab.append(pr)
    shots=[]
    for i,(a,b,c,scale) in enumerate([(90.,-3.,(.01,-.002,.921),.15),(-90.,0.,(-.036,-.002,.921),.15),(134.,-10.,(.024,.031,.892),.22),(0.,31.,(.004,-.035,.922),.217),(-8.,4.,(.003,.006,.786),.48),(180.,0.,(0.,.035,.791),.452)]):
        for pr in ab:
            shots.append(pr.draw(a,b,(614,462),scale,c,mode='tex',shade=.16,aa=2))
    for pr in ab:pr.close()
    grid(shots,4,gap=5).save(C/'recast.jpg',quality=97,subsampling=0)
    orig=np.array(Image.open(texfile('Cloth'))).astype(float)
    after=np.array(Image.open(texfile('Cloth',ALTERNATE))).astype(float)
    d=np.max(abs(orig-after),-1)
    print('shade differences',np.percentile(d,[50,75,90,95,99,99.9,100]),'larger',np.sum(d>15))
if __name__=='__main__':
    if 'baked' not in sys.argv:cast()
    recompute();views()