import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mesh_g import *
from wear_g import attach_color
def wire_mat():
 m=bpy.data.materials.new('09a · 盘金绣线');m.use_nodes=True
 m.diffuse_color=(.658,.337,.08,1.)
 g,t,i,o=group('盘金绣 | 麦穗与盾线',[('金线底色','Color')])
 P,A,B,M,F,dot,ab,unit=ops(t)
 master,L,V,N=inputs(t)
 n=unit(t.mix(N,t.attr('柔化法线','Vector'),.628))
 c=i[0];d=dot(n,L)
 c=t.cmul(c,t.mix((.339,.317,.356),(.875,.868,.939),F(d,-.56,.855)))
 c=t.cmul(c,(.778,.762,.758),F(dot(V,n),.43,.064))
 high=dot(unit(t.vec('ADD',V,L)),n)
 c=t.cadd(c,(.125,.106,.065),F(high,.914,.981),'线圈反光')
 c=t.cadd(c,(.179,.159,.09),F(high,.987,.997),'丝头受光')
 glow(t,o,c,master,.87)
 t=Graph(m.node_tree);o=t.add('OutputMaterial')
 base=t.uv('Q','UVMap','绣线色带')
 spec=t.group(g,'金丝反光')
 t.set(spec.inputs[0],base.outputs[0]);t.set(o.inputs[0],spec.outputs[0])
 layout(t,o,2);base.select=True;t.nc.active=base
 return m
def build():
 atlas('H',replace=True)
 info=atlas('Q')
 met=wire_mat()
 shell=bpy.data.materials[LABELS['porcelain']].copy()
 shell.name='12a · 贝母袖扣'
 for n in shell.node_tree.nodes:
  if n.type=='TEX_IMAGE':
   n.image=info;n.label='袖口小扣';n.name=n.label
 root=bpy.data.collections['05 扣饰、徽章与戒指']
 sub=newcol(root,'05.01 盾徽与麦穗','COLOR_03')
 old=bpy.data.objects['10 麦穗盾徽']
 root.objects.unlink(old);sub.objects.link(old)
 with np.load(TMP/'details.npz') as d:
  for i,name in enumerate(d['keys'].tolist()):
   pearl=name.startswith('07 ')
   pre=str(i)+'_'
   data=lambda n:{k[len(pre+n):]:d[k] for k in d if k.startswith(pre+n)}
   sel=data('g_')
   o=addmesh(name,'pearl' if pearl else 'embroidery',root if pearl else sub,shell if pearl else met,Path(info.filepath[2:]).name,
    d[pre+'v'],d[pre+'q'],d[pre+'uv'],data('a_'),groups=sel)
   if not pearl:o['绣线说明']='跟随盾徽底布曲面。包边与麦穗各为一件，穗粒可按点组选取。'
if __name__=='__main__':build();test_ready()