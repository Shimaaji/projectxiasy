from vischeck import *
from plates import *
ITEMS={
 '头像': (0,0,(884,912),.395,(.030,-.009,1.061)),
 '头侧': (-46.,3.,(884,912),.395,(.014,-.012,1.062)),
 '发背': (164,8.,(884,912),.395,(.022,-.004,1.063)),
 '背面': (180,0.,(884,912),.396,(.022,-.004,1.062)),
 '全身': (0,0.,(1212,2208),1.316,(0.,0.,.612)),
 '右侧': (90,0.,(880,2008),1.316,(0.,0.,.612)),
 '校服': (-8,3.,(990,797),.498,(.004,-.041,.755)),
 '领口': (-20.,13.,(990,797),.286,(.003,-.059,.906)),
 '袖子': (-8.,3.,(990,797),.323,(-.222,.003,.644)),
 '鞋袜': (32.,12.,(990,797),.203,(.091,-.031,.095)),
 '后腰': (183.,4.,(990,797),.338,(.0,.04,.660)),
 '披肩内': (-42.,-28.,(990,797),.287,(-.105,-.023,.745)),
 '下沿': (21.,-24.,(990,797),.303,(.12,-.052,.723)),
 '侧领': (-24.,13.,(990,797),.189,(-.041,-.034,.946)),
 '眼睛': (15.,0.,(990,797),.158,(0.,-.068,1.038)),
 '马尾': (29.,5.,(990,797),.191,(.124,0.,1.004))}
def pairs():
    base=raw();m=reopened()
    final=preview(m)
    directory=D/'原件对照';directory.mkdir(exist_ok=True)
    for name,(a,b,wh,scale,ctr) in ITEMS.items():
        for j,r in enumerate([base,final]):
            im=r.draw(a,b,wh,scale,ctr,mode='tex',shade=.2,red=False,bg=(242,245,245),aa=2)
            im.save(directory/(str(j)+'_'+name+'.png'),compress_level=2)
    base.close();final.close()
    panel=[]
    for k in ITEMS:
        if k in ['全身','右侧']:continue
        g=grid([getpair(k,i) for i in range(2)],2,gap=4)
        g.thumbnail((580,260));panel.append(title(g,k,17))
    grid(panel,3,gap=4).save(C/'pairs.jpg',quality=95)
def getpair(k,i):
    return Image.open(D/'原件对照'/(str(i)+'_'+k+'.png')).convert('RGB')
if __name__=='__main__':pairs()