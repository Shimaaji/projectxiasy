from flow import *
from scipy.signal import find_peaks
def hit(scene,start,end):
    v=(end-start).astype('f')
    a=scene.run(start.astype('f'),unit(v),output=1)
    t=a['tfar']
    hit=start+np.minimum(t,1.e4)[:,None]*unit(v)
    hit[t>1.e4]=np.nan
    return hit
def radial(p,cent,ratio,levels,n=900):
    S,g=buildscene([p])
    angle=ring_points(n,-pi)
    Z,A=np.meshgrid(levels,angle,indexing='ij');zz=Z.ravel();a=A.ravel()
    end=xy(*cent,zz)
    rr=xy(sin(a),-cos(a)*ratio,0.)
    start=end+rr*270.
    v=hit(S,start,end)
    r=np.sum(((v-end)/[1.,ratio,1.])*xy(sin(a),-cos(a),0.),axis=1)
    return angle,r.reshape(len(levels),n)
def elevation(p,cent,scale,low,high,limit=None):
    V=p.v.copy();q=p.q
    x,y,z=V.T
    ang=np.arctan2((x-cent[0])/scale[0],(cent[1]-y)/scale[1])
    edge=np.unique(np.sort(np.c_[q.ravel(),np.roll(q,-1,axis=1).ravel()],axis=1),axis=0)
    j,k=edge.T
    valid=(z>low)&(z<high)
    if limit is not None:valid&=limit
    keep=valid[j]|valid[k];j=j[keep];k=k[keep]
    P=mix(V[j,None,:],V[k,None,:],seq(88)[None,:,None]).reshape(-1,3)
    x,y,z=P.T
    ang=np.arctan2((x-cent[0])/scale[0],(cent[1]-y)/scale[1])
    a=np.linspace(-pi,pi,181)
    curve=[]
    for r in a:
        I=abs((ang-r+pi)%(2*pi)-pi)<pi/167
        if I.any():curve.append(P[np.argmin(np.where(I,z,9999.))])
        else:curve.append([np.nan]*3)
    return a,np.array(curve)
def see():
    m=Model.read('shapes')
    for name,ctr,r,low,high,limit in [('Cape',[3.7,-8],[203.,106.],650,810,None),('Jacket',[.7,-16],[126,97],597,673,abs(m.get('Jacket').v[:,0])<150),('Skirt',[2,-16],[165,108],445,504,None)]:
        a,P=elevation(m.get(name),ctr,r,low,high,limit)
        if name=='Cape':print('cape',np.c_[np.degrees(a),P][90::3].round(1))
        print(name,'hem',np.round(P[::5,2],1))
    p=m.get('Skirt'); levels=[478.,497.,533.,576.,600.]
    ang,r=radial(p,[1.5,-15.],.665,levels)
    for rr in r:
        w=rr-gaussian_filter1d(rr,19,mode='wrap')
        k=find_peaks(-w,distance=25,prominence=2.2)[0]
        print('skirt minima',np.round(np.degrees(ang[k]),1))
        print('deviation',np.round(w[k],1))
    for key in ['Jacket','Cape','Collar','PocketL','BowL']:
        p=m.get(key)
        print(key)
        for k in np.unique(p.ids)[:4]:
            v=p.v[p.q[p.ids==k].ravel()]
            ev,W=np.linalg.eigh(np.cov(v.T));print(k,np.round(ev**.5,1),W[:,-1].round(2))
if __name__=='__main__':see()