import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wear_g import *
def dress_nodes():
 g,t,i,o=group('百褶呢 | 折面与回光',[('底色','Color')],'裙色','Color')
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 c=i[0]
 x,d,h=t.split(t.attr('光色参考位置','Vector'))
 fold,arc,inside=t.split(t.attr('裙褶内外','Vector'))
 nx,ny,nz=t.split(N);f=dot(L,N)
 sun=F(dot(L,(.462,-.584,.623)),.31,.941)
 w=A(t.attr('窗光切面'),master['窗光横移'])
 edge=F(w,.991,1.011)
 drawn=P(sun,master['原画光色'],F(d,57.,-16.))
 lt=P(drawn,edge)
 # A hit of chartreuse on the light side, but keep the deepest inner faces cool.
 inner=F(fold,.119,.398)
 panel=F(fold,.21,.132)
 small=P(F(arc,.736,.93),panel)
 c=t.cmul(c,(.91,1.037,.946),P(lt,F(x,69.,-45.)),'受光青黄')
 c=t.cmul(c,(.929,1.029,.938),P(lt,F(x,-3.,141.)),'右侧折面')
 c=t.cmul(c,(.885,.896,.848),P(drawn,B(1.,edge)),'背光褶面')
 c=t.cmul(c,(.876,.90,.892),P(inner,F(f,.31,-.31)))
 c=t.cadd(c,(.071,.076,.034),P(small,lt,F(f,-.15,.728)),'一道折亮')
 cool=P(drawn,F(x,-18.,-106.),F(h,737.,901.),B(1.,edge))
 c=t.cadd(c,(.003,.026,.036),P(cool,F(arc,.47,.071),F(fold,.139,.039)),'裙内蓝光')
 c=t.cadd(c,(.009,.032,.046),P(cool,inner,F(h,783.,923.)),'褶缝反光')
 c=t.cadd(c,(.019,.026,.012),P(lt,F(fold,.489,.901),F(f,-.4,.6)))
 c=t.cadd(c,(.033,.036,.015),P(drawn,F(w,.972,.986),F(w,1.02,.999),panel),'柔和投影边缘')
 c=t.cmul(c,(.773,.782,.799),P(F(h,789.,703.),F(h,655.,710.),F(d,-18.,-67.)),'制服下摆下方')
 c=t.cmul(c,(.864,.856,.884),inside)
 return finish(t,o,t.mix(i[0],c,t.attr('裙料'),title='百褶裙'))
def build():
 atlas('E',replace=True)
 install('pleats')
 attach_color('校服',dress_nodes(),'褶缝透光')
if __name__=='__main__':build();test_ready()