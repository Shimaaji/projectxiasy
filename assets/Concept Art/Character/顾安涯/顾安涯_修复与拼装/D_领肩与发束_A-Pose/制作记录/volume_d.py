from curve_d import *
def back(p,k):
 x,d,t=proj(p).T
 X=abs(x)
 yy=[132.,176.,207.,239.,269.,292.,320.,341.,364.,386.,409.,431.,475.,529.,578.,620.,669.,714.,759.,790.,821.,847.]
 # Width and depth vary together across the curved cross section of the head.
 lo=curve(t,yy,[113.,110.,105.,66.,68.,74.,91.,102.,115.,123.,129.,134.,143.,147.,150.,157.,162.,169.,180.,190.,191.,188.])
 hi=curve(t,yy,[115.,118.,117.,114.,115.,122.,133.,143.,148.,152.,154.,159.,169.,183.,198.,211.,222.,226.,227.,222.,213.,205.])
 # Drape behind the shoulder, branch into volume after clearing the sleeve and lift toward the tips.
 inside=curve(t,yy,[0.,0.,0.,0.,.0,-1.,-5.,-10.,-14.,-17.,-20.,-23.,-30.,-38.,-41.,-39.,-35.,-33.,-31.,-28.,-19.,-8.])
 outside=curve(t,yy,[0.,.32,4.,9.,12.,13.,12.6,11.8,11.6,12.2,13.8,15.,17.4,21.8,22.,21.,18.,17.,17.6,18.,19.,18.])
 xnorm=R(X,4.,100.+86.*R(t,430.,673.))
 coreoff=xnorm*curve(t,[148.,233.,304.,352.,411.,484.,591.,673.,791.,849.],[0.,32.,42.,34.,23.,15.,5.,3.,3.,2.])
 rimoff=xnorm*curve(t,[155.,238.,318.,360.,411.,488.,590.,684.,735.,811.],[0.,28.,32.,25.,19.,14.,9.,8.,2.,0.])
 lo-=coreoff;hi-=rimoff
 s=.5+(d-.5*(lo+hi))/np.maximum(hi-lo,37.)
 u=np.clip(s,0.,1.)
 # Monotone cubic with a linear bias so that the material can breathe through the mid-plane.
 mix=.5+.5*np.tanh(2.58*(s-.5))
 weight=R(t,182.,278.)*R(d,0.,83.)
 inside=inside*(1.-xnorm*.27*G(t-399.,94.))
 delta=inside+(outside-inside)*mix
 delta=delta*R(t,220.,316.)+R(t,316.,220.)*outside*R(d,9.,109.)
 delta+=xnorm*R(t,452.,593.)*R(t,844.,757.)*(-3.2+2.2*G(t-654.,71.))
 return fromproj(xyz(x,d+weight*delta,t))
def growth(m):
 for k,a in m.items():
  if k.startswith(('20 ','21 ','25 ','27 ','28 ')):vary(a,k,back)
 return m
def allshape():
 return growth(mainlocks(Model().load('fineline')))
def nape_report(m):
 r=Model({k:a for k,a in m.items() if a['mat'] in ['coat','skirt','pocket','crest']})
 w=[a['v'] for k,a in m.items() if k.startswith(('20 ','21 ','25 ','27 ','28 '))]
 v=np.vstack(w)
 v=v[(v[:,2]<coord(280))&(v[:,1]>0)]
 b=r.flatten()
 d=nearest(v,b[0],tris(b[1]))[0]*K*1000;p=proj(v)
 print('back dmin',round(d.min(),2),np.round(p[np.argmin(d)],1),'d by sections',np.round([d[(p[:,2]>q)&(p[:,2]<q+50)].min(initial=500) for q in np.arange(285.,791.,50)],2))
def check(m):
 nape_report(m)
 test(m)
 m.dump('grown',False)
if __name__=='__main__':check(allshape())
