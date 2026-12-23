from heal import *
def getsrc(s):
    a=Source(s);a.sh=np.load(D/(s+'_shells.npy'));a.sf=a.sh.repeat(a.sizes-2)
    return a
def orient(v,f,u,l,o):
    inc=incidence(f)
    graph=defaultdict(list)
    for (a,b),pair in inc.items():
        if len(pair)!=2:continue
        i,j=pair
        same=(f[i][(f[i].index(a)+1)%len(f[i])]==b)==(f[j][(f[j].index(a)+1)%len(f[j])]==b)
        graph[i].append((j,same));graph[j].append((i,same))
    flips={}
    for i in range(len(f)):
        if i in flips:continue
        seq=[i];flips[i]=False
        for h in seq:
            for j,k in graph[h]:
                w=flips[h]^k
                if j in flips:
                    if flips[j]!=w:raise ValueError(('nonorientable',i,h,j))
                else:seq.append(j);flips[j]=w
        if sum(flips[j] for j in seq)*2>len(seq):
            for j in seq:flips[j]=not flips[j]
    for j,a in flips.items():
        if a:f[j]=f[j][::-1];u[j]=u[j][::-1]
    return v,f,u,l,o
def select0(s,index=None,mask=None,ml=.6,main=True,lim=7,edit=None):
    ids=np.flatnonzero(np.isin(s.sh,index) if mask is None else mask)
    inp=prepare(s,ids,min_length=ml,only_main=main)
    if edit:inp=edit(*inp)
    inp=orient(*inp)
    inp=detach_fans(*inp)
    if lim:inp=filltiny(*inp,lim=lim)
    return inp
def part(s,index,name,group,mat,*,merge=True,fix=True,params=None,**kw):
    inp=select0(s,index,**kw)
    p=convert(inp,name,group,mat,s.s+' · '+str(index),merge,**(params or {}))
    a=p.attrs['TripoID'];a[a>len(s.v)]=0
    if fix:finish(p)
    return p
def check(p,detail=False):
    bad,hits=info(p)
    rs=rimloops(p.q)
    print(f'{p.name:<9}',p.report(),len(bad),len(hits),'rims',','.join(str(len(g)) for g in rs[:8]),flush=True)
    if detail:
        for i in rs[:10]:
            print(' loop',len(i),np.r_[p.v[i].min(0),p.v[i].max(0)].round(1))
        if len(bad)+len(hits):
            points=p.v[p.q[np.unique(np.r_[bad,hits.ravel()])]].mean(1)
            print('hit bbox',np.r_[points.min(0),points.max(0)].round(1))
def firstpass(s,parts):
    a=getsrc(s);m=Model()
    for i in parts:
        try:
            p=part(a,i,s+str(i),s,s,ml=.8 if s=='h' else .55,lim=8)
            check(p);m.add(p)
        except Exception as ex:print('ERROR',s,i,ex,flush=True)
    m.save(s+'0');qcache(m,s+'0')
if __name__=='__main__':
    for s in sys.argv[1]:
        firstpass(s,dict(h=[0,1,2,3,4,5,6,7,8,16,15,27],b=[0,1,2,3,4,5,6,7,8,9,10,15,16,22],k=[0,1,2,3,4,5,12,29])[s])
