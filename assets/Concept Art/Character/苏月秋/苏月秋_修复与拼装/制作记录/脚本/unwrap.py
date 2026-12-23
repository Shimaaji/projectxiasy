from unwrapopt import *
import cv2
from scipy.sparse.csgraph import breadth_first_order,maximum_flow
def dual(p):
    q=p.q;idx,jdx=edgepairs(q)
    x=p.v[q]
    vec=np.roll(x,-1,axis=1)-x
    el=lens(vec).ravel()[idx]
    normal=unit(np.cross(x[:,2]-x[:,0],x[:,3]-x[:,1]))
    a,b=idx//4,jdx//4
    cost=el*(.18+.82*np.clip(((normal[a]*normal[b]).sum(1)+.3)/1.3,0,1)**3)
    return a,b,cost/np.maximum(.01,np.median(cost)),normal
def cut(d,s,fac=1):
    # Penalise long seams across smooth patches; prefer existing deep valleys.
    a,b,c,n=d;N=len(s)
    i=np.where(s>0)[0];j=np.where(s<=0)[0]
    r=np.r_[a,b,np.full(len(i),N),j]
    t=np.r_[b,a,i,np.full(len(j),N+1)]
    w=np.r_[c,c,s[i]*fac,-s[j]*fac]
    g=coo_matrix((np.clip(w*100,1,1.e6).astype(np.int32),(r,t)),shape=(N+2,N+2)).tocsr()
    res=g-maximum_flow(g,N,N+1).flow
    v=np.zeros(N+2,bool);v[breadth_first_order(res,N,return_predecessors=False)]=True
    return v[:N]
def squash(p,labels,lim=10):
    # Join tiny connected islands to their longest neighbour.
    a,b,c,n=dual(p)
    count,idx=partition(p.q,np.zeros_like(p.uv),labels)
    for _ in range(3):
        ar=np.bincount(idx)
        for i in np.argsort(ar):
            if ar[i]>=lim:break
            if ar[i]==0:continue
            e=idx[a]==i;f=idx[b]==i
            j=np.r_[idx[a[f]],idx[b[e]]]
            w=np.bincount(j,weights=np.r_[c[f],c[e]],minlength=len(ar))
            w[i]=0
            if w.max()<=0:continue
            k=np.argmax(w);idx[idx==i]=k;ar[k]+=ar[i];ar[i]=0
    return idx
def parts_uv(p):
    # Special cuts are in the original local space, before fitting.
    u=p.uv.copy();l=p.ids.copy()
    m=p.mat
    if m in ('Iris','Sclera'):
        u=p.attrs['HeadCoord'][p.q][:,:,[0,2]].astype(float)
        return u,l*0
    if m=='PinIvory':
        v=p.attrs['PinLocal'][p.q]
        front=v[...,1].mean(1)<(6. if p.params['pin']=='ear' else -1.)
        return np.zeros_like(u),front.astype(int)
    if m in ('Artwork','Lining','Paper','BackBoard','Walnut','Porcelain','Mixing','PaintWell'):
        # Prevent one continuous thin bevel from setting the resolution of a whole sheet.
        nr,nc=p.params['shape']
        j=np.arange(nc)
        l=np.array(l,dtype=int)
        l[:nc*(nr-1)]=np.tile(4*j//nc,nr-1)
        return u,l
    if not p.params.get('native'):return u,l
    d=dual(p);n=d[-1]
    v=p.attrs.get('HeadCoord',p.v)[p.q];x,y,z=v.mean(1).T;ax=abs(x)
    if m=='Face':
        # Single front face incl. eyelids, chin. Oral cavity and neck return have their own seams.
        std=cut(d,-(y+38)/12)
        ears=cut(d,np.minimum.reduce([(ax-188)/5,(z-503)/8,(644-z)/10,(y+77)/12,(57-y)/10]))
        mouth=cut(d,np.minimum.reduce([(56-ax)/4,(z-436)/3,(523-z)/4,(y+210)/2,(-y-117)/3]))
        l=np.where(ears,2+cut(d,-(y-2)/4),std.astype(int))
        l[mouth]=4+cut(d,(z-480)/2)[mouth]
        l[p.ids==703]=6
    elif m in ['Teeth','Tongue','Lash']:
        l=cut(d,-n[:,1]-.08,2.5).astype(int)
    elif m=='Hair':
        zone=p.params['zone']
        if zone=='cap':
            l=cut(d,(n[:,0]*x+n[:,1]*(y-45)+n[:,2]*(z-720))/128,1.7).astype(int)
            l+=2*cut(d,np.minimum(-(x+205)/7,(739-z)/12))
        elif zone in ('front','tuft','long'):
            l=cut(d,-n[:,1]-.05,1.65).astype(int)
            if zone=='front':l+=2*cut(d,(ax-158)/18+np.sign(x)*n[:,0]*.5)
        else:l=cut(d,-n[:,1],1.5).astype(int)
    elif m=='Hand':
        l=cut(d,-n[:,1]-.03,3.5).astype(int)
    elif m=='Knit':
        # Separate sleeves and side pockets along sewn edges. Keep the broad back in one piece.
        l=cut(d,(-y+4)/12).astype(int)
        sl=cut(d,np.minimum((ax+.51*(z-780)-157)/8,(ax-124)/5))
        l+=sl*2
        pk=np.isin(p.ids,[23,25,34]);l[pk]+=4
        l[p.ids==620]=8
    elif m=='Fleece':
        l=cut(d,((x*.46)*n[:,0]+n[:,1]*y+n[:,2]*(z-923).clip(-28,55))/62).astype(int)
        l+=2*cut(d,(z-926)/9)
    elif m in ['Leather','Sock','Leg','Skirt','Shirt','Bow','Ribbon','Knot']:
        return u,l
    elif m.startswith('Bag') or m.startswith('Bun') or m=='Rabbit':
        l=cut(d,-n[:,1]-.04,2.35).astype(int)
    else:return u,l
    return np.zeros_like(u),squash(p,l)
def initial(m,tag):
    state=[]
    for i,p in enumerate(m.parts):
        u,l=parts_uv(p)
        k,g=partition(p.q,u,l)
        for j in range(k):
            f=np.where(g==j)[0]
            state.append((i,f,u[f],0))
    (D/(tag+'-start.pkl')).write_bytes(pickle.dumps(state))
    put(m,tag,state)
def put(m,tag,state):
    vs=[];qs=[];n=0
    for i,f,u,dep in state:
        p=m.parts[i];q=p.q[f]
        idx,tri=loop_cut(q,u,np.zeros(len(f),int))
        vs.append(p.v[idx]);qs.append(tri+n);n+=len(idx)
    print('cut islands',len(qs),'faces',sum(map(len,qs)))
    np.savez(D/(tag+'.npz'),v=np.vstack(vs),q=np.vstack(qs))
def plane(x):
    n=unit(np.cross(x[:,2]-x[:,0],x[:,3]-x[:,1]).sum(0))
    r=unit(np.cross(np.eye(3)[np.argmin(abs(n))],n))
    y=np.cross(n,r)
    return x@np.column_stack([r,y])
def aspect(x,u):
    dx=x[:,2]-x[:,0];dy=x[:,3]-x[:,1]
    du=u[:,2]-u[:,0];dv=u[:,3]-u[:,1]
    a=abs(orient(du,dv))
    uu=lens(dx*dv[:,1:2]-dy*du[:,1:2])
    vv=lens(dy*du[:,0:1]-dx*dv[:,0:1])
    r=np.clip(np.exp(np.average(np.log(np.maximum(uu,1e-13)/np.maximum(vv,1e-13)),weights=a)),.002,500.)
    return u*[np.sqrt(r),1/np.sqrt(r)]
def options(x,u,arr,project=False):
    area=quadarea(x).sum()
    allu=[]
    if abs(qa(u).sum())>1.e-15:allu.append(canon(aspect(x,u),area))
    allu+=[canon(o,area) for o in arr if np.isfinite(o).all() and abs(qa(o).sum())>1.e-12]
    allu.append(canon(plane(x),area))
    costs=[]
    for j,a in enumerate(allu):
        s=score(x,a)
        if j==0 and project:s*=.46
        costs.append(s+2.*np.mean(qa(a)<=0)**.5)
    for j in np.argsort(costs):
        yield costs[j],allu[j]
def find(x,u,arr,project=False):
    best=None;bcost=1.e16
    for cost,a in options(x,u,arr,project):
        if cost>bcost*1.18:break
        bad=np.count_nonzero(qa(a)<=0)
        if bad>max(len(x)*.028,4):continue
        if not bad:
            c,pairs=conflicts(*tid(a))
            if not len(c):return cost,a
            if len(pairs)>max(2,len(x)*.02):continue
        if cost<bcost:bcost=cost;best=a
    if best is not None and bcost<1.25:
        a=optimize(x,best)
        if qa(a).min()>1.e-13 and not len(conflicts(*tid(a))[0]):return score(x,a),a
    return None,None
def split(p,f,u,dep):
    x=p.v[p.q[f]]
    obj=Part('','','','',p.v,p.q[f],u,p.ids[f])
    d=dual(obj);a,b,c,n=d
    X=x.mean(1)
    X=(X-X.mean(0))/np.maximum(.01,np.ptp(X,0).max())
    features=np.column_stack([n-n.mean(0),X*2])
    w,v=np.linalg.eigh(features.T@features)
    trials=[]
    for axis in v.T[::-1][:3]:
        y=features@axis
        for m in (.7,2.8):
            z=cut(d,y-np.median(y)*.7,m)
            n1=min(z.sum(),(~z).sum())
            if n1==0:continue
            variation=0.
            for s in [z,~z]:
                variation+=np.std(n[s],axis=0).sum()*s.mean()
            cost=(c[z[a]!=z[b]].sum()+.1)/np.sqrt(n1)+variation*.68+.6*(len(f)/n1)**.62
            trials.append((cost,z))
    if trials:z=min(trials,key=lambda t:t[0])[1]
    else:z=np.arange(len(f))<len(f)//2
    k,g=partition(p.q[f],u,z)
    return [(None,f[g==j],u[g==j],dep+1) for j in range(k)]
def take(m,tag):
    state=pickle.loads((D/(tag+'-start.pkl')).read_bytes())
    arr=[np.load(D/(tag+'_'+s+'.npy')).astype(float) for s in ('ANGLE_BASED','CONFORMAL','MINIMUM_STRETCH')]
    finished=[];more=[];n=0
    for i,f,u,dep in state:
        p=m.parts[i]
        x=p.v[p.q[f]]
        c,t=find(x,u,[a[n:n+len(f)] for a in arr],p.mat in ('Iris','Sclera','PinIvory'))
        n+=len(f)
        if c is not None and (c<.59 or len(f)<9 or dep>6 or (not p.params.get('native') and c<1.38)):
            finished.append((i,f,t,c));continue
        if dep>=12 or len(f)==1:
            for j in f:
                xx=p.v[p.q[[j]]]
                r=canon(plane(xx),quadarea(xx).sum())
                if qa(r).min()<=0:r=np.array([[[0,0],[1.,0],[1.,1.],[0,1.]]])*np.sqrt(quadarea(xx).sum())
                finished.append((i,np.array([j]),r,score(xx,r)))
            continue
        print('split',i,len(f),None if c is None else round(c,3),flush=True)
        for _,g,v,k in split(p,f,u,dep):more.append((i,g,v,k))
    assert len(arr[0])==n
    sol=D/(tag+'-sol.pkl')
    if sol.exists():finished+=pickle.loads(sol.read_bytes())
    sol.write_bytes(pickle.dumps(finished))
    print('Done',len(finished),'faces',sum(len(f) for _,f,*k in finished),'next',len(more))
    (D/(tag+'-start.pkl')).write_bytes(pickle.dumps(more))
    if more:put(m,tag,more)
    return bool(more)
if __name__=='__main__':
    import subprocess
    stem,tag,bl=sys.argv[1:4]
    m=Model.read(stem);wd=Path(__file__).parent
    if 'resume' not in sys.argv:
        (D/(tag+'-sol.pkl')).write_bytes(pickle.dumps([]))
        initial(m,tag)
    for k in range(14):
        with (D/(tag+'-blender.log')).open('a') as fo:
            subprocess.run([bl,'-b','--factory-startup','--disable-autoexec','-noaudio','--python-exit-code','5','-P',str(wd/'blunwrap.py'),'--',tag],check=True,stdout=fo,stderr=fo)
        if not take(m,tag):break

