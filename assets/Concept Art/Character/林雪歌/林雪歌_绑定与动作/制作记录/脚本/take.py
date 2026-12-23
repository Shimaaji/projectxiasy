import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Editable action library. Blender 5 slotted actions, no Python drivers."""
CLIPS={
    'show':'00 · 六段动作连播',
    'walk_rm':'01 · 走路 · Walk RM',
    'run_rm':'02 · 跑步 · Run RM',
    'sit':'03 · 坐下 · Sit',
    'walk':'04 · 原地走 · Walk IP',
    'run':'05 · 原地跑 · Run IP',
    'idle':'06 · 呼吸站立 · Stand',
    'greet':'07 · 回身招手 · Turn',
    'review':'08 · 查看回放 · Review',
}
SECTIONS=[('idle',1,'站立'),('walk',3,'走路'),('run',4,'跑步'),('sit',1,'坐下'),('greet',1,'回身招手'),('review',1,'查看回放')]
def invert(M):
    R=M[...,:3,:3].swapaxes(-1,-2)
    N=M.copy()
    N[...,:3,:3]=R;N[...,:3,3]=-(R@M[...,:3,3,None])[...,0]
    return N
def quaternion(r):
    # Largest-component method avoids loss of precision near half-turns.
    a,b,c=r[...,0,0],r[...,1,1],r[...,2,2]
    x,y,z=r[...,2,1]-r[...,1,2],r[...,0,2]-r[...,2,0],r[...,1,0]-r[...,0,1]
    i,j,k=r[...,0,1]+r[...,1,0],r[...,1,2]+r[...,2,1],r[...,0,2]+r[...,2,0]
    u=np.stack((1+a+b+c,1+a-b-c,1-a+b-c,1-a-b+c),axis=-1)
    p=np.argmax(u,axis=-1)
    q=np.empty(p.shape+(4,))
    for n,raw in enumerate(((u[...,0],x,y,z),(x,u[...,1],i,k),(y,i,u[...,2],j),(z,k,j,u[...,3]))):
        w=p==n
        q[w]=np.stack([v[w]for v in raw],-1)
    q/=np.maximum(1e-15,slen(q)[...,None])
    q[q[...,0]<0]*=-1.
    flip=(q[1:]*q[:-1]).sum(-1)<0
    q[1:]*=np.cumprod(1.-2.*flip,axis=0)[...,None]
    return q

def localize(rig,meta,key):
    src=np.load(D/('pose_'+key+'.npz'))
    ts=src['ts'].copy();seq=src['seq'];speed=src['speed']
    nb=len(meta['bones']);nt=len(ts)
    M=np.empty((nt,nb,4,4))
    M[:,:meta['channels']]=seq
    M[:,:meta['channels'],:3,3]-=np.einsum('tnij,nj->tni',seq[:,:,:3,:3],np.asarray(meta['offset']))
    index={b['name']:i for i,b in enumerate(meta['bones'])}
    rest=np.array([np.array(rig.data.bones[k].matrix_local) for k in index])
    parent=[index.get(b['parent'],0)for b in meta['bones']]
    # POSE-space Copy Transforms blends around a shared rest pivot. Infer the parent of each sector.
    for name,c in meta['constraints'].items():
        if not name.startswith('MCH.'):continue
        j=index[name]
        if c.get('type')=='turn':
            yaw=np.zeros(nt)
            for target in c['targets']:
                n=index[target]
                local=np.linalg.inv(rest[n])@invert(M[:,parent[n]])@M[:,n]@rest[n]
                yaw+=np.arcsin((-local[:,2,0]).clip(-1,1)).clip(0.,c['max'])*c['gain']
            Y=np.repeat(np.eye(4)[None],nt,axis=0)
            Y[:,0,0]=np.cos(yaw);Y[:,1,1]=np.cos(yaw);Y[:,0,1]=-np.sin(yaw);Y[:,1,0]=np.sin(yaw)
            M[:,j]=M[:,parent[j]]@rest[j]@Y@np.linalg.inv(rest[j])
            continue
        t=index[c['target']];w=c['w']
        l,r=M[:,parent[j]],M[:,t]
        u=rest[j,:3,3]
        p0=(l[:,:3,:3]@u)+l[:,:3,3];p1=(r[:,:3,:3]@u)+r[:,:3,3]
        R=np.array([np.array(Matrix(lo[:3,:3]).to_quaternion().slerp(Matrix(hi[:3,:3]).to_quaternion(),w).to_matrix())for lo,hi in zip(l,r)])
        M[:,j]=np.eye(4);M[:,j,:3,:3]=R;M[:,j,:3,3]=mix(p0,p1,w)-R@u
    for name,c in meta['ik'].items():M[:,index[name]]=M[:,index[c['effector']]]
    local=np.linalg.inv(rest)@(invert(M[:,parent])@M@rest)
    q=quaternion(local[...,:3,:3])
    ch=np.concatenate((local[...,:3,3],q),axis=-1)
    ch[np.abs(ch)<1.2e-7]=0.
    return dict(ts=ts+1.,channels=ch,speed=speed)
def select(rig,act):
    animation=rig.animation_data_create();animation.action=act;animation.action_slot=act.slots[0]

def create(rig,meta,key,ts,channels,cuts=(),seat_range=()):
    name=CLIPS[key];act=bpy.data.actions.new(name);act.use_fake_user=True
    slot=act.slots.new(id_type='OBJECT',name=rig.name)
    layer=act.layers.new('角色');strip=layer.strips.new(type='KEYFRAME')
    bag=strip.channelbag(slot,ensure=True)
    act.use_frame_range=True;act.frame_start=ts[0];act.frame_end=ts[-1]
    if key in ['idle','walk','run']:act.use_cyclic=True
    from bpy.types import Keyframe
    enums=Keyframe.bl_rna.properties['interpolation'].enum_items
    lin=enums['LINEAR'].value;con=enums['CONSTANT'].value
    tt=ts.astype(np.float32)
    mode=np.full(len(ts),lin,np.int32)
    if len(cuts):mode[np.isin(tt,cuts)]=con
    # Always explicitly key root translation so switching from RM to IP resets the origin.
    count=0
    for j,b in enumerate(meta['bones']):
        k=b['name'];pb=rig.pose.bones[k]
        if k in meta['constraints'] or k.endswith('.Root'):continue
        for prop,part,dim in [('location',slice(0,3),3),('rotation_quaternion',slice(3,7),4)]:
            vals=channels[:,j,part]
            if prop=='location'and (pb.bone.use_connect or (np.max(abs(vals))<.0000005 and k!='root'and b['tag']not in ['skirt','cape','jacket','straps','objects'])):continue
            if prop=='rotation_quaternion'and k=='root':continue
            path=pb.path_from_id(prop)
            for i in range(dim):
                v=vals[:,i].astype('f')
                f=bag.fcurves.new(path,index=i,group_name=k)
                m=len(v)
                if np.ptp(v)<.00000012:
                    m=2
                    coords=np.array([[tt[0],v[0]],[tt[-1],v[0]]],'f')
                    flags=np.array([lin]*2,'i')
                else:
                    coords=np.column_stack((tt,v))
                    flags=mode
                keys=f.keyframe_points;keys.add(m)
                keys.foreach_set('co',coords.ravel());keys.foreach_set('interpolation',flags)
                f.update();count+=m
    if 'Seat_Hide'in rig:
        f=bag.fcurves.new('["Seat_Hide"]',index=0,group_name='场景道具')
        marks={float(ts[0]):0 if key=='sit'else 1,float(ts[-1]):0 if key=='sit'else 1}
        if key=='show':
            start,end=seat_range
            marks.update({float(start):0,float(end)+1.:1})
        for t,value in sorted(marks.items()):f.keyframe_points.insert(t,value).interpolation='CONSTANT'
        f.update()
    print(name,round(ts[-1]),len(bag.fcurves),count,flush=True)
    return act
def library(rig,meta):
    clips={k:localize(rig,meta,k)for k,_,_ in SECTIONS}
    idx=1;tracks=[];ticks=[];cuts=[];markers={};sections=[]
    for k,reps,label in SECTIONS:
        markers[idx]=label
        clip=clips[k]
        stop=len(clip['ts'])-1 if k in ['idle','walk','run']else len(clip['ts'])
        for j in range(reps):
            tick=clip['ts'][:stop]+idx-1
            use=tick<=np.floor(tick[-1])if j==reps-1 else np.ones(len(tick),bool)
            channels=clip['channels'][:stop][use];tick=tick[use]
            if j>0:
                # Include the join half-frame of the previous cycle when present.
                assert tick[0]>ticks[-1][-1]
            tracks.append(channels);ticks.append(tick)
            sections.append((k,idx,int(tick[-1])))
            idx=int(tick[-1])+1
        cuts.append(int(tick[-1]))
    timeline={'segments':sections,'cuts':cuts,'markers':markers}
    clips['show']=dict(ts=np.concatenate(ticks),channels=np.vstack(tracks))
    for k in ('walk','run'):
        v=clips[k];ts=v['ts']
        q=v['channels'].copy();q[:,0,1]=v['speed']*(ts-1.)
        clips[k+'_rm']=dict(ts=ts,channels=q)
    actions={}
    for k,name in CLIPS.items():
        data=clips[k]
        actions[k]=create(rig,meta,k,data['ts'],data['channels'],cuts[:-1]if k=='show'else[],next((x,y)for label,x,y in sections if label=='sit'))
    if (D/'timeline.json').exists():
        assert json.loads(json.dumps(timeline,ensure_ascii=False))==js(D/'timeline.json')
    else:savejson(D/'timeline.json',timeline)
    select(rig,actions['show'])
    for scene in bpy.data.scenes:
        scene.frame_start=1;scene.frame_end=cuts[-1]
        for m in list(scene.timeline_markers):scene.timeline_markers.remove(m)
        for f,name in markers.items():scene.timeline_markers.new(name,frame=int(f))
        scene.frame_set(1)
    return actions
