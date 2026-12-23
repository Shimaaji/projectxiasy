from vest import *
def sock(s):
    vv=s.v[s.ix,2];z=np.add.reduceat(vv,s.sizes.cumsum()-s.sizes)/s.sizes
    p=part(s,8,'08 | 短袜.R',V,'Sock',mask=(s.sh==8)&(z<173),ml=.55,params={'line':.69})
    for ring in rimloops(p.q):
        v=p.v[ring]
        if v[:,2].mean()<100:
            a=v.copy();a[:,2]-=10.
            b=a.copy();b[:,:2]=mix(b[:,:2],[-95,50],.11);b[:,2]-=8.
            append_band(p,ring,[a,b],701)
        else:
            theta=np.unwrap(np.arctan2((v[:,1]-53)/29,(v[:,0]+95)/26))
            e=np.sign(theta[-1]-theta[0]);ang=ring_points(len(v))*e
            theta=mix(theta,ang+np.mean(theta-ang),.48)
            rows=[]
            for w,d,h in [(26,30,176),(27.7,31.7,180),(27.65,31.85,184.6),(27.,31.6,187.7),(25.8,30.3,188.5),(24.1,28.7,188.1),(23.2,27.4,186.7),(22.8,27.0,182.),(21.8,26.,177.)]:
                rows.append(xy(-95.7+w*cos(theta),52.1+d*sin(theta),h-.55*sin(theta)+1.27*cos(theta)))
            append_band(p,ring,rows,702)
    finish(p);resmooth(p)
    return p
def shoe(lib):
    p=rawpart(lib,'b5','08 | 乐福鞋.R',V,'Leather',.96)
    # Rest both heel block and forefoot on one plane while preserving the arch.
    x,y,z=p.v.T
    z-=4.397*ease(24,65,y)*ease(56,15,z)
    lo=np.maximum(0.,z);z[:]=lo*ease(-.06,1.36,lo)
    z[z<.055]=0
    p.params['split']=46.
    finish(p)
    return p
def skirt(m,lib):
    p=rawpart(lib,'b2','07 | 橄榄百褶裙',U,'Skirt',1.)
    x,y,z=p.v.T
    x*=1+.017*ease(518,603,z)
    y+=(y-9)*.032*ease(530,596,z)
    # Even the waistline where the original pieces cut through it. Keep the stepped lower edge.
    for ring in rimloops(p.q):
        if p.v[ring,2].mean()<550:continue
        p.v[ring,2]=mix(p.v[ring,2],650.,.55)
    finish(p)
    p.params['split']=40
    m.add(p)
    p=rawpart(lib,'b7','07 | 腰腿 · 连续网格',U,'Leg',.96)
    x,y,z=p.v.T
    w=ease(517,634,z)
    x*=1.-.158*w
    y[:]=mix(y,(y-7)*.79+5.0,w)
    # Make room inside the socks while keeping the ankle contour at the cuff.
    t=ease(227,186,z)
    x[:]=mix(x,np.sign(x)*95.7+(x-np.sign(x)*96.)*.857,t)
    y[:]=mix(y,52.+(y-52.)*.84,t)
    finish(p)
    # Waist continuation is under the knit, ankle ends remain inside the socks.
    m.add(p)
def hands(m,lib):
    p=rawpart(lib,'b1','09 | 手与腕.L',Wrist,'Hand',.71)
    # Keep the intact set of five fingers. A duplicate island overlapped the ring finger.
    ring=rimloops(p.q)[0]
    v=p.v[ring];center=v.mean(0)
    T=unit(np.array([-.583,.061,.824]))
    raw=v-center
    off=raw@T
    cross=raw-np.outer(off,T)
    rows=[center+np.outer(off+t,T)+cross*scale for t,scale in [(3,1.05),(9,1.14),(18,1.23),(30,1.32)]]
    append_band(p,ring,rows,702)
    finish(p);m.add(p,p.mirror())
def make():
    m=Model();lib=Model.read('b1');s=components('b')
    hands(m,lib);skirt(m,lib)
    for p in [sock(s),shoe(lib)]:
        m.add(p,p.mirror(p.name.replace('.R','.L')))
    return m
if __name__=='__main__':
    m=make();qcmodel(m,'lower')
    n=Model(m,Model.read('upper'),Model.read('coat'));qcache(n,'body')
    pic(m,'footcheck',lambda p:p.group==V or p.mat=='Leg',angles=[(0,0),(90,0),(180,0),(-48,14)],sz=(415,337),ctr=(0,.025,.108),sc=.246,red=True)
    pic(n,'outfit0',ctr=(0,0,.54),sc=1.14,sz=(411,585),red=True)

