from stand import *
from ink import preview
from base import grid
def push(p,amount):
    x,y,z=p.v.T*1.34
    d=np.interp(z,[1227,1233,1239,1244.64,1250.77,1259,1267],[0.,2.8,4.45,5.83,8.3,11.7,3.9])
    sx=np.interp(z,[1227,1233,1239,1244.64,1250.77,1259,1267],[59.,57.,55.8,55.9,54.5,50.,42.])
    w=ease(-10,10,np.abs(x)-sx-.5)*ease(1269,1260,z)*ease(26,-12,y)*d
    p.v[:,1]+=.49*w/1.34
    p.v[:,2]-=amount*w/1.34
    p.val('法向',norm(p.v,p.q.ravel()[p.params['split']]))
    p.val('柔化法向',unit(smooth(p.attrs['法向'],avg(p,0.),5,.57)))
    bad,hits=info(p)
    print('tuck',amount,bad[:6],len(hits))
def test():
    imgs=[]
    for amt in [.86,.95,1.05,1.14]:
        m=Model.read('yoke');p=m.parts[51]
        push(p,amt)
        viewer=preview(m,D/'inner',subset=lambda p:p.group[:2]=='06' and p.mat not in ('Bow','Knot','Ribbon') or p.mat=='Neck')
        imgs.extend([viewer.draw(az,el,(418,262),.108,(.026,-.018,.936),mode='tex',shade=.38,bg=(246,244,241),aa=2)for az,el in [(0,0),(34,0),(72,-12)]])
        viewer.close()
    grid(imgs,3,gap=3).save(D/'tuck.jpg',quality=95)
if __name__=='__main__':test()

