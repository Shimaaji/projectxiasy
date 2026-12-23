import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
# These are native bone collections. No startup handlers or custom UI add-ons.
sets={
    'root':('00 · 总控与挂点',True,'e9b449'),
    'body':('01 · 脊柱与头',True,'69d9c1'),
    'arms':('02 · 肩臂 FK',True,'91d4ff'),
    'legs':('03 · 腿脚 FK',True,'91d4ff'),
    'ik':('04 · 手脚 IK',False,'f0b329'),
    'fingers':('05 · 手指',False,'6ddabc'),
    'pony':('06 · 马尾主链',True,'c990fc'),
    'curls':('07 · 五束发梢',False,'c78df6'),
    'rings':('08 · 服装总控',True,'f9b766'),
    'cape':('09 · 披肩',False,'91d877'),
    'skirt':('10 · 百褶裙',False,'e499db'),
    'jacket':('11 · 外套下摆',False,'61dcb9'),
    'objects':('12 · 相机与证件',True,'f69961'),
    'band':('13 · 皮背带',False,'e3a25e'),
    'lace':('14 · 颈绳',False,'eedcab'),
    'folds':('15 · 肘膝与袖口',False,'ecba85'),
    'follow':('16 · 衣物随动',False,'9498aa'),
    'eyes':('17 · 视线',False,'99e9de'),
    'mount':('18 · 背带随动',False,'dd966a')
}
def widget(col,pb,lines,width=1.5):
    name='WGT • '+pb.name
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
    for line,loop in lines:
        path=data.splines.new(type='POLY')
        path.points.add(len(line)-1)
        for p,pt in zip(path.points,line):p.co=(*pt,1.)
        path.use_cyclic_u=loop
    ob=bpy.data.objects.new(name,data)
    col.objects.link(ob);ob.hide_render=True;ob.hide_select=True
    pb.custom_shape=ob;pb.use_custom_shape_bone_size=False
    pb.custom_shape_wire_width=width
    return ob

def draw_ctrl(pb,b,col):
    m=pb.bone.matrix_local.inverted()
    origin=Vector(b['head']);dest=Vector(b['tail']);mid=origin.lerp(dest,.5)
    shape=b['shape'];tag=b['tag'];k=b['name'];lines=[]
    def line(pts,loop=True):
        lines.append(([m@Vector(p)for p in pts],loop))
    def circle(p,x,y,n=48):
        line([Vector(p)+Vector(x)*math.cos(t)+Vector(y)*math.sin(t)for t in np.arange(n)*math.tau/n])
    if shape=='root':
        circle(origin,[.365,0,0],[0,.32,0],64)
        for t in np.arange(4)*math.pi/2:
            g=np.array([math.sin(t),-math.cos(t),0.]);l=np.roll(g,1);l[0]=-g[1]
            z=.32+.045*abs(g[0])
            line([g*(z-.03)-l*.051,g*(z+(.091 if t==0. else .052)),g*(z-.03)+l*.051],False)
    elif shape in ('pelvis','spine','chest','upper','head','capeRing','hemRing','skirtRing'):
        dims={'head':(.137,.157,1.454),'pelvis':(.191,.151,.854),'spine':(.147,.114,.993),'chest':(.176,.154,1.098),'upper':(.185,.145,1.19),'capeRing':(.275,.15,1.145),'hemRing':(.219,.165,.807),'skirtRing':(.264,.192,.660)}
        x,y,z=dims[shape];p=Vector((origin.x,origin.y,z))
        circle(p,[x,0,0],[0,y,0],64)
        if shape=='head':
            line([p+Vector((-.032,-y,0)),p+Vector((0,-y-.031,0)),p+Vector((.032,-y,0))],False)
        if 'Ring'in shape or shape=='pelvis':
            for sig in (-1,1):
                q=p+Vector((sig*x,0,0))
                line([q+Vector(v)for v in [(0,0,.019),(.019,0,0),(0,0,-.019),(-.019,0,0)]])
    elif shape in ('cam','pass'):
        y=.075 if shape=='pass'else .090;x=.052 if shape=='pass'else .088
        # Framed rectangles lie in the camera/credential planes.
        if shape=='pass':axes=(0,0,-.009);y=.078
        else:axes=(0,.075,0);y=.065
        pts=[]
        for xx,yy in [(-1,1),(1,1),(1,-1),(-1,-1)]:
            for a,c in ((.84,1),(1,.80))if xx*yy==1 else((1,.80),(.84,1)):
                pts.append(Vector(axes)+Vector((xx*x*a,yy*y*c if shape=='pass'else 0,0 if shape=='pass'else yy*y*c)))
        lines.append((pts,True))
    elif shape in ('foot','ikfoot'):
        s=1.18 if shape=='ikfoot'else 1.
        p=Vector((origin.x,-.038 if shape=='ikfoot'else -.027,.019 if shape=='ikfoot'else .036))
        line([p+Vector((x*.001*s,y*.001*s,0))for x,y in [(-50,115),(-50,2),(-62,-81),(-55,-132),(-24,-154),(24,-154),(55,-132),(62,-81),(50,2),(50,115)]])
        if shape=='ikfoot':line([p+Vector((x,-.08,z))for x,z in [(-.07,0),(-.07,.026),(.07,.026),(.07,0)]],False)
    elif shape=='ikhand':
        for j in (0,1,2):circle(origin,np.eye(3)[j]*.061,np.eye(3)[(j+1)%3]*.061,n=16)
    elif tag in ('arms','legs','pony','body','fingers','curls','objects'):
        y=pb.bone.length
        r={'arms':.028,'legs':.039,'body':.024,'pony':.015,'fingers':.0038,'curls':.007,'objects':.012}[tag]
        if k.startswith('hand'):r=.022
        r=min(y*.28,r);t=min(y*.25,.054)
        for axis in [0,2]:
            a=Vector((0,0,0));a[axis]=r
            p,q,r1=Vector((0,0,0)),Vector((0,t,0)),Vector((0,y,0))
            lines.append(([p,q+a,r1,q-a],True))
    if lines:widget(col,pb,lines,1.7 if shape else 1.35)

def build_rig(meta,rig_collection,widgets):
    data=bpy.data.armatures.new('LXG · 控制与蒙皮')
    rig=bpy.data.objects.new('LXG_Rig',data)
    rig_collection.objects.link(rig)
    rig.show_in_front=True;data.display_type='OCTAHEDRAL'
    data.show_bone_custom_shapes=True;data.show_names=False
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    for b in meta['bones']:
        bone=data.edit_bones.new(b['name']);bone.head=b['head'];bone.tail=b['tail']
        bone.align_roll(Vector(b['up']));bone.use_deform=b['skin'];bone.head_radius=.006;bone.tail_radius=.003
    for b in meta['bones']:
        if not b['parent']:continue
        u=data.edit_bones[b['name']];p=data.edit_bones[b['parent']];u.parent=p
        if (u.head-p.tail).length<1e-6 and b['tag']in ('body','arms','legs','fingers','pony','curls','folds'):
            u.use_connect=True
    bpy.ops.object.mode_set(mode='OBJECT')
    cols={tag:data.collections.new(cfg[0]) for tag,cfg in sets.items()}
    for tag,col in cols.items():col.is_visible=sets[tag][1]
    for b in meta['bones']:
        k=b['name'];tag=b['tag']
        pb=rig.pose.bones[k];bone=pb.bone;pb.rotation_mode='QUATERNION'
        if k.endswith('.Root'):tag='rings'
        if tag=='straps':tag='band'if k.startswith('camera')else'lace'
        for q in list(bone.collections):q.unassign(bone)
        cols[tag].assign(bone)
        col=sets[tag][2]
        if tag in ('arms','legs','fingers'):col='62c7fc' if k.endswith('.L')else 'ff8274'
        rgb=tuple(int(col[j:j+2],16)/255. for j in (0,2,4))
        bone.color.palette='CUSTOM';bone.color.custom.normal=rgb
        bone.color.custom.select=(1.,.93,.50);bone.color.custom.active=(1.,1.,.93)
        bone.show_wire=True;pb.lock_scale=(True,True,True)
        if tag in ('folds','follow','mount'):bone.hide_select=not k.startswith('forearm.roll')
        if tag in ('skirt','cape','jacket','band','lace'):
            bone.bbone_x=.002;bone.bbone_z=.002
        if tag in ('follow','mount'):continue
        draw_ctrl(pb,b,widgets)
    for k,p in meta['constraints'].items():
        pb=rig.pose.bones[k]
        if p.get('type')=='turn':
            for target in p['targets']:
                c=pb.constraints.new('TRANSFORM')
                c.target=rig;c.subtarget=target;c.name='侧马尾 · 转向让位 · '+target
                c.target_space='LOCAL';c.owner_space='LOCAL'
                c.map_from='ROTATION';c.from_rotation_mode='XYZ'
                c.from_min_y_rot=0.;c.from_max_y_rot=p['max']
                c.map_to='ROTATION';c.to_euler_order='XYZ'
                c.map_to_z_from='Y';c.to_min_z_rot=0.;c.to_max_z_rot=p['max']*p['gain']
                c.mix_mode_rot='AFTER'
            continue
        c=pb.constraints.new('COPY_TRANSFORMS')
        c.target=rig;c.subtarget=p['target'];c.influence=p['w']
        c.name='肘膝 · 平分弯曲'if not k.startswith('MCH.')else '挂点 · 随动' if pb.bone.collections[0].name.startswith('18') else '衣物 · 随动'
        c.owner_space='POSE';c.target_space='POSE';c.mix_mode='REPLACE'
    for k,p in meta['ik'].items():
        pb=rig.pose.bones[k]
        pb['IK']=0.
        pb.id_properties_ui('IK').update(min=0.,max=1.,soft_min=0.,soft_max=1.,description='0 用 FK，1 用此目标控制手脚。动作内目标与手脚位置同步。')
        for name,kind in [(p['joint'],'IK'),(p['effector'],'COPY_ROTATION')]:
            node=rig.pose.bones[name]
            c=node.constraints.new(kind);c.target=rig;c.subtarget=k;c.influence=0.
            c.name='末端 · '+k
            if kind=='IK':
                c.chain_count=2;c.use_stretch=False;c.iterations=96
            else:c.owner_space='POSE';c.target_space='POSE'
            dr=c.driver_add('influence').driver;dr.type='AVERAGE'
            var=dr.variables.new();var.name='factor';var.type='SINGLE_PROP'
            var.targets[0].id=rig;var.targets[0].data_path=pb.path_from_id()+'["IK"]'
    data.bones.active=data.bones.get('hips')
    data.show_axes=False
    bpy.context.view_layer.update()
    return rig