from meshlib import *
from collections import defaultdict,Counter
class Source:
    def __init__(self,s):
        self.s=s
        d=raw(s)
        self.v=d['v']*1000.;self.f=d['tri']
        self.sizes=sz=d['sizes'];self.ix=ix=d['faces']
        self.faces=np.split(ix,sz.cumsum()[:-1])
        uv=d.get('uv',np.zeros((len(ix),2)))
        self.uv=np.split(uv.astype(float),sz.cumsum()[:-1])
        self.triuv=uv[d['loops']]
        labs=np.load(D/(s+'_labels.npz'))
        self.labels=labs['uv'];self.comp=labs['comp'];self.vcomp=labs['vcomp']
        self.uf=self.labels.repeat(sz-2);self.cf=self.comp.repeat(sz-2)
    def pick(self,labs):
        return np.flatnonzero(np.isin(self.labels,labs))
    def inspect(self,parts,tag,sz=(470,460),cols=2,center=None,sc=None,angles=[(0,0),(90,0),(180,0),(-47,-24)],mode='clay',back=True,chart=False):
        from render import Preview
        lab=self.uf if chart else self.cf
        if parts is None:parts=np.unique(lab)
        take=np.isin(lab,parts); f=self.f[take];v=self.v/1000
        g={0:(v,f,self.triuv[take])}
        if mode=='id':
            g={}
            for i in parts:
                ix,inv=np.unique(self.f[lab==i],return_inverse=True);g[i]=(v[ix],inv.reshape(-1,3))
        r=Preview(g,(lambda _:tex(self.s)) if mode=='tex' else None)
        a=v[f].reshape(-1,3)
        if center is None:center=(a.max(0)+a.min(0))*.5
        if sc is None:sc=np.ptp(a,0).max()*1.13
        ims=[r.draw(x,y,sz,sc,center,mode=mode,red=back,shade=.23 if mode=='tex' else 1.,aa=2) for x,y in angles]
        grid(ims,cols,gap=2).save(D/(tag+'.jpg'),quality=96,subsampling=0);r.close()
