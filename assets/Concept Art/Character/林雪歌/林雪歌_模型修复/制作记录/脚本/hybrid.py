from nativehair import *
import portrait
def guard(m):
    # A radial ray envelope from the fitted facial surface, including brows and lashes.
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    protected=m.renderdata(lambda p:p.group[:2] in ('01','02'))
    v,f=cat(protected)
    I=RayMeshIntersector(trimesh.Trimesh(v*1000.,f,process=False))
    for p in m.parts:
        tag=p.params.get('tag')
        if tag not in ('Fringe4','Fringe3','Fringe5','Fringe6','Fringe7','N10','SideL','SideR'):continue
        x,y,z=p.v.T
        if tag in ('Fringe3','Fringe5','Fringe6'):
            x[:]+=np.sign(x)*np.exp(-((z-410)/78.)**2)*ease(144,180,abs(x))*10.5
        pos=xy(np.zeros(len(x)),-15.,z)
        d=unit(p.v-pos);r=lens(p.v-pos)
        xyz,i0,_=I.intersects_location(pos+640.*d,-d,multiple_hits=False)
        bound=np.zeros(len(x))
        bound[i0]=lens(xyz-pos[i0])
        a=ease(289,359,z)*ease(605,534,z)
        if tag in ['Fringe4','Fringe6']:a=ease(298,361,z)*ease(740,633,z)
        if tag in ['SideL','SideR']:a*=ease(65,99,-y)
        diff=np.minimum(31.,np.maximum(0.,bound+4.-r))*a
        mat=adjmat(p.v,p.q)
        diff0=diff.copy()
        for _ in range(8):
            diff=.74*(mat@diff)+.26*diff
            diff=np.maximum(diff,diff0*.94)
        p.v+=d*diff[:,None]
        finish(p,steps=3)
def main_tail(m,old,fit=False):
    for i in range(80,94):
        p=old.parts[i].copy()
        x,y,z=p.v.T
        x[:]+=17.6-6.*ease(780,966,z)
        y[:]-=48.-13*ease(743,970,z)
        z[:]+=5.1
        if i==81:z[:]+=2.9*(1-ease(25,180,z))
        p.source+=' / j1'
        p.params['tag']='R'+str(i)
        m.add(p)
    if fit:
        import fit as align
        s=Source('j');v=s.v.copy()
        v[:,0]+=85.49
        tar={0:(v*.001,s.f,None)}
        align.fit(m,tar,lambda p:p.group[:2]=='05','newtail',scale=1.235,ctr=(.066,0,.50),niter=5)
    for p in m.parts:
        if p.group[:2]!='05':continue
        n,k=p.params['shape'];a=p.v[:n*k].reshape(n,k,3).mean(1);t=unit(np.gradient(a,axis=0))
        p.val('Flow',np.vstack([np.repeat(t,k,axis=0),t[0],t[-1]]))
        p.val('Radial',unit((p.v-[0,-5,517])/[340,330,352]))
def ornament(m,old):
    # Scale the six-armed crystal to the newer head source and seat it on a concealed pin.
    o=old.parts[94].copy()
    T0=unit(np.array([.879,.477,0]))
    N0=unit(np.cross(T0,[0,.355,1]))
    Z0=unit(np.cross(N0,T0))
    T=unit(np.array([1.,.28,.045]))
    N=unit(np.cross(T,[0,.291,1.]))
    Z=unit(np.cross(N,T))
    c=np.array([239.,-180.,854.])
    o.v=((o.v-[228.,-128.,857.])@np.array([T0,Z0,N0]).T*[1.065,1.065,1.])@np.array([T,Z,N])+c
    o.params['tag']='Pin';o.group=S;o.source='j3 / h23'
    m.add(o)
    p=old.parts[95].copy();p.params['tag']='TieIn';p.group=B
    p.v+=[12.,-32.,-2.]
    m.add(p)
    m.add(tube('06 | 雪花 · 夹脚',S,'SnowBase','j3 • 遮挡区补夹具',np.array([np.r_[c-N*y,r] for y,r in [(3,10),(6,13.2),(10,14.2),(16,11.6),(28,8.6),(61,8.6),(108,9.8),(128,10.)]]),width=T,n=21,m=12,line=.36))
def build(fit=False):
    m=Model.read('portrait');n=Model.read('nlocks');old=Model.read('head')
    for p in n.parts:
        k=p.params['tag']
        if p.group[:2] in ['05','06'] or k in ['N8','N13']:continue
        if k in ('N23','N24'):continue
        m.add(p)
    guard(m);main_tail(m,old,fit);ornament(m,old)
    return m
def outputs(fit=False):
    m=build(fit)
    m.save('hybrid');qcache(m,'hybrid');render(m,'hy')
    testmodel(m,'hyface',(650,500),.66,(0,-.12,.36),angles=[(0,0),(67,5)],modes=['color'],color=color,red=True)
if __name__=='__main__':outputs('fit' in sys.argv)
