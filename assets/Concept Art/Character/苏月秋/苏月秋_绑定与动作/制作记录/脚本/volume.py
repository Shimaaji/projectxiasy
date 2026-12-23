"""Native armature transforms supply clamped scalar inputs to local mesh correctives."""
import bpy,math
from mathutils import Vector
TRAVEL=.040
def reader(pb,rig,spec):
    for source,axis,w in spec['inputs']:
        c=pb.constraints.new('TRANSFORM')
        c.name='压褶 · '+source+' · '+axis
        c.target=rig;c.subtarget='MCH.read.'+source
        c.target_space='LOCAL';c.owner_space='LOCAL'
        c.map_from='ROTATION';c.from_rotation_mode='XYZ'
        c.map_to='LOCATION';c.mix_mode='ADD'
        for a in 'xyz':setattr(c,'map_to_'+a+'_from',axis)
        if len(spec['inputs'])>1:
            # A signed sum. Convert degrees into 4 cm of travel at the requested angle.
            amin,amax=-80.,80.
            vmin,vmax=[TRAVEL*x*w/spec['peak']for x in (amin,amax)]
        else:
            amin=spec['start']/w;amax=spec['peak']/w
            vmin,vmax=0.,TRAVEL
            if amin>amax:amin,amax=amax,amin;vmin,vmax=vmax,vmin
        setattr(c,'from_min_'+axis.lower()+'_rot',math.radians(amin))
        setattr(c,'from_max_'+axis.lower()+'_rot',math.radians(amax))
        c.to_min_x=vmin;c.to_max_x=vmax
    c=pb.constraints.new('LIMIT_LOCATION');c.name='限制在修正范围内'
    c.owner_space='LOCAL';c.use_min_x=True;c.use_max_x=True
    c.min_x=0.;c.max_x=TRAVEL
def drive(block,rig,ctl):
    f=block.driver_add('value');d=f.driver;d.type='AVERAGE'
    var=d.variables.new();var.name='strength';var.type='TRANSFORMS'
    t=var.targets[0];t.id=rig;t.bone_target=ctl
    t.transform_space='LOCAL_SPACE';t.transform_type='LOC_X'
    for mod in list(f.modifiers):f.modifiers.remove(mod)
    m=f.modifiers.new('GENERATOR')
    m.mode='POLYNOMIAL';m.poly_order=1;m.coefficients=(0.,1./TRAVEL)

