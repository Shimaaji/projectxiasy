from heal import *
from scipy.ndimage import gaussian_filter1d
from hands import A,B,M,ORI
J='10 · 湖青外套'
H='11 · 领结与衬衫'
K='12 · 披肩与兜帽'
LK='07 · 腰腿与短袜'
SS='09 · 百褶裙'
def blazer(s,m):
    def edit(v,f,u,l,o):
        # Splay two tiny pinched darts at the lapel roots before refinement.
        a=adjmat(v,f)
        pts=np.unique(np.concatenate([q for row,q in zip(o,f) if row in [1074,3259,3260,3261,2632]]))
        mask=np.zeros(len(v));mask[pts]=1.
        w=spread(a,mask,2,.37)[:,None]
        for i in range(4):v+=.42*w*(a@v-v)
        return v,f,u,l,o
    labs=[0,57,63,82,83,84,87,95]
    p=native_clean(s,labs,'Jacket',J,'Jacket',edit=edit,reject=lid(s,0,[0,-20,679])+[722],line=.72)
    # Preserve the original inner turn of the cuffs. Open out the lower jacket,
    # removing only the obstructing transverse disk on the inside.
    x,y,z=p.v.T
    u=(np.column_stack([abs(x),y,z])-ORI)@M.T
    p.val('袖向',u)
    m.add(p)
    return p
def cape(s,m):
    def edits(v,f,u,l,o):
        # Both halves of the clasp socket overlap where Tripo folded them closed.
        for idx,side in [(50,-1),(52,1)]:
            ix=s.groups[idx]
            x=v[ix,0];v[ix,0]=3.908+side*mix(.46,4.16,((x-3.908)*side+1.23)/5.4)
        return v,f,u,l,o
    p=native_clean(s,[2,25,27,35,50,52],'Cape',K,'Cape',edit=edits,line=1.)
    m.add(p);return p
def native_skirt(s,m):
    # Correct the crossing folds from the first complete undistorted ring.
    # Keep all lower pleat valleys, a closed hem and the original inner surface.
    allids=s.pick([1,91,94])
    omit=[i for i in allids if s.v[s.faces[i],2].max()>640]
    def edits(v,f,u,l,o):
        north=norm(v,s.f)
        e=incidence(f);links=defaultdict(list)
        for a,b in e:links[a].append(b);links[b].append(a)
        verts=np.unique(np.concatenate(f))
        zsource=v[:,2].copy()
        for zz,z1 in [(580,597),(600,617),(618,640)]:
            unseen={i for i in verts if zz<zsource[i]<z1}
            while unseen:
                ring=[unseen.pop()]
                while True:
                    nxt=[k for k in links[ring[-1]] if k in unseen]
                    if not nxt:break
                    b=nxt[0];unseen.remove(b);ring.append(b)
                assert len(ring)>110
                P=v[ring];base=P[:,:2]+[0.,16]
                sign=np.sign(np.sum(north[ring,:2]*base))
                rad=lens(base)
                # Angular order uses an arc parameter over each actual ring.
                d=np.sign(np.sum(np.sin(np.diff(np.arctan2(base[:,0],-base[:,1])))))
                a=np.unwrap(np.arctan2(base[:,0],-base[:,1]))
                leng=lens(np.roll(base,-1,axis=0)-base)
                t=np.r_[0,np.cumsum(leng[:-1])]/leng.sum()
                target=d*2*pi*t
                a0=target+gaussian_filter1d(a-target,4,mode='wrap')
                phase=1 if zz>590 else .53
                a=mix(a,a0,phase)
                z=P[:,2].mean()
                t0=(z-583.)/(629.-583.)
                xr=125.-16*t0;yr=86.-10*t0
                R=1./np.sqrt((sin(a)/xr)**2+(cos(a)/yr)**2)
                fval=rad-gaussian_filter1d(rad,1.9,mode='wrap')
                r=R+sign*1.52+fval*(1.-.8*t0)*.59
                dest=np.c_[sin(a)*r,-cos(a)*r]
                w=np.clip(.49+t0*1.4,0,1)
                v[ring,:2]=mix(base,dest,w)-[0.,16]
                v[ring,2]+=[3.8,12.,23.][[580,600,618].index(zz)]
        return v,f,u,l,o
    p=native_clean(s,[1,91,94],'Skirt',SS,'Skirt',edit=edits,reject=omit,line=.85)
    # Keep each side of the inward pleat separate. Only the fabric around a
    # crossing receives displacement, tapering at the next pair of loops.
    for k in range(7):
        hits=collisions(p,either=True)
        if not len(hits):break
        sel=p.q[np.unique(hits.ravel())]
        A=p.v[sel]
        n=unit(np.cross(A[:,2]-A[:,0],A[:,3]-A[:,1]))
        shift=np.zeros_like(p.v);np.add.at(shift,sel.ravel(),n.repeat(4,axis=0))
        mat=adjmat(p.v,p.q)
        shift=unit(shift)*.54
        p.v+=.7*shift+.53*(mat@shift)
    improve(p,bound=.06)
    m.add(p);return p
def legs(s,m):
    p=native_clean(s,[3,4,22,23,65],'Legs',LK,'Legs',line=.63)
    x,y,z=p.v.T
    # Keep visible calf, knee and rib top untouched, taper the hidden upper band.
    w=ease(514,605,z)
    x*=1.-.102*w
    y[:]=(y+16)*(1-.127*w)-16
    m.add(p);return p
def neckset(s,m):
    d=cases('k')
    for lab,key,mat in [('Collar',[5,15,89],'Collar'),('Tie',d['Tie'],'Tie'),('BowL',d['BowL'],'Ribbon'),('BowR',d['BowR'],'Ribbon'),('Buckle',d['Buckle'],'Buckle'),('PocketL',d['PocketL'],'Pocket'),('PocketR',d['PocketR'],'Pocket')]:
        p=native_clean(s,key,lab,J if lab.startswith('Pocket') else H,mat,line=.61)
        m.add(p)
    for i in [15,16]:
        p=native_clean(s,None,'Button'+str(i),J,'Brass',comp=i,line=.4)
        m.add(p)
def build():
    s=Source('k');m=Model()
    blazer(s,m);cape(s,m);native_skirt(s,m);legs(s,m);neckset(s,m)
    if 'tune' in globals():tune(m)
    return m
def quick(m):
    m.save('wear');qcache(m,'wear')
    status(m)
    testmodel(m,'wear',(540,462),.557,(.0,.0,.754),angles=[(0,0),(50,2),(180,0),(-40,-25)],red=True)
    from sections import waist
    waist(m)
def tune(m):
    p=m.get('Cape');j=m.get('Jacket')
    x,y,z=j.v.T
    w=ease(811,867,z)*(1.-ease(894,943,z))*ease(20,50,abs(x))
    y[:]+=w*(-y)*.075
    x[:]*=1.-w*.043
    z[:]-=1.1*w
    # Narrow the hidden upper sleeve along its local axis under the cape.
    for sign in [-1,1]:
        Q=(j.v*[sign,1,1]-ORI)@M.T
        u,t,s=Q.T
        f=ease(-102,-162,s)*ease(-335,-248,s)*ease(65,123,x*sign)
        u[:]-=f*(.09*u+2.1+2.2*(sign<0))
        t[:]-=f*(.13*(t-4)+3.2*(sign<0))
        j.v[:]=(Q@M+ORI)*[sign,1,1]
    x,y,z=p.v.T
    w=ease(797,842,z)*ease(951,913,z)*ease(-31,-61,y)*ease(140,75,abs(x))
    y[:]-=4.6*w
    y[:]+=ease(108,66,np.abs(x))*ease(917,943,z)*ease(0,34,y)*ease(100,55,y)*6.1
    w=ease(102,54,abs(x))*ease(918,942,z)*ease(57,16,abs(y))
    x[:]+=(x-3.5)*w*.136
    z[:]+=3.3*w
    # Move the under-layer tie behind the clasp and keep it seated on the blouse.
    x,y,z=m.get('Tie').v.T
    y[:]+=5.5*ease(876,905,z)*ease(939,923,z)
    for a in ['BowL','BowR','Buckle']:m.get(a).v[:,1]-=5.2
    b=m.get('Collar');b.v+=np.array([0.,-1.54,.68])
    for a in ['PocketL','PocketR']:m.get(a).v[:,1]-=.91
    for a in ['Button15','Button16']:m.get(a).v[:,1]-=.78
    finish(j,steps=2)
    finish(p,steps=2)

def sewing(m):
    # Ease the left shoulder only below the cape. Retain the sleeve fold landmarks.
    p=m.get('Jacket')
    w=np.exp(-np.sum(((p.v-[-96.,-6.,907.])/[25.,48.,20.])**2,axis=1))
    p.v+=w[:,None]*[5.,0.,-3.4]
    rings=rimloops(p.q)
    for ring in rings:
        v=p.v[ring]
        if abs(v[:,0].mean())<190:continue
        sign=np.sign(v[:,0].mean())
        Q=(v*[sign,1,1]-ORI)@M.T
        uv=Q[:,:2]-[2.,10.]
        theta=np.arctan2(uv[:,0],-uv[:,1])
        P=[]
        for tt,rr in [(-5.,1.01),(-11.5,1.025),(-14.,.98),(-14.6,.91),(-14.7,.63),(-14.9,.36)]:
            P.append((xy(2.+rr*uv[:,0],10.+rr*uv[:,1],tt+.32*(Q[:,2]+2))@M+ORI)*[sign,1,1])
        append_band(p,ring,P,602+int(sign))
    p.val('袖向',(p.v*[np.sign(1.),1,1]*np.c_[np.sign(p.v[:,0]),np.ones((len(p.v),2))]-ORI)@M.T)
    finish(p)
    # The old sock ended above the side of the loafer. Extend its own perimeter
    # below the throat, rolling the back seam inside the heel cup.
    l=m.get('Legs');x,y,z=l.v.T
    t=ease(128,78,z)
    x[:]+=t*np.sign(x)*1.72
    y[:]=mix(y,8.+(y-9.)*.82,t)
    y[:]-=1.6*t*ease(1.,-20.,y)
    for ring in rimloops(l.q):
        v=l.v[ring];sign=np.sign(v[:,0].mean())
        th=np.arctan2((abs(v[:,0])-96.3)/23.8,-(v[:,1]-6.4)/34.5)
        P=[]
        for step,end in [(.24,26.3),(.57,26),(.84,26),(.96,26)]:
            dest=xy(sign*(96.7+22.9*sin(th)),5.3-35.7*cos(th),end+4.3*(-cos(th)))
            # The top of the sole has an upward arch at the heel, keep fabric off it.
            dest[:,2]=np.maximum(29.+ease(-30,4,dest[:,1])*4.,dest[:,2])
            P.append(mix(v,dest,step))
        append_band(l,ring,P,712+int(sign))
    finish(l)
def hands_shoes(m):
    import hands
    hands.hand(m)
    for p in m.parts:
        if p.mat!='Hand':continue
        sign=np.sign(p.v[:,0].mean());Q=(p.v*[sign,1,1]-ORI)@M.T
        u,y,s=Q.T;w=ease(32,-2,s)
        u[:]=mix(u,(u-5.8)*.922+2.6,w)
        y[:]=mix(y,(y-5.5)*.926+9.,w)
        p.v[:]=(Q@M+ORI)*[sign,1,1]
    from lower import shoes
    shoes(m)
def addshirt(m):
    # Underlap extends only into the protected volume beneath the tailored lapels.
    # The dimensions were read from the scan in the local tangential sections.
    row=np.array([[790,1.6,-86.3,12,3.4],[800,1.8,-87.,14,3.7],[812,2.,-86.6,16,4.],[827,2.2,-85.4,19,4.4],[843,2.6,-82.6,24,6.1],[860,2.7,-77.6,29,8.3],[877,3.,-68.,34.,8.9],[891,3.1,-57.8,37.,9.5],[906,3.4,-47.6,40.2,10.4],[914,3.5,-41.4,40.2,11.8],[926,3.8,-39.6,40.8,14.8],[937,3.9,-40.,36.1,14.5],[946,3.7,-42.5,29.3,14.5],[950,3.6,-42.4,24.5,13.]])
    t=seq(21)[None,:]*2.-1
    z,x,y,w,d=row.T[:,:,None]
    P=xy(x+w*t,y+d*t*t,z)
    p=gridpart('Shirt',H,'Shirt','k44 · b4 / B19',P,line=.37)
    p.axis([0,-1,0]);m.add(p)
    # Neck reaches into the face behind the jaw. Its top seam is hidden.
    ctrl=np.array([[925,4.,-2.,29.,30.],[931,4.,-2.,29.,30.6],[939,4.,-3.5,28.,30.7],[945,4.,-5.,26.,30.],[950,3.9,-6.,24.9,29.7],[956,3.7,-7.5,23.8,29.2],[962,3.5,-9.5,22.,28.5],[970,3.,-12.,21.,27.9],[976,2.2,-14.4,20.65,27.4],[981,1.6,-16.1,20.4,27.5],[987,1.2,-17.4,20.38,27.8],[993,.85,-18.2,20.8,28.2],[999,.6,-18.9,21.,28.4],[1006,.3,-19.,21.8,28.8],[1012,0.,-19.,22.5,29.]])
    t=ring_points(40,-pi)[None,:]
    z,x,y,w,d=ctrl.T[:,:,None]
    P=xy(x+w*sin(t),y-d*cos(t),z)
    p=gridpart('Neck',H,'Neck','k44 · b45 / B35',P,True,line=.51);p.outside();m.add(p)
def yoke(m):
    # Cover the open transition between the shirt stand and hood lining.
    t=ring_points(56,-np.pi)[None,:]
    r=np.array([[21.8,27.,-10.5,964.,19.],[23.,28.,-10.,964.,18.],[24.,29.,-9.5,962.,18.],[26.,29.5,-8.,952.,16.],[28.,31.,-6.,948.,15.],[34.,34.9,-5.,945.,15.],[40.,40.,-4.,941.,16.],[47.,45.,-2.,940.,19.],[51.,47.,0.,938.,22.],[56.,51.,1.,934.,21.]])
    w,d,cy,z,dz=r.T[:,:,None]
    P=xy(3.5+w*sin(t),cy-d*cos(t),z-dz*ease(.19,1,cos(t))+(8.*ease(30,46,w)+14.8*np.exp(-((w-40.)/8.)**2))*ease(.05,-.48,cos(t)))
    p=gridpart('Yoke',H,'Stand','k44 · b4',P,True,line=.14)
    p.axis([0,0,1]);m.add(p)
def body():
    m=build()
    sewing(m);hands_shoes(m);addshirt(m);yoke(m)
    return m
def output():
    m=body()
    m.save('body');qcache(m,'body')
    testmodel(m,'outfit',(537,789),1.04,(0.,0.,.5),angles=[(0,0),(90,0),(180,0),(40,0)],red=True)
    testmodel(m,'bust',(580,470),.237,(0.,-.038,.913),angles=[(0,0),(80,4),(-31,-28),(0,35)],red=True)
    testmodel(m,'shoe',(446,320),.164,(.096,-.024,.07),angles=[(90,0),(-37,16)],red=True)
    testmodel(m,'hand',(410,337),.156,(.277,.009,.581),angles=[(0,0),(105,-44)],red=True)
if __name__=='__main__':output()