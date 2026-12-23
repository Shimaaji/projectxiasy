"""Blender-side installation of the H face, with synchronized projected brow strokes."""
import os,bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from basis_h import *
from blender_g import Graph,node,ops,layout,link_value,control,scene,LABELS
from scale_gu import K
S='笑意';B='眉梢';O='微露齿'
def driv(entry,param,bindings,expr=None,owner=scene,index=None):
 f=entry.driver_add(param) if index is None else entry.driver_add(param,index)
 d=f.driver
 d.type='SCRIPTED' if expr else 'AVERAGE'
 for var,key in bindings.items():
  v=d.variables.new();v.type='SINGLE_PROP';v.name=var;t=v.targets[0]
  t.id_type=owner.id_type;t.id=owner;t.data_path='["'+key+'"]'
 if expr:d.expression=expr
 return f
def shape(o,key,xyz,bind=None,formula=None):
 if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
 k=o.shape_key_add(name=key,from_mix=False)
 k.data.foreach_set('co',np.ascontiguousarray(xyz/1000.,'f').ravel())
 if bind:driv(k,'value',bind,formula)
 return k
def positions(o,v,norm=True):
 me=o.data
 me.vertices.foreach_set('co',np.ascontiguousarray(v/1000.,'f').ravel());me.update()
 if norm and '柔化法线' in me.attributes:
  q=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',q)
  me.attributes['柔化法线'].data.foreach_set('vector',np.ascontiguousarray(qnorm(v,q.reshape(-1,4)),'f').ravel())
def adjust_brow(save):
 g=bpy.data.node_groups['顾安涯 | 刘海下的眉线']
 t=Graph(g);i=t.add('NodeGroupInput').outputs;o=t.add('NodeGroupOutput')
 P,A,D,M,F,dot,ab,unit=ops(t)
 sc=K*1000.
 x,y,z=t.split(i[0]);vx,vy,vz=t.split(i[1])
 x=M(x,.49*sc);y=M(A(M(y,.49),10.),sc);z=M(A(M(A(z,7.6),.49),695.),sc)
 front=P(F(vy,-.59,-.944),F(ab(vz),.55,.25))
 ratio=t.math('DIVIDE',1.,t.math('MAXIMUM',.42,M(vy,-1.)))
 def horner(u,C):
  a=float(C[0])
  for c in C[1:]:a=t.math('MULTIPLY_ADD',u,a,float(c))
  return a
 def coord(x):return M(D(ab(x),20.),1/54)
 def ray(x):return M(D(horner(coord(x),.5*(save['depthvL']+save['depthvR'])),y),ratio)
 X=D(x,M(vx,ray(x)));depth=ray(X)
 X=D(x,M(vx,depth));Z=D(z,M(vz,depth));u=coord(X)
 n=t.add('Value','眉弓变化');link_value(n.outputs[0],B)
 a=n.outputs[0];ref=horner(u,save['coefbL'])
 L=horner(u,save['coefvL']-save['coefbL']);Rr=horner(u,save['coefvR']-save['coefvL'])
 mid=A(ref,P(a,A(L,M(F(X,16.,-16.),Rr))))
 def ease(u,u0,u1):
  d=F(u,u0,u1);return P(d,d,D(3.,M(2.,d)))
 w=P(A(.112,P(.927,t.math('POWER',ease(u,-.015,.211),.685))),D(1.,M(.953,ease(u,.399,1.))),A(D(1.11,M(.16,u)),P(.125,ease(u,.3,.134),ease(u,-.033,.134))))
 dist=ab(D(mid,Z))
 mask=P(F(D(dist,w),.216,-.236),F(u,-.009,.03),F(u,1.01,.899),F(depth,-.55,4.2),F(y,-57.,-80.),front)
 t.set(o.inputs[0],mask);layout(t,o,5)
 m=bpy.data.materials[LABELS['brow']];t=node(m.node_tree);a=next(n for n in t.nc if n.type=='GROUP')
 t.set(a.inputs[0],t.cmul(a.inputs[0].links[0].from_socket,(.68,.711,.74),.92,'收眉色'));layout(t)
def install_mouth(save):
 o=bpy.data.objects[LIP];me=o.data
 mat=o.active_material
 v=save['lipv'];q=save['lipq']
 old=dict()
 for attr in me.attributes:
  if attr.name in ('接触遮蔽','窗边投影'):
   data=np.empty(len(me.vertices),'f');attr.data.foreach_get('value',data)
   old[attr.name]=data
 for g in list(o.vertex_groups):o.vertex_groups.remove(g)
 mesh=bpy.data.meshes.new('微笑 · 唇弧与一点齿白')
 mesh.from_pydata((v/1000.).tolist(),[],q.tolist());mesh.update()
 mesh.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
 mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',save['lipUVMap'].astype('f').ravel())
 mesh.materials.append(mat);o.data=mesh
 if me.users==0:bpy.data.meshes.remove(me)
 x=save['lipx'];h=save['liph']
 for g,which in [('唇心',abs(x)<.248),('嘴角.L',x>.711),('嘴角.R',x<-.711),('露齿弧',(abs(x)<.67)&(abs(h)<.638))]:
  o.vertex_groups.new(name=g).add(np.flatnonzero(which).tolist(),1.,'REPLACE')
 mesh.attributes.new('柔化法线','FLOAT_VECTOR','POINT')
 for k,val in old.items():
  grid=val.reshape(5,92)
  t=np.linspace(-1,1,92);t=t*(1+.323*(1-t*t))
  r=np.clip(np.rint((h+1)*2).astype(int),0,4)
  attr=mesh.attributes.new(k,'FLOAT','POINT')
  vals=np.stack([np.interp(x,t,g) for g in grid])
  attr.data.foreach_set('value',np.ascontiguousarray(vals[r,np.arange(len(x))],'f'))
 positions(o,v)
 shape(o,'合唇',save['smile01'],dict(w=O),'1-w')
 shape(o,'收起笑意',save['smile10'],dict(w=S),'1-w')
 corr=save['smile00']-save['smile10']-save['smile01']+v
 shape(o,'合唇联动',v+corr,dict(a=S,b=O),'(1-a)*(1-b)')
 o['唇形说明']='嘴角由笑意控制，微露齿同步驱动齿白和唇间距。根部沿脸部弧面，保留唇形选区。'
 t=node(mat.node_tree);sub=next(n for n in t.nc if n.type=='GROUP' and n.label.startswith('窗下'))
 col=sub.inputs[0].links[0].from_socket
 value=t.add('Value','上齿露出');link_value(value.outputs[0],O)
 white=t.fac(value.outputs[0],.13,.58,'随微笑露齿')
 t.set(sub.inputs[0],t.mix((.347,.109,.068),col,white,title='暖色唇间'))
 g=next(n for n in t.nc if n.type=='GROUP' and n!=sub);base=g.inputs[0].links[0].from_socket
 light=t.fac(t.wire(t.add('RGBToBW'),col).outputs[0],.362,.695)
 t.set(g.inputs[0],t.mix(base,col,t.mul(light,t.mul(white,.49)),title='上齿柔光'))
 layout(t)
def face():
 for k,tip in [(O,'收唇到微露上齿。'),(B,'轻挑一侧眉峰，透过前发的眉线一同跟随。'),(S,'由含蓄到微扬嘴角。左嘴角略高于右侧。')]:
  control(scene,k,tip,1.,0.,1.)
 save=dict(np.load(TMP/'face.npz'))
 for name,u in save.items():
  if name.startswith('v'):
   obj=bpy.data.objects[name[1:]]
   positions(obj,u)
   if name.startswith('v19'):
    shape(obj,'放松眉梢',save['b'+name[1:]],dict(b=B),'1-b')
 old=next(i for i in bpy.data.images if i.name.startswith('顾安涯 · B_'))
 p=TMP/'染色'/'B_眉眼与表情.png'
 im=bpy.data.images.load(str(p),check_existing=False);im.pack();im.filepath='//贴图/'+p.name
 old.user_remap(im);label=old.name;bpy.data.images.remove(old);im.name=label
 adjust_brow(save);install_mouth(save)
 bpy.context.view_layer.update()
if __name__=='__main__':
 face()
 from shoot_h import *
 previews(sys.argv[sys.argv.index('--')+1:])
