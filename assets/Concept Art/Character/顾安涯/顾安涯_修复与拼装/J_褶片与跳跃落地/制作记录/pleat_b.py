"""Native Blender pleat correction, evaluated between the armature and the shading transport.
Rebuild in the I A-pose. Tables are stored directly on the skirt. No handler, cache or Python at playback.
"""
import sys,os,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base_b import *
import fold_j as folds
from node_h import Graph,mesh_attr,attach
FOLD='J · 百褶裙随动展开'
ATTR='褶片 · '
def paint(m):
 # Coordinates here are local metres. Recompute the sections from the actual reference vertices.
 A=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',A.ravel())
 table=folds.Table(A.astype(float)*1000.)
 assert A.shape==(18144,3)
 def store(key,X,kind='FLOAT_VECTOR',hem=False):
  data=np.asarray(X)
  data=data.reshape(-1,3 if kind=='FLOAT_VECTOR'else 1)
  if hem:data=np.pad(data,((0,18144-len(data)),(0,0)))
  assert len(data)==18144,(key,data.shape)
  mesh_attr(m,ATTR+key,kind,data)
 lo,hi=folds.vertical_ids()
 a=np.arange(18144,dtype=np.int32).reshape(48,18,21)
 S=a-a%21;E=np.roll(S,-1,axis=1)
 for key,ix in zip(('起','止','下起','下止','上起','上止'),(S,E,S[lo],E[lo],S[hi],E[hi])):store(key,ix,'INT')
 store('弦长与余量',np.concatenate([x*(1 if i==2 else .001)for i,x in enumerate(np.broadcast_arrays(table.d,table.spare,table.arc))],axis=-1))
 for n,D in enumerate(table.keys):
  store(f'展幅 {n}',.001*(D-(table.keys[n-1]if n else 0)))
 k,t=table.ref
 for i,key in enumerate(['邻前','外沿','邻后']):
  store(key,k//378*378+(k%378+i-1)%378,'INT',True)
 store('外沿比例',t,'FLOAT',True)
 store('折边间距',table.rel*.001,hem=True)
 store('弯头邻点',table.pair,'INT',True)
 store('弯头限度',table.pair0*.001*1.025,'FLOAT',True)
 store('弯头分量',table.part,'FLOAT',True)
 m.update()
class Field(Graph):
 def __init__(self,label,ins={},outs=None,mod=False):
  super().__init__('J · '+label,ins,{'坐标':'V'}if outs is None else outs,mod)
  self.p=self.op('GeometryNodeInputPosition')
 def get(self,key,typ='FLOAT_VECTOR'):return self.attr(ATTR+key,typ)
 def index(self,key):return self.get(key,'INT')
 def sample(self,k):
  if isinstance(k,str):k=self.index(k)
  return self.op('GeometryNodeFieldAtIndex',('Index',k),('Value',self.p),data_type='FLOAT_VECTOR',domain='POINT',title='取点',hide=True)
 def sub(self,a,b):return self.vec('SUBTRACT',a,b)
 def plus(self,a,b):return self.vec('ADD',a,b)
 def factor(self,v,t):return self.vec('SCALE',v,t)
 def mix(self,a,b,t):return self.plus(a,self.factor(self.sub(b,a),t))
 def axis(self,v):return self.vec('NORMALIZE',v)
 def sep(self,v):return self.add('ShaderNodeSeparateXYZ',v,hide=True).outputs
 def cross(self,a,b):return self.vec('CROSS_PRODUCT',a,b)
 def clamp(self,x):return self.op('ShaderNodeClamp',x,0.,1.,hide=True)
 def smoothstep(self,x,a,b):
  return self.op('ShaderNodeMapRange',x,a,b,0.,1.,interpolation_type='SMOOTHSTEP',title='平滑进入')
 def offset(self,dp,u,X):
  T=self.axis(dp);N=self.axis(self.cross(T,u));Z=self.cross(N,T)
  x,y,z=self.sep(X)
  return self.plus(self.factor(T,x),self.plus(self.factor(N,y),self.factor(Z,z)))
def profile():
 g=Field('01 • 按褶深释放藏量')
 a=g.sample('起');b=g.sample('止')
 D=g.sub(b,a);d=g.vec('LENGTH',D)
 top=g.plus(g.sample('上起'),g.sample('上止'))
 bot=g.plus(g.sample('下起'),g.sample('下止'))
 d0,L,R=g.sep(g.get('弦长与余量'))
 z=g.scalar('MULTIPLY',5.,g.clamp(g.scalar('DIVIDE',g.scalar('SUBTRACT',d,d0),L)))
 w=g.smoothstep(g.scalar('DIVIDE',d,d0),.994,1.09)
 profile=g.get('展幅 0')
 for i in range(5):
  f=g.clamp(g.scalar('SUBTRACT',z,float(i)))
  profile=g.plus(profile,g.factor(g.get(f'展幅 {i+1}'),f))
 target=g.plus(g.mix(a,b,R),g.offset(D,g.sub(top,bot),profile))
 return g.out(g.mix(g.p,target,w))
def inside():
 g=Field('02 • 内翻边贴合外层')
 t=g.get('外沿比例','FLOAT')
 def line(k):
  i=g.index(k)
  p=g.sample(i);q=g.sample(g.scalar('ADD',i,378.))
  return g.mix(p,q,t),g.sub(q,p)
 p,u=line('外沿')
 d=g.sub(line('邻后')[0],line('邻前')[0])
 return g.out(g.plus(p,g.offset(d,u,g.get('折边间距'))))
def short():
 g=Field('03 • 限制弯头拉长')
 d=g.sub(g.p,g.sample('弯头邻点'))
 fac=g.scalar('MINIMUM',1.,g.scalar('DIVIDE',g.get('弯头限度','FLOAT'),g.vec('LENGTH',d)))
 w=g.scalar('MULTIPLY',g.get('弯头分量','FLOAT'),g.scalar('SUBTRACT',fac,1.))
 return g.out(g.plus(g.p,g.factor(d,w)))
def system():
 groups=profile(),inside(),short()
 g=Field('百褶裙展开与回收',ins={'几何':'G','展开修正':'F'},outs={'几何':'G'},mod=True)
 a=g.t.interface.items_tree['展开修正'];a.subtype='FACTOR';a.default_value=1.;a.min_value=0.;a.max_value=1.
 a.description='1 随大腿撑开内褶，0 对照修正前的骨骼变形。保持原有点序。'
 initial=g.add('GeometryNodeCaptureAttribute',g.gin[0],domain='POINT',title='保留蒙皮原位')
 initial.capture_items.clear();initial.capture_items.new('VECTOR','原位');g.t.links.new(g.p,initial.inputs['原位'])
 geo=initial.outputs[0]
 ind=g.op('GeometryNodeInputIndex')
 sel=g.scalar('LESS_THAN',ind,4158.)
 for j,group in enumerate(groups):
  value=g.group(group).outputs[0]
  geo=g.op('GeometryNodeSetPosition',geo,sel if j else True,value,title=['展开褶面','内层跟随','收紧细边'][j])
 pos=g.mix(initial.outputs['原位'],g.p,g.clamp(g.gin[1]))
 geo=g.op('GeometryNodeSetPosition',geo,True,pos,title='总修正')
 return g.out(geo)
def install_fold():
 o=ob[piece['skirt']]
 assert [m.type for m in o.modifiers]==['ARMATURE','NODES']
 paint(o.data)
 tree=system()
 m=attach(o,tree,FOLD)
 bpy.context.view_layer.objects.active=o
 with bpy.context.temp_override(object=o,active_object=o):
  bpy.ops.object.modifier_move_up(modifier=m.name)
 assert o.modifiers[1]==m
 for t in bpy.data.node_groups:
  if t.name.startswith('J · '):
   for n in t.nodes:
    if n.type in ['GROUP','GROUP_INPUT','GROUP_OUTPUT']:n.width=234.
    n.select=False
 o.data.update();bpy.context.view_layer.update()
 print('J MOD',m.name,str(m.node_group),o.matrix_world,flush=True)
 return m
def proto():
 install_fold()
 s.render.use_persistent_data=False
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(TMP/'pleat.blend'),compress=True,relative_remap=False)
if __name__=='__main__':proto()
