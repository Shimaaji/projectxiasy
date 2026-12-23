from lockvolume import *
from render import Preview
from flow import graph
from layout import sdev
angles=[0,18,30,45,66,78,90,-13,-36,-55,-77]
def inspectmesh(geo):
    v,f=geo
    r=Preview({0:(v*.001,f)})
    res=[]
    for az in angles:
        _,depth=r.draw(az,0,(1280,800),.400,(0.,-.075,.19),mode='clay',shade=0,aa=1,depth=True)
        res.append(depth[4:]>-2.)
    r.close()
    return res
def score(m,target,tag):
    i,j=m.parts[18:20]
    path=D/(tag+'_split.npz')
    if path.exists():
        for p in (i,j):p.params['split']=np.load(path)[p.name]
    v=(np.r_[i.v,j.v]-[0,-12,848])/.346
    f=np.vstack([i.q.ravel()[i.params['split']],j.q.ravel()[j.params['split']]+len(i.v)])
    ims=inspectmesh((v,f));result=[(a&b).sum()/(a|b).sum() for a,b in zip(target,ims)]
    print(tag,'view',np.round(result,3),'mean',np.mean(result),flush=True)
    base=Model.read('curl');rel=[];sd=[];dif=[]
    for k,p in enumerate([i,j]):
        e,g=graph(p);l=base.parts[18+k]
        rel.extend(lens(p.v[e]-p.v[g])/lens(l.v[e]-l.v[g]))
        sd.extend(np.exp(sdev(p.v[p.q],p.uv)[0]))
        dif.extend(lens(p.v-l.v))
    print(tag,'edges %.2f %.2f %.2f %.2f'%tuple(np.percentile(rel,[0,1,99,100])),'stretch',np.round(np.percentile(sd,[50,95,99,100]),2),'max displacement mm',np.max(dif)*1.34)
    imgs=[]
    r=preview(m,T,subset=lambda p:p.params.get('zone')=='long' and p.v[:,0].mean()>0)
    for angle in [0,45,90,137]:
        imgs.append(r.draw(angle,3,(316,308),.094,(.064,-.036,.888),mode='tex',shade=.57,bg=(246,244,238),aa=2))
    r.close()
    return imgs
if __name__=='__main__':
    target=inspectmesh(read()[1][0])
    images=[]
    for name in sys.argv[1:] or ['curl','volume']:
        images+=score(Model.read(name),target,name)
    grid(images,4,gap=2).save(D/'volumeangles.jpg',quality=96)
