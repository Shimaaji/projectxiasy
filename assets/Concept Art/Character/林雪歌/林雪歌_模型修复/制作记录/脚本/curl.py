from hybrid import *
from locks import lock
def pieces(m):
    # Build the split curls on four lengthwise guides derived from the j1 sections.
    # Units are the normalized head span divided into 1000 parts. N points to the dominant face.
    locks=[
    ('前卷 · 向外','j18,104',[
      [449,103,473,19,17,0],[455,72,410,34,33,-1],[442,35,346,34,41,-4],
      [415,18,295,31,43,-3],[400,12,245,34,48,-2],[397,19,205,36,54,0],
      [411,35,153,37,55,2],[444,55,113,33,53,0],[493,73,92,26,40,0],
      [529,78,92,17.1,26,0],[554,69,104,9.5,14,0],[565,55,119,3.98,5.3,0],[568,48,130,.52,.64,0]],50,20,-.004),
    ('后卷 · 远梢','j26',[
      [421,158,458,28,26,0],[419,170,378,48,41,-4],[392,179,273,42,44,-8],[382,182,212,35,40,-4],[393,185,164,34,42,0],
      [421,199,125,36,45,0],[463,221,99,29.6,41,0],[504,249,92.,20.1,32,0],[541,280,100,15.2,21,0],[565,301,119,9.3,11,0],
      [576,312,137,3.75,4.6,0],[580,319,151,.51,.62,0]],49,20,-.034),
    ('里卷 · 轻钩','j19',[
      [417,123,411,19,18,0],[425,126,349,39,49,0],[409,138,275,40,43,0],
      [405,135,227,37,46,0],[421,136,180,34,40,0],[449,143,155,26,37,0],[480,154,153,18.4,27,0],
      [500,165,165,13.3,18,0],[515,175,184,6.7,9.,0],[521,181,208,.58,.63,0]],42,16,-.018),
    ('下弦 · 长梢','j41,65',[
      [404,100,412,19,21,0],[405,83,348,35,53,0],[408,81,302,38,62,0],[388,87,208,44,67,1],[389,103,146,43,58,0],[390,117,91,35,46,3],
      [407,133,48,28.,37,4],[438,151,21,19,28,0],[468,166,9.5,10,18,0],[491,175,12,7.8,11.,0],[505,184,20,3.52,4.4,0],
      [513,189,28,.47,.54,0]],58,20,.009),
    ('向内 · 收尖','j49,72',[
      [407,142,488,22,31,0],[387,125,396,44,61,0],[355,114,320,51,83,2],[326,114,244,47,89,1],
      [315,126,185,42,87,0],[313,143,132,36,69,0],[324,161,87,27,41,0],
      [345,166,59,13.5,20,0],[368,167,46,5.,6.,0],[377,167,43.5,.56,.72,0]],53,20,-.026)]
    for i,(name,src,ctrl,n,k,tone) in enumerate(locks):
        p=lock(m,name,src,ctrl,D0,N=(0,-1,0),n=n,m=k,shade=tone,edge=.84)
        p.params.update(tag='Curl'+str(i),tip=1.)
    return m
def fix_full(s):
    p=native_clean(s,None,'05 | 原马尾 · 连续网格',D0,'Hair',comp=1,lim=8,line=.92,tag='EntireTail')
    p.v[:,0]+=85.49
    # Undo an inverted overlap where a pair of tip strips meet.
    ids=p.params['native']['kept_faces']
    sel=np.zeros(len(p.v))
    sel[p.q[np.isin(ids,[22226,22227])]]=1
    relax(p,sel,steps=9,amount=.49,edges=3,fall=.61)
    # Ease facets on the locally fused curl. Keep the cant and tip of each swept section.
    x,y,z=p.v.T
    w=ease(308,202,z)*ease(564,482,x)*ease(11,68,z)
    relax(p,w,steps=4,amount=.385,edges=0,mu=.47)
    finish(p,steps=5)
    return p
def regenerate():
    s=Source('j')
    core=native_clean(s,[1,47,57,82,86,51,84],'05 | 结顶与外掠',D0,'Hair',lim=8,line=.95,tag='TailCore')
    core.v[:,0]+=85.49
    p=fix_full(s)
    t=Model();t.add(core,p)
    for a in t.parts:
        b,h=info(a)
        print(a.name,len(b),len(h),[len(r) for r in rimloops(a.q)])
    t.save('core')
def selected(mode='curl'):
    m=Model.read('portrait');n=Model.read('nlocks');old=Model.read('head')
    for p in n.parts:
        k=p.params['tag']
        if p.group[:2] in ['05','06'] or k in ['N23','N24']:continue
        if k in ['Fringe5','Fringe6']:
            x,y,z=p.v.T
            x[:]+=np.sign(x)*8.64*np.exp(-((z-391.)/51.)**2)*ease(162,212,abs(x))
        m.add(p)
    guard(m)
    core=Model.read('core')
    if mode=='curl':
        m.add(core.parts[0]);pieces(m)
    else:m.add(core.parts[1])
    ornament(m,old)
    for p in m.parts:
        if p.group==S:p.v+=[-2.,29.,0.]
    if 'refine' in globals():refine(m)
    return m
def output(mode):
    m=selected(mode)
    m.save(mode);qcache(m,mode)
    render(m,mode)
    testmodel(m,mode+'ends',(415,418),.557,(.408,.124,.234),angles=[(0,0),(84,0),(180,0),(-78,5)],red=True,pick=lambda p:p.group==D0)

def refine(m):
    from clear import capfit,as_group
    h=as_group(m)
    capfit(h['Cap'],m.parts[0])
    # Taper the core into the split. Retain all rows along the upper ponytail.
    if 'TailCore' in h:
        p=h['TailCore'];r=rimloops(p.q)[1]
        A=adjmat(p.v,p.q);w=np.zeros(len(p.v))
        w[r]=1.;d=w.copy()
        for i in range(10):
            d=.92*(A@d);d[r]=1.
        V=p.v.copy()
        target=np.column_stack([388+(V[:,0]-388)*.58,114+(V[:,1]-114)*.57,V[:,2]-13.])
        p.v=mix(V,target,d[:,None])
        relax(p,d,steps=4,amount=.23,edges=0)
        finish(p)
    for p in m.group('05'):
        x,y,z=p.v.T
        step=np.exp(-((x-281.)/88.)**2-((z-97.)/106.)**2)
        step2=np.exp(-((x-265.)/50.)**2-((z-119.)/53.)**2-((y-226)/71.)**2)
        p.v+=step[:,None]*[27.,-5.,8.7]+step2[:,None]*[4.,3.,14.5]
        if p.params.get('tag')=='Curl4':
            s=ease(291,364,x)*ease(153,57,z)
            p.v+=s[:,None]*[-16.,0.,7.5]
        finish(p,steps=4)
    # Move the snow clasp close enough to rest on the lock instead of hanging in air.
    for p in m.parts:
        if p.group==S:p.v+=[-1.,4.,0.]
