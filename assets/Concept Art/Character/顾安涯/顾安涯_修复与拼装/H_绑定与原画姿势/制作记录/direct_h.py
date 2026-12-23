from fit_arm import *
def stance0(b,spread=0,spin=-15,dx=0.):
 p=Pose(b)
 p.set('hips',euler(0.,-.45,-.8),np.array([0.,0.,-1.05]))
 p.leg_ik('L',np.array([55.,18.,95.]),np.array([-325.,-390.,510.]),rot(Z,-8.1))
 p.leg_ik('R',np.array([-58.,50.,95.]),np.array([165.,-438.,526.]),rot(Z,.7))
 gesture(p)
 p.set('spine',euler(2.7,2.55,-.4))
 p.set('chest',euler(.43,-1.27,-.84))
 p.set('upper_chest',euler(-1.24,.02,-2.56))
 p.set('neck',euler(2.1,-2.2,1.73))
 p.set('head',euler(-.5,-7.66,2.13))
 p.set('clavicle.R',euler(0.,-1.17,-1.8))
 p.sets()
 low(p,'R',203.+dx,29.+spread,836.,spin,'half')
 return p.sets()
def fold_R(p):
 return fingers(p,'R',[(17,18,12,-5),(32,43,22,7),(37,52,26,2),(39,59,31,-4),(46,59,27,-9)])
def fold_L(p,A=43,s=1):
 b=p.b
 f=[(13,9,22,-8),(0,0,0,0),(A,81,46,4*s),(A+15,88,47,-3*s),(A+25,87,46,-7*s)]
 keep={k:v for k,v in p.L.items() if k.startswith('index.') and k.endswith('.L')}
 fingers(p,'L',f)
 for k,v in keep.items():p.set(k,v)
 return p.sets()
def trial_U():
 m,b,d,_=sample();st=setup(m,b,d);p=stance0(b)
 U=fit(p,contact=[4.,-7.55,6.4],delta=-4.,info=True);fold_L(p);fold_R(p)
 vv=apply(st,p,32,24)
 targets(st,p,vv);view(vv,p,st)
 save_v(st,vv,'d3');np.save(TMP/'U3.npy',U)
if __name__=='__main__':trial_U()
