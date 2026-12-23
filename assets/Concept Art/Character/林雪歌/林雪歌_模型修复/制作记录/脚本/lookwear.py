from ink import *
from native import tex
def inspect():
    from render import Preview
    m=game_model();g={i:(p.v*.001,p.q,p.uv2['Tripo 4K']) for i,p in enumerate(m.parts) if not p.params.get('headpart') and 'Tripo 4K' in p.uv2}
    v=[];u=[];q=[];n=0
    for k,(x,f,t) in g.items():v.append(x);q.append(f+n);u.append(t);n+=len(x)
    for names,key,ctr,sc in [
        (['Cape','BowL','BowR','Tie','Buckle','Collar'],'hood',(0.,-.008,.839),.303),
        (['Jacket','Tie','PocketL','PocketR','Button15','Button16','Collar'],'suit',(0.,-.008,.775),.42),
        (['Skirt'],'kilt',(0.,-.008,.557),.234)]:
        v=[];u=[];q=[];n=0
        for k,(x,f,t) in g.items():
            if m.parts[k].name in names:v.append(x);q.append(f+n);u.append(t);n+=len(x)
        r=Preview({0:(np.vstack(v),np.vstack(q),np.vstack(u))},lambda i:tex('k'))
        im=grid([r.draw(a,b,(730,505),sc,ctr,mode='tex',shade=.3,aa=2) for a,b in [(0,0),(180,0),(74,0),(149,-26)]],2)
        im.save(C/('source_'+key+'.jpg'),quality=97)
        r.close()
if __name__=='__main__':inspect()