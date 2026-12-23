"""Keyed local fabric relaxation in the action library. The neutral rig defaults to zero."""
from base import *
def basis(key,t):
    k=key.removesuffix('_rm')
    if k=='run':
        u=t%22.
        r1=float(H(u,3.,5.85)*H(u,9.4,6.7))
        r2=float(H(u,14.,16.85)*H(u,20.4,17.7))
        b=float(H(u,4.5,7.5)*H(u,18.5,15.5))
        return {0:(1.-b)*(1.-r1-r2),6:r1,10:b*(1.-r1-r2),17:r2}
    if k=='sit':
        a,b,c,d=(float(H(t,u,v))for u,v in [(15.,31.),(30.,41.),(41.,49.),(49.,64.)])
        return {30:a*(1.-b),41:b-c,49:c-d,67:d}
    if k=='adjust':
        a,b,c=(float(H(t,u,v))for u,v in [(11.,30.),(34.,51.),(61.,82.)])
        return {33:a*(1.-b),53:b-c}
    if k=='greet':return {62:float(H(t,12.,31.)*H(t,85.,69.))}
    if k=='bow':return {37:float(H(t,20.,35.)*H(t,78.,61.))}
    if k=='walk':return {12:float(H(t,7.,10.)*H(t,19.,15.)),28:float(H(t,23.,26.)*H(t,35.,31.) if t>8. else H(t+32.,35.,31.))}
    return {}
def label(k,t):return k+'_'+str(t)
def points():
    for k in ['sit','run','greet','adjust','bow','walk']:
        for t in basis(k,0):
            ids=[75,69,51,76] if k in ['sit','bow']or (k=='run' and t in [6,17])else[75,69]if k=='run'else[69]if k=='walk'else[75]
            yield k,t,ids

def titles():
    names={'sit':'坐下','walk':'走路','run':'跑步','bow':'鞠躬','greet':'招手','adjust':'提带'}
    return {label(k,t):'布料 · '+names[k]+' '+str(t+1).zfill(2) for k,t,_ in points()}
def pack(meta,data,source):
    collect={}
    with np.load(source) as f:
        for key in f.files:
            tag,i=key.rsplit('_',1);index='fabric_'+key
            data[index]=(f[key]*.001).astype('f')
            collect.setdefault(i,[]).append([titles()[tag],index,tag])
    meta['fabric']=collect
    meta['props']=titles()
def read(k,t):
    return {label(k.removesuffix('_rm'),n):x for n,x in basis(k,t).items()}
def initialize(rig,meta):
    pb=rig.pose.bones['hem.Root']
    for key,title in meta.get('props',{}).items():
        pb[title]=0.
        pb.id_properties_ui(title).update(min=0.,max=1.,description='动作布料修形。数字对应单独动作的参考帧。新姿势默认 0。')
def drive(block,rig,title):
    f=block.driver_add('value');d=f.driver;d.type='AVERAGE'
    var=d.variables.new();var.type='SINGLE_PROP';var.name='relax'
    target=var.targets[0];target.id=rig;target.data_path=rig.pose.bones['hem.Root'].path_from_id()+'["'+title+'"]'
def curves(key,ticks,sections,rig,meta,bag,mode):
    def values(f):
        if key=='show':
            k,x,y=next((k,x,y)for k,x,y in sections if x<=f<y+1.)
            return read(k,f-x)
        return read(key,f-1.)
    states=[values(float(f)) for f in ticks];count=0
    for k,title in meta.get('props',{}).items():
        path=rig.pose.bones['hem.Root'].path_from_id()+'["'+title+'"]'
        f=bag.fcurves.new(path,index=0,group_name='hem.Root')
        y=np.array([r.get(k,0.)for r in states],np.float32)
        if y.max()>0.:idx=np.arange(len(y))
        else:idx=np.array([0,len(y)-1])
        data=np.stack([ticks[idx],y[idx]],axis=1).astype('f')
        pts=f.keyframe_points;pts.add(len(idx))
        pts.foreach_set('co',data.ravel());pts.foreach_set('interpolation',mode[idx]);f.update()
        count+=len(idx)
    return count
