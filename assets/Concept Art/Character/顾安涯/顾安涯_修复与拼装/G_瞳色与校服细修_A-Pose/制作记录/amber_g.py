import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from wear_g import *
def warmth(part):
 g,t,i,o=group('窗下 | '+part,[('分色','Color'),('暖影','Float',.72)],'合色','Color')
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 x,d,h=t.split(t.attr('光色参考位置','Vector'));X=ab(x)
 lx,ly,lz=t.split(L)
 vx,vy,vz=t.split(V)
 c=i[0]
 sun=F(dot(L,(.52,-.64,.57)),.21,.951)
 light=F(dot(N,L),-.36,.613)
 power=P(i[1],master['原画光色'],A(.285,M(.715,sun)))
 def bell(v,center,r):
  q=B(v,center)
  return t.math('EXPONENT',M(-1./(r*r),M(q,q)))
 if part=='脸颊与颈侧':
  sx,sy,sz=t.split(t.attr('刘海近距遮蔽','Vector'))
  # Under the fringe the local amber is interrupted by two softer, cooler planes near the ears.
  neck=F(h,283.,337.)
  face=P(F(h,306.,259.),F(d,2.,-41.),F(h,151.,204.))
  eye=P(F(h,178.,205.),F(h,239.,217.),F(d,-29.,-60.))
  low=P(F(h,215.,280.),F(h,304.,286.))
  cool=P(F(h,266.,209.),F(X,45.,78.))
  c=t.cmul(c,t.mix((.592,.626,.498),(.674,.686,.568),light),power,'温润底色')
  band=P(face,F(h,245.,193.),A(.24,M(.76,F(sx,.06,.923))))
  c=t.cmul(c,(.74,.741,.617),P(band,power),'眉上暖影')
  c=t.cmul(c,(.917,.927,1.078),P(cool,power))
  c=t.cmul(c,(1.,.826,.837),P(neck,power,F(d,31.,-41.),F(h,362.,296.)), '下颌反射')
  c=t.cadd(c,(.059,.037,.014),P(power,low,F(d,-15.,-66.)),'颏面回光')
  # A soft turn around the nose and cheek using the same object-space mask in every camera.
  c=t.cmul(c,(.932,.882,.812),P(power,bell(x,-3.1,9.),bell(h,239.,9.6),F(d,-87.,-92.)),'鼻尖琥珀色')
  rose=P(bell(X,44.,22.6),bell(h,229.,10.7),F(d,-28.,-62.))
  c=t.cmul(c,(1.019,.934,.906),P(rose,power),'颊上暖红')
  c=t.cmul(c,(.95,.98,1.079),P(eye,power,bell(X,42.,32.)))
  # Light on the underside of the cheek follows both the view and the side of the key.
  rel=ab(dot(V,N))
  jaw=P(F(h,216.,239.),F(h,301.,287.),F(d,-20.,-40.),F(X,82.,52.),F(A(h,M(X,.66)),255.,276.),F(d,-91.,-78.))
  side=F(M(x,lx),-8.,16.)
  edge=P(jaw,power,F(rel,.524,.205),side,F(rel,.064,.191),F(vy,-.31,-.98))
  c=t.cadd(c,(.504,.423,.342),edge,'贴颊亮边')
  c=t.mix(c,(.269,.077,.031),P(power,jaw,F(rel,.22,.04),.81),title='下颌轮廓')
 elif part=='长发明暗':
  fore,back,inside=t.split(t.attr('分层区域','Vector'))
  near,shade,free=t.split(t.attr('相邻遮光','Vector'))
  H=unit(t.attr('发幕法向','Vector'))
  occ=F(dot(H,L),-.48,.809)
  upper=F(h,531.,283.)
  front=P(upper,F(d,79.,-56.))
  c=t.cmul(c,t.mix((.549,.592,.532),(.674,.691,.608),occ),P(power,upper),'墨色')
  c=t.cmul(c,(.658,.747,.729),P(power,front,F(h,216.,117.)),'发冠深绿')
  c=t.cmul(c,(.657,.672,.693),P(power,F(shade,.07,.83),front),'下层暗部')
  c=t.cadd(c,(.005,.003,.001),P(power,fore,F(h,91.,179.),F(h,252.,191.)))
  # Daylight crosses the temple in two broad, tapered planes.
  turn=F(dot(H,L),-.42,.84)
  head=P(upper,F(h,19.,53.),F(h,291.,198.),F(d,34.,-22.))
  day=P(power,head,F(M(x,lx),16.,43.6),F(d,-78.,-32.))
  slash=A(A(h,M(.52,x)),M(.79,d))
  c=t.cmul(c,(.64,.738,.719),P(day,F(slash,113.,105.)),'鬓角暗面')
  c=t.cadd(c,(.064,.054,.012),P(day,turn,F(slash,105.,111.)),'窗光掠过侧发')
  # Muted blue-violet persists on the light-away silhouette.
  edge=P(power,F(ab(dot(V,H)),.42,.195),F(h,557.,291.),F(x,4.,-78.),F(d,48.,-70.))
  c=t.cadd(c,(.006,.019,.037),edge,'额侧冷光')
 elif part=='唇间':
  c=t.cmul(c,(.655,.641,.537),power,'唇间暖色')
 elif part=='眼白':
  c=t.cmul(c,(.786,.77,.716),power,'眼睫暖色')
 elif part=='鼻尖':
  c=t.cmul(c,(.558,.505,.478),A(.321,M(.681,power)),'鼻下笔尖')
  shadow=t.mix((.878,.541,.292),(.539,.359,.143),power)
  c=t.mix(c,shadow,M(.918,F(ab(vx),.346,.61)),title='侧面收线')
 elif part=='手足':
  c=t.cmul(c,t.mix((.651,.635,.531),(.847,.829,.79),M(light,F(h,723.,908.))),power,'肤色收光')
 return finish(t,o,c)
def tip():
 # Soften the old grazing ink very locally in a three-quarter view.
 # This lets the projected nose-tip stroke hand off to the real profile.
 g=bpy.data.node_groups['顾安涯 | 面部光影'];t=node(g)
 P,A,B,M,F,dot,ab,unit=ops(t)
 line=next(n for n in g.nodes if n.type=='MIX_RGB' and not n.inputs[2].is_linked and abs(n.inputs[2].default_value[0]-.708)<.0002)
 f=line.inputs[0].links[0].from_socket
 x,d,h=t.split(t.attr('光色参考位置','Vector'))
 master,L,V,N=inputs(t)
 vx,vy,vz=t.split(V)
 tip=P(F(d,-90.,-96.),F(ab(x),11.,4.),F(h,215.,231.),F(h,257.,246.),F(vy,-.1,-.53))
 t.set(line.inputs[0],M(f,B(1.,M(.925,tip))))
 layout(t,n=6)
def build():
 tip()
 ctrl='窗下暖影'
 control(scene,ctrl,'眼周暖影、暗绿发冠与脸颊逆光。1 为较浓的窗下金色，0 关闭。受原画光色影响。',.647,0.,1.)
 for g,p in [('面部光影','脸颊与颈侧'),('手足','手足')]:
  sub=attach_color(g,warmth(p),'窗下 · '+p)
  link_value(sub.inputs[1],ctrl)
 for k,p in [('nose','鼻尖'),('smile','唇间'),('sclera','眼白')]:
  m=bpy.data.materials[LABELS[k]]
  t=node(m.node_tree)
  n=next(j for j in t.nc if j.type=='GROUP')
  sub=t.group(warmth(p),'窗下 · '+p)
  t.set(sub.inputs[0],n.inputs[0].links[0].from_socket)
  link_value(sub.inputs[1],ctrl)
  t.set(n.inputs[0],sub.outputs[0])
  layout(t)
 g=bpy.data.node_groups['顾安涯 | 发流与层次']
 t=node(g);sub=t.group(warmth('长发明暗'),'窗下 · 长发明暗')
 n=next(j for j in t.nc if j.type=='GROUP' and j.node_tree.name.endswith('发冠与顺发高光'))
 t.set(sub.inputs[0],n.inputs[0].links[0].from_socket)
 link_value(sub.inputs[1],ctrl)
 t.set(n.inputs[0],sub.outputs[0])
 layout(t)
if __name__=='__main__':
 build()
 from pose_g import diagonal
 args=options()
 if 'all' in args:
  scene['窗下暖影']=1.
  args.remove('all')
 bpy.context.view_layer.update()
 diagonal(args[0]);test_ready()