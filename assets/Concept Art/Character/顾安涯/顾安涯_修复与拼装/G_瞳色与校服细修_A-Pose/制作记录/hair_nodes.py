import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from blender_g import *
def pigment():
 g,t,i,o=group('04 发内丝色',[('发色','Color'),('挑染','Color'),('范围','Float'),('强度','Float'),('视线','Vector'),('光向','Vector'),('原画','Float'),('法向','Vector')],'发色','Color')
 P,A,B,M,F,dot,ab,unit=ops(t)
 x,d,h=t.split(t.attr('光色参考位置','Vector'))
 V=i['视线'];L=i['光向'];N=i['法向']
 vx,vy,vz=t.split(V);lx,ly,lz=t.split(L)
 near,sh,crease=t.split(t.attr('相邻遮光','Vector'))
 cold=i['挑染'];day=F(dot(L,(.55,-.59,.52)),.12,.83)
 f=F(dot(N,L),-.52,.77)
 lower=F(h,312.,606.)
 amp=t.math('MINIMUM',P(i['强度'],i['范围'],A(.87,M(.13,F(vy,.62,-.53)))),1.)
 cold=t.cmul(cold,t.mix((.799,.847,.926),(1.06,1.06,1.029),f),1.,'透光明暗')
 cold=t.cmul(cold,(.76,.771,.85),B(1.,day),'暗面')
 cold=t.cmul(cold,(.72,.758,.785),near,'束间近影')
 c=t.mix(i['发色'],cold,amp,title='发内挑染')
 c=t.cadd(c,(.012,.018,.024),P(amp,lower,F(h,520.,740.),F(ab(dot(V,N)),.67,.11),B(1.,sh)),'低处冷反光')
 return finish(t,o,c)
def crown():
 # A few tapered breaks that bend around the skull instead of a continuous band.
 for title,layer in [('发冠与顺发高光','断续发冠高光'),('发缘与透眉','发顶轮廓')]:
  g=next(k for k in bpy.data.node_groups if k.name.endswith(title))
  t=node(g);n=next(j for j in t.nc if j.label==layer)
  i=next(j for j in t.nc if j.type=='GROUP_INPUT').outputs
  P,A,B,M,F,dot,ab,unit=ops(t)
  x,d,h=t.split(i['参考位置'])
  val=n.inputs[0].links[0].from_socket
  if title.startswith('发冠'):
   # Azimuth on the ellipsoid, slightly fanned at the sides.
   rad=t.math('ARCTAN2',x,B(5.,d))
   u=P(98.,rad,A(1.,M(.0018,B(98.,h))))
   def window(x0,w):
    return F(ab(B(u,x0)),w+.43,w-.23)
   cuts=A(A(M(.92,window(1.,1.09)),M(.87,window(-18.,1.5))),M(.95,window(31.6,1.28)))
   cuts=A(cuts,A(M(.91,window(-34.,.87)),M(.86,window(43.9,.63))))
   y=A(M(u,.274),M(.96,t.math('SINE',M(u,.173))))
   brush=F(t.math('SINE',y),-.76,-.98)
   tint=P(A(.295,M(.783,F(d,-2.,-68.))),B(1.,M(.49,brush)),B(1.,cuts))
   t.set(n.inputs[0],P(val,tint))
  else:
   # Tighten the magenta rim at the crown so that it falls away before the root.
   v=ab(dot(i['视线'],i['发幕法向']))
   fall=A(.51,M(.61,F(v,.354,.053)))
   t.set(n.inputs[0],P(val,A(1.,M(F(h,217.,83.),B(fall,1.)))))
  layout(t)
def build():
 crown()
 atlas('O',False,True)
 m=bpy.data.materials[LABELS['hair']]
 nt=m.node_tree;t=node(nt)
 sub=next(n for n in t.nc if n.type=='GROUP' and n.node_tree.name.endswith('发流与层次'))
 g=sub.node_tree
 socket(g,'INPUT','发内丝色','Color')
 socket(g,'INPUT','发内范围','Float')
 socket(g,'INPUT','发内挑染','Float',1.,0.,1.5)
 aux=t.uv('O','UVMap','内层丝色与渐变 · RGBA')
 t.set(sub.inputs['发内丝色'],aux.outputs[0]);t.set(sub.inputs['发内范围'],aux.outputs[1])
 control(scene,'发内挑染','0 为原有发色，1 为校服原画中的蓝青、浅橄榄内层与细缕。')
 link_value(sub.inputs['发内挑染'],'发内挑染')
 layout(t,n=2)
 for j,n in enumerate(sorted([n for n in t.nc if n.type=='TEX_IMAGE'],key=lambda n:n.image.name)):
  n.location.y=757.-442*j
  n.inputs[0].links[0].from_node.location.y=n.location.y-75.
 sub.location.y=205
 b=node(g);i=next(n for n in g.nodes if n.type=='GROUP_INPUT').outputs
 edge=next(n for n in g.nodes if n.type=='GROUP' and n.node_tree.name.endswith('发缘与透眉'))
 a=b.group(pigment(),'04  发内丝色')
 b.wire(a,edge.inputs[0].links[0].from_socket,i['发内丝色'],i['发内范围'],i['发内挑染'],*[edge.inputs[k].links[0].from_socket for k in ['视线','主光','原画','真实法向']])
 b.set(edge.inputs[0],a.outputs[0])
 layout(b)
 t.nc.active=sub;sub.select=True
if __name__=='__main__':build();test_ready()
