"""Inner layer follows the original thigh surface, in rest space. No UV or texture edits."""
import numpy as np
def inner(o,h):
    attr=o.data.attributes.new('SYQ.Knit','FLOAT','POINT')
    attr.data.foreach_set('value',h)
    mat=o.data.materials[0]=o.data.materials[0].copy()
    mat.name='05 · 校服内搭与腿 / 手腿与鞋袜'
    t=mat.node_tree
    img=next(a for a in t.nodes if a.type=='TEX_IMAGE')
    g=next(a for a in t.nodes if a.type=='GROUP')
    for a in list(t.nodes):
        if a.type in ['OUTPUT_MATERIAL','EMISSION','GROUP']:a.location.x+=645.
        else:a.location.x-=186
    def add(typ,x,y,label):
        a=t.nodes.new(typ);a.location=(x,y);a.label=label;a.width=186
        return a
    enabled=add('ShaderNodeValue',-945,-625,'内搭开关   1 显示 / 0 关闭')
    enabled.name='内搭开关';enabled.use_custom_color=True;enabled.color=(.217,.314,.166)
    enabled.outputs[0].default_value=1.
    atr=add('ShaderNodeAttribute',-946,-279,'随网格移动的裁片');atr.attribute_name=attr.name
    def math(op,x,y,left,right,label):
        a=add('ShaderNodeMath',x,y,label);a.operation=op
        t.links.new(left,a.inputs[0])
        if isinstance(right,(int,float)):a.inputs[1].default_value=right
        else:t.links.new(right,a.inputs[1])
        return a.outputs[0]
    f=math('GREATER_THAN',-690,-268,atr.outputs['Fac'],667.,'内搭下缘')
    r=math('GREATER_THAN',-690,-556,atr.outputs['Fac'],674.,'收边')
    m=math('MULTIPLY',-440,-260,f,enabled.outputs[0],'启用内搭')
    def sw(x,y,fac,a,b,label):
        mix=add('ShaderNodeMixRGB',x,y,label)
        t.links.new(fac,mix.inputs[0])
        for j,c in enumerate([a,b]):
            if type(c)==tuple:mix.inputs[j+1].default_value=(*(((np.array(c)/255.+.055)/1.055)**2.4),1.)
            else:t.links.new(c,mix.inputs[j+1])
        return mix.outputs[0]
    knit=sw(-403,-566,r,(42,45,38),(58,63,53),'深苔绿棉布')
    out=sw(82,65,m,img.outputs[0],knit,'校服内搭')
    t.links.new(out,g.inputs[0]);t.nodes.active=img
    for n in t.nodes:n.select=n==img
