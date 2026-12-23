from base import *
def bind(obj,r,meta,buf,rig):
    i=r['id'];names=meta['bones']
    assert len(obj.data.vertices)==r['nv'] and len(obj.data.polygons)==r['nq']
    idx=buf[f'{i}_idx'];wt=buf[f'{i}_wt']
    assert np.allclose(wt.sum(axis=1),1.)
    if any(str(i) in meta.get(group,{}) for group in ('fixes','sculpts','fabric')):
        assert obj.data.shape_keys is None
        basis=obj.shape_key_add(name='原始修复网格',from_mix=False)
        pos=vbuf(basis.data,'co').astype(float)
        inv=np.linalg.inv(np.array(obj.matrix_world)[:3,:3])
        for name,key in meta['fixes'].get(str(i),[]):
            k=obj.shape_key_add(name=name,from_mix=False)
            k.data.foreach_set('co',(pos+buf[key]@inv.T).astype('f').ravel())
            k.value=1.
        from volume import drive
        for name,key,source in meta.get('sculpts',{}).get(str(i),[]):
            k=obj.shape_key_add(name=name,from_mix=False)
            k.data.foreach_set('co',(pos+buf[key]@inv.T).astype('f').ravel())
            drive(k,rig,source)
        import motion_fields
        for name,key,source in meta.get('fabric',{}).get(str(i),[]):
            k=obj.shape_key_add(name=name,from_mix=False)
            k.data.foreach_set('co',(pos+buf[key]@inv.T).astype('f').ravel())
            motion_fields.drive(k,rig,name)
        obj.active_shape_key_index=0
    old=len(obj.vertex_groups)
    assert not set(obj.vertex_groups.keys())&set(r['used'])
    groups={n:obj.vertex_groups.new(name=names[n]['name']) for n in np.unique(idx[wt>0.])}
    if len(groups)==1:next(iter(groups.values())).add(list(range(len(idx))),1.,'REPLACE')
    else:
        a,b=np.nonzero(wt>0)
        for vi,n,w in zip(a.tolist(),idx[a,b].tolist(),wt[a,b].tolist()):
            groups[n].add([vi],w,'REPLACE')
    obj.vertex_groups.active_index=old if old>0 else 0
    mod=obj.modifiers.new('月秋 · 角色蒙皮','ARMATURE')
    mod.object=rig;mod.use_vertex_groups=True;mod.use_bone_envelopes=False;mod.use_deform_preserve_volume=False
    obj['SYQ_ID']=i
