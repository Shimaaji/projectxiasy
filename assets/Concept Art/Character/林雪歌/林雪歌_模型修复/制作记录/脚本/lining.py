from ink import *
from heal import rimloops,finish,info
from inter import collisions
def tuck(m):
    p=m.get('Cape')
    x,y,z=p.v.T
    u=abs(x-4.65)
    rho=np.sqrt((x-4.65)**2+((y-.5)*1.05)**2)
    s=ease(-3.,19.,y)*ease(57.,43.,rho)*np.isin(np.arange(len(x)),p.q[p.ids==35])
    h=951.6+.232*(rho-35.)-.93*ease(23.,6.,u)
    z+=s*(h-z)
    finish(p)
    return m
def test():
    from render import Preview
    from flow import norm
    m=game_model(m=Model.read('dressed'))
    p=m.get('Cape')
    prev=p.v.copy()
    tuck(m)
    print('largest',round(float(lens(p.v-prev).max()),2),[len(z) for z in info(p)])
    for other in m.parts:
        if p is other:continue
        if any((p.v.max(0)<other.v.min(0))|(p.v.min(0)>other.v.max(0))):continue
        c=collisions(p,other,True)
        if len(c):
            print(other.name,len(c),p.v[p.q[c[:,0]]].mean((0,1)).round(1),np.unique(c[:,0])[:9])
    def g(p):
        f=p.q.ravel()[p.params['split']]
        return p.v*.001,f,p.uv.reshape(-1,2)[p.params['split']],norm(p.v,f)
    pr=Preview({i:g(p) for i,p in enumerate(m.parts) if sheet(p)=='Cloth'},lambda i:Image.open(texfile('Cloth')))
    imgs=[pr.draw(a,b,(441,433),.224,(.004,0,.941),mode='tex',shade=.33,aa=2,red=True) for a,b in [(0,35),(162,42),(-42,31),(0,90)]]
    grid(imgs,2).save(C/'lining.png');pr.close()
    from vischeck import backs
    backs(m)
if __name__=='__main__':test()

def band(m,scale=1.,debug=True):
    from clear import Surface
    p=m.get('Cape')
    tuck(m)
    r=np.array(rimloops(p.q)[0])
    a=np.r_[12:18,20:32,34:41]
    r0=r[a]
    # Shape each corner into a quad bridging the two returns of the inner shelf.
    p.v[r[19]]+=[1.72,-.16,-.12]
    p.v[r[32]]+=[-1.58,-.17,-.01]
    p.v[r[17]]+=[.12,-3.9,.17];p.v[r[34]]+=[-.12,-3.9,.17]
    p.v[r[20]]+=[-.17,1.9,-.22];p.v[r[31]]+=[.17,1.9,-.2]
    corner=r[[[20,19,18,17],[34,33,32,31]]]
    j=Surface(m.get('Jacket'))
    c=Surface(m.get('Collar'))
    Y=Surface(m.get('Yoke'))
    V=p.v[r0].copy()
    x,y,z=V.T
    rad=unit(V[:,:2]-[4.,-6.])
    # roll the lining toward the jacket, tangent to the shoulder but not attached to it.
    depth=np.interp(a,[12,13,14,15,16,17,20,21,24,27,30,31,34,35,36,37,38,39,40],[1.,2.1,2.8,3.8,6.,7.,4.7,4.8,7.,7.,4.8,4.7,7.,6.7,6.,3.8,2.8,2.1,1.])
    new=V.copy()
    new[:,:2]-=rad*depth[:,None]*scale
    new[:,2]-=np.interp(a,[12,13,15,16,17,20,25,31,34,36,37,39,40],[1.8,1.,1.,3.5,4.,1.,2.,1.,4.,3.5,1.,1.,1.8])
    # Trace the remaining relief of Tripo's asymmetric shoulder inside the fold.
    base,normal,spacing,_=j.near(new,90)
    factor=np.interp(a,[12,13,14,29,30,32,38,39,40],[.16,.55,.82,.85,.92,.95,.9,.64,.14])
    new+=factor[:,None]*np.clip((spacing-.57),0.,4.0)[:,None]*(-normal)
    for _ in range(4):
        for s in (j,c,Y):
            point,N,d,fi=s.near(new,86)
            new+=N*np.clip(.49-d,0.,4.)[:,None]
    new[:,2]+=.62*np.isin(a,[16,17,20,21,30,31,34,35])
    if debug:
        print('V',np.c_[a,V,new,j.near(new,86)[2],c.near(new,70)[2]].round(1))
    top=len(p.v);r1=np.arange(top,top+len(r0))
    q1=np.c_[r0[1:],r0[:-1],r1[:-1],r1[1:]]
    addq=np.concatenate([corner,q1])
    nold=len(p.q)
    p.v=np.vstack([p.v,new])
    p.q=np.vstack([p.q,addq])
    p.ids=np.r_[p.ids, np.full(len(addq),35,int)]
    return nold,r0,r1
def probe(scale=1.,debug=False):
    from render import Preview
    from flow import norm
    m=game_model(m=Model.read('dressed'))
    p=m.get('Cape')
    nold,r0,r1=band(m,scale,debug)
    def summary():
        bad,hits=info(p)
        print('bad/hits',bad[:12],hits[:9],flush=True)
        for other in m.parts:
            if p is other or other.mat=='Ribbon':continue
            if any((p.v.max(0)<other.v.min(0))|(p.v.min(0)>other.v.max(0))):continue
            c=collisions(p,other,True)
            if len(c):
                print(other.name,len(c),p.v[p.q[c[:,0]]].mean((0,1)).round(1),np.unique(c[:,0])[:12],flush=True)
    summary()
    finish(p)
    summary()
    p.params['split']=np.vstack([p.params['split'],np.arange(nold*4,len(p.q)*4).reshape(-1,4)[:,[[0,1,2],[0,2,3]]].reshape(-1,3)])
    from track import trace
    trace(m)
    pr=Preview({i:(p.v*.001,p.q.ravel()[p.params['split']]) for i,p in enumerate(m.parts) if sheet(p)=='Cloth'})
    imgs=[pr.draw(a,b,(411,386),.224,(.004,0,.941),mode='clay',shade=.85,aa=2,red=True) for a,b in [(0,35),(162,42),(-42,31),(0,90)]]
    grid(imgs,2).save(C/'liningtest.png');pr.close()

def hem_return(m):
    p=m.get('Cape')
    oldlen=len(p.v)
    start,r0,r1=band(m,1.,False)
    finish(p)
    n=len(p.q)-start
    for key,fill in [('kept_faces',-1),('edits',3)]:
        p.params['native'][key]=np.r_[p.params['native'][key],np.full(n,fill,int)]
    p.val('TripoID',np.r_[p.attrs['TripoID'][:,0],np.zeros(len(p.v)-oldlen)])
    # One connected chart in the free bottom margin of sheet 05.
    x=np.r_[0.,lens(np.diff(p.v[r0],axis=0)).cumsum()]*3.
    up=np.c_[x,np.zeros_like(x)]
    lo=np.c_[x,-np.clip(lens(p.v[r0]-p.v[r1])*3.,8.,24.)]
    lo[:,1]=.65*lo[:,1]-6.05
    uv=np.stack([up[1:],up[:-1],lo[:-1],lo[1:]],1)
    tips=[]
    for q in p.q[start:start+2]:
        end=np.flatnonzero(r0==q[0])[0];assert r0[end-1]==q[3]
        a,b=up[end],up[end-1]
        u,v=(18.,36.) if end<11 else (36.,18.)
        tips.append(np.array([a,a+[-.86,u],b+[1.46,v],b]))
    u=np.vstack([tips,uv])
    assert qa(u).min()>1.e-7
    assert u[:,:,1].min()>-25. and u[:,:,1].max()<37.
    local=(u+[875.,79.])/4096.
    p.uv=np.concatenate([p.uv,local])
    p.uv2['Tripo 4K']=np.concatenate([p.uv2['Tripo 4K'],local])
    p.params['paintuv']=np.concatenate([p.params['paintuv'],(u+[0.,25.])/[583.,66.]])
    chart=max(int(part.params['chart'].max()) for part in m.parts if sheet(part)=='Cloth')+1
    p.params['chart']=np.r_[p.params['chart'],np.full(n,chart,int)]
    print('Hood facing',len(p.v)-oldlen,n,chart,flush=True)
    return m