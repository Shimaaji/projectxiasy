import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_g import *
def finish_mat(cloth):
 key='P' if cloth else 'G'
 name='15 · 雪白罗纹与细棉' if cloth else '14 · 深茶皮革与叠跟'
 m=bpy.data.materials.new(name);m.use_nodes=True
 m.diffuse_color=(.917,.903,.845,1.) if cloth else (.053,.048,.036,1.)
 g,t,i,o=group('棉袜 | 编织与冷灰影' if cloth else '乐福鞋 | 皮革与低跟',[('底色','Color'),('反光' if not cloth else '鞋口遮光','Float',1.)])
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 NN=unit(t.mix(N,t.attr('柔化法线','Vector'),.51 if cloth else .27))
 d=dot(NN,L)
 face=F(dot(V,NN),.51,.107)
 near,far,enclosed=t.split(t.attr('鞋袜遮光','Vector'))
 oc=master['接触阴影'];selfao=t.attr('接触遮蔽')
 look=master['原画光色']
 light=F(d,-.73,.88)
 hard=t.mix(light,F(d,.026,.192),M(master['明暗切面'],.62))
 c=i['底色']
 if cloth:
  shadow=t.mix((.588,.616,.69),(.662,.682,.74),look)
  # Cotton keeps a neutral footbed even with the shoes hidden.
  c=t.cmul(c,t.mix(shadow,(.985,.973,.965),hard))
  sh=F(dot(N,L),.53,.03)
  depth=F(t.split(N)[2],-.142,-.531)
  c=t.cmul(c,(.809,.795,.842),P(sh,depth))
  c=t.cmul(c,(.871,.873,.916),P(look,F(t.split(t.attr('光色参考位置','Vector'))[0],111.,-87.),F(t.split(L)[0],-.15,.48)),'暗侧袜筒')
  c=t.cmul(c,(.59,.583,.647),P(selfao,oc))
  c=t.cmul(c,(.776,.772,.796),P(i[1],oc,enclosed),'鞋口柔影')
  c=t.cadd(c,(.045,.043,.052),P(face,F(d,-.27,.4)),'棉纤维边光')
 else:
  x,y,z=t.split(t.attr('鞋面坐标','Vector'))
  lit=t.mix((.52,.515,.552),(1.29,1.236,1.128),hard)
  c=t.cmul(c,lit)
  c=t.cmul(c,(.658,.61,.611),P(near,oc),'接缝与压边')
  c=t.cmul(c,(.67,.69,.737),P(far,oc))
  reflect=t.vec('REFLECT',t.vec('SCALE',V,None,None,-1.),N)
  R=unit(t.mix(reflect,t.vec('REFLECT',t.vec('SCALE',V,None,None,-1.),NN),.22))
  H=unit(t.vec('ADD',V,L))
  spec=P(t.attr('皮革区'),i[1],B(1.,P(oc,.89,far)))
  nh=dot(NN,H);facing=dot(V,NN)
  # Light moves with the main lamp. The narrow blue return stays on the opposite side.
  diffuse=F(nh,.745,.969)
  sharp=F(nh,.959,.998)
  blue=F(dot(R,(-.78,-.523,.278)),.586,.93)
  c=t.cadd(c,(.012,.022,.032),P(spec,blue,A(.826,M(.43,face))),'暗侧天光')
  c=t.cadd(c,(.032,.027,.024),P(spec,diffuse),'牛皮润色')
  c=t.cadd(c,(.031,.022,.017),P(spec,sharp),'抛光')
  right=unit(t.vec('CROSS_PRODUCT',(0.,0.,1.),L))
  vert=unit(t.vec('CROSS_PRODUCT',L,right))
  rx=dot(R,right);ry=dot(R,vert)
  def band(x,a,b,w):return P(F(x,a-w,a+w),F(x,b+w,b-w))
  pane=A(band(rx,-.31,.061,.035),M(.59,band(rx,.094,.19,.019)))
  xx,yy,hh=t.split(t.attr('光色参考位置','Vector'))
  dx,dy,dz=t.split(NN)
  lightX=F(t.split(L)[0],-.56,.56)
  shadow_x=F(t.mix(xx,t.sub(0.,xx),lightX),-87.,77.)
  illum=F(dot(L,(.47,-.59,.557)),.19,.82)
  strength=P(look,illum,spec)
  sun=P(pane,band(ry,-.47,.24,.067),F(dot(L,R),.789,.956))
  sun=P(sun,spec,A(.66,M(.34,look)))
  c=t.cadd(c,(.239,.218,.235),P(sun,A(.97,M(-.5,P(look,shadow_x,illum)))),'分段高光')
  c=t.cadd(c,(.241,.23,.249),P(sun,F(nh,.968,.996)),'窗格亮边')
  c=t.cmul(c,(.776,.874,.965),P(strength,shadow_x),'冷侧牛皮')
  c=t.cadd(c,(.0016,.00536,.0072),P(strength,shadow_x,F(d,-.26,.52)),'青色环境')
  c=t.cadd(c,(.014,.016,.0041),P(strength,B(1.,shadow_x),F(d,-.557,.49)),'对侧暖反光')
  # The upper window follows the curved tongue even when the viewer faces the character.
  view=F(t.split(V)[1],-.36,-.906)
  wx=dot(R,(.98,.117,-.134))
  wx=B(wx,M(.434,t.split(L)[0]))
  sky=P(F(dz,.44,.776),F(t.split(R)[2],.17,.51),F(y,-124.,-54.),F(z,45.,67.),F(t.split(L)[2],-.07,.421))
  wshade=P(spec,view,sky)
  blueglass=band(wx,-.81,-.25,.061)
  win=band(wx,-.08,.158,.023)
  darkband=P(band(A(wx,M(.08,t.split(R)[1])),-.68,-.273,.065),A(.41,M(.59,F(t.split(R)[2],-.24,.7))),F(z,13.,35.),view,spec)
  c=t.cmul(c,(.495,.505,.56),darkband,'暗柱的倒影')
  c=t.cadd(c,(.015,.019,.026),P(wshade,blueglass),'弧面映色')
  c=t.cadd(c,(.182,.154,.176),P(wshade,win,A(.43,M(.65,B(1.,shadow_x)))),'鞋舌方光')
  c=t.cadd(c,(.028,.026,.021),P(wshade,F(wx,.051,.19)),'鞋舌右侧反光')
  c=t.cadd(c,(.033,.027,.022),P(face,spec,F(d,-.72,.41)),'皮沿反光')
  c=t.cmul(c,(.674,.667,.708),F(facing,.18,.052),'轮廓收色')
 glow(t,o,c,master)
 t=Graph(m.node_tree)
 base=t.uv(key,'UVMap','短袜与罗纹' if cloth else '深茶皮革、压线与跟底')
 sub=t.group(g,'棉线分色' if cloth else '鞋面反射')
 t.set(sub.inputs[0],base.outputs[0])
 title,desc=('鞋口遮光','白袜在鞋口的淡灰阴影，单看袜子时可调至 0。') if cloth else ('皮鞋反光','皮革上的窗格高光和反射。')
 control(scene,title,desc)
 link_value(sub.inputs[1],title)
 out=t.add('OutputMaterial')
 t.set(out.inputs[0],sub.outputs[0]);layout(t,out,2)
 base.select=True;t.nc.active=base
 return m
def build():
 mats={'F':bpy.data.materials[LABELS['legs']]}
 mats['F'].name='05 · 腿部与足弓'
 for k in ('F','G','P'):atlas(k,replace=k!='P')
 tex={k:Path(IMAGES[k].filepath[2:]).name for k in 'FGP'}
 mats['G']=finish_mat(False);mats['P']=finish_mat(True)
 root=bpy.data.collections['04 校服与鞋袜']
 skin=bpy.data.collections['01 头颈与四肢']
 socks=newcol(root,'04.01 白棉短袜','COLOR_05')
 shoes={s:newcol(root,n+' 乐福鞋.'+s,'COLOR_02') for s,n in [('L','04.02'),('R','04.03')]}
 targets=[o for o in scene.objects if o.type=='MESH' and (o.name.startswith(('11 ','12 ','13 ')) or o.name=='02 腰腿与短袜')]
 assert len(targets)==7
 for o in targets:remove_geo(o)
 for o in scene.objects:
  if o.get('分类')=='hands':o['底色图']=tex['F']
 for k,kind,v,q,uv,attrs in readback(TMP/'feet.npz'):
  x,y,z=v.T
  if kind=='legs':
   key='F';col=skin
   ids={'左腿':(x>0)&(z<.844),'右腿':(x<0)&(z<.844),'足弓.L':(x>0)&(z<.117),'足弓.R':(x<0)&(z<.117),'脚踝':(z>.057)&(z<.14)}
  elif kind in ('sock','rib'):
   key='P';col=socks
   ids={'脚背':(y<-.028)&(z>.043),'袜尖':y<-.092,'脚跟':(y>.042)&(z<.102),'袜筒':z>.107,'罗纹边':z>.212}
  else:
   key='G';col=shoes[k[-1]]
   px,py,pz=attrs['鞋面坐标'].T
   ids={'鞋头':py<-84.,'鞋跟':py>40.}
   if kind=='leather':
    ids.update({'内衬':attrs['皮革区']<.1,'鞋舌':(py<-19.)&(pz>75.),'鞋口':(pz>71.)&(py>=-19.)})
   if kind=='saddle':ids={'横带开孔':(abs(px)<15.)&(pz>61.)}
  obj=addmesh(k,kind,col,mats[key],tex[key],v,q,uv,attrs,groups=ids)
  if kind=='legs':obj['足部说明']='穿袜用连趾足型。可分开隐藏短袜与乐福鞋。'
  if kind=='sock':obj['短袜说明']='封闭双层白棉袜。袜口折边单独成件，脚尖至脚跟共用白棉纹理。'
  if kind=='leather':obj['鞋面说明']='围口连续接到内衬，鞋舌与鞋面相连。横带、围缝和后跟压片为独立件。'
 remove_orphans()
if __name__=='__main__':build();test_ready()