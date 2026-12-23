from parts import *
from align import field,sample
F='01 · 头颈';E='02 · 眉眼与笑容';H='03 · 头发';A='04 · 兔子发夹'
MID=8.45
def shell(m,lib):
    p=rawpart(lib,'h0','01 | 头型 · 耳与面部',F,'Face',1.15);p.v[:,0]+=MID
    for rim in rimloops(p.q):
        v=p.v[rim].copy()
        if v[:,2].mean()>600:
            # restore the missing crown inside the existing swept hair, low and rounded.
            c=np.array([0.,22.,945.])
            rows=[]
            for k in [.16,.36,.57,.77,.90]:
                w=mix(v,c,k)
                w[:,2]=v[:,2]+(c[2]-v[:,2])*np.sin(k*pi*.5)
                rows.append(w)
            end=append_band(p,rim,rows,701);capgrid(p,end,702,rise=1.,axis=[0.,0.,1.])
        else:
            # Original neck aperture rolls over inward. The neck extends inside the rim.
            w=v.copy();w[:,1]+=(w[:,1]+12.)*-.09;w[:,0]*=.91;w[:,2]+=5.4
            w2=w.copy();w2[:,2]+=14.;w2[:,1]=(w[:,1]+12)*.88-12;w2[:,0]*=.86
            append_band(p,rim,[w,w2],703)
    finish(p);resmooth(p,4)
    x,y,z=p.v.T
    # Mid-face depth only, attenuation before the lashes, lips, cheeks and chin.
    f=field('H',0)
    a=sample(f,x-9.,z);b=sample(f,-x-9.,z)
    target=-(a+b)/2.0
    fade=ease(485,506,z)*ease(584,549,z)*ease(-130,-189,y)*ease(135,68,abs(x))
    delta=np.clip(target-y,-12,16)*fade
    M=adjmat(p.v,p.q)
    for _ in range(3):delta=.65*delta+.35*(M@delta)
    before=p.v.copy()
    p.v[:,1]+=.64*delta
    # Slight rounding of the nasal ridge and the skin outside the eyelid rim.
    mask=ease(-210,-246,y)*ease(31,8,abs(x))*gauss(z,533,18)
    relax(p,mask,steps=2,amount=.19,edges=0)
    # The forehead layer sits below the top parting.
    x,y,z=p.v.T
    shrink=ease(726,880,z)
    p.v[:,0]*=1-.035*shrink;p.v[:,1]+=(20-y)*.080*shrink
    # Mild taper of the lower temple, never move the lips or the ears with it
    p.v[:,0]*=1-.018*gauss(z,518,59)*ease(70,158,abs(x))*ease(-12,-121,y)
    p.val('面中深度调整',p.v[:,1]-before[:,1])
    finish(p)
    m.add(p)
def eyeheight(x,z,channel=0):
    dx=x-100.
    return -196.5+.344*dx+.0037*dx**2+.0075*(z-597.)**2-channel
def eyes(m,lib):
    # independent lens, sclera and lash strips at the original eye corners
    for sig in [1,-1]:
        suffix=side(sig)
        lash=rawpart(lib,'h7' if sig==1 else 'h6','02 | 上睫与眼尾'+suffix,E,'Lash',.16)
        lash.v[:,0]+=MID
        lash.v[:,1]-=1.25
        m.add(lash)
        x,z=np.meshgrid(np.linspace(45.,165.,37),np.linspace(560.,640.,29))
        P=xy(x,eyeheight(x,z)+ease(144,166,x)*(7.8+21*ease(596,555,z)),z)
        p=gridpart('02 | 眼白'+suffix,E,'Sclera','H · 眼线定位与浅眼窝',P,False,line=0)
        p.axis((0,-1,0));p.uv2['draw']=p.uv.copy()
        if sig<0:p=p.mirror(p.name)
        m.add(p)
        theta=ring_points(56)[None,:]
        r=np.r_[.055,.21,.4,.61,.81,.94,.985,1.][:,None]
        x=95.+30.5*cos(theta)*r;z=597.8+32.6*sin(theta)*r
        P=xy(x,eyeheight(x,z,1.12+1.4*(1-r*r)),z)
        p=gridpart('02 | 榛绿虹膜'+suffix,E,'Iris','H · 橄榄虹膜与瞳孔',P,True,line=0)
        p.axis((0,-1,0))
        capgrid(p,min(rimloops(p.q),key=lambda g:np.ptp(p.v[g,0])),92)
        p.uv2['draw']=((p.v[p.q][:,:,[0,2]]-[95.,597.8])/[61,65.2])+.5
        if sig<0:p=p.mirror(p.name)
        m.add(p)
        # creases and brows follow the head rather than the image plane
        line=[[57,-220.,676,1.05,1.4],[68,-222.,683,3.4,2.2],[92,-220.2,687.6,5.1,2.4],[122,-210.3,685.3,4.5,2.8],[147,-200.4,681.1,2.7,1.8],[162,-191.5,677.4,.35,.4]]
        b=tube('02 | 细眉'+suffix,E,'Brow','h31/32 · 贴额',line,width=(0.,0.,1.),m=8,n=21,line=.07)
        if sig<0:b=b.mirror(b.name)
        m.add(b)
        line=[[62,-214,622,.18],[79,-213.6,636,.85],[104,-205.,642,1.0],[125,-197.3,640,.8],[144,-187.8,634,.18]]
        b=tube('02 | 双眼皮'+suffix,E,'Lid','h29/30 · 眼褶',line,width=(0.,0.,1.),m=6,n=22,line=0)
        if sig<0:b=b.mirror(b.name)
        m.add(b)
        line=[[61,-200.5,576,.17],[72,-203.5,573,.58],[96,-196.5,572,.85],[119,-186.0,571,.83],[139,-177.,572.5,.45],[149,-164.3,577,.19]]
        p=tube('02 | 下眼缘'+suffix,E,'Lid','H · 下睑',line,width=(0.,0.,1.),m=6,n=23,line=0)
        if sig<0:p=p.mirror(p.name)
        m.add(p)
def smile(m,lib):
    # retain Tripo's recessed mouth. Fit the upper teeth just behind the lip.
    for i,n,mat in [('h15','02 | 上齿','Teeth'),('h27','02 | 舌面','Tongue')]:
        p=rawpart(lib,i,n,E,mat,0)
        p.v[:,0]+=MID
        if i=='h15':
            x,y,z=p.v.T
            z-=ease(-170,-215,y)*ease(494,481,z)*4.4
        m.add(p)
    line=[[-43.5,-217.5,484.6,.25],[-38,-222.5,483.7,1.4],[-30,-229,483.2,1.25],[-17,-234,482,.92],[0,-234.,481.5,.72],[17,-234,482.,.92],[30,-229,483.2,1.25],[38,-222.5,483.7,1.4],[43.5,-217.5,484.6,.25]]
    p=tube('02 | 微笑唇线',E,'LipLine','H · 口角',line,width=(0.,0.,1.),m=6,n=41,line=0)
    m.add(p)
def face():
    lib=Model.read('h2');m=Model();shell(m,lib);eyes(m,lib);smile(m,lib)
    return m
def basic(p):
    return dict(Face=(252,207,184),Lash=(68,41,32),Iris=(107,100,55),Lid=(194,114,88),Teeth=(255,247,226),Sclera=(255,248,235),Brow=(175,126,94),Tongue=(224,128,103),LipLine=(125,50,34),Hair=(222,181,152),PinIvory=(253,237,215),PinPink=(248,148,122),PinBrown=(137,73,42),PinBlush=(239,126,105),PinMetal=(152,115,72)).get(p.mat,(206,148,122))
def shot(m,t,ctr=(0.,-.075,.598),sc=.49,sz=(550,475),angles=[(0,0),(35,0),(75,0),(-39,-22)],shade=.55):
    pic(m,t,angles=angles,sz=sz,ctr=ctr,sc=sc,mode=basic,red=False,shade=shade)
if __name__=='__main__':
    m=face();qcmodel(m,'face');check(m.parts[0],True);shot(m,'face')

