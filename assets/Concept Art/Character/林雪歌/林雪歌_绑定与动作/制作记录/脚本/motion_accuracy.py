import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Compare the in-place and travelling actions and confirm grip, contacts and support using the reopened meshes."""
from real_scan import *
from take import CLIPS, select
from mathutils.bvhtree import BVHTree
def maxdelta(a,b):
    return float(slen(a-b).max())
def allv(v):return np.concatenate([v[k]for k in ids],0).astype(float)
def read(k,t):
    view_frame(k,t);return capture()
def measure_sets():
    out={}
    for k,p,v in [('idle',90,0.),('walk',32,31.8),('run',22,74.)]:
        start,f,r0=read(k,0)
        end,f,r1=read(k,p)
        arr=allv(start)
        data={'loop_mm':maxdelta(arr,allv(end))}
        if k!='idle':
            rm=k+'_rm';r=keys.index('root')
            z0,_,m0=read(rm,0);z1,_,m1=read(rm,p);tr=(m1[r,:3,3]-m0[r,:3,3])*1000.
            data.update(speed_m_s=v*.03,root_motion_mm=tr,cycle_mm=maxdelta(allv(z1)-tr,allv(z0)))
            vals={}
            u0,u1=((3.,13.)if k=='walk'else(1.5,4.5))
            for a,side in enumerate(('L','R')):
                vs=[];soles=[];tim=np.arange(u0,u1+.001,.25)+a*p*.5
                for t in tim:
                    surf,_,r1=read(rm,t)
                    feet=surf[71+a]
                    vs.append(feet)
                    soles.append(feet[:,2].min())
                vs=np.stack(vs);sel=vs[0,:,2]<2.0
                slip=slen(np.ptp(vs[:,sel,:2],0))
                vals[side]={'clip_frames':[tim[0]+1,tim[-1]+1],'count':len(vs),'sole_vertices':sel.sum(),'slip_mm':slip.max(),'height_mm':[min(soles),max(soles)]}
            data['loaded']=vals
            data['rm_to_ip_mm']=[]
            for t in [1.5,4.25,7.5,12.,17.5,20.25]:
                a=allv(read(rm,t)[0]);b=allv(read(k,t)[0])
                data['rm_to_ip_mm'].append([t+1,maxdelta(a+[0.,v*t,0.],b)])
        print(k,data,flush=True);out[k]=data
    return out
def showcheck():
    samples=[]
    for k,x,y in js(D/'timeline.json')['segments']:
        for t in [0.,(y-x)*.5,y-x]:
            a=allv(read('show',x+t-1.)[0]);b=allv(read(k,t)[0])
            samples.append([k,x+t,t+1.,maxdelta(a,b)])
    print('max at repeated clips',max(a[-1]for a in samples),flush=True)
    return samples
def fingers():
    masks={}
    for side,i in [('L',69),('R',70)]:
        ob=objs[i]
        for digit in ['thumb','index','middle','ring','pinky']:
            tip={g.index for g in ob.vertex_groups if g.name in (digit+'.02.'+side,digit+'.03.'+side)}
            masks[side,digit]=[v.index for v in ob.data.vertices if any(g.group in tip and g.weight>.15 for g in v.groups)]
    checks=[]
    for t in (13.,18.,25.,31.,41.,43.,45.,58.,66.,75.5,82.,97.,106.,113.,117.,131.,143.):
        v,f,_=read('review',t)
        trees=[BVHTree.FromPolygons(v[k].tolist(),f[k].tolist(),all_triangles=True)for k in [85,86,87,88]]
        def dist(p):return min(r.find_nearest(p)[3]for r in trees)
        clearance={}
        for side,digit in masks:
            if side=='L'and(t<43 or t>113):continue
            i=69 if side=='L'else 70
            clearance[digit+'.'+side]=min(dist(pt)for pt in v[i][masks[side,digit]].tolist())
        checks.append([t+1,clearance])
    print('grip min/max',np.round([min(min(r.values())for t,r in checks),max(max(r.values())for t,r in checks)],4),'full',checks[9],flush=True)
    return checks
def saved_frame():
    view_frame('show',0)
    first=allv(capture()[0]);ranges=[]
    for k,ts in [('idle',[0]),('run',[5.,10.,16.,21.]),('walk',[0.,9.,19.,27.]),('greet',[32.,65.]),('sit',[26.,46.,78.]),('review',[22.,37.,78.])]:
        for t in ts:
            v,f,R=read(k,t)
            x=allv(v)
            upper=np.max(x,0);lower=np.min(x,0)
            ranges.append([k,t,lower,upper])
    view_frame('show',0.)
    report={'frame1_mm':maxdelta(allv(capture()[0]),first),'ranges_mm':ranges}
    print('max head',max(a[-1][2]for a in ranges),'return to start mm',report['frame1_mm'],flush=True)
    return report
if __name__=='__main__':
    savejson(A/'步态与握持.json',dict(accuracy=measure_sets(),compare=showcheck(),grip=fingers(),limits=saved_frame()))
