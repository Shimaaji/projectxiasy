import bpy,math
from pathlib import Path
W=Path(__file__).resolve().parents[1];D=Path(__import__('os').environ.get('SYQ_CACHE',W/'缓存'));C=W/'检查';O=W.parent;T=O/'贴图'
def sRGB(v):
    return tuple(c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4 for c in [j/255. for j in v])
def feed(tree,sock,v):
    if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,sock)
    else:
        if sock.type=='RGBA' and len(v)==3:v=(*v,1.)
        sock.default_value=v
def socket(t,k,io,ty,default=None,minval=0.,maxval=1.):
    h=t.interface.new_socket(name=k,in_out=io,socket_type='NodeSocket'+ty)
    if default is not None:
        h.default_value=default
        if ty=='Float':h.min_value=minval;h.max_value=maxval
    return h
class Node:
    def __init__(self,tree):
        self.t=tree
    def new(self,typ,label='',pos=None):
        n=self.t.nodes.new(typ)
        if label:n.label=label
        if pos:n.location=pos
        return n
    def math(self,op,a,b=None,c=None,label=''):
        n=self.new('ShaderNodeMath',label)
        n.operation=op
        for i,z in enumerate([a,b,c]):
            if z is not None:feed(self.t,n.inputs[i],z)
        return n.outputs[0]
    def vec(self,op,a,b=None,label=''):
        n=self.new('ShaderNodeVectorMath',label);n.operation=op
        feed(self.t,n.inputs[0],a)
        if b is not None:feed(self.t,n.inputs[3 if op=='SCALE' else 1],b)
        return n.outputs[1 if op in ['DOT_PRODUCT','LENGTH','DISTANCE'] else 0]
    def clamp(self,a,lo=0.,hi=1.):
        n=self.new('ShaderNodeClamp')
        for i,v in enumerate([a,lo,hi]):feed(self.t,n.inputs[i],v)
        return n.outputs[0]
    def ramp(self,a,lo,hi,bottom=0.,top=1.,label=''):
        n=self.new('ShaderNodeMapRange',label)
        n.interpolation_type='SMOOTHSTEP';n.clamp=True
        for i,v in enumerate([a,lo,hi,bottom,top]):feed(self.t,n.inputs[i],v)
        return n.outputs[0]
    def blend(self,a,b,k,label=''):
        n=self.new('ShaderNodeMix',label);n.data_type='RGBA';n.clamp_factor=True
        for i,v in [(0,k),(6,a),(7,b)]:feed(self.t,n.inputs[i],v)
        return n.outputs[2]
    def xyz(self,a):
        n=self.new('ShaderNodeSeparateXYZ');feed(self.t,n.inputs[0],a)
        return n.outputs[0],n.outputs[1],n.outputs[2]
    def attr(self,k,idx=2):
        n=self.new('ShaderNodeAttribute',k);n.attribute_name=k
        return n.outputs[idx]
    def uv(self,k):
        n=self.new('ShaderNodeUVMap',k);n.uv_map=k
        return n.outputs[0]
    def image(self,tex,label,v):
        n=self.new('ShaderNodeTexImage',label);n.image=tex;n.extension='EXTEND'
        feed(self.t,n.inputs[0],v)
        return n
    def layout(self,root):
        # Level order keeps long material graphs readable when entering a group.
        layer={}
        def put(n,k):
            if layer.get(n,-1)>=k:return
            layer[n]=k
            for i in n.inputs:
                if i.is_linked:put(i.links[0].from_node,k+1)
        put(root,0)
        levels={}
        for n,l in layer.items():levels.setdefault(l,[]).append(n)
        for lev,ns in levels.items():
            y=(len(ns)-1)*179
            for n in ns:
                n.location=(-246*lev,y);n.width=186 if n.bl_idname!='ShaderNodeTexImage' else 231
                y-=373 if n.bl_idname not in ['ShaderNodeAttribute','ShaderNodeVectorMath','ShaderNodeMath'] else 281
                if n.label:
                    n.use_custom_color=True;n.color=(.13,.31,.29)
        for n in list(self.t.nodes):
            if n not in layer:self.t.nodes.remove(n)
TYPES={'Skin':'面部 · 方向阴影','Eye':'五官 · 固有色','Hair':'头发 · 丝光','Fabric':'表面 · 柔阶','Metal':'扣饰 · 金属','SkinBody':'颈与四肢 · 肤色','Leather':'皮鞋 · 反光','Clip':'兔夹 · 象牙白'}
SHADOW={'Skin':(.88,.715,.687),'SkinBody':(.86,.718,.683),'Hair':(.787,.663,.644),'Fabric':(.742,.71,.702),'Metal':(.72,.742,.676),'Clip':(.89,.798,.782),'Leather':(.66,.673,.774)}
def finish(t,g,n,out):
    root=t.nodes.new('NodeGroupOutput')
    feed(t,root.inputs[0],out);n.layout(root)
    return t
def shading(fam,sun,tex):
    t=bpy.data.node_groups.new('月秋 · '+TYPES[fam],'ShaderNodeTree')
    socket(t,'固有色','INPUT','Color',(1.,1.,1.,1.))
    socket(t,'明度','INPUT','Float',1.,0.,1.75)
    if fam!='Eye':
        socket(t,'暗面','INPUT','Float',1.,0.,1.65)
        socket(t,'边缘','INPUT','Float',.76,0.,1.5)
    if fam in ['Metal','Leather','Hair','Clip']:socket(t,'光泽','INPUT','Float',.82,0.,2.)
    socket(t,'着色','OUTPUT','Color')
    n=Node(t);g=n.new('NodeGroupInput')
    col=n.vec('SCALE',g.outputs[0],g.outputs[1])
    if fam=='Eye':return finish(t,g,n,col)
    geo=n.new('ShaderNodeNewGeometry','平滑法线与视线')
    coord=n.new('ShaderNodeTexCoord','主光位置');coord.object=sun
    # Offset between world and local coordinates of the light widget is the sun vector.
    light=n.vec('SUBTRACT',geo.outputs['Position'],coord.outputs['Object'])
    L=n.vec('NORMALIZE',n.vec('SUBTRACT',light,(0,0,.96)),label='主光方向')
    N=geo.outputs['Normal'];V=geo.outputs['Incoming']
    nl=n.vec('DOT_PRODUCT',N,L)
    nv=n.vec('DOT_PRODUCT',N,V)
    v=n.math('ABSOLUTE',nv)
    edge=n.ramp(v,.035,.30,1.,0.,'轮廓柔边')
    cut=n.ramp(nl,.018,.187,.87,.0,'明暗分界')
    shadow=n.math('ADD',cut,n.ramp(nl,-.72,.87,.15,0.,'柔光'))
    if fam=='Skin':
        side=n.vec('NORMALIZE',n.vec('MULTIPLY',L,(1.,1.,0.)))
        theta=n.math('DIVIDE',n.math('ARCCOSINE',n.clamp(n.vec('DOT_PRODUCT',side,(0.,-1.,0.)),-1.,1.)),math.pi,label='水平光角')
        flip=n.math('LESS_THAN',n.xyz(side)[0],0.)
        uv=n.uv('Face_SDF')
        other=n.vec('ADD',n.vec('MULTIPLY',uv,(-1.,1.,1.)),(1.,0.,0.))
        a=n.image(tex('09_面部方向阴影_SDF.png',True),'面部转折阈值',n.blend(uv,other,flip)).outputs[0]
        tone=n.ramp(n.math('SUBTRACT',theta,a),-.035,.035,0.,.90,'鼻影与脸颊')
        high=n.ramp(n.xyz(L)[2],-.14,-.85,0.,.24)
        tone=n.math('ADD',tone,high)
        region=n.attr('正脸')
        shadow=n.math('ADD',n.math('MULTIPLY',shadow,n.math('SUBTRACT',1.,region)),n.math('MULTIPLY',region,tone))
    dark=n.vec('MULTIPLY',col,SHADOW[fam],'阴影色调')
    result=n.blend(col,dark,n.math('MULTIPLY',shadow,g.outputs[2]),'漫反射')
    if fam in ['Metal','Leather','Hair','Clip']:
        H=n.vec('NORMALIZE',n.vec('ADD',V,L))
        nh=n.vec('DOT_PRODUCT',H,N)
        if fam=='Hair':
            T=n.vec('NORMALIZE',n.attr('Flow',1))
            d=n.math('ABSOLUTE',n.vec('DOT_PRODUCT',H,T))
            oc=n.ramp(nh,.29,.95,0.,.114)
            spec=n.math('MULTIPLY',n.ramp(d,.038,.228,1.,0.,'顺发丝高光'),oc)
            spec=n.math('ADD',spec,n.ramp(nh,.84,.996,0.,.053))
            spec=n.math('MULTIPLY',spec,n.ramp(n.attr('RootTip'),.01,.19,.33,1.))
            tint=(1.,.933,.796)
        elif fam=='Leather':
            spec=n.math('ADD',n.ramp(nh,.88,.985,0.,.049),n.ramp(nh,.972,.998,0.,.102))
            tint=(1.,.795,.58)
        else:
            spec=n.math('ADD',n.ramp(nh,.636,.99,0.,.134),n.ramp(nh,.89,.99,0.,.32))
            tint=(1.,.958,.784) if fam=='Metal' else (1.,.984,.956)
        result=n.blend(result,tint,n.math('MULTIPLY',spec,g.outputs[4]),'反射')
    # Thin coloured edges. Same shader works in Eevee and Cycles.
    tone=(.65,.453,.41) if fam in ['Skin','SkinBody'] else (.625,.455,.424) if fam=='Hair' else (.57,.60,.6)
    fall=n.vec('MULTIPLY',col,tone)
    amt=n.math('MULTIPLY',n.math('MULTIPLY',edge,g.outputs[3]),.71)
    result=n.blend(result,fall,amt,'收边')
    return finish(t,g,n,result)
def make_material(info,groups,tex,widget):
    fam=info['family']
    if fam not in groups:groups[fam]=shading(fam,widget,tex)
    mat=bpy.data.materials.new(info['image'].split('_')[0]+' · '+TYPES[fam]+' / '+info['image'].split('_')[1])
    mat.use_nodes=True
    t=mat.node_tree;t.nodes.clear();n=Node(t)
    uv=n.uv('UVMap');uv.node.location=(-790,100)
    base=n.image(tex(info['image']),'01  ·  颜色贴图',uv);base.location=(-561,100);base.width=262
    g=n.new('ShaderNodeGroup','02  ·  '+TYPES[fam],(-210,100));g.node_tree=groups[fam];g.width=218
    g.use_custom_color=True;g.color=(.115,.292,.265)
    feed(t,g.inputs[0],base.outputs[0])
    em=n.new('ShaderNodeEmission','03  ·  画面',(98,100));feed(t,em.inputs[0],g.outputs[0])
    out=n.new('ShaderNodeOutputMaterial','输出',(346,100));feed(t,out.inputs[0],em.outputs[0])
    for a in t.nodes:a.select=False
    base.select=True;t.nodes.active=base
    mat.diffuse_color=(*sRGB(dict(Skin=(251,205,173),Eye=(131,104,63),Hair=(222,185,163),Fabric=(212,189,156),Metal=(235,206,146),SkinBody=(247,207,179),Leather=(133,96,66),Clip=(250,234,224))[fam]),1.)
    return mat
