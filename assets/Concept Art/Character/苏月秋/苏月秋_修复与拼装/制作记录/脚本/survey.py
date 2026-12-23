from base import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import io,struct
def high(s):
    p=next(RAW.glob('*'+keys[s.lower()]+'*.glb'))
    with open(p,'rb') as f:
        f.seek(12);l=struct.unpack('<I',f.read(4))[0];f.read(4);doc=json.loads(f.read(l))
        f.read(8);start=f.tell()
        def get(i):
            b=doc['bufferViews'][i]
            f.seek(start+b.get('byteOffset',0));return f.read(b['byteLength'])
        def acc(i):
            a=doc['accessors'][i]
            return np.frombuffer(get(a['bufferView']),{5126:'f',5125:'i',5123:'H'}[a['componentType']]).reshape(a['count'],-1)
        a=doc['meshes'][0]['primitives'][0]
        v,n,uv=[acc(a['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0']]
        t=acc(a['indices']).reshape(-1,3)
        tex=Image.open(io.BytesIO(get(doc['images'][0]['bufferView']))).convert('RGB')
        tex.save(D/(s+'high.png'),compress_level=1)
        # Y-up glTF faces +X as in Tripo FBX
        v=v[:,[2,0,1]].copy();v[:,:2]*=-1;v[:,2]+=.5
        n=n[:,[2,0,1]].copy();n[:,:2]*=-1
        uv=uv.copy();uv[:,1]=1-uv[:,1]
        print(s,len(v),len(t),v.min(0),v.max(0),tex.size)
        np.savez(D/(s+'high.npz'),v=v,n=n,uv=uv,tri=t)
def cc(a,b,n,sort=True):
    mat=coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n))
    _,labs=connected_components(mat,directed=False)
    return np.argsort(np.argsort(-np.bincount(labs),kind='stable'))[labs] if sort else labs
def groups(s):
    d=raw(s);v=d['v'];f=d['faces'];sz=d['sizes'];ind=np.r_[0,sz.cumsum()[:-1]]
    nex=np.arange(len(f))+1;nex[ind+sz-1]=ind
    comps=cc(f,f[nex],len(v))
    u=d.get('uv',np.zeros((len(f),2)))
    uvind=np.unique(np.column_stack([f,np.round(u*1e6)]),axis=0,return_inverse=True)[1].ravel()
    cl=cc(uvind,uvind[nex],uvind.max()+1)[uvind[ind]]
    fi=comps[f[ind]]
    print(s,'comps',comps.max()+1,'isles',cl.max()+1,'duplicate',len(v)-len(np.unique(v,axis=0)))
    np.savez(D/(s+'_labels.npz'),comp=fi,vcomp=comps,uv=cl)
    for prefix,arr in [('c',fi),('u',cl)]:
        out=[]
        for i in np.unique(arr):
            vi=np.unique(f[(arr==i).repeat(sz)]);p=v[vi]*1000
            out.append(f"{i:3} ({comps[vi[0]]:3}) {len(vi):5} {np.rint(np.r_[p.min(0),p.max(0)]).astype(int)}")
        (D/(s+prefix+'.txt')).write_text('\n'.join(out))
        if prefix=='c':print('\n'.join(out[:12]))
def viewraw(s):
    from render import Preview
    if s.islower():
        d=raw(s);v=d['v'];f=d['tri'];uv=None if s=='h' else d['uv'][d['loops']];n=None
        g={0:(v,f,uv,n)}
    else:
        d=np.load(D/(s+'high.npz'));v=d['v'];f=d['tri'];uv=d['uv'];n=d['n'];g={0:(v,f,uv,n)}
    r=Preview(g,lambda i:tex(s))
    ctr=(v.max(0)+v.min(0))*.5
    sz={'b':(470,680),'p':(425,550),'a':(545,440)}.get(s,(460,555))
    sc=1.08 if s!='a' else .95
    angles=[(0,0),(90,0),(180,0),(-35,9)] if s!='a' else [(0,56),(90,0),(180,14),(-35,38)]
    for mode in (['clay','tex'] if uv is not None else ['clay']):
        ims=[r.draw(a,b,sz,sc,ctr,mode=mode,shade=.16 if mode=='tex' else 1.,aa=2) for a,b in angles]
        grid(ims,gap=2).save(D/(('high_' if s.isupper() else 'low_')+s+mode+'.jpg'),quality=96,subsampling=0)
    r.close()
    if s.isupper():return
    labs=np.load(D/(s+'_labels.npz'))
    for name in ['comp','uv']:
        if name=='uv' and s=='h':continue
        lab=labs[name].repeat(d['sizes']-2);g={}
        for j in np.unique(lab):
            vs,ii=np.unique(f[lab==j],return_inverse=True)
            g[j]=(v[vs],ii.reshape(-1,3))
        r=Preview(g)
        ims=[r.draw(a,b,sz,sc,ctr,mode='id',shade=.65,aa=2) for a,b in angles]
        grid(ims,gap=2).save(D/(s+name+'.jpg'),quality=96)
        ims=[]
        for i,(q,t) in g.items():
            if len(q)<8 or i>=120:continue
            mi,ma=q.min(0),q.max(0);cs=(mi+ma)*.5;scale=(ma-mi).max()*1.1
            im=grid([r.draw(az,10,(128,128),scale,cs,[i],mode='id',aa=2) for az in [0,72]],2)
            ims.append(title(im,i,15))
        for j in range(0,len(ims),40):grid(ims[j:j+40],5,gap=2).save(D/(s+name+str(j)+'.jpg'),quality=94)
        r.close()
if __name__=='__main__':
    for s in sys.argv[1]:
        if s.islower():groups(s)
        else:high(s)
        viewraw(s)

