import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Validation of the saved .blend using Blender's own evaluated surface and loop triangles."""
from take import CLIPS,select
from mathutils.bvhtree import BVHTree
from itertools import combinations_with_replacement
import gc
gc.disable()
sc=bpy.context.scene;rig=bpy.data.objects['LXG_Rig']
objs={ob['LXG_ID']:ob for ob in sc.objects if 'LXG_ID'in ob};ids=sorted(objs)
assert ids==list(range(95))
n=len(ids)
allpairs=np.array(list(combinations_with_replacement(ids,2)),int)
bones=js(D/'rig.json')['bones']
keys=[b['name']for b in bones]
ref=np.array([np.asarray(rig.data.bones[k].matrix_local)for k in keys])
def capture():
    deps=bpy.context.evaluated_depsgraph_get()
    world=rig.evaluated_get(deps)
    R=np.array([np.asarray(world.pose.bones[k].matrix)for k in keys])
    v={};f={}
    for i in ids:
        o=objs[i].evaluated_get(deps);m=o.data
        x=np.empty(len(m.vertices)*3,np.float32)
        m.vertices.foreach_get('co',x)
        V=x.reshape(-1,3)*1000.
        w=np.asarray(o.matrix_world)
        assert (abs(w-np.eye(4))<1e-6).all()
        v[i]=V
        a=np.empty(len(m.loop_triangles)*3,np.int32)
        m.loop_triangles.foreach_get('vertices',a)
        f[i]=a.reshape(-1,3)
    return v,f,R

def bvh(v,f,only=None):
    t={}
    ll=np.array([v[i].min(0)for i in ids])
    hh=np.array([v[i].max(0)for i in ids])
    a,b=allpairs.T
    active=(ll[a]<=hh[b]).all(1)&(ll[b]<=hh[a]).all(1)
    hits={}
    for j in ids if only is None else only:
        t[j]=BVHTree.FromPolygons(v[j].tolist(),f[j].tolist(),all_triangles=True)
    for i,j in allpairs[active].tolist():
        if i not in t or j not in t:continue
        pairs=t[i].overlap(t[j])
        if not pairs:continue
        a=np.asarray(pairs,np.int32)
        if i==j:
            a=a[a[:,0]<a[:,1]]
            u,l=a.T
            q=(f[i][u,:,None]==f[j][l,None,:]).any(axis=(1,2))
            a=a[~q]
            if not len(a):continue
        hits[i,j]=a
    return hits
def edges(obj):
    ed=np.empty(2*len(obj.data.edges),'i');obj.data.edges.foreach_get('vertices',ed)
    return ed.reshape(-1,2)
def serial(h):
    return {f'{i}-{j}':len(a)for(i,j),a in sorted(h.items())}
def elen(x,e):
    a,b=e.T
    return slen(x[a]-x[b])
def rest():
    rig.data.pose_position='REST';sc.frame_set(1)
    v,f,R=capture();h=bvh(v,f)
    rig.data.pose_position='POSE';sc.frame_set(1)
    return v,f,h
def tally(v,f,h,base):
    bx,bf,bh=base
    new={f'{i}-{j}':len(a)for(i,j),a in h.items()if i==j or(i,j)not in bh}
    return serial(h),new
def view_frame(key,t,offset=0.):
    if key!='rest':
        act=bpy.data.actions[CLIPS[key]]
        if rig.animation_data.action!=act:select(rig,act)
        T=t+offset+1.
        sc.frame_set(int(T),subframe=T%1)
def test():
    st=time.perf_counter();base=rest()
    print('rest',len(base[2]),'sec',round(time.perf_counter()-st,3),'self or props',[(k,len(x))for k,x in base[2].items()if k[0]==k[1]or k[1]>=85],flush=True)
    savejson(D/'base_contact.json',serial(base[2]))
    if not bpy.data.actions:return
    for k,m in [('idle',0),('walk_rm',3),('run',6),('run',20.25),('sit',39),('sit',81),('greet',36)]:
        st=time.perf_counter();view_frame(k,m)
        v,f,R=capture()
        dt=time.perf_counter()-st
        hits=bvh(v,f)
        h,new=tally(v,f,hits,base)
        print(k,m,round(dt,3),round(time.perf_counter()-st,3),len(h),'new',new,flush=True)
if __name__=='__main__'and not args:test()

import csv
def approved():
    names={o.name:i for i,o in objs.items()}
    with (V/'制作记录'/'验收'/'主版_跨物件接触.csv').open('r',encoding='utf-8-sig')as file:
        rows=csv.reader(file);next(rows)
        return {tuple(sorted([names[row[0]],names[row[1]]])):row[2] for row in rows}
def work(tag,index,count):
    jobs=js(D/(tag+'_jobs.json'))
    allowed=approved()
    start=time.perf_counter()
    base=rest()
    assert not set(base[2]).difference(allowed)
    result=[]
    e={i:edges(objs[i])for i in ids}
    l={i:elen(base[0][i],e[i])for i in ids}
    centers={}
    for i,j in allowed:
        if (i,j)not in base[2]:continue
        a=base[2][i,j]
        for k,id in enumerate((i,j)):centers[i,j,k]=np.unique(base[1][id][a[:,k]])
    stools=[o for o in sc.objects if '道具 | 坐姿参照'in o.name]
    if stools:
        m=stools[0].data
        a=np.array([v.co[:]for v in m.vertices])*1000.
        c=np.array([r.vertices[:]for r in m.loop_triangles])
        bench=BVHTree.FromPolygons(a.tolist(),c.tolist(),all_triangles=True)
        maxHeight=a[:,2].max()
    for rep,(key,t)in enumerate(jobs[index::count]):
        view_frame(key,t)
        v,f,R=capture();hits=bvh(v,f)
        new={f'{i}-{j}':len(h)for(i,j),h in hits.items()if i==j or(i,j)not in allowed}
        metrics={}
        for i in [0,*range(47,53),56,57,58,59,69,70,71,72,85,86,87,88,89,90,91,92,93,94]:
            ratio=elen(v[i],e[i])/l[i]
            metrics[i]=np.array([ratio.min(),*np.quantile(ratio,[.01,.99]),ratio.max(),(ratio<.5).sum(),(ratio>1.8).sum()]).round(5)
        contact={}
        for (i,j),hs in hits.items():
            if (i,j)not in allowed or j<47 or (i not in (0,56,57,59) and j>55):continue
            vals=[]
            for k,id in enumerate((i,j)):
                refpts=base[0][id][np.unique(f[id][hs[:,k]])]
                vals.append([*refpts.min(0),*refpts.max(0)])
            contact[f'{i}-{j}']=np.array(vals).round(3)
        # A shared pair can still be new trouble if contact moves into a ribbon tail or a finger.
        bounds_check={}
        for h,part in [(57,62),(57,63),(56,69),(56,70)]:
            if (h,part)not in hits:continue
            vs=np.unique(f[part][hits[h,part][:,1]])
            box=base[0][part][vs]
            if h==57:
                u=.84*abs(box[:,0]-5)+.54*(1220.-box[:,2])
                bounds_check[part]=round(float(u.max()),4)
            else:
                digit=[g.index for g in objs[part].vertex_groups if g.name.split('.')[0]in ['thumb','index','middle','ring','pinky']]
                bounds_check[part]=max([float(g.weight)for vi in vs for g in objs[part].data.vertices[int(vi)].groups if g.group in digit]or[0.])
        feet=np.array([v[i][:,2].min()for i in (71,72)]).round(5)
        equipment={}
        if stools:
            o=stools[0]
            expected=key=='sit'or(key=='show'and 274.<=t<366.)
            visible=(not o.hide_viewport and not o.hide_render)
            equipment['seat_on']=visible
            equipment['seat_switch_ok']=visible==expected
            if visible:
                equipment['support']=round(float(np.min(v[58][:,2])-maxHeight),5)
                hitseats={}
                for j in ids:
                    if v[j][:,2].min()>maxHeight or v[j][:,1].max()<90:continue
                    tree=BVHTree.FromPolygons(v[j].tolist(),f[j].tolist(),all_triangles=True)
                    h=tree.overlap(bench)
                    if h:hitseats[j]=len(h)
                equipment['seat_hits']=hitseats
        result.append(dict(action=key,t=t,new=new,hits=serial(hits),bounds=contact,limits=bounds_check,metrics=metrics,feet=feet,**equipment))
        if rep%24==0:
            gc.collect()
            print(tag,index,rep,key,t,new,'seconds',round(time.perf_counter()-start,1),flush=True)
    savejson(D/(tag+'_worker'+str(index)+'.json'),result)
    print('complete',index,len(result),flush=True)
if __name__=='__main__'and args:work(args[0],int(args[1]),int(args[2]))
