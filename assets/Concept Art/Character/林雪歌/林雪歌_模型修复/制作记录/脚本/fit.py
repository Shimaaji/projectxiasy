from meshlib import *
from render import Preview
import cv2
from scipy.ndimage import gaussian_filter
from scipy.sparse import csr_matrix
def features(mask):
    # Use all open and closed outlines. Do not fill eye or ribbon gaps.
    return np.column_stack(np.nonzero(mask&(cv2.erode(mask.astype('u1'),np.ones((3,3),'u1'))==0)))[:,::-1].copy()
def fit(model,target,sel,tag,angles=None,scale=1.16,ctr=(.04,0,.5),res=1350,niter=5):
    if angles is None: angles=[(a,b) for b in [0,-26,22] for a in range(0,180,15)]+[(0,90),(0,0),(0,0),(0,90),(90,0),(90,0),(-45,0)]
    r=Preview(target)
    lines={}
    for a,b in angles:
        im=r.draw(a,b,(res,res),scale,ctr,shade=0,bg=(0,0,0))
        xy0=features(np.asarray(im)[:,:,0]>0)
        lines[a,b]=xy0,cKDTree(xy0)
    r.close()
    existing=[p.v.copy() for p in model.parts]
    for step in range(niter):
        active=model.renderdata()
        r=Preview(active)
        pts=np.vstack([v[0] for v in active.values()])*1000
        tree=cKDTree(pts)
        delta=np.zeros((len(pts),4),float)
        for a,b in angles:
            im,dep=r.draw(a,b,(res,res),scale,ctr,shade=0,bg=(0,0,0),depth=True)
            pixels=features(np.asarray(im)[:,:,0]>0)
            xy0,T=lines[a,b]
            d,idx=T.query(pixels)
            # Nearby points on the silhouette correspond to the closest 3D loops.
            center=np.array(ctr)*1000
            rot=view(a,b)
            pix=scale*1000/res
            pos=(np.c_[(pixels+.5-res*.5)*[pix,-pix],dep[pixels[:,1],pixels[:,0]]*1000])@rot+center
            dist,vid=tree.query(pos,k=3)
            w=1/(dist+1)
            w/=w.sum(1)[:,None]
            w*=np.minimum(1,23/(d[:,None]+.03))
            vec=(xy0[idx]-pixels)*np.array([pix,-pix])@rot[:2,:]
            wt=1+int(b==0)
            np.add.at(delta,vid,wt*w[:,:,None]*np.c_[vec,np.ones(len(vec))][:,None,:])
        r.close()
        j=0
        for p,start in zip(model.parts,existing):
            row=delta[j:j+len(p.v)];j+=len(p.v)
            if not sel(p):continue
            n,m=p.params['shape']
            data=row[:n*m].reshape(n,m,4)
            blur=gaussian_filter(data,(max(.93,n/24),m*.18,0),mode=('nearest','wrap','nearest'))
            d=blur[:,:,:3]/(blur[:,:,3:]+.17)
            d=d*np.minimum(1.,9./np.maximum(lens(d),1.e-4))[:,:,None]
            # Keep the root and taper coherent. Preserve the small tip ring.
            t=(seq(n))[:,None,None]
            d=mix(d,d.mean(axis=1,keepdims=True),.26+.74*np.maximum(ease(.19,.02,t),ease(.77,.95,t)))
            d*=ease(0,.19,t)
            d=gaussian_filter(d,(1.08,.85,0),mode=('nearest','wrap','nearest'))
            shift=np.vstack([d.reshape(-1,3),d[0].mean(0),d[-1].mean(0)])
            dis=p.v-start+shift*.72
            f=16. if p.group.startswith('05') else 12.
            dis=dis/(np.maximum(1.,lens(dis)/f)[:,None])
            p.v=start+dis
    savejson(C/(tag+'_fit.json'),[dict(part=p.name,displacement=lens(p.v-v).max(),mean=lens(p.v-v).mean()) for p,v in zip(model.parts,existing) if sel(p)])
def refine():
    import previewhead
    m=previewhead.build()
    g=load('h')
    for v,_,_ in g.values():v[:,0]+=.072
    def sel(p):return p.mat=='Hair' and not ('中分' in p.name or '月弧' in p.name or '外翻' in p.name or '颊侧' in p.name or '结心' in p.name)
    fit(m,g,sel,'head')
    for p in m.parts:
        if p.mat=='Hair':
            n,k=p.params['shape']
            a=p.v[:n*k].reshape(n,k,3).mean(1)
            t=unit(np.gradient(a,axis=0))
            p.val('Flow',np.vstack([np.repeat(t,k,axis=0),t[0],t[-1]]))
            p.val('Radial',unit((p.v-[0,-5,517])/[340,330,352]))
    m.save('head');qcache(m,'head')
    testmodel(m,'h02',size=(800,760),scale=1.1,center=(.04,0,.5),modes=['color'],color=previewhead.color,angles=[(0,0),(90,0),(180,0),(-40,5)])
if __name__=='__main__':refine()