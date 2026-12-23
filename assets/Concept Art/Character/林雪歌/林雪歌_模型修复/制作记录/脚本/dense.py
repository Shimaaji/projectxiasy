from flow import *
from ink import *
import time
def points(ps,idx,w):
    v=[];n=[];f=[];sc=[];nv=0
    for p in ps:
        v.append(p.v.astype('f'));n.append(p.attrs['法向'])
        f.append(p.q.ravel()[p.params['split']]+nv)
        nv+=len(p.v)
        spread=11. if p.params.get('headpart') else 18.
        sc.append(np.full(len(f[-1]),spread,'f'))
    pos=np.vstack(v);nor=np.vstack(n);tri=np.vstack(f);s=np.concatenate(sc)
    P=[];N=[]
    for j in range(0,len(w),200000):
        k=idx[j:j+200000]
        b=w[j:j+200000]
        weights=np.c_[1.-b.sum(-1),b]
        nn=unit(np.einsum('ij,ijd->id',weights,nor[tri[k]]))
        point=pos[tri[k]]
        fn=unit(np.cross(point[:,1]-point[:,0],point[:,2]-point[:,0]))
        P.append(np.einsum('ij,ijd->id',weights,point)+fn*.093)
        N.append(unit(nn*.91+fn*.09))
    return np.vstack(P),np.vstack(N),s[idx]
def pertexel(m,tag,rays=134):
    sec=time.perf_counter()
    S,g=buildscene([p for p in m.parts if sheet(p)!=('Pony' if tag=='Extra' else 'Extra')])
    sizes=dict(Cloth=2352,Face=1072,Lower=1434,Hair=1744,Pony=1024,Extra=1024)
    size=sizes[tag]
    ps=[p for p in m.parts if sheet(p)==tag]
    uv=np.vstack([p.uv.reshape(-1,2)[p.params['split']] for p in ps])
    idx,bw=rasterize(uv.astype(float)*[size,-size]+[-.5,size-.5],size)
    valid=idx>0
    x,n,spread=points(ps,idx[valid]-1,bw[valid])
    print('ambient',tag,len(x),flush=True)
    val=np.zeros((len(x),3),'f')
    del uv,bw
    L=sphere(rays).astype('f')
    for base in range(0,len(x),4300):
        j=slice(base,base+4300);w=spread[j]
        W=np.maximum(0.,np.einsum('ij,kj->ik',n[j],L))
        ii,jj=np.where(W>.0)
        d=S.run(x[j][ii],L[jj],dists=w[ii]*4.6,output=1)['tfar']
        total=np.maximum(1.e-4,np.bincount(ii,weights=W[ii,jj],minlength=len(w)))
        d=d/w[ii]
        for i,length in enumerate([.37,1.,2.]):
            val[j,i]=np.bincount(ii,weights=np.exp(-d/length)*W[ii,jj],minlength=len(w))/total
    buf=np.zeros((size,size,3),'f');buf[valid]=val
    # Denoise within painted charts and extend a few pixels through the gutter.
    f=valid.astype('f')
    d,ix=cv2.distanceTransformWithLabels((~valid).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    for k,r in enumerate([.94,1.40,2.32]):
        field=buf[:,:,k]
        field[:]=cv2.GaussianBlur(field,(0,0),r)/np.maximum(1.e-8,cv2.GaussianBlur(f,(0,0),r))
    fill=(~valid)&(d<7)
    buf[fill]=buf[valid][ix[fill]-1]
    buf[(~valid)&(d>=7)]=0.
    np.save(D/('AO_'+tag+'.npy'),buf.astype('f2'))
    print('AO done',tag,round(time.perf_counter()-sec,1),flush=True)
if __name__=='__main__':
    m=Model.read('shapes')
    for tag in sys.argv[1:] or ['Cloth','Lower','Hair','Pony','Extra','Face']:pertexel(m,tag)