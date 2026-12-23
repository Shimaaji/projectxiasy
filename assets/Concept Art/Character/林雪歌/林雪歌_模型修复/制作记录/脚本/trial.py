from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).parent))
from shoot import *
from toon import *
def border_mat(name,c):
    m=bpy.data.materials.new('勾线 · '+name)
    m.use_nodes=True;m.use_backface_culling=True
    m.diffuse_color=(*sRGB(c),1.)
    m.node_tree.nodes.clear()
    a=m.node_tree.nodes.new('ShaderNodeEmission');a.inputs[0].default_value=m.diffuse_color
    out=m.node_tree.nodes.new('ShaderNodeOutputMaterial');out.location=(214,0)
    m.node_tree.links.new(a.outputs[0],out.inputs[0])
    return m
def sides(sc,amount=1.,soft=False):
    table={
    'Face':(.71,(167,98,79)),'Hair':(.56,(72,131,145)),'Crown':(.62,(72,131,145)),
    'Snow':(.48,(176,126,107)),'Cape':(.81,(138,141,79)),'Jacket':(.77,(52,112,113)),
    'Collar':(.52,(157,133,101)),'Skirt':(.74,(44,51,42)),'Legs':(.74,(183,128,97)),
    'Hand':(.54,(185,123,101)),'Leather':(.67,(82,55,46)),'Sole':(.6,(59,45,39)),
    'Tie':(.43,(36,103,113)),'Ribbon':(.57,(141,149,81)),'Buckle':(.6,(161,134,91)), 'Keeper':(.43,(74,51,31)), 'Tongue':(.54,(81,59,38)), 'Pocket':(.28,(51,116,111)),'Brass':(.43,(137,95,49))}
    ink={}
    for ob in sc.objects:
        if ob.type!='MESH':continue
        key=ob['类型']
        if key not in table: continue
        val,c=table[key]
        if soft:
            c=tuple(int(a+.39*(b-a)) for a,b in zip(c,{'Face':(244,187,153),'Legs':(244,187,153),'Hand':(244,187,153),'Hair':(170,212,210),'Crown':(170,212,210),'Skirt':(73,87,72)}.get(key,(183,190,165))))
        if c not in ink:ink[c]=border_mat(key,c)
        ob.data.materials.append(ink[c])
        mod=ob.modifiers.new('边线 · 可关闭','SOLIDIFY')
        mod.material_offset=1;mod.offset=-1.;mod.thickness=-val*.001*amount
        mod.use_flip_normals=True;mod.use_rim=False;mod.use_even_offset=False
        mod.show_in_editmode=False
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    sides(sc,float(args[0]),len(args)>1)
    for s in ['face','front','portrait','rear','profile','hand','shoe']:
        render(('soft_' if len(args)>1 else 'ink_')+s,views[s],16,84)
