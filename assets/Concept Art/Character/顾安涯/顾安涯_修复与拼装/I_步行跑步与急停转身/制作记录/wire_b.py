"""Diagnostic frames. The warm lines are exact intersection segments advanced along the orthographic viewing axis."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from faults_b import *
from assay_h import shapes_of,verts
def write_face(k,t):
 r=activate(k);frame(t);h=shapes_of(r)
 V=np.empty((h['nv'],3),'f');F=np.empty((h['nf'],3),'i')
 verts(h,bpy.context.evaluated_depsgraph_get(),V,F)
 np.savez(stage()/f'wires_{k}{t}.npz',v=V,f=F,starts=np.asarray(list(h['ranges'].values()))[:,0])
def draw(k,t,label):
 r=activate(k);frame(t)
 p,h,az,el=matched(k,t,label)
 aim(s.camera,tuple(root(r)+p),h,az,el,0,0,w=960,H=892)
 v=np.load(stage()/f'lines_{k}_{label}.npy')
 direction=np.array(s.camera.rotation_euler.to_matrix())[:,2]
 objects=[]
 for j,(color,width,bias) in enumerate([((.98,.81,.57),.0027,.74),((.93,.081,.018),.00155,.75)]):
  c=bpy.data.curves.new('相交线段','CURVE');c.dimensions='3D';c.bevel_depth=width;c.bevel_resolution=2;c.use_fill_caps=True
  o=bpy.data.objects.new('相交线',c);s.collection.objects.link(o);objects.append(o)
  for x in v:
   sp=c.splines.new('POLY');sp.points.add(1)
   for point,value in zip(sp.points,x):point.co=(*tuple(value+direction*bias),1.)
  m=bpy.data.materials.new('校核线');m.use_nodes=True;g=m.node_tree;g.nodes.clear()
  a=g.nodes.new('ShaderNodeEmission');a.inputs[0].default_value=(*color,1.)
  slot=g.nodes.new('ShaderNodeOutputMaterial')
  g.links.new(a.outputs[0],slot.inputs['Surface']);c.materials.append(m)
 shoot(stage()/f'lines_{k}_{label}.png',(960,892))
 for o in objects:o.hide_render=True
def main(args):
 if 'extract'in args:
  write_face('run',15);write_face('run',7)
 else:
  setup();set_preview(10);ob[FLOOR].hide_render=True
  draw('run',15,'sleeve');draw('run',7,'hem')
if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1:])
