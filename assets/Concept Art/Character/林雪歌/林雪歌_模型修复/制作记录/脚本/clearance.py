from exterior import *
from seamscheck import partcheck
import shutil
HOLD=D/'收尾前';HOLD.mkdir(exist_ok=True)
def backup():
    for tag,f in [('main',O/'林雪歌_四边面精修.blend'),('alt',O/'对照版本'/'林雪歌_原马尾精修对照.blend')]:
        files=[f,D/f'package_{tag}.npz',D/f'reopened_{tag}.npz',C/f'{tag}_coincident.json',C/f'visibility_{tag}.json',D/f'near_{tag}.npz',C/f'reopen_{tag}_qc.json',C/f'verify_{tag}.json',C/f'seams_{tag}.json']
        for src in files:
            dst=HOLD/src.name
            if not dst.is_file():shutil.copy2(src,dst)
def before(tag):
    m=reopened(tag)
    data=dict(np.load(HOLD/f'reopened_{tag}.npz'))
    for i,p in enumerate(m.parts):
        p.v=data[f'{i}_V'].astype('d')/.00135
        p.params['split']=data[f'{i}_loops']
    return m
def adjust(m,tag,check=True):
    v0=[p.v.copy() for p in m.parts]
    allv=np.vstack(v0)
    _,at,cnt=np.unique(allv,axis=0,return_inverse=True,return_counts=True)
    multi=np.split(cnt[at],np.cumsum([len(p.v) for p in m.parts])[:-1])
    edits=[];used=set()
    def delta(who,ids,millimeters):
        i=who if type(who)==int else next(i for i,p in enumerate(m.parts) if p.name==who)
        p=m.parts[i];ids=np.atleast_1d(ids)
        assert (multi[i][ids]==1).all()
        p.v[ids]+=np.array(millimeters)/1.35
        used.add(i)
    # Outer temple. Keep the shared edge at rest, open the near-flat crease towards its existing interior.
    delta(26,876,[-.046,-.002,.010])
    delta(26,938,[.023,.001,-.005])
    # Hair parting, upper rim shared by 03, 03 and 04. Separate only the inner row on each side.
    delta(30,[355,328],[[.002,.010,.064],[-.004,.006,.066]])
    delta(30,[325,331,357],[0.,.002,.027])
    delta(27,[414,375],[0.,-.009,-.055])
    delta(27,[417,376],[0.,-.004,-.031])
    # Partial overlap between side whisk and tuft. Leave visible outer crest unchanged.
    delta(42,[32,33,34],[-.046,-.033,-.029])
    # Inside the rear shoe opening, create clearance instead of changing the visible shoe rim.
    delta('Legs',[3932,3965],[-.084,.031,-.008])
    delta('Legs',[3779,3812],[.084,.031,-.008])
    if tag=='main':
        delta(47,[5045],[.009,.074,-.009])
        delta(47,[259],[-.006,-.04,.005])
    else:
        p=next(p for p in m.parts if p.group.startswith('05'))
        pv=np.load(HOLD/'reopened_main.npz')['47_V']/.00135
        for k,v in [(5045,[.009,.074,-.009]),(259,[-.006,-.04,.005])]:
            t=lens(p.v-pv[k]);j=t.argmin()
            if t[j]<.001:delta(p.name,int(j),v)
    for i in sorted(used):
        p=m.parts[i];p.v=(p.v*.00135).astype('f').astype(float)/.00135
        d=lens(p.v-v0[i])*1.35;nz=np.where(d>0)[0]
        if check:
            c=partcheck(p)
            print('test',p.name,len(nz),round(d.max(),6),len(c['wedge']),len(c['both_cuts']),c['slender'])
            assert not c['wedge'] and not c['both_cuts'] and not c['slender']
        edits.append(dict(part=p.params['outname'],indices=nz,delta_mm=(p.v[nz]-v0[i][nz])*1.35,max_mm=d.max()))
    savejson(C/('clearance_'+tag+'.json'),dict(objects=edits,total=sum(len(x['indices']) for x in edits),max_mm=max(x['max_mm'] for x in edits)))
    return m
def trial(tag):
    m=adjust(before(tag),tag);coincident(m,'try_'+tag)
def store(tag):
    m=adjust(before(tag),tag)
    data=dict(np.load(HOLD/f'package_{tag}.npz'))
    for i,p in enumerate(m.parts):
        k=f'{i}_V'
        assert np.array_equal(data[k],np.load(HOLD/f'reopened_{tag}.npz')[k])
        data[k]=(p.v*.00135).astype('f')
    np.savez(D/f'package_{tag}.npz',**data)
if __name__=='__main__':
    backup()
    for t in sys.argv[1:] or ['main']:
        if t.startswith('save_'):store(t[5:])
        else:trial(t)