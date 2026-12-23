"""Read-only workers. Each starts Blender with auto-execution disabled, from the saved artifact."""
from base import *
from concurrent.futures import ThreadPoolExecutor
intervals={'idle':90,'walk':32,'run':22,'sit':91,'greet':96,'review':156}
import subprocess
def launch(opts):
    blender,blend,tag,worker,n=opts
    command=[blender,'-b','--factory-startup','--disable-autoexec','-noaudio','--python-exit-code','5','-t','3',str(blend),'--python',str(Path(__file__).with_name('real_scan.py')),'--',tag,str(worker),str(n)]
    logfile=D/(tag+'_worker'+str(worker)+'.txt')
    with logfile.open('w',encoding='utf-8')as log:
        p=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,creationflags=0x08000000 if os.name=='nt'else 0)
    if p.returncode:
        print(logfile.read_text('utf8',errors='replace')[-500:]);p.check_returncode()
    return js(D/(tag+'_worker'+str(worker)+'.json'))
def tasks(mode):
    if mode=='halfshow':
        ends={b for k,a,b in js(D/'timeline.json')['segments'][:-1]}
        return [('show',q-.5)for q in range(1,621)if q not in ends]
    jobs=[(k,t)for k in intervals for t in np.arange(0.,intervals[k]+.03,.5)]
    if mode=='full':
        jobs+=[(k+'_rm',t)for k in ['walk','run']for t in np.arange(0,intervals[k]+.05,.5)]
        jobs+=[(k,t)for k in ['walk','run','sit','greet','review']for t in np.arange(.25,intervals[k],.5)]
        timeline=js(D/'timeline.json')
        jobs+=[('show',t)for t in np.arange(0.,timeline['cuts'][-1],1.)]
        jobs+=[('show',b-.5)for k,a,b in timeline['segments'][:-1]]
    return jobs
if __name__=='__main__':
    blender,tag,mode=sys.argv[1:4]
    blend=ANIM if 'release'in sys.argv else TEST
    jobs=tasks(mode);start=time.time()
    savejson(D/(tag+'_jobs.json'),jobs)
    n=5
    with ThreadPoolExecutor(max_workers=n)as ex:
        data=sum(ex.map(launch,[(blender,blend,tag,i,n)for i in range(n)]),[])
    data=sorted(data,key=lambda r:(r['action'],r['t']))
    assert len(data)==len(jobs)
    savejson(D/(tag+'_result.json'),data)
    hits=defaultdict(list)
    for row in data:
        for k,v in row['new'].items():hits[row['action'],k].append((row['t'],v))
    print('verified',len(data),'frames',len(hits),'new groups',round(time.time()-start,1),'sec')
    for k,a in hits.items():print(k,len(a),a[:4],a[-1],max(a,key=lambda x:x[1]))
