from heal import *
from portrait import color
import backs
SCALE=.286
ANCHOR=np.array([.8,-15.,939.])
def unify(m,b):
    shell=m.get('01 | 头型与双耳')
    neck=b.get('Neck')
    V=neck.v.reshape(*neck.params['shape'],3);z=V[...,2].mean(1)
    x=V[...,0].mean(1);y=V[...,1].mean(1);wx=np.ptp(V[...,0],axis=1)*.5;wy=np.ptp(V[...,1],axis=1)*.5
    interp=PchipInterpolator(z,np.column_stack((x,y,wx,wy)))
    ring=next(r for r in rimloops(shell.q) if np.mean(shell.v[r,1])>-60)
    a=shell.v[ring]
    xy0=a[:,:2]-[.8,-15.]
    theta=np.unwrap(np.arctan2(xy0[:,0]/19.7,-xy0[:,1]/27.9))
    t=np.arange(len(a))/len(a)*pi*2*np.sign(np.mean(np.diff(theta)))
    t+=np.mean(theta-t)
    P=[]
    for i,(weight,dz) in enumerate([(0.,2.),(.08,4.8),(.16,7.5),(.28,10.),(.49,13.),(.75,17.5),(.89,25.),(1.,31.8)]):
        zz=mix(a[:,2]-dz,985.2-dz,weight)
        tx,ty,u,w=interp(zz).T
        ang=mix(theta,t,.125+.82*weight)
        out=xy(tx+u*sin(ang),ty-w*cos(ang),zz)
        if i<4:
            out[:,:2]=mix(a[:,:2],out[:,:2],[.34,.6,.78,.93][i])
        P.append(out)
    for zz in [947.,939.,932.,925.]:
        x1,y1,w1,d1=interp(zz);P.append(xy(x1+w1*sin(t),y1-d1*cos(t),zz))
    append_band(shell,ring,P,899)
    finish(shell)
    shell.val('头部坐标',(shell.v-ANCHOR)/SCALE)
    b.parts.remove(neck)
def gather(h='curl',weld=True):
    m=Model.read(h);b=Model.read('body')
    for p in m.parts:
        p.v=p.v*SCALE+ANCHOR
        p.params['headpart']=True
    if weld:unify(m,b)
    # Return the exposed shirt edge and collar stand into the underside.
    for name,thick in [('Shirt',1.4),('Yoke',1.75)]:
        p=b.get(name)
        if name=='Yoke':
            Q=p.v.reshape(*p.params['shape'],3)
            t=ring_points(Q.shape[1],-pi)[None,:]
            # Monotone nested ellipses keep the folded underside clear.
            front=np.array([28.5,29.55,30.8,32.2,33.8,35.5,38.4,41.,43.,46.2])[:,None]
            back=Q[:,0,1,None]+5.
            Q[:,:,1]=-5.-np.where(cos(t)>0,front,back)*cos(t)
            layer(p,thick,side=np.broadcast_to([0.,0.,1.],p.v.shape))
            p.q[504:1008]=np.roll(p.q[504:1008],1,axis=1)
            p.uv[504:1008]=np.roll(p.uv[504:1008],1,axis=1)
        else:layer(p,thick)
        finish(p,steps=3)
    return Model(m,b)
def bodycolor(p):
    if p.params.get('headpart'):return color(p)
    return {'Jacket':(116,190,181),'Pocket':(140,203,193),'Buckle':(255,245,214),'Ribbon':(216,225,157),'Brass':(220,178,104),'Skirt':(79,80,71),'Legs':(245,207,174),'Hand':(249,213,179),'Neck':(249,213,179),'Collar':(251,249,230),'Shirt':(221,233,226),'Stand':(255,250,233),'Tie':(50,155,159),'Cape':(202,218,132)}.get(p.mat,(114,82,62))
def check(m,tag,doimg=True):
    m.save(tag);qcache(m,tag)
    if doimg:
        testmodel(m,tag+'up',(560,554),.496,(.008,0.,1.023),angles=[(0,0),(90,0),(180,0),(-42,8)],red=True,color=bodycolor,modes=['color'])
        testmodel(m,tag+'neck',(460,346),.17,(.0,-.025,.964),angles=[(0,0),(90,5),(180,0),(-33,-38)],red=True,color=bodycolor,modes=['color'])
        testmodel(m,tag+'all',(510,854),1.31,(0,0,.614),angles=[(0,0),(90,0),(180,0),(-40,0)],red=True,color=bodycolor,modes=['color'])
def red(m):
    return backs.backcheck(m,[(a,b) for a in range(0,360,30) for b in [0,24,-23]],specs=(750,.381,[.017,0.,1.071]))
if __name__=='__main__':check(gather(),'all1')
