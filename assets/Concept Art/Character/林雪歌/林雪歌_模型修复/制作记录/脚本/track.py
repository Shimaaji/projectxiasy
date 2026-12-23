from ink import *
from render import Preview
from collections import Counter
import lining
def trace(m,mode=0):
    p=m.get('Cape')
    pr=Preview({i:(p.v*.001,p.q.ravel()[p.params['split']]) for i,p in enumerate(m.parts)})
    ctr=np.array([.032,0.,1.077])
    n=860;scale=.411
    Y=p.v[p.q].mean(1)
    from flow import buildscene
    S,G=buildscene([p])
    for a,b in [(0,24),(30,24),(-60,24),(180,24),(210,24)]:
        color,depth=pr.draw(a,b,(n,n),scale,ctr,red=True,shade=0.,depth=True)
        px=np.array(color);u,v=np.where(px[:,:,0].astype(int)-px[:,:,1]>100)
        if not len(u):continue
        V=np.array([(v+.5-n*.5)*scale/n,(n*.5-u-.5)*scale/n,depth[u,v].astype(float)]).T
        orient=view(a,b);P=(V@orient+ctr)*1000.
        L=np.tile(orient[2],(len(u),1))
        hits=S.run((P+L*.3).astype('f'),(-L).astype('f'),dists=np.full(len(u),.6,'f'))
        sel=hits>=0
        face=p.params['split'][hits[sel],0]//4
        sample=P[sel]
        print(a,len(P),len(sample),np.round(sample.min(0),1) if len(sample) else '',np.round(sample.max(0),1) if len(sample) else '',Counter(p.ids[face].tolist()).most_common(3))
        if mode:
            for fi,total in Counter(face.tolist()).most_common(5):print('face',fi,total,p.q[fi],Y[fi].round(1))
    pr.close()
if __name__=='__main__':
    m=game_model(m=Model.read('dressed'));trace(m,1);trace(lining.tuck(m))