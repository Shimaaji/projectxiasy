from ink import *
from heal import finish,info,qcache,rimloops
from flow import avg,smooth
def g(x,x0,w):return np.exp(-((x-x0)/w)**2)
def tuning(amp=1.,lock=1.,pin=1.,version=1):
    m=Model.read("skin")
    for p in m.parts:
        if 'HeadCoord' not in p.attrs:continue
        V=p.attrs['HeadCoord'].astype(float)
        x,y,z=V.T;a=abs(x);s=np.sign(x)
        if '分缝刘海与颊发' in p.name or '斜分.L' in p.name:
            t=ease(683,597,z)*ease(116,185,a)
            # move the sides of the bangs back into the plane of the temples
            cheek=ease(594,548,z)
            base=(.724+.276*ease(-147,-222,y))
            k=amp*base*mix(t,ease(77,115,a),cheek)
            dy=k*(42.+2.8*cheek)
            dx=k*(g(z,608,31)*11.+.9*cheek)+13.8*g(z,613,38)*g(a,163,41)
            mask=ease(716,596,z)*ease(72,20,a)
            dz=mask*(4.7-6.4*g(x,-9,12)-3.1*g(x,19,5))
            # Round the frontal lip of the center parting to match the side view.
            cap=ease(859.,934.,z)*ease(167,84,a)
            dy+=cap*5.6
            dz-=cap*4.15
            dz+=g(z,557,22)*ease(187,117,a)*ease(82,115,a)*(-1.8)
            dx+=ease(97,68,a)*s*0
            shift=xy(s*dx,dy,dz)
            shift=smooth(shift,avg(p),4,.39)
            r=lens(V-[-192.,-210.,615.])
            shift=mix(shift,[-15.7,37.,0.],ease(32,10,r)[:,None])
        elif '右侧分缝' in p.name:
            shift=xy(0,1.,-3.*ease(821,934,z))
        elif '长鬓发' in p.name:
            root=ease(561,715,z)*ease(798,724,z)
            dx=lock*(1.6*root-19*ease(753,797,z)-10*g(z,552,52)*ease(-103,-170,y))
            bend=ease(398,557,z)*ease(716,606,z)
            shift=xy(s*dx,lock*(30*bend+13*root),0.)
        elif p.mat.startswith('Pin'):
            shift=xy(4*s,4.5-5.7*ease(665,773,z),1.)*pin
        elif p.mat=='Teeth':
            k=ease(498.,479.,z)*ease(-173,-215,y)
            shift=xy(x*.046*k,-2.0*k,-k*(4.92+1.96*g(a,18,11)))
        elif p.mat=='LipLine':
            shift=xy(0,2.6*g(x,0,25),.85*g(x,0,24))
        else:continue
        p.v+=shift*.346
        before=p.v.copy()
        finish(p,steps=4)
        bc=info(p)
        if any(len(x) for x in bc):print(p.name,'bad:',[len(x) for x in bc])
        v=V+shift+(p.v-before)/.346
        p.val('HeadCoord',v)
        p.val('法向',norm(p.v,p.q.ravel()[p.params['split']]))
        p.val('柔化法向',unit(smooth(p.attrs['法向'],avg(p),5,.57)))
    return m
def test(t,*args):
    m=tuning(*args)
    qcache(m,t);m.save(t)
    frameset(m,t,angles=[(0,0),(47,-3),(90,0),(69,2),(-90,0),(-31,5)],center=(0,-.017,1.072),size=(482,432),scale=.302,shade=.37,cols=3)
if __name__=='__main__':test(sys.argv[1],*map(float,sys.argv[2:]))
