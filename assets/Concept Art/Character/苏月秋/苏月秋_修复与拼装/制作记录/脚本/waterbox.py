from propslib import *
BASE='16 · 水彩盒底座';PANS='17 · 二十色水彩';LID='18 · 调色盖';HINGE='19 · 黄铜合页'
PIV=np.array([0.,0.,84.])
ANGLE=56.04
# Rows open as seen from the front of the painting kit.
SWATCH=[[245,228,202],[243,130,151],[192,107,182],[246,154,28],[117,178,69],[246,67,12],[66,151,215],[14,94,162],[197,42,24],[252,187,115],
       [55,42,36],[186,208,218],[255,191,8],[244,114,83],[82,128,34],[4,156,157],[21,49,128],[119,70,135],[122,111,41],[36,60,39]]
NAMES=['瓷白','蔷薇','丁香','金橙','嫩绿','朱红','天蓝','湖蓝','绯红','肤橙','墨黑','雾蓝灰','藤黄','珊瑚','草绿','孔雀绿','群青','紫藤','橄榄','深松绿']
def attach(m,p,rot=False):
    p.val('PaintCoord',p.v)
    if rot:
        p.v=p.v@matrix(0,ANGLE)+PIV
        p.params['hinge']=True
    p.params['sheet']='Paint'
    m.add(p)
    return p
def rim(n,g,m,src,wh,r,profile,ctr,k=4,a=7,b=4,**kw):
    P=[]
    for z,dx in profile:
        vv=perim(wh[0]+dx,wh[1]+dx,r+dx,k,a,b)
        P.append(np.c_[vv,np.full(len(vv),z)])
    p=closed_grid(n,g,m,src,np.stack(P),grid=(k//2,k+a),**kw)
    p.v+=ctr
    return p
def case(m):
    base=[(0,-14),(1.7,-7),(5.4,-2),(11.,0.),(70.,0.),(76.,-1.8),(79.,-5.),(79.,-26.),(76.,-31.),(69.,-32.),(44.,-32.),(40.,-35.)]
    lid=[(-68.,-15.),(-66.7,-7.),(-62.,-2.),(-57.,0),(-14.,0.),(-8.,-2.),(-5.,-5.),(-5.,-29.),(-9.,-34.),(-16.,-35.),(-39.,-35.),(-42.,-39.)]
    attach(m,rim('16 | 胡桃木槽框',BASE,'Walnut','a22 · 下盒框',[426.,169.],48.,base,np.array([0.,-176.,0.]),k=8,a=16,b=8,line=.78))
    attach(m,rim('18 | 上盖木框',LID,'Walnut','a27 · 上盖框',[426.,169.],48.,lid,np.array([0.,176.,0.]),k=8,a=16,b=8,line=.78),True)
    attach(m,slab('18 | 调色区 · 暖橙混色',LID,'Mixing','a27/53 · 原调色区',[0.,176.,-38.],[389.,132.,4.5],14.,2.,n=4,nu=12,nv=6,line=.31,density=1.32),True)
    attach(m,slab('16 | 瓷白底盘',BASE,'Porcelain','a34/35 · 盘底',[0.,-176.,43.],[392.,135.,4.3],13.,1.6,n=4,nu=12,nv=6,line=.24,density=1.05))
    # Raised seating lip closes the gap between the two wooden halves.
    a=perim(400.,143.,22.,8,19,11)
    outside=perim(405.8,148.8,27.8,8,19,11)
    normal=unit(outside-a)
    U=xy(normal[:,0],normal[:,1],0)
    v=xy(a[:,0],a[:,1]-176.,83.12)
    t=ring_points(12)
    P=v[:,None,:]+U[:,None]*spow(cos(t),.44)[None,:,None]*4.4+spow(sin(t),.46)[None,:,None]*[0,0,5.64]
    attach(m,gridpart('16 | 木框止口',BASE,'LipWood','a22/27 · 合盖内沿',P,True,True,line=.19,vs=lengths(np.vstack([v,v[0]]))))
def pans(m):
    for j in range(20):
        a,b=j%10,j//10
        x=(a-4.5)*77.6
        y=-101.5-b*126.
        # Independent pigment inserts sit on the raised enamel tray.
        profile=[(47.35,-2.7),(49.,0.),(68.,0.),(70.,-.9),(70.8,-2.2),(70.8,-3.65),(69.5,-4.9),(67.6,-5.2),(65.2,-5.35),(64.6,-6.4)]
        p=rim('17 | %02d '%(j+1)+NAMES[j],PANS,'PaintWell','a0–17 · 08 三视图第 %d 行第 %d 色'%(b+1,a+1),[37.9,58.3],10.2,profile,np.array([x,y,0.]),k=4,a=3,b=5,index=j,line=.2,density=1.64)
        p.params['center']=[x,y]
        attach(m,p)
def hinges(m):
    for sig in [-1,1]:
        x=sig*265.;post=side(sig)
        for islid in [False,True]:
            g=LID if islid else BASE
            prefix='上' if islid else '下'
            y=18.6 if islid else -18.6
            z=-3.25 if islid else 80.75
            wname='19 | '+prefix+'合页座'
            p=slab(wname+post,HINGE,'Hinge','a28/29 · 合页片',[x,y,z],[36.,6.65,2.1],3.8,1.5,n=2,nu=4,nv=2,line=.29,density=1.74)
            attach(m,p,islid)
            for r,(xx,w) in enumerate(([(0.,13.5)] if islid else [(-26.,9.8),(26.,9.8)])):
                f=slab('19 | '+prefix+'页舌'+str(r+1)+post,HINGE,'Hinge','a28/29 · 轴套接片',[x+xx,10.1 if islid else -10.1,z],[w,4.4,1.74],1.7,.66,n=2,nu=3,nv=2,line=.06,density=1.35)
                attach(m,f,islid)
            for j in [-1,1]:
                p=ellipsoid('19 | '+prefix+'铜钉 '+str(1 if j<0 else 2)+post,HINGE,'Rivet','a18–26 · 铆钉',[x+24.*j,y,z+1.78],[3.87,3.87,1.15],m=10,n=6,line=.18,density=2.2)
                attach(m,p,islid)
        for j,(a,b) in enumerate([(-38.,-15.2),(-14.4,14.4),(15.2,38.)]):
            pivot=0. if j==1 else 84.
            path=np.array([[x+a,0.,pivot,9.95],[x+a+.78,0.,pivot,10.73],[x+b-.78,0.,pivot,10.73],[x+b,0.,pivot,9.95]])
            p=tube('19 | 合页轴套 '+str(j+1)+post,HINGE,'Barrel','a28/29 · 轴套',path,width=[0.,1.,0.],n=0,m=16,line=.26,density=1.94)
            attach(m,p,j==1)
def box():
    m=Model()
    case(m);pans(m);hinges(m)
    return m
def simple(p):
    return dict(PaintWell=SWATCH[p.params.get('index',0)],Walnut=(132,65,32),Porcelain=(232,211,184),Mixing=(231,190,145),Rivet=(255,222,136),Barrel=(200,124,42)).get(p.mat,(185,117,49))
def shut(m,opening=0):
    g=Model()
    for p in m.parts:
        q=p.copy()
        if q.params.get('hinge'):q.v=(q.v-PIV)@matrix(0,180.-opening-ANGLE)+PIV
        g.add(q)
    return g
if __name__=='__main__':
    m=box();qcmodel(m,'water')
    pic(m,'water',angles=[(0,49),(90,6),(180,43),(-34,27)],sz=(594,398),ctr=(0.,-.042,.148),sc=.695,mode=simple,red=True)
    for a in [0,60,90,150]:
        g=shut(m,a);qcache(g,'shut'+str(a))
    pic(shut(m),'closed',angles=[(0,0),(90,0),(-30,12),(0,55)],sz=(580,290),ctr=(0.,-.17,.075),sc=.53,mode=simple,red=True)

