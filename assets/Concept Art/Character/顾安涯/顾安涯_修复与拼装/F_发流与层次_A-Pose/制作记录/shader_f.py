"""Layered hair shading. All directions in the character's local coordinates.
The active shader only requires seven vertex attributes (plus two UV sets).
"""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shader_gu import Graph,socket,IMAGES,LABELS
from paths import *
from install_f import save_f
def group(title,inputs,out='发色',output='Color'):
 g=bpy.data.node_groups.new('顾安涯 | '+title,'ShaderNodeTree')
 for k,ty,*default in inputs:
  socket(g,'INPUT',k,ty,*(default or [None]))
 socket(g,'OUTPUT',out,output)
 t=Graph(g);i=t.add('NodeGroupInput').outputs;o=t.add('NodeGroupOutput')
 return g,t,i,o
def finish(t,o,c,columns=4):
 t.set(o.inputs[0],c)
 keep=set()
 def mark(n):
  if n in keep:return
  keep.add(n)
  for s in n.inputs:
   for link in s.links:mark(link.from_node)
 mark(o)
 for n in list(t.nc):
  if n not in keep:t.nc.remove(n)
 t.arrange(o,249,columns)
 for n in t.nc:n.select=False
 return t.nt
def ops(t):
 def prod(x,*rest):
  for y in rest:x=t.mul(x,y)
  return x
 return prod,t.plus,t.sub,t.mul,t.fac,lambda x,y:t.vec('DOT_PRODUCT',x,y),lambda x:t.math('ABSOLUTE',x),lambda x:t.vec('NORMALIZE',x)
shared=[('主光','Vector'),('视线','Vector'),('真实法向','Vector'),('发幕法向','Vector'),('参考位置','Vector'),('原画','Float')]
def layer():
 g,t,i,o=group('01 整体明暗与层次',[('墨色','Color'),*shared,('笔触','Color'),('强度','Float'),('入射投影','Float'),('开窗','Float'),('明暗切面','Float'),('肌理','Float'),('内层透光','Float')])
 P,A,B,M,F,dot,abs_,unit=ops(t)
 L,V,N,H,v,art=[i[k]for k,_ in shared]
 x,d,h=t.split(v);X=abs_(x);lx,ly,lz=t.split(L);vx,vy,vz=t.split(V)
 near,shade,free=t.split(t.attr('相邻遮光','Vector'))
 lf,lb,outer=t.split(t.attr('左侧入光','Vector'))
 rf,rb,trans=t.split(t.attr('右侧入光','Vector'))
 fore,back,skin=t.split(t.attr('分层区域','Vector'))
 fiber,glaze,tip=t.split(i['笔触'])
 c=i['墨色']
 # The wide plane drives cel separation. A small amount of local variation preserves the overlap.
 n=unit(t.mix(H,N,A(.106,M(.113,fore)),title='外形大面'))
 nl=dot(n,L)
 sun=F(lx,-.42,.42)
 front=F(ly,.42,-.52)
 def blend(a,b,w):return A(a,M(w,B(b,a)))
 oc=blend(blend(lb,rb,sun),blend(lf,rf,sun),front)
 occlusion=P(i['强度'],A(M(.66,near),M(.34,shade)))
 level=B(nl,P(oc,.25,i['入射投影']))
 first=F(level,-.35,.41)
 second=F(level,.613,.779)
 direct=F(dot(L,(.58,-.65,.57)),.16,.95)
 energy=A(.6,M(.4,direct))
 power=M(i['开窗'],energy)
 soft=t.mix((.867,.893,.929),(1.093,1.096,1.077),first)
 sunplane=t.mix(soft,(1.371,1.332,1.248),M(second,i['明暗切面']),title='整体明暗')
 c=t.cmul(c,sunplane)
 c=t.cmul(c,(.56,.577,.616),occlusion,'近层遮蔽')
 recess=P(F(free,.022,.318),i['强度'])
 c=t.cmul(c,(.576,.587,.601),recess,'中分下侧折面')
 c=t.cmul(c,(.748,.791,.796),P(oc,i['强度'],i['入射投影']),'压在下方的发束')
 c=t.cmul(c,A(.931,M(.138,fiber)),i['肌理'],'顺发细纹')
 c=t.cmul(c,(1.126,1.127,1.048),P(tip,back),'梢端染色')
 # Backlit under-surface. Restrict it to actual inward faces and the front half-space.
 sky=P(F(vy,-.054,-.817),trans,i['内层透光'],F(h,855.,716.))
 inner=t.mix((.139,.156,.052),(.222,.239,.084),F(h,752.,266.))
 inner=t.mix(inner,(.264,.292,.105),P(F(X,148.,41.),F(h,439.,312.),art),title='领间暖透光')
 inner=t.cmul(inner,(.727,.744,.715),occlusion)
 inner=t.cmul(inner,(.734,.742,.773),A(M(.36,glaze),M(.6,F(dot(N,V),.974,.49))),'内侧错层')
 inward=F(X,29.,121.)
 inner=t.cmul(inner,(.827,.846,.807),P(inward,F(h,213.,359.)),'靠肩收光')
 inner=t.cadd(inner,(.023,.021,.012),P(F(h,336.,263.),F(X,32.,55.),F(X,99.,52.)),'透光过渡')
 c=t.mix(c,inner,P(sky,A(.72,M(.246,power))),title='透光层')
 c=t.cmul(c,(.934,.946,1.042),P(F(x,-15.,-105.),power,art),'左侧冷调')
 c=t.cmul(c,(1.048,1.065,1.101),P(power,art,F(h,604.,204.)),'窗光')
 return finish(t,o,c,5)
def highlights():
 g,t,i,o=group('02 发冠与顺发高光',[('受光色','Color'),*shared,('笔触','Color'),('光泽设计','Color'),('光泽量','Float'),('窗光','Float'),('后光','Float'),('细节','Float')])
 P,A,B,M,F,dot,abs_,unit=ops(t)
 L,V,N,H,v,art=[i[k] for k,_ in shared]
 lx,ly,lz=t.split(L);x,d,h=t.split(v);X=abs_(x)
 near,shade,free=t.split(t.attr('相邻遮光','Vector'))
 fore,back,skin=t.split(t.attr('分层区域','Vector'))
 T=unit(t.attr('发束切线','Vector'))
 fiber,gain,tip=t.split(i['笔触'])
 plate,ripple,line=t.split(i['光泽设计'])
 c=i['受光色'];strength=i['光泽量']
 # Broad Kajiya-Kay response and authored segmentation. The half vector varies with both camera and light.
 half=unit(t.vec('ADD',V,L))
 along=abs_(dot(half,T))
 spec=F(along,.342,.018)
 lit=F(dot(H,L),-.71,.84)
 fresh=A(.38,M(lit,.62))
 open_=B(1.,M(.94,shade))
 bright=P(strength,open_,fresh)
 flicker=A(.849,M(gain,.338))
 weight=P(bright,flicker,plate,A(.72,M(.28,spec)),A(.735,M(art,.265)))
 iris=t.mix((.045,.082,.144),(.204,.178,.068),F(x,-30.,-9.))
 iris=t.mix(iris,(.158,.129,.158),F(x,-5.,19.),title='暖光转淡紫')
 iris=t.mix(iris,(.188,.119,.065),F(x,39.,52.))
 iris=t.mix(iris,(.091,.096,.075),F(d,-55.,62.))
 c=t.cadd(c,iris,weight,'断续发冠高光')
 c=t.cadd(c,(.014,.016,.012),P(bright,spec,gain,F(dot(N,V),.17,.74),F(h,389.,112.)),'沿发向反射')
 secondary=P(bright,ripple,i['后光'],A(.39,M(.61,spec)),F(h,140.,382.))
 c=t.cadd(c,(.081,.078,.093),secondary,'后发漫射带')
 accents=P(i['细节'],strength,open_,line,A(.41,M(.59,spec)))
 c=t.cadd(c,t.mix((.018,.039,.062),(.065,.046,.022),F(x,-18.,41.)),accents,'细缕笔触')
 return finish(t,o,c,4)
def contour():
 g,t,i,o=group('03 发缘与透眉',[('基色','Color'),*shared,('轮廓光','Float'),('窗光','Float'),('透眉','Float'),('后光','Float')])
 P,A,B,M,F,dot,abs_,unit=ops(t)
 L,V,N,H,v,art=[i[k] for k,_ in shared]
 lx,ly,lz=t.split(L);vx,vy,vz=t.split(V)
 x,d,h=t.split(v);X=abs_(x)
 near,shade,free=t.split(t.attr('相邻遮光','Vector'))
 lf,lb,outer=t.split(t.attr('左侧入光','Vector'))
 fore,back,skin=t.split(t.attr('分层区域','Vector'))
 c=i['基色'];rim=i['轮廓光'];sun=F(lx,-.47,.47)
 facing=abs_(dot(V,H));true=abs_(dot(V,N))
 visibility=B(1.,M(.96,shade))
 incidence=F(dot(H,L),-.48,.77)
 edge=F(facing,.43,.101)
 orient=F(dot(H,N),-.23,.61)
 # Outline envelopes see the whole head; very narrow strand reflections have a separate intensity.
 tint=t.mix((.567,.282,.551),(.772,.323,.522),F(x,-81.,99.),title='冠缘紫红')
 halo=P(outer,edge,visibility,orient,rim,A(.215,M(.785,art)),A(.73,M(.27,incidence)))
 chip=P(halo,A(.32,M(.68,F(true,.58,.115))))
 c=t.cadd(c,tint,chip,'发顶轮廓')
 # Window reflected by a whole region of the upper hair, gradual fade at the ear.
 high=P(F(h,293.,151.),F(h,57.,106.),F(X,74.,102.),A(.845,M(.155,edge)),visibility)
 # Reflection is strongest on a glancing part of the envelope; keep the side view readable.
 high=P(high,A(.319,M(.681,F(facing,.973,.252))))
 right=F(x,-57.,64.)
 side=A(P(sun,right),P(B(1.,sun),B(1.,right)))
 power=P(high,side,i['窗光'],rim,A(.44,M(art,.56)),F(d,105.,25.))
 c=t.cadd(c,(.396,.372,.137),power,'一片金光')
 c=t.cadd(c,(.016,.021,.023),P(high,B(1.,side),rim),'冷侧反光')
 skirt=P(F(h,163.,377.),F(h,887.,724.),back,i['后光'],visibility,skin,A(.33,M(.67,art)))
 glaze=P(skirt,F(facing,.79,.099),F(X,81.,191.))
 c=t.cadd(c,t.mix((.031,.017,.036),(.014,.031,.049),right),glaze,'后发侧光')
 # Ribbon of light follows the mass, not each strand's grazing edge.
 nx,ny,nz=t.split(H)
 highside=P(visibility,F(abs_(nx),.43,.95),F(h,857.,688.),F(h,60.,138.),F(d,-59.,-16.))
 deep=M(highside,P(skin,back,i['后光'],rim,A(.27,M(.73,art))))
 backlight=P(deep,side,A(.472,M(.528,F(h,773.,397.))), A(.67,M(.33,edge)))
 c=t.cadd(c,(.086,.091,.029),backlight,'后发整体暖光')
 c=t.cadd(c,(.012,.019,.029),P(deep,B(1.,side)),'后发整体冷光')
 folded=P(back,F(h,232.,486.),F(h,859.,715.),visibility,F(d,29.,123.),i['后光'])
 c=t.cadd(c,(.006,.006,.005),folded,'发尾柔光')
 face=P(F(d,-84.,-101.),F(h,135.,190.),F(X,72.,37.),art,F(h,217.,197.))
 c=t.cadd(c,(.033,.021,.011),face,'额前暖透光')
 # Leave drawn open space between brow tips intact as the head turns.
 brow=t.group(bpy.data.node_groups['顾安涯 | 刘海下的眉线'],'透眉深度')
 qx=M(x,1./1.338/.49)
 qy=M(B(M(d,1./1.338),10.),1./.49)
 qz=B(M(B(M(B(1629.35,h),1./1.338),695.),1./.49),7.6)
 hp=t.wire(t.add('CombineXYZ'),qx,qy,qz).outputs[0]
 t.wire(brow,hp,V)
 c=t.mix(c,(.041,.025,.012),P(brow.outputs[0],i['透眉']),title='刘海后眉线')
 return finish(t,o,c,5)
def shader():
 g,t,i,o=group('发流与层次',[('底色','Color'),('顺发笔触','Color'),('光泽设计','Color')]+[(k,'Float',v,0.,2.) for k,v in [('发束阴影',1.),('发冠高光',1.),('顺发细纹',1.),('内层透光',1.),('发缘反光',1.),('整体明暗',1.),('曝光倍率',1.)]],'着色器','Shader')
 P,A,B,M,F,dot,abs_,unit=ops(t)
 geom=t.add('NewGeometry','几何与视线')
 master=t.group(bpy.data.node_groups['顾安涯 | 总控 · 局部光向与画面'],'全身共用光向').outputs
 def local(x):
  node=t.add('VectorTransform',vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT')
  node.hide=True
  return unit(t.wire(node,x).outputs[0])
 L=unit(t.mix(master['光向'],local(master['光向']),master['世界光向'],title='角色空间光向'))
 V=local(geom.outputs['Incoming']);N=local(geom.outputs['Normal'])
 H=unit(t.attr('发幕法向','Vector'));v=t.attr('光色参考位置','Vector')
 common=[L,V,N,H,v,master['原画光色']]
 diff=t.group(layer(),'01  整体明暗与层次')
 t.wire(diff,i[0],*common,i[1],M(master['接触阴影'],i['发束阴影']),master['投影'],master['窗光浓度'],master['明暗切面'],i['顺发细纹'],i['内层透光'])
 high=t.group(highlights(),'02  发冠与顺发高光')
 t.wire(high,diff.outputs[0],*common,i[1],i[2],i['发冠高光'],master['窗光浓度'],master['后发反光'],i['顺发细纹'])
 edge=t.group(contour(),'03  发缘与透眉')
 t.wire(edge,high.outputs[0],*common,M(master['轮廓光'],i['发缘反光']),master['窗光浓度'],master['眉线透色'],master['后发反光'])
 c=t.mix(i[0],edge.outputs[0],i['整体明暗'],title='底色与分色')
 em=t.add('Emission','卡通色')
 t.wire(em,c,M(master['明度'],i['曝光倍率']))
 return finish(t,o,em.outputs[0],4)
def install():
 for nm in ['C','J']:
  IMAGES[nm]=next(im for im in bpy.data.images if im.name.startswith('顾安涯 · '+nm+'_'))
 m=bpy.data.materials[LABELS['hair']]
 t=Graph(m.node_tree)
 base=t.uv('C','UVMap','无光底色')
 pen=t.uv('J','矩形','顺发笔触')
 pen.extension='REPEAT'
 sheet=t.uv('N','UVMap','光泽设计 · 冠 / 背 / 细缕')
 sub=t.group(shader(),'分色 | 发流与层次');sub.width=277
 t.wire(sub,base.outputs[0],pen.outputs[0],sheet.outputs[0])
 out=t.add('OutputMaterial')
 t.set(out.inputs[0],sub.outputs[0])
 t.arrange(out,348,2)
 for k,n in enumerate([base,pen,sheet]):
  n.location.y=622.-461.*k
  n.inputs[0].links[0].from_node.location.y=n.location.y-76.
  n.inputs[0].links[0].from_node.width=183
 sub.location.y=163.;out.location.y=148.
 t.nc.active=sub;sub.select=True
 for nm in ('顾安涯 | 分束高光','原画光色 | 分束高光'):
  old=bpy.data.node_groups.get(nm)
  if old and not old.users:bpy.data.node_groups.remove(old)
 bpy.context.view_layer.update()
 print('fields',sorted(set(n.attribute_name for g in bpy.data.node_groups if g.name in ['顾安涯 | '+s for s in ['发流与层次','01 整体明暗与层次','02 发冠与顺发高光','03 发缘与透眉']]for n in g.nodes if n.type=='ATTRIBUTE')))
 return m
if __name__=='__main__':
 options=sys.argv[sys.argv.index('--')+1:]
 install()
 save_f(TEMP/'test'/(options[0]+'.blend'))
 if len(options)>1:
  from look_f import go
  go(options)
