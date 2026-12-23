from ink import *
from flow import avg
from heal import rimloops,finish,improve,info,qcache
from scipy.sparse import identity
from scipy.sparse.linalg import spsolve
def disk(p,steps=3,w=0.):
    A=avg(p,w)
    # The folded sliver on Tripo island 101 is a disk. Reflow those existing quads
    # into the new back panel, fixing the surrounding exterior contour.
    reg=np.zeros(len(p.v),bool);reg[p.q[p.ids==101]]=True
    for _ in range(steps):
        reg[p.q[reg[p.q].any(1)]]=True
    x,y,z=p.v.T
    reg&=(x>15)&(x<100)&(y>43)&(z>861)&(z<928.5)
    for r in rimloops(p.q):reg[r]=False
    def measure(label):
        pp=p.v[p.q];a=unit(np.cross(pp[:,2]-pp[:,0],pp[:,3]-pp[:,1]))
        g=reg[p.q].any(1)&(pp[:,:,2].mean(1)<923)
        wrong=np.where(g&(a@[.38,.89,.23]<.1))[0]
        print(label,reg.sum(),'wrong',len(wrong),'normal',round((a[g]@[.38,.89,.23]).min(),3), 'quads',wrong[:6])
    measure('before')
    old=p.v.copy()
    bv=spsolve(identity(reg.sum(),format='csr')-A[reg][:,reg],A[reg][:,~reg]@p.v[~reg])
    p.v[reg]=bv
    n=np.array([.395,.90,.19]);n=unit(n);K=unit(np.cross(n,[0,0,1.]));J=unit(np.cross(K,n))
    def lift(P):
        u,v=((P-[62.,73.,913.])@np.column_stack((K,J))).T
        return np.column_stack([np.ones_like(u),u,v,u*v,u*u,v*v])
    neighborhood=(lens(old-[62.,73.,913.])<27.)&(old[:,2]<928.)&(p.attrs['法向']@n>.66)
    f=np.linalg.lstsq(lift(old[neighborhood]),old[neighborhood]@n,rcond=None)[0]
    target=lift(bv)@f
    amp=ease(24,7,lens(bv-[62.,73.,913.]))*ease(929,921,bv[:,2])
    p.v[reg]+=np.outer((target-bv@n)*amp,n)
    finish(p,steps=3)
    bad,cuts=info(p)
    print('quality',len(bad),len(cuts),'max_delta source',lens(old-p.v).max())
    measure('after')
    return reg
def test():
    m=Model.read('glaze');p=next(o for o in m.parts if o.mat=='Knit')
    for steps in [1,2,3,4,5]:
        try:disk(p.copy(),steps)
        except Exception as e:print('fail',e)
def make():
    from wear import placebag
    m=Model.read('glaze')
    for p in m.parts:
        if p.mat=='Knit':
            touched=disk(p,1);p.val('后肩重排',touched.astype('f'))
        if p.mat=='Shirt' and '领下' in p.name:
            x,y,z=p.v.T
            w=ease(931.,946.,z)*ease(3,10,abs(x))
            z+=5.2*w;y+=.9*w
        if p.mat=='Teeth':
            x,y,z=p.attrs['HeadCoord'].T
            d=ease(-175,-219,y)*ease(496,482,z)
            p.v[:,1]+=d*3.15*.346
            p.attrs['HeadCoord'][:,1]+=d*3.15
    m.save('set1');qcache(m,'set1')
    qcache(Model(m,placebag(Model.read('bag3'),True)),'carry1')
if __name__=='__main__':make()
