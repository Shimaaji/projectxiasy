import bpy
for typ,names in [('GeometryNodeTree',['GeometryNodeSampleIndex','GeometryNodeInputNamedAttribute','GeometryNodeObjectInfo','GeometryNodeSetPosition','FunctionNodeIntegerMath']),('ShaderNodeTree',['ShaderNodeMapRange','ShaderNodeMix','ShaderNodeNewGeometry','ShaderNodeAttribute','ShaderNodeVectorMath','ShaderNodeTexCoord','ShaderNodeEmission'])]:
    t=bpy.data.node_groups.new(typ,typ)
    for k in names:
        z=t.nodes.new(k)
        if k=='ShaderNodeMix':z.data_type='RGBA'
        elif k in ['GeometryNodeInputNamedAttribute','GeometryNodeSampleIndex']:z.data_type='FLOAT_VECTOR'
        print(k,'in',[(i,s.name) for i,s in enumerate(z.inputs) if s.enabled],'out',[(i,s.name) for i,s in enumerate(z.outputs) if s.enabled])
