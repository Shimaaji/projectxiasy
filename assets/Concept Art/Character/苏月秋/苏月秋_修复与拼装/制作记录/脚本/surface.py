from flow import *
def guide(p,A):
    v=p.attrs['HeadCoord'].astype(float);x,y,z=v.T
    shape=p.params.get('zone')
    if p.params.get('detail'):
        r,k=p.params['shape']
        c=p.v[:r*k].reshape(r,k,3).mean(1)
        f=unit(np.gradient(c,axis=0))
        t=lengths(c);flow=np.vstack([np.repeat(f,k,axis=0),f[0],f[-1]])
        progress=np.r_[np.repeat(t,k),0.,1.]
        p.uv2['矩形']=p.params['paintuv'].copy()
    else:
        if shape in ('cap','front'):
            radial=unit(v-[0.,4.,699.])
            pole=unit(np.array([.0,-.34 if shape=='front' else -.14,1.]))
            delta=radial@pole
            progress=np.arccos(np.clip(delta,-1.,1.))/2.5
            flow=unit(radial*delta[:,None]-pole)
        else:
            root=np.array([277,75,697]) if shape=='tuft' else v[np.argmax(z)]
            M=mat(p,True)
            t=dijkstra(M,indices=np.argmin(lens(v-root)),directed=False)
            if np.isfinite(t).all():t/=t.max()
            else:t=(z.max()-z)/np.ptp(z)
            if shape=='long':t=.79*(z.max()-z)/np.ptp(z)+.21*t
            t=smooth(t,A,7,.57)
            t=(t-t.min())/np.ptp(t)
            T=seq(75)
            w=np.exp(-((T[:,None]-t[None,:])/.047)**2)
            c=(w@p.v)/np.maximum(1.e-9,w.sum(1)[:,None])
            c=gaussian_filter1d(c,1.75,axis=0,mode='nearest')
            flow=unit(CubicSpline(T,unit(np.gradient(c,axis=0)))(t))
            progress=t
        p.uv2['矩形']=hair_coordinate(p,v,progress)
    n=p.attrs['柔化法向'];flow=unit(flow-n*(n*flow).sum(1,keepdims=True)*.94)
    p.val('Flow',flow);p.val('RootTip',np.clip(progress,0.,1.))
def generate(stem,meshes,save):
    m=Model.read(stem)
    f=np.load(D/(meshes+'_split.npz'))
    for p in m.parts:
        p.params['split']=f[p.name]
        p.val('法向',norm(p.v,p.q.ravel()[p.params['split']]))
        A=avg(p,0.)
        p.val('柔化法向',unit(smooth(p.attrs['法向'],A,5 if p.mat!='Hair' else 8,.57)))
        if p.mat=='Hair':guide(p,A)
        elif p.mat=='Face':
            v=p.attrs['HeadCoord']
            p.uv2['Face_SDF']=np.clip((v[p.q][...,[0,2]]-[-258.,391.])/[516.,560.],.002,.998)
            N=p.attrs['柔化法向'].copy()
            radial=unit((v-[0.,-27.,637.])/[194.,221.,225.])
            N=unit(mix(N,radial,(ease(-21,-170,v[:,1])*.90)[:,None]))
            p.val('着色法向',N)
        elif p.mat in ('Lash','Lid','Brow','LipLine'):
            v=p.attrs['HeadCoord']
            p.uv2['draw']=np.clip((v[p.q][...,[0,2]]-[-202.,444.])/[404.,268.],.002,.998)
        for k,uv in p.uv2.items():assert np.isfinite(uv).all(),(p.name,k)
    print('AO',flush=True)
    if any(p.params.get('strap') for p in m.parts):
        # Standalone and worn straps must not cast permanent shadows on each other.
        for state in ['wear','solo']:
            z=Model()
            z.parts=[p for p in m.parts if p.params.get('strap') in (state,None)]
            for p in z.parts:p.v*=.55
            ao(z,312)
            for p in z.parts:p.v/=.55
    else:ao(m,348)
    m.save(save)
if __name__=='__main__':generate(*sys.argv[1:4])

