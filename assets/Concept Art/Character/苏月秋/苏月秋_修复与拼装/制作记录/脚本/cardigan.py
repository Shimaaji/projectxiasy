from parts import *
import shapely
B='05 · 毛领开衫';G='06 · 衬衣与背心';U='07 · 百褶裙与腿';V='08 · 鞋袜';Wrist='09 · 双手'
def fillpanel(s):
    inp=select0(s,0,(s.comp==0)&(s.labels!=1),ml=.55,lim=8)
    v,f,u,l,o=inp
    # One folded quad at the shoulder lies exactly on the patch border.
    reject={i for i,q in enumerate(f) if 26049 in q and l[i]==101}
    assert len(reject)==1
    f,u,l,o=[[q for i,q in enumerate(col) if i not in reject] for col in [f,u,l,o]]
    r=rimloops(f)[0]
    left,right=r.index(2907),r.index(25813)
    line=r[left:right+1]
    # The scan cut into the upper back. Complete that jagged edge below the fleece.
    arc=resample([v[line[-1]],[50,78,928],[20,84,926],[0,85,925.5],[-34,82,926],v[line[0]]],12)
    ring=line+list(range(len(v),len(v)+len(arc)-2));v=np.vstack([v,arc[1:-1]])
    v[r[110],0]-=2.;v[r[115],0]+=1.9
    poly=v[ring][:,[0,2]];shape=shapely.Polygon(poly)
    assert shape.is_valid,shapely.is_valid_reason(shape)
    tris0=shapely.get_parts(shapely.constrained_delaunay_triangles(shape))
    assert len(tris0)==len(poly)-2
    for rec in tris0:
        coords=np.array(rec.exterior.coords)[:-1]
        at=cKDTree(poly).query(coords)[1];pts=v[np.array(ring)[at]]
        if np.cross(pts[1]-pts[0],pts[2]-pts[0])[1]<0:at=at[::-1]
        f.append(np.array(ring)[at].tolist());u.append((poly[at]-[-120,850])/[240.,120.]);l.append(608);o.append(-2)
    # Add shoulder coverage toward the neck along the existing open edge.
    r=rimloops(f)[0];a=r.index(line[0]);b=r.index(line[-1])
    src=r[a-24:b+25]
    vv=v[src];n=len(src)
    assert vv[0,0]<0 and vv[-1,0]>0
    curve=resample([vv[0],[-56,-81,832],[-57,-61,866],[-57,-39,895],[-58,-21,917],[-60,0,933],[-57,31,945],[-43,52,950],[0,62,954],[43,52,950],[57,31,945],[60,0,933],[57,-21,917],[56,-39,895],[53,-60,866],[49,-79,835],vv[-1]],n)
    # Parameter along the U-shaped neckline, based on edge arc length and anchor locations.
    a0=lengths(vv)
    arcmap=np.interp(a0,[0,a0[16],a0[24],a0[-25],a0[-17],1],[0,.25,.37,.63,.75,1])
    goal=CubicSpline(seq(n),curve)(arcmap)
    blend=ease(0,.125,np.minimum(a0,1-a0))[:,None]
    goal=mix(vv,goal,.87*blend+.13)
    last=src
    for step in range(1,5):
        t=step/4
        vs=mix(vv,goal,t)
        vs[:,2]+=np.sin(pi*t)*2.2*blend[:,0]
        inds=[src[0]]+list(range(len(v),len(v)+n-2))+[src[-1]]
        v=np.vstack([v,vs[1:-1]])
        for j in range(n-1):
            q=[last[j+1],last[j],inds[j],inds[j+1]]
            uv=np.array([[a0[j+1],(step-1)/4],[a0[j],(step-1)/4],[a0[j],t],[a0[j+1],t]])
            drop=[0,1,3] if j==0 else [0,1,2] if j==n-2 else [0,1,2,3]
            f.append([q[k] for k in drop]);u.append(uv[drop]);l.append(609);o.append(-2)
        last=inds
    p=convert(orient(v,f,u,l,o),'05 | 针织开衫 · 袖与口袋',B,'Knit','b0 · 后肩补网',line=1.)
    p.attrs['TripoID'][p.attrs['TripoID']>len(s.v)]=0
    w=np.zeros(len(p.v));w[p.q[p.ids>=608]]=1.;relax(p,w,steps=5,amount=.48,edges=2,fall=.32)
    finish(p);resmooth(p)
    return p
def cuffs(p):
    # Turn both open cuffs inward, leaving sufficient space for the wrists.
    for ring in rimloops(p.q)[1:]:
        v=p.v[ring];ctr=v.mean(0);s=np.sign(ctr[0])
        T=unit(np.array([-s*.56,.1,.84]))
        u=(v-ctr)@T
        X=(v-ctr)-np.outer(u,T)
        rows=[ctr+X*scale+np.outer(u+dd,T) for scale,dd in [(.95,-.75),(.86,-.3),(.83,1.35),(.82,5.),(.78,10.)]]
        append_band(p,ring,rows,620)
    finish(p,steps=4)
def fur(s):
    p=part(s,1,'05 | 绒毛翻领',B,'Fleece',mask=s.labels==1,ml=.55,params={'line':.75})
    # Roll over the free edge of the fur and seat it into the new back panel.
    x,y,z=p.v.T
    top=ease(780,905,z)
    p.v[:,2]+=2.4*top;p.v[:,1]+=2.*ease(0,75,y)*top
    ring=rimloops(p.q)[0]
    p0=p.v[ring];x,y,z=p0.T
    ax=unit(xy(-x*.0043,-y*.0092,-ease(835,920,z)*1.33))
    k=ease(764,829,z)
    rows=[p0+ax*(k*a+.04)[:,None] for a in [1.9,5.2,10.]]
    append_band(p,ring,rows,610)
    finish(p);resmooth(p)
    return p
def coat():
    s=components('b');m=Model()
    p=fillpanel(s);cuffs(p);m.add(p)
    m.add(fur(s));return m
if __name__=='__main__':
    m=coat()
    for p in m.parts:check(p,True)
    qcmodel(m,'coat')
    for k in [1,2]:
        pic(m,'coa'+str(k),None if k==2 else [m.parts[0].name],angles=[(0,0),(180,0),(45,15),(150,35)],sz=(430,310),ctr=(0.,0.,.868),sc=.271,mode='id',red=True)

