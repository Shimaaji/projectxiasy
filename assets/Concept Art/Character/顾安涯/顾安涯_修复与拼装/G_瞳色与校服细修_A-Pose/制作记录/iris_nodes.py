import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from blender_g import *
def layer():
 g,t,i,o=group('烟紫虹膜与瞳面映光',[('虹膜底色','Color'),('瞳底紫光','Float',1.,0.,1.5),('瞳面映光','Float',1.,0.,1.5),('视差','Float',1.,0.,2.)])
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 vx,vy,vz=t.split(V);lx,ly,lz=t.split(L)
 f=F(dot(N,L),-.88,.9);front=F(dot(N,V),.09,.68)
 U=t.add('UVMap','虹膜正面坐标',uv_map='draw').outputs[0]
 c=t.cmul(i[0],(.883,.852,.887),B(1.,f),'侧向明暗')
 c=t.cmul(c,(.83,.82,.87),B(1.,front),'玻璃边缘')
 def mapping(a,b,label):
  du=A(P(vx,a),P(B(lx,.605),b));dv=A(P(vz,a*.82),P(B(lz,.58),b*.75))
  off=t.wire(t.add('CombineXYZ',label),du,dv,0.).outputs[0]
  return t.vec('SUBTRACT',U,t.vec('SCALE',off,None,None,i['视差']))
 def sample(where,label):
  tex=t.add('TexImage',label,image=IMAGES['K'],interpolation='Linear',extension='EXTEND')
  t.set(tex.inputs[0],where)
  tex.width=204
  return (*t.split(tex.outputs[0]),tex.outputs[1])
 lower,_,_,haze=sample(mapping(-.018,.012,'透过虹膜的偏移'),'瞳底聚光与晕色')
 _,glint,wash,_=sample(mapping(.059,.044,'外表面偏移'),'上方光点与天光')
 visible=P(i[1],A(.75,M(.25,front)),A(.72,M(.28,master['原画光色'])))
 under=t.math('MINIMUM',M(lower,visible),1.)
 c=t.cadd(c,(.024,.004,.077),P(haze,visible),'淡紫光晕')
 paint=t.mix((.437,.069,.729),(.796,.32,.971),F(lower,.835,1.),title='瞳底碎光')
 c=t.mix(c,paint,under,title='下缘紫光')
 glass=P(i[2],A(.73,M(.27,f)),A(.58,M(.42,front)))
 c=t.cadd(c,(.105,.082,.133),P(glass,wash),'天光映色')
 c=t.mix(c,t.mix((.46,.223,.776),(1.,.92,1.),F(glint,.461,.995)),t.math('MINIMUM',P(glint,glass),1.),title='上缘星点')
 return glow(t,o,c,master)
def build():
 atlas('B',replace=True)
 atlas('K',True,True,True)
 m=bpy.data.materials[LABELS['iris']]
 nt=m.node_tree;t=Graph(nt)
 src=t.uv('B','UV0','眉眼图集 · 虹膜')
 sub=t.group(layer(),'分色 | 烟紫虹膜');sub.width=254
 t.wire(sub,src.outputs['Color'])
 for k,desc in [('瞳底紫光','虹膜下部的紫色聚光和半透晕色。'),('瞳面映光','瞳孔上方的小白点和角膜天光。')]:
  control(scene,k,desc)
  link_value(sub.inputs[k],k)
 out=t.add('OutputMaterial');t.set(out.inputs[0],sub.outputs[0]);layout(t,out,2)
 sub.select=True;t.nc.active=sub
 old=bpy.data.node_groups.get('顾安涯 | 虹膜')
 if old and not old.users:bpy.data.node_groups.remove(old)
if __name__=='__main__':build();test_ready()
