from toon import *
def make_hair_group():
    t=bpy.data.node_groups.new('月秋 · 四条引导线调整发束','GeometryNodeTree')
    t.is_modifier=True
    socket(t,'网格','INPUT','Geometry')
    guide=socket(t,'引导线','INPUT','Object')
    amount=socket(t,'影响','INPUT','Float',1.,0.,1.)
    socket(t,'网格','OUTPUT','Geometry')
    n=Node(t)
    inp=n.new('NodeGroupInput','四条引导线',(-1220,300))
    obj=n.new('GeometryNodeObjectInfo','读取控制点',(-984,348))
    obj.transform_space='ORIGINAL'
    feed(t,obj.inputs[0],inp.outputs[1])
    pos=n.new('GeometryNodeInputPosition','曲线点位置',(-968,29))
    disps=[]
    def named(k,typ,x,y):
        a=n.new('GeometryNodeInputNamedAttribute',k,(x,y));a.data_type=typ;a.inputs[0].default_value=k;a.width=172
        return a.outputs[0]
    for i,title in enumerate(['内沿','外沿','前脊','后脊']):
        y=405.-i*1035.
        idx=named('rail.%s'%i,'INT',-751,y-248)
        rest=named('rest.%s'%i,'FLOAT_VECTOR',-515,y-237)
        weight=named('weight.%s'%i,'FLOAT',-272,y-216)
        sample=n.new('GeometryNodeSampleIndex',title+' · 控制点',(-508,y+50));sample.data_type='FLOAT_VECTOR';sample.domain='POINT'
        for a,b in zip(sample.inputs,[obj.outputs['Geometry'],pos.outputs[0],idx]):feed(t,a,b)
        blend=named('rail.mix','FLOAT',-1193,y-190)
        plus=n.math('ADD',idx,1.);plus.node.location=(-510,y-437)
        other=n.new('GeometryNodeSampleIndex',title+' · 下一点',(-508,y-660));other.data_type='FLOAT_VECTOR';other.domain='POINT'
        for a,b in zip(other.inputs,[obj.outputs['Geometry'],pos.outputs[0],plus]):feed(t,a,b)
        diff=n.vec('SUBTRACT',other.outputs[0],sample.outputs[0],'相邻两点');diff.node.location=(-270,y-457)
        part=n.vec('SCALE',diff,blend);part.node.location=(-48,y-478)
        both=n.vec('ADD',part,sample.outputs[0]);both.node.location=(160,y-267)
        delta=n.vec('SUBTRACT',both,rest,title+' · 位移')
        delta.node.location=(398,y+53)
        d=n.vec('SCALE',delta,weight,title+' · 过渡');d.node.location=(618,y+50)
        disps.append(d)
    first=n.vec('ADD',disps[0],disps[1]);first.node.location=(842,-243)
    last=n.vec('ADD',disps[2],disps[3]);last.node.location=(842,-2313)
    offset=n.vec('ADD',first,last);offset.node.location=(1059,-1163)
    tuned=n.vec('SCALE',offset,inp.outputs[2]);tuned.node.location=(1285,-884)
    setpos=n.new('GeometryNodeSetPosition','沿原网格调整',(1529,383))
    feed(t,setpos.inputs['Geometry'],inp.outputs[0]);feed(t,setpos.inputs['Offset'],tuned)
    out=n.new('NodeGroupOutput','四边面',(1756,384));feed(t,out.inputs[0],setpos.outputs[0])
    return t,guide.identifier,amount.identifier
def bind(o,info,vals,parent,group):
    title='引导 | '+info['name'].split(' | ')[-1]
    cu=bpy.data.curves.new(title,'CURVE')
    cu.dimensions='3D'
    for rail in vals:
        s=cu.splines.new('POLY');s.points.add(len(rail)-1)
        for p,v in zip(s.points,rail):p.co=(*v,1.)
    c=bpy.data.objects.new(title,cu)
    parent.objects.link(c)
    c.hide_render=True
    c.show_in_front=True;c.display_type='WIRE';c.color=(.04,.73,.82,1.)
    c['关联发束']=info['name']
    c['编辑方法']='编辑模式移动点，可配合衰减编辑。四组点按内、外、前、后排列。保持点数和顺序。'
    mod=o.modifiers.new('发束引导 · 保持四边面','NODES')
    mod.node_group=group[0]
    if hasattr(mod,'properties') and hasattr(mod.properties,'inputs'):
        getattr(mod.properties.inputs,group[1]).value=c
        getattr(mod.properties.inputs,group[2]).value=1.
    else:
        mod[group[1]]=c;mod[group[2]]=1.
    mod.show_in_editmode=False
    o['引导线']=c.name
    return c
