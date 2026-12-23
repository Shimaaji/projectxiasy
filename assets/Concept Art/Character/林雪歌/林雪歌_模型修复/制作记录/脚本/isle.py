from native import *
from collections import Counter,defaultdict
class Source:
    def __init__(self,s):
        self.s=s
        v,f,uv,sz,ix,uvs=Q(s)
        self.v=v.astype(float)
        self.f=f
        self.triuv=uv
        self.sizes=sz;self.ix=ix
        self.faces=np.split(ix,sz.cumsum()[:-1])
        self.uv=np.split(uvs.astype(float),sz.cumsum()[:-1])
        self.labels=np.load(D/('native_'+s+'_UV.npy'))
        self.comp=np.load(D/('native_'+s+'_lab.npy'))[ix[np.cumsum(sz)-sz]]
        self.vcomp=np.load(D/('native_'+s+'_lab.npy'))
        self.uf=self.labels.repeat(sz-2)
        self.cf=self.comp.repeat(sz-2)
        self.sites=np.load(D/('native_'+s+'_sites.npz'))
        self.rings=defaultdict(list)
        self.adj=defaultdict(Counter)
        self.groups={}
        owners=defaultdict(list)
        for i,face in enumerate(self.faces):
            for a,b in zip(face,np.roll(face,-1)):
                owners[tuple(sorted([int(a),int(b)]))].append(int(self.labels[i]))
        for (a,b),xs in owners.items():
            if len(xs)==2 and xs[0]==xs[1]:continue
            for x in set(xs):
                self.rings[x].append([a,b])
                for y in list(set(xs)-{x}) or [-len(xs)]:self.adj[x][y]+=1
        self.owners=owners
        for i in np.unique(self.labels):
            self.groups[i]=np.unique(self.f[self.uf==i])
    def report(self,parts,labs=None):
        for k in sorted(parts):
            print('----',self.s,k)
            for i in np.unique(self.labels[self.comp==k]):
                if labs is not None and i not in labs:continue
                v=self.v[self.groups[i]]
                print(i,len(v),np.r_[v.min(0),v.max(0)].round().astype(int),dict(self.adj[i]))
    def pick(self,labs):
        return np.flatnonzero(np.isin(self.labels,labs))
    def view(self,labs,tag,ctr=None,scale=None,angles=[(0,0),(80,0),(180,0),(-40,-23)],mode='id',sz=(390,390),red=True,cols=2):
        from render import Preview
        if mode=='tex':labs2=[0]
        else:labs2=labs
        g={}
        for x in labs2:
            which=np.isin(self.uf,labs) if mode=='tex' else (self.uf==x)
            v,inv=np.unique(self.f[which],return_inverse=True)
            g[int(x)]=(self.v[v]/1000,inv.reshape(-1,3),self.triuv[which])
        a=np.vstack([row[0] for row in g.values()])
        if ctr is None:ctr=(a.max(0)+a.min(0))*.5
        if scale is None:scale=np.ptp(a,0).max()*1.09
        r=Preview(g,texture=(lambda i: tex(self.s)) if mode=='tex' else None)
        ims=[r.draw(a,b,sz,scale,ctr,mode=mode,red=red,shade=.43 if mode=='tex' else 1.,aa=2) for a,b in angles]
        grid(ims,cols,gap=2).save(C/(tag+'.jpg'),quality=95)
        r.close()
