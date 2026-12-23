from meshlib import *
import scipy.sparse as sp
def Q(s):
    v,f,uv=next(iter(load(s).values()))
    idx=(s+str(next(iter(load(s).keys()))))
    d=np.load(D/('low_'+s+'.npz'))
    sizes=d[idx+'sizes'];faces=d[idx+'faces']
    uvs=d[idx+'uvs']
    return v*1000.,f,uv,sizes,faces,uvs
def comp(s,verbose=False):
    v,f,uv,sizes,faces,uvs=Q(s)
    a=f.ravel(); b=np.roll(f,1,axis=1).ravel()
    e=sp.coo_matrix((np.ones(len(a)),(a,b)),shape=(len(v),len(v)))
    n,k=sp.csgraph.connected_components(e,directed=False)
    counts=np.bincount(k);idx=np.argsort(-counts)
    rank=np.empty_like(idx);rank[idx]=np.arange(n)
    lab=rank[k]
    if verbose:
        print(s,'polys',np.bincount(sizes),'parts',n,'isolate',np.sum(counts<3),'unique v',len(np.unique(v,axis=0)))
        bl={}
        for i in range(n):
            x=v[lab==i]
            if len(x)<3:break
            rect=np.r_[x.min(0),x.max(0),x.mean(0)].round().astype(int).tolist()
            bl[i]=[len(x),rect]
            if i<54:print(i,len(x),rect)
        savejson(C/('native_'+s+'_parts.json'),bl)
    return lab
def tex(s):
    return Image.open(next((D/('quad_head' if s=='j' else 'quad_body')).rglob('*.jpg'))).convert('RGB')
def inspect(s):
    from render import Preview
    v,f,uv,*_=Q(s)
    lab=comp(s,True)
    P=Preview({0:(v/1000.,f,uv)},lambda i:tex(s))
    for mode in ['tex','clay']:
        ims=[P.draw(a,b,(740 if s=='j' else 540,740),1.066,(0,0,.5),mode=mode,red=True,shade=.37 if mode=='tex' else 1.,aa=2) for a,b in [(0,0),(90,0),(180,0),(-40,5)]]
        grid(ims,2,gap=2).save(C/('native_'+s+'_'+mode+'.jpg'),quality=97,subsampling=0)
    P.close()
if __name__=='__main__':
    for s in ['j','k']:inspect(s)

def islands(s,show=True):
    v,f,uv,sizes,faces,uvs=Q(s)
    p=np.repeat(np.arange(len(sizes)),sizes)
    ends=np.cumsum(sizes);st=ends-sizes
    nxt=np.arange(1,len(p)+1);nxt[ends-1]=st
    a=np.minimum(faces,faces[nxt]).astype(np.int64)*len(v)+np.maximum(faces,faces[nxt])
    left=np.argsort(a)
    i,j=left[:-1],left[1:]
    valid=(a[i]==a[j])&(faces[i]==faces[nxt[j]])&(lens(uvs[i]-uvs[nxt[j]])<1.e-6)&(lens(uvs[j]-uvs[nxt[i]])<1.e-6)
    e=sp.coo_matrix((np.ones(valid.sum()),(p[i[valid]],p[j[valid]])),shape=(len(sizes),len(sizes)))
    n,k=sp.csgraph.connected_components(e,directed=False)
    counts=np.bincount(k);idx=np.argsort(-counts);rank=np.empty_like(idx);rank[idx]=np.arange(n)
    lab=rank[k]
    compid=comp(s)[faces[st]]
    if show:
        print('islands',n)
        for m in np.unique(compid)[:15]:
            ls,cnt=np.unique(lab[compid==m],return_counts=True)
            print(m,'total charts',len(ls),'main',[(int(i),int(j)) for i,j in zip(ls[:12],cnt[:12])])
        for i in range(min(20,n)):
            x=v[faces[lab[p]==i]]
            print(i,(lab==i).sum(),np.r_[x.min(0),x.max(0)].round().astype(int).tolist())
    return lab
def showislands(s):
    from render import Preview
    v,f,uv,sizes,faces,uvs=Q(s)
    lab=islands(s)
    np.save(D/('native_'+s+'_UV.npy'),lab)
    c=comp(s);ct=c[f[:,0]]
    x=lab.repeat(sizes-2);print('check',np.sum(ct!=c[faces[np.cumsum(sizes)-sizes]][:].repeat(sizes-2)))
    for compid in ([0,1] if s=='k' else [0,1,2]):
        g={}
        for i in np.unique(x[ct==compid]):
            m=(ct==compid)&(x==i)
            iv,ix=np.unique(f[m],return_inverse=True)
            g[int(i)]=(v[iv]/1000,ix.reshape(-1,3),uv[m])
        if s=='k':sz=(570,390);scale=.443;ctr=(0,0,.8 if compid==0 else .55)
        else:sz=(480,420);scale=.84 if compid!=1 else 1.;ctr=(-.085 if compid!=1 else .25,0,.53 if compid!=2 else .44)
        r=Preview(g)
        ims=[r.draw(a,b,sz,scale,ctr,mode='id',aa=2,red=True) for a,b in [(0,0),(69,7),(180,0),(-53,-40)]]
        grid(ims,2,gap=2).save(C/(s+'isle'+str(compid)+'.jpg'),quality=94)
        r.close()
