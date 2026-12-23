import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
from take import *
rig=bpy.data.objects['LXG_Rig'];sc=bpy.context.scene
meta=js(D/'rig.json')
names=[b['name']for b in meta['bones']]
n=meta['channels']
R=np.array([np.asarray(rig.data.bones[k].matrix_local)for k in names])
rho=np.linalg.inv(R)
def posecheck(m,t,seq=None,show=False):
    rm=m.endswith('_rm');key=m.replace('_rm','')
    if m!='rest':
        start=1
        if show:start=next(a for k,a,b in js(D/'timeline.json')['segments']if k==key)
        select(rig,bpy.data.actions[CLIPS['show' if show else m]])
        sc.frame_set(start+int(t),subframe=t%1.)
        seq=np.load(D/('pose_'+key+'.npz'))if seq is None else seq
        ix=np.argmin(abs(seq['ts']-t));d=seq['seq'][ix]
        d[:,:3,3]-=np.einsum('nij,nj->ni',d[:,:3,:3],np.asarray(meta['offset']))
        if rm:d[:,1,3]-=seq['speed']*t
    else:
        sc.frame_set(1);d=np.repeat(np.eye(4)[None],n,axis=0)
    dg=bpy.context.evaluated_depsgraph_get()
    r=rig.evaluated_get(dg)
    M=np.array([np.asarray(r.pose.bones[k].matrix)for k in names])
    e=M@rho
    pred=d@R[:n]
    dp=slen(M[:n,:3,3]-pred[:,:3,3])*1000
    dr=np.sqrt(((M[:n,:3,:3]-pred[:,:3,:3])**2).sum((1,2))*.5)*57.296
    loc=np.argsort(-(dp+dr))[:5]
    light=bpy.data.objects['转向  ·  head'].evaluated_get(dg)
    err=np.max(abs(light.matrix_world.to_3x3()-Matrix(e[names.index('head'),:3,:3]))) if False else float(np.max(abs(np.array(light.matrix_world)-e[names.index('head')])))
    out=[]
    for i in [0,47,48,56,57,58,59,69,85,89,91,92]:
        o=bpy.data.objects[meta['rows'][i]['name']]
        x=o.evaluated_get(dg)
        if i==0:
            l=x.data.attributes.get('LXG.Head')
            if not l:print('head attribute missing')
            else:
                from mathutils import Euler
                rot=np.array(Euler(l.data[0].vector).to_matrix())
                err=max(err,float(np.max(abs(rot-e[names.index('head'),:3,:3]))))
        if i in [47,48]:
            attr=x.data.attributes.get('Flow')
            if attr:
                vals=np.empty(len(attr.data)*3,'f');attr.data.foreach_get('vector',vals)
                assert np.isfinite(vals).all()
                if not np.linalg.norm(vals)>1:print('Flow ERROR',i)
    stats.append(dict(action=m,t=t,show=show,max_pos_mm=dp.max(),max_angle_deg=dr.max(),face_error=err))
    print(m,t,'show'if show else'','helpers',(round(dp.max(),5),round(dr.max(),6)),f'lighting {err:.1e}',[(names[j],round(dp[j],4),round(dr[j],4))for j in loc if dp[j]+dr[j]>.001],flush=True)
    return e
stats=[]
if __name__=='__main__':
    print('reopened',bpy.data.filepath,'actions',len(bpy.data.actions),'mesh',len([o for o in sc.objects if 'LXG_ID'in o]),'images',len([x for x in bpy.data.images if x.packed_file]))
    if not bpy.data.actions:posecheck('rest',0)
    else:
        for k,t in [('idle',0),('walk',5.5),('run',6),('run',18.5),('sit',46),('sit',85),('greet',42),('review',12.5),('review',76),('run_rm',21.5),('walk_rm',32),('sit',73),('idle',45)]:
            posecheck(k,t,show=not k.endswith('_rm'))
            posecheck(k,t)
    savejson(A/('动作回读.json' if bpy.data.actions else '中性矩阵.json'),stats)
