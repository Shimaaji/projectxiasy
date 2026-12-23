"""Alternative loose hair for the isolated headsheet. The body variant remains untouched."""
from ink import *
from heal import finish,qcache
from inter import info
from flow import avg,smooth,gaussian_filter1d
from scipy.interpolate import CubicSpline
from pack import rails
IDS=(18,19)
def assemble():
    m=Model.read('model')
    m.parts=m.parts[:50]
    for i in IDS:
        p=m.parts[i]
        z=p.v[:,2].copy()
        rest=p.attrs['HeadCoord'].astype(float)*.346+[0.,-12.,848.]
        # Restore the actual long-lock profiles captured before fitting to the fleece.
        # Keep the assembled roots, including the temple and eye corrections.
        p.v=mix(p.v,rest,ease(1044.,1009.,z)[:,None])
        print(p.name,p.v.min(0),info(p)[0][:16],info(p)[1][:6],flush=True)
        if any(map(len,info(p))):finish(p,steps=5)
    m.save('loose');qcache(m,'loose')
    return m
def field(p):
    M=avg(p,0.)
    n=norm(p.v,p.q.ravel()[p.params['split']]);p.val('法向',n)
    n=unit(smooth(n,M,8,.57));p.val('柔化法向',n)
    t=p.attrs['RootTip'].ravel()
    T=seq(75)
    w=np.exp(-((T[:,None]-t[None,:])/.047)**2)
    c=(w@p.v)/np.maximum(1.e-9,w.sum(1)[:,None])
    c=gaussian_filter1d(c,1.75,axis=0,mode='nearest')
    f=unit(CubicSpline(T,unit(np.gradient(c,axis=0)))(t))
    p.val('Flow',unit(f-n*(n*f).sum(1,keepdims=True)*.94))
def inspect():
    m=Model.read('loose')
    for i in IDS:
        p=m.parts[i];p.params['split']=np.load(D/'loose_split.npz')[p.name]
        field(p)
    m.save('portrait')
    frameset(m,'hairdrop',angles=[0,90,180,-90,43,-35],size=(446,504),center=(0,-.012,1.021),scale=.404,shade=.38,cols=3)
if __name__=='__main__':assemble()

def persist(stem='portrait'):
    # Preserve the 206 original keys. Add 2 interchangeable meshes with exactly the same topology.
    m=Model.read(stem)
    stage=dict(np.load(D/'package.npz'))
    meta=json.loads((D/'package.json').read_text('utf8'))
    added=[]
    for i in IDS:
        master=meta['entries'][i]
        p=m.parts[i];k=master['key'];assert p.name==master['name']
        key='h'+k[1:]
        v=p.v*meta['units']['body']
        guides,attributes=rails(p,v)
        for name,arr in list(stage.items()):
            if name.startswith(k):stage[key+name[len(k):]]=arr
        assert np.array_equal(p.q,stage[k+'q']) and np.array_equal(p.uv.astype('f'),stage[k+'uv.UVMap'])
        stage[key+'v']=v.astype('f')
        stage[key+'rail']=guides
        for name,val in {**attributes,'Flow':p.attrs['Flow']}.items():
            target=key+'attr.'+name
            stage[target]=val.astype(stage[target].dtype).reshape(stage[target].shape)
        item={**master,'name':master['name'].replace('长鬓发','垂发'),'key':key,'source':master['source']+' · 独立头部，按高模截面校正垂发与分叉','equivalent':k}
        added.append(item)
        print(item['name'],'delta mm',np.linalg.norm(v-stage[k+'v'],axis=1).max()*1000.,'control',guides.shape)
    base=D/'before-fall'/'cache'
    assert all(np.array_equal(v,stage[n]) for n,v in np.load(base/'package.npz').items())
    meta['portrait']=added
    np.savez(D/'package.npz',**stage)
    savejson(D/'package.json',meta)
    savejson(C/'网格索引.json',meta)
