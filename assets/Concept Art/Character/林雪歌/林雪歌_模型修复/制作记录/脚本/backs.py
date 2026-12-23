from meshlib import *
from render import Preview
def backcheck(m,views,specs=(760,1.21,[.06,0.,.493]),exc=None,verbose=True):
    r=Preview(m.renderdata())
    res,span,center=specs
    sites={}; counts={}
    for a,e in views:
        im,dep=r.draw(a,e,(res,res),span,center,shade=0,red=True,depth=True)
        mat=np.array(im)
        y,x=np.where((mat[:,:,0]==255)&(mat[:,:,1]<60))
        if not len(y):continue
        sel=np.asarray(r.draw(a,e,(res,res),span,center,shade=0,mode='mask'))[y,x,0].astype('i')-1
        positions=(np.c_[(x+.5-res*.5)*span/res,(y+.5-res*.5)*-span/res,dep[y,x]]@view(a,e)+center)*1000
        for i in np.unique(sel):
            p=m.parts[i];key=p.params.get('tag',p.name)
            if exc and key in exc:continue
            sites.setdefault(key,[]).append(positions[sel==i])
            counts.setdefault(key,[]).append([a,e,int(np.sum(sel==i))])
    r.close()
    groups={k:np.vstack(v) for k,v in sites.items()}
    if verbose:
        for k,x in sorted(groups.items(),key=lambda t:-len(t[1])):print(k,len(x),np.r_[x.min(0),x.max(0)].round().astype(int).tolist(),max(counts[k],key=lambda rec:rec[2]))
    return groups
def default(m):
    return backcheck(m,[(a,b) for a in range(0,360,30) for b in [0,24,-23]],exc=['01 | 头型与双耳'])
if __name__=='__main__':default(Model.read(sys.argv[1]))
