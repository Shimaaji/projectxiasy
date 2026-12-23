from fit import *
def complete():
    m=Model.read('fit1')
    p=next(p for p in m.parts if p.mat=='Knit')
    x,y,z=p.v.T
    z+=4.8*gauss(abs(x),101,24)*gauss(y,17,52)*ease(885,935,z)
    finish(p);check(p)
    for n,(x,y,z,r,h,s) in enumerate([(-96,-98.,559,8.,9.3,1.04),(-83,-102.8,631,6.9,4.9,.74),(-75.4,-103,675.5,6.6,5.,.78),(-65,-99.7,761,6.7,6.5,.77)]):
        d=unit(np.array([-s,-1.,.09]));u=unit(np.array([1.,-s,0]))
        v=np.cross(d,u)
        a=np.array([u,-d,v])
        ctr=np.array([x,y,z])+1.18*d
        k=ellipsoid('05 | 青果扣 '+str(n+1),p.group,'Btn','b20/27/32/33 · 门襟扣位',ctr,[r,2.25,h],m=16,n=9,axes=a,profile=.84,line=.35)
        k.val('LocalButton',(k.v-ctr)@a.T/[r,2.25,h]);m.add(k)
    # Openwork stitched buttonholes are backed by the intact knit.
    for j,(x,y,z,s) in enumerate([(86,-93.6,559,.68),(66,-101.3,676,.72),(57,-98.8,761,.77),(-71,-103.,709,-.82)]):
        d=unit(np.array([s,-1.,.095]));u=unit(np.array([1.,s,0.]))
        ctr=np.array([x,y,z])+.35*d
        a=np.linspace(-pi/2,pi/2,9)
        t=np.r_[a,a+pi];along=np.r_[np.full(9,5.5),np.full(9,-5.5)]
        path=ctr+np.outer(1.57*cos(t)+along,u)+np.outer(1.57*sin(t),np.cross(d,u))
        b=tube('05 | 锁眼线 '+str(j+1),p.group,'Stitch','b21/29/34 · 暗扣锁眼',np.c_[path,np.full(len(t),.69)],width=d,closed=True,n=0,m=6,line=.07)
        m.add(b)
    return m
if __name__=='__main__':
    m=complete();qcmodel(m,'tailor')
    pic(m,'tdetail',ctr=(0,-.045,.737),sc=.431,sz=(440,594),angles=[(0,0),(-38,5)],mode=bas,red=False)

