from ink import *
from flow import *
def newfoot(m):
    for ext,sgn in [('.L',1.),('.R',-1.)]:
        def get(k):return m.get('08 | '+k+ext)
        def fit(p,G):
            n=G.shape[0]*G.shape[1]
            D=G.reshape(-1,3)*[sgn,1,1]-p.v[:n]
            p.v[:n]+=D;p.v[n:]+=D
        def tongue(x,s,strap=False):
            top=PchipInterpolator([0.,.14,.32,.56,.77,1.],[45.8,49.8,53.3,58.7,68.7,81.])
            edge=PchipInterpolator([0.,.14,.32,.56,.77,1.],[29.,31.7,35.5,40.3,44.,46.3])
            y=-66.+41.45*s+(.45+(s**2)*8.7)*x*x
            z=top(s)-(top(s)-edge(s))*(.79*x*x+.21*x**4)
            X=96.75+(26.7-2.86*s)*x
            if strap:
                y+=-1.01+.56*x*x
                X+=x*3.98
                z+=2.88+2.14*x**2-12.1*x**4
            return xy(X,y,z)
        p=get('鞋舌')
        fit(p,tongue(seq(25)[None,:]*2.-1.,seq(14)[:,None]))
        p=get('横皮带')
        fit(p,tongue(seq(29)[None,:]*2.-1.,.233+.445*seq(8)[:,None],True))
        p=get('乐福鞋面')
        n,k=p.params['shape'];v=p.v.reshape(n,k,3)
        t=ring_points(k)
        # Raise the throat only where the heel counter meets the vamp.
        h0=v[12,:,2]
        y=v[12,:,1]
        goal=PchipInterpolator([-42,-31,-11,1,19,48,54],[55.1,51.1,49.,52.1,61.,76.,78.])(y)
        delta=goal-h0
        s=np.array([0,0,.02,.054,.11,.205,.35,.49,.63,.762,.89,.97,1.,1.,1.,1.,.94,.8,.5,.15,.03])[:,None]
        v[:,:,2]+=delta*s
        # A rolled return and subtle rim. Ease the outward slope at the toe.
        t=t[None,:]
        edge=xy(sin(t),-cos(t),0.)*[sgn,1.,1.]
        v+=edge*(gauss((np.arange(n)[:,None]-10.)/1.4)*1.14*ease(.92,.4,cos(t)))[:,:,None]
        v+=edge*(ease(.21,.93,cos(t))*np.array([0,.14,.62,1.36,1.89,2.08,2.19,1.83,1.15,.79,.46,.18,0.,0.,0.,0.,0.,0.,0.,0.,0.])[:,None])[:,:,None]
        v[:,:,2]+=ease(.59,.97,cos(t))*gauss((np.arange(n)[:,None]-5.45)/3.)*3.51
        p=get('鞋头围缝')
        n1,k1=p.params['shape']
        # Constrain the ends into the upper. Follow the shoe surface along the entire piping.
        C=[]
        a=seq(n1)
        for j,theta in enumerate((a*2.-1.)*1.16):
            w=ease(.12,1.13,abs(theta))
            row=5.14+1.11*w
            u=(theta/(2.*pi)%1.)*k
            def lin(l):return mix(v[l,int(u)%k],v[l,(int(u)+1)%k],u%1.)
            pt=mix(lin(int(row)),lin(int(row)+1),row%1.)
            d=pt-mix(lin(int(row)-1),lin(int(row)),row%1.)
            lateral=(v[int(row),(int(u)+1)%k]-v[int(row),int(u)%k])
            N=unit(np.cross(lateral,d))*sgn
            C.append(pt+N*(.42-1.66*ease(.961,1,abs(theta))))
        C=np.asarray(C)
        A,U,V=frames(C,[0.,0.,1.])
        W=1.14-.39*ease(.34,.50,abs(seq(n1)-.5))
        ang=ring_points(k1,-pi/2)
        if sgn<0:V*=-1
        P=C[:,None,:]+(cos(ang)[None,:,None]*U[:,None,:]+sin(ang)[None,:,None]*V[:,None,:])*W[:,None,None]
        p.v[:n1*k1]=P.reshape(-1,3);p.v[-2:]=C[[0,-1]]
        p=get('曲底与后跟')
        x,y,z=p.v.T
        z+=ease(1.,3.15,z)*ease(-93.,-121.,y)*1.1
        y-=ease(0,19,z)*ease(38,65,y)*1.8
        # Avoid a nearly straight angle where the front and heel sections close.
        x[[5,17,929,941]]+=sgn*np.array([.105,-.105,.195,-.195])
        p=get('后提环')
        x,y,z=p.v.T
        y-=ease(77,56,z)*4.9+ease(79.,101.,z)*1.1
        z-=ease(80.,100.,z)*1.
    return m
def check():
    from ink import game_model,frameset
    m=newfoot(game_model())
    qcache(m,'shfit')
    frameset(m,'shoe_fit',[0,90,(-42,21),(145,11)],(568,396),(.093,-.028,.065),.154,shade=.31,aa=2,subset=lambda p:p.v[:,0].mean()>20 or p.mat=='Legs')
if __name__=='__main__':check()
