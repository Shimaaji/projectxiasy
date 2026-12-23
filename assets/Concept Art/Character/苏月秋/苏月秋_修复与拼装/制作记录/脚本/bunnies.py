from parts import *
from head import rawpart
BAG='10 · 书包';STR='11 · 肩带与扣具';TAN='12 · 趴趴兔';WHT='13 · 白兔吊坠'
def patch(s,i):
    mask=s.sh==i
    if i==2:
        d=lens(s.v-[27.8,-188.,753.])
        mask&=np.minimum.reduceat(d[s.ix],np.cumsum(s.sizes)-s.sizes)>17.
    p=part(s,i,'k'+str(i),'k','k',mask=mask,ml=.74 if i in (2,3) else .55,lim=118 if i!=0 else 8)
    if i==0:
        for loop in rimloops(p.q):
            capgrid(p,loop,702)
    finish(p,steps=3);resmooth(p,14,6,7)
    p.attrs['TripoID'][p.attrs['TripoID']>len(s.v)]=0
    check(p,True)
    return p
if __name__=='__main__':
    s=getsrc('k')
    m=Model()
    for i in [0,2,3,29,4,5]:
        try:p=patch(s,i);m.add(p)
        except Exception:
            import traceback;traceback.print_exc()
    qcmodel(m,'buns')
    pic(m,'buns',angles=[(0,0),(90,0),(180,0),(-34,27)],sz=(484,502),ctr=(0,0,.5),sc=1.1,mode='id',red=True)

