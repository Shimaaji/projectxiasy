"""The rear collar stand is a U-shaped extension of the original front shirt insert."""
from vest import *
from inter import info,collisions
from layout import qa,sdev
from flow import avg,smooth
def backstand(p):
    assert len(p.v)==625 and len(p.q)==576 and p.mat=='Shirt'
    N=24
    old=p.v.copy()
    v=(p.v*1.34).reshape(25,25,3)
    # Turn the raised ends under the folded collar.
    for j,s in enumerate([1,-1]):
        idx=np.arange(24,18,-1) if s==1 else np.arange(0,6,1)
        v[24,idx[:6],:2]=np.array([[40.7,-5.9],[38.1,-8.68],[35.6,-11.4],[32.97,-13.7],[30.5,-15.47],[27.9,-17.2]])*[s,1.]
        v[23,idx[:3],:2]=np.array([[48.6,-9.7],[45.8,-12.68],[41.9,-15.21]])*[s,1.]
    # Yoke lower edge sits under the back of the sweater. The rear stand follows the neck.
    P=[[[66.1,-20.9,1244.6],[66.9,-11,1248],[63.6,2,1251],[58.7,16,1253.5],[52.2,34,1254.3],[42.3,47.4,1255],[30.2,57.9,1255.2],[15.5,62.7,1255.4],[0,64.2,1255.4]],
       [[40.7,-5.9,1274.6],[40.2,2,1280.6],[37.6,11,1285.5],[35.9,20,1291],[33.1,30.6,1294.7],[28.4,40.4,1297.5],[21,48.7,1299.6],[10.6,54.1,1300],[0.,55.65,1300.2]]]
    grid=np.linspace(0,8,N//2+1)
    amounts=np.array([0.,.222,.47,.732,1.])
    u=amounts[:,None,None]
    bounds=PchipInterpolator(np.arange(9),np.asarray(P),axis=1)(grid)
    near=v[-5:,24]
    surf=(1-u)*bounds[0]+u*bounds[1]
    surf+=((near-surf[:,0])[:,None,:])*(1-ease(0.,2.5,grid))[None,:,None]
    # Keep the inner yoke just outside the neck and roll its hem below the vest.
    surf[:,:,0]-=(np.sin(np.pi*amounts)**2)[:,None]*np.interp(grid,[0,1,3,5,8],[0.,2.1,3.1,1.3,0.])
    surf[:,:,1]-=(np.sin(np.pi*amounts)**2)[:,None]*np.interp(grid,[0,1,3,5,8],[0.,0.,.75,1.7,2.4])
    surf=np.concatenate([surf,surf[:,::-1,:][:,1:]*[-1.,1.,1.]],axis=1)
    assert np.max(abs(surf[:,0]-near))<1e-5 and np.max(abs(surf[:,-1]-v[-5:,0]))<1e-5
    # Reuse the existing side boundary on both ends.
    ids=np.arange(len(p.v)).reshape(25,25)
    mid=np.arange(5*(N-1)).reshape(5,N-1)+len(p.v)
    F=np.c_[ids[-5:,24],mid,ids[-5:,0]]
    patch=np.stack([F[:-1,:-1],F[:-1,1:],F[1:,1:],F[1:,:-1]],-1).reshape(-1,4)
    p.v=np.vstack((v.reshape(-1,3),surf[:,1:-1].reshape(-1,3)))/1.34
    # Roll the front edge beneath the ribbing on both shoulders.
    x,y,z=p.v.T*1.34
    knots=[1227.,1233.,1239.,1244.64,1250.77,1259.,1267.]
    d=np.interp(z,knots,[0.,2.8,4.45,5.83,8.3,11.7,3.9])
    sx=np.interp(z,knots,[59.,57.,55.8,55.9,54.5,50.,42.])
    w=ease(-10,10,np.abs(x)-sx-.5)*ease(1269,1260,z)*ease(26,-12,y)*d
    p.v[:,1]+=.49*w/1.34
    p.v[:,2]-=1.05*w/1.34
    p.q=np.vstack([p.q,patch])
    p.ids=np.r_[p.ids,np.full(len(patch),719,dtype=p.ids.dtype)]
    # Reserved atlas rectangle. All existing UV coordinates remain byte-identical.
    X=np.linspace(232.,758.,N+1)
    Y=np.array([507.,481.,449.,416.,383.])
    draft=np.stack(np.meshgrid(X,Y),-1)
    uv=np.stack((draft[:,:,0]/4096.,1.-draft[:,:,1]/4096.),-1)
    chart=np.stack([uv[:-1,:-1],uv[:-1,1:],uv[1:,1:],uv[1:,:-1]],-2).reshape(-1,4,2)
    p.uv=np.vstack([p.uv,chart])
    oldcharts=p.params['chart']
    p.params['chart']=np.r_[oldcharts,np.full(len(patch),oldcharts.max()+1)]
    p.params['paintuv']=np.vstack([p.params['paintuv'],chart])
    p.attrs['遮蔽']=np.vstack([p.attrs['遮蔽'],np.tile(np.array([.54,.48,.41],'f'),(mid.size,1))])
    p.val('领座补面',np.r_[np.zeros(625),np.ones(mid.size)])
    p.params['stand']=True
    p.source='03 · V口内层，两侧接后领座'
    bad,hits=info(p)
    A=p.v[patch]
    Nrm=unit(np.cross(A[:,2]-A[:,0],A[:,3]-A[:,1]))
    dots=(unit(A.mean(1)-[0,14,951])*Nrm).sum(1)
    print('stand',len(p.v),len(p.q),'min outward',round(dots.min(),3),'n bad',len(bad),'intersections',len(hits),'min UV corner',qa(chart).min()*4096**2,'stretch',np.round(np.exp(np.percentile(sdev(A,chart)[0],[5,50,95,100])),3))
    if len(bad)+len(hits):print('bad',bad[:25],'hits',hits[:10])
    assert not len(bad) and not len(hits)
    return p
def make():
    m=Model.read('before-collar/model');p=backstand(m.parts[51])
    for q in m.parts:
        if q==p or (p.v.min(0)>q.v.max(0)).any() or (q.v.min(0)>p.v.max(0)).any():continue
        hits=collisions(p,q)
        ext=hits[hits[:,0]>=576]
        if len(ext):
            v=p.v[p.q[ext[:,0]]]*1.34
            print(q.name,len(ext),np.round([v.min((0,1)),v.max((0,1))],1).tolist())
    m.save('standoff');qcache(m,'standoff')
if __name__=='__main__':make()

def color():
    from flow import ao
    from ink import sheet,texfile,bake,T,D
    from fabric import uniform
    from PIL import Image
    from layout import validate
    import shutil
    old=Model.read('before-collar/model')
    draft=Model.read('standoff')
    m=Model.read('before-collar/model')
    p=draft.parts[51]
    p.params['split']=np.load(D/'standoff_split.npz')[p.name]
    p.val('法向',norm(p.v,p.q.ravel()[p.params['split']]))
    p.val('柔化法向',unit(smooth(p.attrs['法向'],avg(p,0.),5,.57)))
    p.params['chart'][576:]=1+max(a.params['chart'].max() for a in m.parts if sheet(a)=='Cloth')
    x=draft.parts[51]
    ao(draft,348)
    # Only the existing front panel and the collar extension get updated local shading.
    m.parts[51]=x
    m.save('yoke')
    print('AO',np.percentile(x.attrs['遮蔽'],[5,50,95]))
    out=validate(m,save=False)
    assert all(o['negative']==o['overlaps']==0 for o in out.values())
    target=D/'inner';target.mkdir(exist_ok=True)
    for f in T.glob('*.png'):shutil.copy2(f,target/f.name)
    bake(m,'Cloth',uniform,where=target)
    delta=np.max(abs(np.asarray(Image.open(texfile('Cloth',target))).astype('i')-np.asarray(Image.open(texfile('Cloth'))).astype('i')),axis=-1)
    allowed=np.zeros(delta.shape,'u1')
    import cv2
    uv=p.uv*[4096,-4096]+[0,4096]
    for q in np.rint(uv).astype('i'):cv2.fillConvexPoly(allowed,q,1)
    far=cv2.dilate(allowed,np.ones((47,47),'u1'))==0
    print('changed',np.sum(delta>0),'max beyond',delta[far].max(),'changed more than 1',np.sum(delta[far]>1))
    assert np.sum(delta[far]>1)==0
    # Restore byte-exact values everywhere unrelated to this insert.
    vals=np.asarray(Image.open(texfile('Cloth',target))).copy()
    vals[far]=np.asarray(Image.open(texfile('Cloth')))[far]
    Image.fromarray(vals).save(texfile('Cloth',target),compress_level=5)
    return m


def look():
    from ink import preview
    from base import grid
    tag='yoke'
    imgs=[]
    masks=[lambda p:p.group[:2] in ('05','06') or p.mat=='Neck',lambda p:p.group[:2]=='06' or p.mat=='Neck',lambda p:p.mat in ('Neck','Placket','Shirt','ShirtBtn') and '翻领' not in p.name,lambda p:p.mat in ('Neck','Placket','Shirt','ShirtBtn')]
    for pred in masks:
        g=preview(Model.read(tag),D/'inner',pred)
        for a,e in [(0,10),(75,4),(124,-2),(180,8)]:
            imgs.append(g.draw(a,e,(408,340),.188,(0,.017,.943),mode='tex',shade=.32,aa=2,bg=(252,250,245)))
        g.close()
    grid(imgs,4,gap=3).save(D/'innercheck.jpg',quality=95)

