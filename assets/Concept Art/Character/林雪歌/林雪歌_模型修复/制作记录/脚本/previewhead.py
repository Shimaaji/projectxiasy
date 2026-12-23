from meshlib import *
import face,locks
def build():
    m=face.build()
    for func in ('crown','fringe','sweep','tail','pin'):
        if hasattr(locks,func):getattr(locks,func)(m)
    return m
def color(p):
    if p.mat in face.palette:return face.palette[p.mat]
    if p.mat=='Snow':return (255,250,240)
    a=(np.array([171,222,217])+p.params.get('shade',0)*230)
    return tuple(a.clip(0,255).astype(int))
if __name__=='__main__':
    m=build();m.save('head')
    print('high curvature',[(p.name,round(p.params['curve_min'],2)) for p in m.parts if p.params.get('curve_min',1)<.6])
    testmodel(m,'h01',size=(770,730),scale=1.1,center=(.04,0,.5),modes=['color','clay'],color=color,angles=[(0,0),(90,0),(180,0),(-40,5)])
