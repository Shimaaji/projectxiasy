from reel import *
import cv2
cv2.setNumThreads(1)
def audit(k):
    path=P/FILES[k]
    count=620 if k=='main'else 1240
    cap=cv2.VideoCapture(str(path))
    assert cap.isOpened()and abs(cap.get(cv2.CAP_PROP_FPS)-30.)<.01
    ix=0;prev=None;diff=[];extras=[1,27,88,105,113,118,186,190,194,197,204,210,237,275,306,321,345,358,366,373,393,410,416,439,465,478,499,512,539,555,566,586,603,619,620]
    use=set((f-1)*count//620 for f in extras)|{count-1}
    if k=='detail':use|={int((f-.5)*2) for f in [90,305,341,396,541,584]}
    folder=D/('check_'+k);folder.mkdir(exist_ok=True)
    audit={}
    while True:
        ok,a=cap.read()
        if not ok:break
        assert a is not None and a.shape==(1080,1920,3)
        tri=cv2.resize(a[135:971,42:-42],(459,209),interpolation=cv2.INTER_AREA)
        assert tri.std()>6. and tri.mean()>70.
        if prev is not None:diff.append(float(cv2.absdiff(tri,prev).mean()))
        prev=tri
        if ix in use:
            f=1+ix*(620/count)
            pic=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB))
            pic.save(folder/(str(f)+'.jpg'),quality=97,subsampling=0)
            if f in [1.,194.,345.,410.,539.,619.,541.5,620.5]:
                true=np.asarray(shot((k,ix))[0],dtype=np.float32)
                mse=((np.asarray(pic)-true)**2).mean()
                audit[str(f)]=float(20*np.log10(255/np.sqrt(mse)))
        ix+=1
    cap.release()
    assert count==ix and min(audit.values())>=30.
    v=np.asarray(diff)
    marge=np.min(js(D/(k+'_margins.json')),axis=0)
    if k=='main':assert marge.min()>15
    cuts=set((x-1)*count//620 for x in SPANS[1:-1])
    m=sorted([(round(float(x),3),1.+(i+1)*620/count)for i,x in enumerate(v)if i+1 not in cuts],reverse=True)
    dec=dict(path=path.name,sha256=sha(path),decoded_frames=count,width=1920,height=1080,fps=30,seconds=count/30.,frame_increment=620./count,min_native_margins_ltrb=marge.tolist(),PSNR_rgb_dB=audit,largest_motion_excluding_cuts=m[:8],min_decoded_frame_change=float(v.min()))
    print(path.name,count,np.round(list(audit.values()),2),m[:3],round(v.min(),5),flush=True)
    return dec
if __name__=='__main__':savejson(A/'视频核对.json',{k:audit(k)for k in FILES})
