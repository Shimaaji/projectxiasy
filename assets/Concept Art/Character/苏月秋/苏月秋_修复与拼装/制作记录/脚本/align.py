from meshlib import *
from render import Preview
import cv2
from scipy.ndimage import map_coordinates,gaussian_filter
def prefix(s):return ('high_' if s.isupper() else 'low_')+s.lower()
def high(s):
    d=np.load(D/(s+'high.npz'))
    return d['v'].astype(float)*1000.,d['tri'],d['uv'],d['n']
def rawdata(s):
    d=raw(s);return d['v']*1000.,d['tri'],None if s=='h' else d['uv'][d['loops']],None
def cache(s,angles=[0,90,180,-90],size=1350):
    if s.isupper():v,f,uv,n=high(s)
    else:v,f,uv,n=rawdata(s)
    r=Preview({0:(v/1000.,f,uv,n)},lambda k:tex(s))
    for a in angles:
        img,dep=r.draw(a,0,(size,size),1.08,(0,0,.5),mode='tex',shade=0.,depth=True)
        np.save(D/(prefix(s)+'-dep'+str(a)+'.npy'),dep*1000.)
        img.save(D/(prefix(s)+'-col'+str(a)+'.png'))
    r.close()
def transform(s):
    # first solve overall extents; do not assume same inferred side profile
    if s=='h':return np.array([1.048,1.0,1.]),np.array([0.,0.,0.])
    if s=='k':return np.array([1.02,1.,1.]),np.array([0.,0.,0.])
def field(s,ang):
    a=np.load(D/(prefix(s)+'-dep'+str(ang)+'.npy'))
    return a
def coords(x,z,n,scale=1080.):
    return np.stack([(.5+(500-z)/scale)*n-.5,(.5+x/scale)*n-.5],0)
def sample(f,x,z):
    return map_coordinates(f,coords(x,z,len(f)),order=1,mode='constant',cval=-3125.)
def report(s):
    for a in [0,90]:
        lo=field(s,a);hi=field(s.upper(),a);n=len(lo)
        for z in ([900,800,605,530,460,320,150] if s=='h' else [850,700,500,200,40]):
            out=[]
            for d in [lo,hi]:
                y=round((.5+(500-z)/1080)*n-.5);x=np.where(d[y]>-1000)[0]
                out+=[np.rint([(x.min()+.5-n/2)*1080/n,(x.max()+.5-n/2)*1080/n,d[y,x].max(),d[y,n//2],d[y,n//2+int(n*.075)]]).astype(int).tolist() if len(x) else '']
            print(s,a,z,*out)
if __name__=='__main__':
    for s in sys.argv[1]:
        cache(s)
        if s.isupper():report(s.lower())
