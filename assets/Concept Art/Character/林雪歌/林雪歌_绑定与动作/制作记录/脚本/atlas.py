"""Overlay the actual rest-bone joints and widget splines on the matching Blender cameras."""
from folio import *
bones=js(D/'widgets.json')
def projected(k,az,el,ctr,scale,idx):
    im=plate(k)
    rot=view(az,el);wh=np.array(im.size)
    def xy(pts):
        return (wh*.5+((np.array(pts)-ctr)@rot.T)[...,:2]*[max(wh)/scale,-max(wh)/scale]).round().astype(int)
    draw=ImageDraw.Draw(im)
    if idx==-1:
        for sub in (0,1):
            for name,b in bones.items():
                if not b['visible']:continue
                for sp in b['draw']:
                    pts=list(map(tuple,xy(sp['points'])))
                    if sp['cycle']:pts.append(pts[0])
                    col=tuple((np.array(b['color'])*255.).round().astype(int))
                    draw.line(pts,fill=col if sub else '#1b3d42',width=4 if sub else 7,joint='curve')
        return im
    def select(k):
        if idx==0:return k.startswith('ponytail.')
        if idx in (1,2):return k.startswith(('cape.'if idx==1 else'skirt.')+'Front')or k.startswith(('cape.'if idx==1 else'skirt.')+'Side')
        return bones[k]['collection'].startswith('05 ') and k.endswith('.L')
    def choose(k):return k.startswith([('ponytail.04','ponytail.05'),'cape.Front2.L.','skirt.Front2.L.','index.'][idx])
    for on in [False,True]:
        for name,b in bones.items():
            if not select(name)or choose(name)!=on:continue
            p,q=xy([b['root'],b['tip']])
            tan=unit(q-p);v=np.array([-tan[1],tan[0]])
            a=.74*p+.26*q
            s=10.3 if on else 7.5
            if idx==0 and name.count('.')==2:s*=.82
            col='#ffb046'if on else '#83ede4'
            edge='#744520'if on else'#19444a'
            verts=[tuple(t)for t in [p,a+v*s,q,a-v*s,p]]
            draw.polygon(verts,fill=col)
            draw.line(verts,fill=edge,width=4,joint='curve')
            for t in [q,p]:
                r=8 if on else 6
                draw.ellipse((*list(t-r),*list(t+r)),outline=edge,width=3,fill='#fff8ec')
    return im
def make():
    im=Image.new('RGB',(3380,2210),white)
    top(im,'骨骼与权重','RIG   &   WEIGHTS',3,'407 根骨骼   /   335 根变形骨   /   每个顶点最多受 4 根骨骼影响')
    put(im,(99,248),'母版默认显示的控制器',36,INK,'zh',615,2)
    put(im,(1230,248),'A-POSE',27,GILT,'latin',500,5,'rm')
    put(im,(1320,248),'控制范围',36,INK,'zh',615,2)
    put(im,(1870,248),'骨链位置',36,INK,'zh',615,2)
    put(im,(2588,248),'橙色骨链的权重和',36,INK,'zh',615,2)
    f=np.array([[27,47,84],[40,86,156],[24,154,174],[95,193,164],[247,216,91],[248,134,77],[211,62,66]])
    for j in range(248):
        cc=tuple(int(np.interp(j/247.,[0.,.12,.23,.41,.62,.81,1.],r))for r in f.T)
        line(im,j+3000,240,j+3000,261,cc,1)
    put(im,(2980,249),'0',30,SUB,'num',anchor='rm');put(im,(3265,249),'1',30,SUB,'num')
    pic=bg(1132,1796,'#c6e5e1','#fffef5',(.52,.45),1)
    shadow(pic,566,1644,229,21,.102)
    art=projected('posedRig',-21.,8.,(0.,0.,.789),1.928,-1)
    paste(pic,art,566,1780,h=1770,trim=False)
    im.paste(pic,(98,315))
    rows=[('马尾与发梢','主链 5 节，另有 5 束发梢','主链末两节','ponytail.04  +  .05','ponOrig','ponMap',68.,4.,(.16,.043,1.447),.46),
        ('披肩','16 条骨链，每条 4 节','左前第 2 链','cape.Front2.L.01–04','hoodOrig','hoodMap',5.,20.,(.001,.01,1.146),.69),
        ('百褶裙','16 条骨链，每条 5 节','左前第 2 链','skirt.Front2.L.01–05','skirtOrig','skirtMap',3.,15.,(.0,-.01,.762),.609),
        ('手指','单手 15 节，可独立弯曲','左手食指','index.01.L  –  index.03.L','armRig','handMap',20.,22.,(.376,.012,.799),.258)]
    for idx,(title,sub,note,lab,a,b,az,el,c,s)in enumerate(rows):
        y=315+454*idx
        if idx:line(im,1320,y-11,3282,y-11)
        put(im,(1320,y+85),title,44,INK,'serif',670,4)
        put(im,(1321,y+168),sub,31,SUB,'zh',510)
        pin(im,1332,y+272,11,'#e89c46');put(im,(1362,y+268),note,32,INK,'zh',545)
        put(im,(1320,y+346),lab,31,green,'mono')
        for j,z in enumerate([projected(a,az,el,c,s,idx),plate(b)]):
            piece=bg(694,434,'#e0efeb' if j==0 else'#e5eee9','#f9fbf4')
            paste(piece,z,347,434,h=434,w=694,trim=False)
            im.paste(piece,(1870+718*j,y))
    finish(im,'03_骨骼与权重.png')
if __name__=='__main__':make()
