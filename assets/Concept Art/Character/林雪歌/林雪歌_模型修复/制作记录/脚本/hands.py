from meshlib import *
A=unit(np.array([.57,0,-.82]))
Y=np.array([0.,1.,0.]);B=np.cross(A,Y)
ORI=np.array([252.,0.,620.]);M=np.array([B,Y,A])
def raw(s='b'):
    g=load(s,[0] if s=='b' else [17,37])
    v,f=cat(g);v=(v*1000-ORI)@M.T
    return v,f
def sections(deg=0,s='b'):
    import trimesh
    v,f=raw(s)
    a=np.deg2rad(deg)
    P=np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
    v[:,:2]=v[:,:2]@P.T
    g=trimesh.Trimesh(vertices=v,faces=f,process=False)
    print(v.min(0),v.max(0))
    for k in np.arange(-10,102,4):
        sl=g.section(plane_origin=[0,0,k],plane_normal=[0,0,1])
        if sl is None:continue
        out=[]
        for x in sl.discrete:
            if len(x)<4:continue
            r=x[:,:2]
            c=(r.min(0)+r.max(0))*.5;d=np.ptp(r,axis=0)/2.
            U,V=np.linalg.eigh(np.cov(r.T))
            theta=(np.rad2deg(np.arctan2(*V[::-1,-1]))+90.)%180-90.
            out.append(tuple(float(round(w,1)) for w in np.r_[c,d,theta]))
        print(k,*sorted(out))

G='06 · 手臂与手'
def hand(m):
    # A 4x4 square cross-section per finger, with interior web edges at each branch.
    # The thumbs use the proximal branch, leaving the four distal webs uninterrupted.
    n=4;pieces=[]
    def perim(k):
        x=np.arange(n*k)
        return np.r_[x,np.full(n,n*k),n*k-x,np.zeros(n)].astype(int),np.r_[np.zeros(n*k),np.arange(n),np.full(n*k,n),n-np.arange(n)].astype(int)
    def palm(k,ring):
        ii,jj=perim(k);x,y=ii/(k*n),jj/n
        out=[]
        for row in ring:
            s,l,r,c,d,b,a=row
            u=x*2-1;v=y*2-1
            y1=c+d*v*np.sqrt(1-.62*u**4)+a*u+.97*(u*u-.5)
            # Shape the thumb mound and dorsal metacarpals.
            y1+=b*ease(.43,.008,x)*(1+.26*v)
            x1=mix(l,r,x)-np.sign(u)*2.1*v*v*abs(u)**4
            out.append(xy(x1,y1,s))
        return np.array(out)
    def split(P,k,div):
        ii,jj=perim(k)
        index={(int(i),int(j)):p for i,j,p in zip(ii,jj,P[-1])}
        paths=[]
        for i in div[1:-1]:
            for j in range(1,n):
                index[(n*i,j)]=mix(index[(n*i,0)],index[(n*i,n)],j/n)+[0,0,1.45*sin(j*pi/n)]
        for a,b in zip(div[:-1],div[1:]):
            paths.append(np.array([index[(a*n+i,j)] for i,j in zip(*perim(b-a))]))
        return paths
    base=palm(5,[[-20,-10,24,-2.6,10.9,0,0],[-12,-10.6,24,-2.6,11.,0,0],[-6,-10.8,25,-2.5,11,0,0],[-1,-10.9,26,-2.4,11.1,0.,-.7],[3,-12.4,29,-2.1,11.9,.3,-1.2],[7,-14.8,31.2,-2.1,12,1.5,-1.5],[11,-16.3,32.6,-2.5,12.2,2.6,-2.],[15,-17.6,34.2,-3.0,12.2,3.9,-2.4],[19,-19.2,35.2,-3.32,11.8,5.4,-2.3],[23,-20.3,36.25,-3.94,11.3,6.3,-2.],[27,-21.7,36.9,-4.48,10.85,7.4,-1.3],[30,-22.4,37.1,-4.8,10.3,8.35,-.9]])
    ii,jj=perim(5)
    base[-1,:,1]+=2.45*ease(9,4,ii)*ease(0,4,ii)-3.*ease(12,4,ii)*ease(0,4,ii)*(jj/2-1)
    base[-1,:,2]-=1.*ease(9,4,ii)*ease(0,4,ii)
    pieces.append(base)
    thumb,start=split(base,5,[0,1,5])
    outer=palm(4,[[34,-11.7,37.7,-5.3,9.99,1.5,-.35],[38,-10.8,38.4,-5.73,9.62,1.3,.05],[41,-10.2,39.1,-6.1,9.1,1.15,.4],[44,-9.8,39.6,-6.3,8.88,1.1,.56],[47,-9.9,40.1,-6.38,8.33,1.1,.62],[50,-9.8,40.15,-6.1,7.9,1.1,.72],[53,-9.6,40.3,-6.02,7.66,1.18,.9]])
    ii,jj=perim(4)
    # Stagger the webs along the curve of the knuckles.
    spread=ii/16
    influence=seq(len(outer))[:,None]**.81
    outer[:,:,2]-=(.2+6.55*ease(.24,.92,spread))*influence
    outer[:,:,0]+=1.65*sin(spread*pi)*influence
    outer[:,:,1]-=(.43+.98*influence**4)*cos(ii*pi/2)*(jj/2-1)*sin(spread*pi)**.4
    outer=np.concatenate([start[None],outer])
    pieces.append(outer)
    roots=[thumb]+split(outer,4,[0,1,2,3,4])
    fs=[
    [[33,-16.2,4.43,6.18,6.63],[36,-16.95,5.05,5.96,6.21],[39.2,-18.3,5.42,5.48,5.89],[42,-19.39,5.9,5.28,5.63],[44.,-20.16,6.1,5.29,5.67],[46.6,-21.47,6.17,5.0,5.44],[49.6,-23.2,6.59,4.81,4.94],[52.5,-24.7,6.98,4.02,4.1],[54.1,-25.65,7.1,2.8,2.97],[55.,-26.,7.1,1.2,1.35]],
    [[56.3,-3.12,-4.7,5.83,5.77],[60,-3.2,-4.28,5.48,5.38],[63,-3.36,-3.72,5.21,5.23],[65.9,-3.44,-3.11,5.23,5.12],[68.7,-3.57,-2.35,4.93,4.86],[71.3,-3.68,-1.58,4.7,4.77],[74.8,-3.71,-.24,4.51,4.53],[77.9,-3.74,1.14,4.5,4.56],[80.3,-3.84,2.18,4.29,4.22],[83.4,-3.86,3.47,3.98,4.02],[86.4,-3.94,4.67,3.72,3.58],[88.8,-4.02,5.13,2.72,2.71],[90.2,-4.12,5.44,1.12,1.25]],
    [[55.2,10.58,-6.25,6.32,6.13],[58,10.87,-6.34,6,5.92],[61.6,11.29,-6.02,5.68,5.73],[65,11.65,-5.7,5.51,5.38],[68,12.03,-5.09,5.42,5.31],[70.8,12.34,-4.53,5.4,5.25],[73.5,12.68,-4.08,5,4.81],[77.6,13.23,-3.33,4.82,4.56],[81.,13.61,-2.7,4.56,4.42],[83.8,13.98,-1.97,4.5,4.23],[86.7,14.28,-1.18,4.29,4.05],[90.3,14.45,-.73,4.12,3.95],[93.8,14.57,-.22,3.7,3.56],[96,14.6,-.06,2.68,2.56],[97.33,14.67,.17,1.2,1.21]],
    [[53.2,24.13,-5.9,5.6,5.84],[56,24.74,-6.1,5.4,5.63],[59.6,25.42,-5.97,5.27,5.32],[62.7,26.03,-5.66,5.2,5.14],[65.4,26.59,-5.3,5.1,4.98],[68.5,27.36,-4.97,4.74,4.55],[72.5,28.16,-4.53,4.58,4.16],[75.6,28.95,-4.19,4.47,3.96],[78.4,29.4,-3.99,4.45,3.8],[81.2,29.97,-3.83,4.22,3.73],[85,30.68,-3.71,3.6,3.31],[87.4,30.84,-3.71,2.6,2.48],[88.63,31.06,-3.74,1.18,1.22]],
    [[49.98,35.51,-3.25,5.09,4.85],[52.67,36.31,-3.12,4.8,4.61],[55.8,37.1,-2.97,4.5,4.33],[59.1,38.03,-2.76,4.34,4.04],[61.7,38.74,-2.7,4.32,3.96],[64.7,39.4,-2.57,4.08,3.71],[68.4,40.36,-2.55,3.92,3.42],[71.3,41.04,-2.54,3.78,3.38],[74.6,41.78,-2.54,3.52,3.07],[77.1,42.36,-2.57,2.76,2.39],[78.74,42.72,-2.65,1.3,1.15]]]
    t=ring_points(4*n,-.75*pi)[None,:]
    for i,(root,rows) in enumerate(zip(roots,fs)):
        s,x,y,w,d=np.array(rows).T[:,:,None]
        u=spow(cos(t),.91);v=spow(sin(t),.91)
        P=xy(x+w*u,y+d*v,s)
        # Rotate softly around the fingertip to round the nail bed.
        P[-3:,:,2]+=np.array([.15,.46,.4])[:,None]*v
        P[0]=.71*P[0]+.29*mix(root,P[1],.55)
        P=np.concatenate([root[None],P])
        pieces.append(P)
    v=[];qu=[];uv=[];islands=[];idx=0;nl=0
    for i,P in enumerate(pieces):
        p=gridpart('_','','','',P,True,cap=(False,i>=2),vs=lengths(P.mean(1)))
        # At seams orient each path identically, then weld the common perimeter.
        qu.append(p.q+nl);v.append(p.v);uv.append(p.uv);islands.append(p.ids+idx)
        nl+=len(p.v);idx+=p.ids.max()+1
    unique,first,rem=np.unique(np.concatenate(v),axis=0,return_index=True,return_inverse=True)
    q=rem[np.vstack(qu)]; V=unique.copy()
    # Local relaxation at the webs, protecting the fingertips and wrist edge.
    e=np.unique(np.sort(np.stack([q.ravel(),np.roll(q,1,axis=1).ravel()],1),1),axis=0)
    needs=np.maximum(np.exp(-((V[:,2]-31.)/6.8)**2)*ease(13,-5,V[:,0]),np.exp(-((V[:,2]-50.)/6.9)**2)*ease(-17,-8,V[:,0]))
    Dg=np.bincount(e.ravel())
    for j in range(9):
        dest=np.stack([np.bincount(e.ravel(),V[e[:,::-1],a].ravel())/Dg for a in range(3)],axis=1)
        V=mix(V,dest,(.45*needs)[:,None])
    a=np.deg2rad(55.)
    R=np.array([[cos(a),sin(a),0],[-sin(a),cos(a),0],[0,0,1.]])@M
    # Finger tags and local positions are preserved for texture baking.
    h=Part('06 | 手掌与五指.L',G,'Hand','b0,1 · B15,17,37,46',V@R+ORI,q,np.concatenate(uv),np.concatenate(islands),params=dict(line=.45))
    h.val('掌坐标',V);h.outside()
    m.add(h,h.mirror())
    return h
def quick():
    m=Model();hand(m);m.save('hands');qcache(m,'hands')
    testmodel(m,'ha0',(475,400),.127,(.280,.003,.581),angles=[(0,0),(80,11),(-55,4),(145,-12)],red=True,pick=lambda p:'.L' in p.name)
if __name__=='__main__':quick()
