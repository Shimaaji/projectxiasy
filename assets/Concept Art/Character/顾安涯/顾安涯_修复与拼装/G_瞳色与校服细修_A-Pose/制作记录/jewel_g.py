import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wear_g import *
def fingernail():
 g,t,i,o=group('手部 | 甲面与掌心',[('肤色','Color')],'颜色','Color')
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 c=i[0]
 pal,nail,rim=t.split(t.attr('手掌与甲面','Vector'))
 NN=unit(t.mix(N,t.attr('柔化法线','Vector'),.55))
 d=dot(NN,L);h=dot(unit(t.vec('ADD',V,L)),NN)
 c=t.cadd(c,(.053,.034,.022),P(pal,F(dot(NN,V),.02,.87)),'掌侧暖光')
 c=t.cmul(c,(.854,.797,.762),rim,'暗银戒下缘')
 c=t.cadd(c,(.086,.061,.068),P(nail,F(h,.673,.947)),'薄透甲面')
 c=t.cadd(c,(.374,.301,.339),P(nail,F(h,.933,.998)),'甲面映光')
 return finish(t,o,c)
def burnish():
 g,t,i,o=group('银戒 | 窄亮面',[('底色','Color')],'颜色','Color')
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 c=i[0]
 sweep,outer,gap=t.split(t.attr('戒身','Vector'))
 ref=t.vec('REFLECT',t.vec('SCALE',V,None,None,-1.),N)
 half=dot(N,unit(t.vec('ADD',V,L)))
 r=dot(ref,(.591,.76,-.235))
 high=P(F(r,-.04,.062),F(r,.541,.414))
 c=t.cmul(c,(.514,.532,.578),P(outer,F(r,.37,.84)))
 light=P(outer,F(half,.547,.813))
 c=t.cadd(c,(.079,.085,.099),P(outer,F(r,.55,.11),F(r,-1.,-.63)))
 c=t.cadd(c,(.249,.218,.182),P(light,high))
 c=t.cmul(c,(.384,.394,.413),gap)
 c=t.cadd(c,(.16,.16,.145),P(F(sweep,.72,.948),outer,F(half,.18,.73)))
 c=t.cadd(c,(.291,.318,.358),P(F(r,-.595,-.51),F(r,-.323,-.394),outer,F(half,.51,.716)),'冷侧切光')
 return finish(t,o,c)
def build(reuse=True):
 if not reuse:atlas('F',replace=True)
 install('hands')
 ring=bpy.data.objects['04 暗银戒 · 左手无名指']
 j=np.arange(len(ring.data.vertices))//44
 assert j.max()==16
 base=np.take([.61,1.,.83,.54,.23,.02,.06,.11,.16,.49,.8,1.,.54,.33,.17,.16,.25],j)
 edge=np.take([0.,.46,.78,1.,1.,.9,.91,.94,1.,1.,.77,.5,.1,0.,0.,0.,0.],j)
 groove=(j==5)|(j==6)
 setdata(ring.data,'戒身',np.stack([base,edge,groove],1))
 attach_color('手足',fingernail(),'甲面与指节')
 attach_color('金属与纽扣',burnish(),'暗银折面')
if __name__=='__main__':build(False);test_ready()