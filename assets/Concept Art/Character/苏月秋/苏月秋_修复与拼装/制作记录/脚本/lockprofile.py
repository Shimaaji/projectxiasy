"""Fit loose, visible hair lengths to the supplied full-resolution head scan, below the jaw."""
from fallen import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
def sections(v,f,heights):
    f=f[(v[f,2].min(1)<max(heights)) & (v[f,2].max(1)>min(heights))]
    start=v[f];end=np.roll(start,-1,axis=1)
    # monotone edge crossings, no dependence on tessellation density
    a,b=start.reshape(-1,3),end.reshape(-1,3)
    m=a[:,2]<b[:,2]
    a=a[m];b=b[m];out=[]
    for h in heights:
        m=(a[:,2]<=h)&(b[:,2]>h);lo,hi=a[m],b[m]
        p=lo+(hi-lo)*((h-lo[:,2:])/(hi[:,2:]-lo[:,2:]))
        bounds=[]
        for sig in (1,-1):
            s=p[p[:,0]*sig>0]*[sig,1,1]
            bounds.append(np.array([s[:,:2].min(0),s[:,:2].max(0)]))
        out.append(bounds)
    return np.array(out)
def cache():
    m=Model.read('portrait')
    v=np.load(D/'Hhigh.npz')
    P=v['v']*1000.
    # Set lateral offset by the ridge of the nose in the high scan.
    face=P[(P[:,2]>529)&(P[:,2]<540)&(np.abs(P[:,0])<25)]
    mid=float(np.median(face[face[:,1]<np.quantile(face[:,1],.20),0]))
    print('nose center uncorrected',mid)
    shift=np.array([-mid,0.,-P[:,2].min()])
    H=np.r_[np.arange(4.,389.,4.)]
    X=P+shift
    mask=X[:,2]<455
    tri=v['tri'];tri=tri[mask[tri].all(1)]
    high=sections(X,tri,H)
    i,j=m.parts[18:20]
    coords=(np.r_[i.v,j.v]-[0.,-12.,848.])/.346
    def tris(p):return p.q.ravel()[p.params['split']]
    f=np.vstack([tris(i),tris(j)+len(i.v)])
    low=sections(coords,f,H)
    np.savez(D/'lock-measure.npz',H=H,high=high,base=low,shift=shift)
    for n,(a,b) in enumerate(zip(low,high)):
        if n%6==0:print(int(H[n]),'center delta',np.rint((b-a).mean(1)).astype(int).tolist(),'width ratios',np.round((b[:,1]-b[:,0])/(a[:,1]-a[:,0]),2).tolist())
def target(p,j,amp=1.,profile=1.,end=555.):
    d=np.load(D/'lock-measure.npz')
    lo,hi=d['base'][:,j],d['high'][:,j]
    heights=d['H']
    H=(p.v[:,2]-848.)/.346
    # Position corrections from reliable groups of contour samples. The tip keeps its taper.
    src=p.v.copy();X=(src-[0.,-12.,848.])/.346
    sign=1. if j==0 else -1.
    X[:,0]*=sign
    def sample(line,s=3.):
        return PchipInterpolator(heights,gaussian_filter1d(line,s,axis=0,mode='nearest'))(np.clip(H,heights[0],heights[-1]))
    shift=sample(np.clip(hi.mean(1)-lo.mean(1),[-18.,-18.],[18.,61.]),4.)
    newspan=hi[:,1]-hi[:,0];span=lo[:,1]-lo[:,0]
    stretch=sample(np.clip(newspan/np.maximum(span,.001),[.82,.76],[1.16,1.18]),4.)
    center=sample(lo.mean(1))
    taper=ease(end,394,H)
    # Preserve the source side curl and silhouette wisps.
    X[:,:2]+=taper[:,None]*(shift*[.95,amp]+(X[:,:2]-center)*(stretch-1.)*profile)
    X[:,0]*=sign
    p.v=np.where((H>=end)[:,None],src,X*.346+[0.,-12.,848.])
    before=p.v.copy()
    bad,hits=info(p)
    if len(bad) or len(hits):finish(p,steps=6)
    bad,hits=info(p)
    print('fixed mm',np.max(np.linalg.norm(p.v-before,axis=1))*1.34,'bad',len(bad),'hits',len(hits))
    return p
def shape(tag='drape',a=1.,s=1.,end=555.,full=True):
    m=Model.read('portrait')
    from inter import collisions
    for j,i in enumerate(IDS):
        p=target(m.parts[i],j,a,s,end)
        for q in m.parts:
            if p==q or (p.v.min(0)>q.v.max(0)).any() or (q.v.min(0)>p.v.max(0)).any():continue
            h=collisions(p,q)
            if len(h):
                z=(p.v[p.q[h[:,0]]][:,:,2].min()-848.)/.346
                if z<end+5.:print(p.name,'contacts',q.name,len(h),round(z,1))
        field(p)
    if full:
        m.save(tag);qcache(m,tag)
        frameset(m,tag+'check',angles=[0,90,180,-90,43,-35],size=(367,400),center=(0,-.012,1.021),scale=.404,shade=.38,cols=3)
    return m
if __name__=='__main__':cache();shape()

