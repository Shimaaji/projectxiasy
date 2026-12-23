from pathlib import Path
import bpy,sys,os,math,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gu import *
from mathutils import Matrix
s=stage()
look=TEMP/'光照测试'
look.mkdir(parents=True,exist_ok=True)
master=next(g for g in bpy.data.node_groups if '总控' in g.name)
key=master.nodes['光从右上方照来']
keep=[x.default_value for x in key.inputs]
obs=[o for o in s.objects if o.type=='MESH'];basis=[o.matrix_world.copy() for o in obs]
v=((0,0,963),482,0,0)
def snap(k,a=0,c=v,sz=(705,800)):
 turn=Matrix.Rotation(math.radians(a),4,'Z')
 for o,t in zip(obs,basis):o.matrix_world=turn@t
 bpy.context.view_layer.update()
 render(s,look/(k+'.png'),sz,c,7)
snap('基准')
snap('姿态正四十',40)
snap('姿态负五十',-50)
snap('姿态后',155)
for k,values in [('左窗',(-.72,-.65,.69)),('反打',(-.48,.83,.51)),('斜顶',(.21,-.21,.92))]:
 for x,f in zip(key.inputs,values):x.default_value=f
 snap(k)
for x,f in zip(key.inputs,keep):x.default_value=f
snap('腰',0,((0,0,814),410,0,1),(1148,820))
snap('鞋',0,((0,0,81),225,0,7),(765,527))
snap('中景',0,((0,0,616),1248,0,1),(800,1440))
snap('正侧',0,((0,0,929),595,98,1),(670,922))
if '--eevee' in sys.argv:
 s.render.engine='CYCLES' if False else 'BLENDER_EEVEE'
 s.render.use_compositing=False
 if hasattr(s,'eevee'):s.eevee.taa_render_samples=8
 snap('EEVEE')
 snap('EEVEE全身',0,((0,0,616),1248,0,1),(800,1440))

