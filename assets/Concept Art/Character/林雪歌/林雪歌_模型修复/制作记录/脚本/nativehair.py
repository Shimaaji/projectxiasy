from heal import *
from portrait import color
A='03 · 前发与鬓发';B='04 · 发壳与扎发';D0='05 · 高马尾';S='06 · 雪花与发夹'
def names(s):
    table={
    'Cap':[B,'发壳 · 后枕与分缝',[0,32,109,110,111,114,116,117]],
    'Fringe1':[A,'右额 · 外鬓侧翘',None],
    'Fringe2':[A,'右额 · 月弧片',None],
    'Fringe3':[A,'左额 · 外翻与颊侧',[7,13,55,132]],
    'Fringe4':[A,'中分 · 扫眉',None],
    'Fringe6':[A,'右额 · 内鬓',None],
    'Fringe7':[A,'右额 · 收尖',None],
    'SideL':[A,'耳前 · 主鬓.L',None],
    'SideR':[A,'耳前 · 主鬓.R',None],
    'Wisp1':[B,'右顶 · 后掠',None],
    'Wisp2':[A,'中分 · 飞翘',None],
    'Wisp3':[B,'右顶 · 外须',None],
    'Tail':[D0,'后结 · 主马尾',[1,47,57,82,86]],
    'TipA':[D0,'外梢 · 前弯',[18,104]],
    'TipB':[D0,'外梢 · 上钩',[19]],
    'TipC':[D0,'外梢 · 背弯',[26]],
    'TipD':[D0,'下梢 · 回卷',[41,65]],
    'TipE':[D0,'下梢 · 内翘',[49,72]],
    'TipF':[D0,'后梢 · 贴发',[51,84]],
    'Snow':[S,'六瓣雪花',None]}
    for i,label in zip([8,10,13,14,17,18,19,20,21,22,23,24],['发结 · 后掠','右眉 · 轻挑','发结 · 内收','发结 · 上翘','发结 · 左翘','发根 · 碎发','发结 · 立梢','发结 · 飞翘','耳前 · 内鬓.L','耳前 · 内鬓.R','耳前 · 游丝.L','耳前 · 游丝.R']):
        table['N%d'%i]=[A if i in [10,21,22,23,24] else B,label,np.unique(s.labels[s.comp==i]).tolist()]
    for k,(g,n,labs) in table.items():
        yield k,g,g[:2]+' | '+n,labs or cases('j')[k]
def native(s,tag,group,name,labs):
    def edit(v,f,u,l,o):
        if tag=='Cap':
            # Move the two folded margin vertices back into their own row.
            pass
        return v,f,u,l,o
    p=native_clean(s,labs,name,group,'Crown' if tag=='Cap' else ('Snow' if tag=='Snow' else 'Hair'),edit=edit,lim=(11 if tag in ['Fringe3','Fringe4','Fringe6','Fringe7','N17','N18','N10'] else 5),post=(tag!='Cap'),line=.7 if tag!='Cap' else 1.,tag=tag,shade=0.)
    if tag=='Cap':
        # Separate the two overlapping strips at the right crown before fairing.
        fc=p.params['native']['kept_faces'];M=adjmat(p.v,p.q)
        mask=np.zeros(len(p.v))
        mask[p.q[np.isin(fc,[1189,1193,10869,10894,10902,11008])]]=-1.
        mask[p.q[np.isin(fc,[10858,10859,10860,10899,10905,10906])]]=1.
        w=mask.copy()
        for _ in range(5):
            w=.38*w+.62*(M@w);w[mask!=0]=mask[mask!=0]
        p.v[:,1]+=4.8*w
        finish(p)
    p.v[:,0]+=85.49
    return p
def build(s=None):
    if s is None:s=Source('j')
    m=Model()
    for k,g,n,l in names(s):
        p=native(s,k,g,n,l)
        m.add(p)
    return m
def render(m,tag='nx'):
    testmodel(m,tag,(555,526),1.087,(.065,0.,.5),angles=[(0,0),(90,0),(180,0),(-40,4)],modes=['color'],color=color,red=True)
    testmodel(m,tag+'b',(492,440),1.15,(.065,0.,.5),angles=[(-80,0),(140,13),(28,-33),(-21,49)],modes=['color'],color=color,red=True)
def listing(m):
    from render import Preview
    g=m.renderdata()
    r=Preview(g)
    ims=[]
    for i,p in enumerate(m.parts):
        t=p.params.get('tag',str(i));v=p.v*.001
        center=(v.min(0)+v.max(0))/2.
        scale=np.ptp(v,0).max()*1.14
        ims.append(title(grid([r.draw(a,0,(121,134),scale,center,[i],red=True,aa=2) for a in [0,84]],cols=2),t,14))
    r.close();grid(ims,5,gap=3).save(C/'nativelocks.jpg',quality=95)
if __name__=='__main__':
    m=build()
    m.save('nlocks');listing(m)
    avatar=Model(Model.read('portrait'),m)
    qcache(avatar,'nhead');render(avatar)
