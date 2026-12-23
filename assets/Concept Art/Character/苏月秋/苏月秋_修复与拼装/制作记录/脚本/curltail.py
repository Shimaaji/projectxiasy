"""Match the separate curl tips that appear/disappear between neighbouring profile samples."""
from lockprofile import *
from flow import mat,dijkstra
left=[(17,[130,-94.,.43],22.),(79,[212,-56.5,36.4],43.),(308,[128,-93.9,44.8],34.),(102,[224.0,-32.5,58.2],56.)]
right=[(55,[124,-92.,.02],22.),(93,[213.2,-56.3,34.2],46.),(636,[124.8,-93.,43.8],34.),(5,[224.3,-32.4,58.3],56.)]
def tips(p,which,amt=1.):
    sig=-1. if which else 1.
    anchors=right if which else left
    x=(p.v-[0.,-12.,848.])/.346*[sig,1,1]
    ids,goals,spans=zip(*anchors)
    ids=list(ids);goals=np.array(goals)
    M=mat(p,True)
    r=dijkstra(M,directed=False,indices=ids)/.346
    w=np.exp(-((r/np.array(spans)[:,None])**2))
    delta=(w.T@np.linalg.solve(w[:,ids].T,goals-x[ids]))*ease(151.,105.,x[:,2])[:,None]
    p.v+=delta*[sig,1,1]*.346*amt
    bad,hits=info(p)
    before=p.v.copy()
    if len(bad)+len(hits):finish(p,steps=5)
    print('tip adjustment',p.name,len(bad),len(hits),'smoothed',np.max(lens(p.v-before))*1.34,'after',list(map(len,info(p))))
def stats(m):
    d=np.load(D/'lock-measure.npz');i,j=m.parts[18:20]
    f=np.vstack([i.q.ravel()[i.params['split']],j.q.ravel()[j.params['split']]+len(i.v)])
    after=sections((np.r_[i.v,j.v]-[0,-12,848])/.346,f,d['H'])
    a=np.abs(after-d['high'])*.46364
    print('edges mean/p50 p95 worst',np.mean(a),np.percentile(a,[50,95,99,100]),'mid X Y mm',np.mean(np.abs(after.mean(2)-d['high'].mean(2)),axis=(0,1))*.46364)
    print('worst by z',[(int(d['H'][n]),round(float(a[n].max()),2))for n in np.argsort(np.max(a,axis=(1,2,3)))[-6:]])
    return after
def work(tag='curl',amt=1.):
    m=Model.read('drape')
    for j,p in enumerate(m.parts[18:20]):
        tips(p,j,amt);field(p)
    m.save(tag);qcache(m,tag);stats(m)
    return m
def closeup():
    pic=[]
    for tag in ['portrait','drape','curl']:
        m=Model.read(tag)
        r=preview(m,T,subset=lambda p:p.params.get('zone')=='long' and p.v[:,0].mean()>0.)
        for angle in [0,90,150]:
            pic.append(r.draw(angle,7,(370,304),.064,(.064,-.038,.873),mode='tex',shade=.61,bg=(246,244,238),aa=2))
        r.close()
    grid(pic,3,gap=3).save(D/'spikes.jpg',quality=97)
if __name__=='__main__':work();closeup()

def seal():
    m=Model.read('curl')
    s=np.load(D/'curl_split.npz')
    for p in m.parts[18:20]:
        p.params['split']=s[p.name];field(p)
    stats(m)
    m.save('final_head')
    persist('final_head')
