from ink import *
from flow import avg,smooth
def fitnorm(v,target,ref,amp):
    # Limit artistic normal transport to the front hemisphere of each source patch.
    c=(target*ref).sum(1)
    w=ease(-.29,.54,c)*np.broadcast_to(amp,c.shape)
    return unit(mix(v,target,w[:,None]))
def tailnorm(m):
    p=m.parts[-1];assert p.params['tag']=='EntireTail'
    q=p.q
    nn=unit(.65*p.attrs['法向']+.35*p.attrs['柔化法向'])
    uv=seq(5);w=np.stack([(1-uv[:,None])*(1-uv),uv[:,None]*(1-uv),uv[:,None]*uv,(1-uv[:,None])*uv],-1).reshape(-1,4)
    pts=np.einsum('sp,qpx->qsx',w,p.v[q]).reshape(-1,3)
    field=np.einsum('sp,qpx->qsx',w,nn[q]).reshape(-1,3)
    kdt=cKDTree(pts)
    for p in m.group('05'):
        if p.params['tag']=='EntireTail':continue
        dis,idx=kdt.query(p.v,k=18)
        v=p.attrs['着色法向'];n=p.attrs['法向']
        h=np.exp(-((dis-dis[:,:1])/1.15)**2)
        f=unit((field[idx]*h[:,:,None]).sum(1))
        z=(p.v[:,2]-939)/.286
        t=p.attrs['发根到发梢'][:,0]
        active=ease(125.,286.,z)*ease(583.,400.,z)
        if p.params.get('guided'):active=np.maximum(active,ease(.63,.15,t))
        strength=active*ease(12.,1.2,dis[:,0])*.94
        p.val('交接柔化',strength)
        custom=fitnorm(v,f,n,strength)
        p.val('着色法向',unit(smooth(custom,avg(p),1,.105)))
def refine(m):
    for p in m.parts:
        if p.mat in ['Iris','Sclera','Brow','Ink','Lid','Lips','Mouth']:continue
        N=p.attrs['法向'].astype(float);NS=p.attrs['柔化法向']
        soft=dict(Face=.26,Hair=.26,Crown=.21,Jacket=.145,Cape=.17,Skirt=.03,Legs=.18,Collar=.08,Tie=.22,Hand=.18,Leather=.11,Snow=.0).get(p.mat,.04)
        norm=fitnorm(N,NS,N,soft)
        if p.mat=='Face':
            x,y,z=((p.v-[.8,-15.,939.])/.286).T
            hull=unit(xy(x/218.,(y+21)/258.,(z-390.)/308.))
            front=ease(-42,-188,y)*ease(138,222,z)
            norm=fitnorm(norm,hull,N,.73*front)
            p.val('正脸',front*ease(240,194,abs(x)))
        p.val('着色法向',norm)
    tailnorm(m)
    return m
def make():
    m=refine(Model.read('shapes'))
    m.save('dressed')
    return m
def beforeafter():
    for name,m in [('coarse',game_model()),('fused',game_model(m=make()))]:
        frameset(m,'tips_'+name,[65,105,143,180],(423,449),(.111,.021,1.036),.226,aa=2,cols=2,shade=.75,subset=lambda p: p.group[:2]=='05')
if __name__=='__main__':beforeafter()