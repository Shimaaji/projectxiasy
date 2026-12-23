from quadfix import *
def full():
    final=Model()
    report={}
    arr={}
    for s in 'jk':
        raw=Source(s);count=0
        for i in range(max(raw.comp)+1):
            name=s+str(i).zfill(2)
            p=native_part(raw,None,name,'H' if s=='j' else 'B',s,comp=i,prep={'clean':False,'maxfan':0})
            md=p.params['native'];seen=int(np.count_nonzero(p.attrs['TripoID']))
            count+=seen
            report[name]=dict(source_points=seen,start_triangles=md['ntri'],start_quads=md['initial']-md['ntri'],paired=md['paired'],intact=int(np.sum(md['edits']==0)),final=len(p.q))
            if s=='j':p.v=(p.v+[85.5,0,0])*.286+[0,-10,944]
            final.add(p)
            arr[name+'uv']=p.uv.astype('f');arr[name+'id']=p.attrs['TripoID'].astype('i');arr[name+'edit']=md['edits']
        assert count==len(raw.v)
    savejson(C/'02_新四边面来源.json',report)
    print({k:sum(x[k] for x in report.values()) for k in next(iter(report.values()))})
    qcache(final,'newbase')
    np.savez(D/'newbase_stage.npz',**arr)
if __name__=='__main__':full()
