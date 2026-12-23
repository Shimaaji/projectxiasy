import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_g import *
def install(source):
 changes={}
 with np.load(TMP/(source+'.npz')) as d:
  for j,name in enumerate(d['keys'].tolist()):
   obj=bpy.data.objects[name]
   k=obj.get('分类');tex=obj['底色图'];parent=obj.users_collection[0]
   legacy={i:x for i,x in obj.items() if i not in ['分类','底色图']}
   material=obj.active_material
   pr=str(j)+'_'
   def load(key):return d[pr+key]
   def read(pref):return {n[len(pr+pref):]:d[n] for n in d if n.startswith(pr+pref)}
   att=read('a_')
   sel={n:u>.479 for n,u in read('g_').items()}
   # For an unchanged topology keep the original mesh, material indices, face UVs, seams and weighted groups.
   if source in ('hands','lips','buttons'):
    me=obj.data
    assert np.array_equal(arr(me.loops,'vertex_index').reshape(-1,4),load('q')),name
    assert np.allclose(arr(me.uv_layers[0].data,'uv',2,np.float32).reshape(-1,4,2),load('uv'),atol=1.e-7),name
    me.vertices.foreach_set('co',load('v').ravel())
    for n,u in att.items():setdata(me,n,u)
    selection(obj,{n:u for n,u in sel.items() if n not in obj.vertex_groups})
    me.update();changes[name]=obj
    continue
   color=obj.color[:]
   remove_geo(obj)
   o=addmesh(name,k,parent,material,tex,load('v'),load('q'),load('uv'),att,groups=sel)
   o.color=color
   for n,x in legacy.items():o[n]=x
   for n,p in read('u_').items():
    layer=o.data.uv_layers.new(name=n)
    layer.data.foreach_set('uv',p.ravel())
   o.data.uv_layers.active_index=0
   o.data.uv_layers[0].active_render=True
   changes[name]=o
 return changes
def attach_color(tree,patch,title):
 g=bpy.data.node_groups['顾安涯 | '+tree]
 t=node(g);em=g.nodes['卡通色']
 sub=t.group(patch,title)
 t.set(sub.inputs[0],em.inputs[0].links[0].from_socket)
 t.set(em.inputs[0],sub.outputs[0])
 layout(t,n=6)
 return sub
def jacket_color():
 g,t,i,o=group('制服 | 毛料、翻领与褶面',[('分色','Color'),('褶面明暗','Float',1.)],'上装','Color')
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 c=i[0]
 x,d,h=t.split(t.attr('光色参考位置','Vector'));X=ab(x)
 arm,compression,gain=t.split(t.attr('制服褶面','Vector'))
 roll,pocket,rib=t.split(t.attr('缝制服装','Vector'))
 NN=unit(t.mix(N,t.attr('柔化法线','Vector'),.73))
 nx,ny,nz=t.split(NN);lx,ly,lz=t.split(L);f=dot(NN,L)
 look=master['原画光色']
 openL=F(dot(L,(.512,-.61,.579)),.29,.96)
 shine=P(i[1],look,openL)
 warmth=F(x,-139.,141.)
 # Follow the actual sculpted slope instead of a decal when the light moves.
 light=F(f,-.55,.797)
 lag=F(ab(dot(V,NN)),.797,.16)
 fold=P(arm,i[1],F(h,328.,408.))
 armTrans=A(M(.36,F(f,-.34,.67)),M(.64,F(f,-.06,.138)))
 step=t.mix((.62,.646,.681),(1.135,1.131,1.088),armTrans)
 c=t.cmul(c,step,P(fold,F(d,41.,12.)),'衣袖转折')
 ridge=P(F(nz,.084,.416),F(d,43.,16.))
 valley=P(F(nz,.021,-.285),F(d,47.,19.))
 c=t.cmul(c,(.759,.747,.743),P(fold,valley,A(.46,M(.54,look))),'肘褶暗部')
 c=t.cadd(c,t.mix((.015,.019,.012),(.066,.061,.02),warmth),P(fold,ridge,shine,light),'肘部反光')
 c=t.cadd(c,(.018,.031,.044),P(F(nx,-.14,-.881),shine,lag,arm),'左袖透光')
 # The back is in the shade of the long hair, but the darts should still read on their own.
 back=P(F(d,18.,59.),F(ny,.01,.64),F(X,156.,73.),i[1])
 bridle=P(back,F(h,714.,627.),F(h,448.,515.))
 turn=F(A(M(nz,.88),M(nx,.224)),-.078,.143)
 c=t.cmul(c,t.mix((.887,.887,.89),(1.236,1.221,1.18),turn),back,'背部斜面')
 c=t.cadd(c,(.012,.015,.0056),P(back,A(.7,M(.71,F(h,719.,328.)))),'背面散射')
 c=t.cadd(c,(.0161,.017,.009),P(bridle,F(compression,.022,1.42),turn),'后腰折返')
 c=t.cmul(c,(.752,.742,.724),P(bridle,F(compression,.16,-1.3)),'后腰暗面')
 c=t.cadd(c,(.022,.026,.011),P(F(d,32.,61.),arm,F(nz,.08,.34),i[1]),'后袖弧面')
 c=t.cmul(c,(.853,.854,.81),P(F(d,30.,59.),arm,F(nz,.024,-.23),i[1]))
 # A cooler vest and a distinct notch at each side of the shirt.
 torso=P(F(X,139.,96.),F(d,23.,-28.),F(h,760.,732.),i[1])
 waist=P(torso,F(h,500.,567.),F(h,696.,618.))
 c=t.cmul(c,(.867,.853,.862),P(waist,F(compression,.03,-.98)),'腰部压褶')
 c=t.cadd(c,(.012,.014,.005),P(waist,F(compression,.09,1.13),A(.3,M(.7,light))),'腰省受光')
 c=t.cmul(c,(1.091,1.097,1.064),P(roll,torso,F(f,.04,.87)))
 c=t.cadd(c,(.019,.019,.004),P(roll,shine,F(h,399.,465.),F(d,-56.,-91.),light),'翻领受光')
 c=t.cmul(c,(1.044,1.063,1.007),P(rib,torso))
 c=t.cmul(c,(1.083,1.085,1.027),P(pocket,torso))
 c=t.cadd(c,(.016,.014,.008),P(pocket,F(nz,-.027,.161),shine,F(x,34.,105.)),'袋盖卷面')
 # Preserve a narrowly shaped reflected light along the back edge.
 edge=P(arm,F(d,31.,-4.),F(h,782.,723.),lag,F(nz,-.41,.15))
 c=t.cadd(c,(.041,.015,.043),P(shine,edge),'布边紫光')
 c=t.mix(i[0],c,F(h,786.,762.),title="上装范围")
 return finish(t,o,c)
def insert():
 ctrl='褶面明暗'
 sub=attach_color('校服',jacket_color(),'翻领、肩袖与后腰起伏')
 control(scene,ctrl,'衣袖、腰省和袋盖的分面光。')
 link_value(sub.inputs[1],ctrl)
def build():
 atlas('D',replace=True)
 insert()
 install('suit')
 install('buttons')
if __name__=='__main__':build();test_ready()