from boards import *
import cv2,subprocess,imageio_ffmpeg
from concurrent.futures import ThreadPoolExecutor
VR=D/os.environ.get('SYQ_ORBIT','orbit')
VIDEO=P/'00_苏月秋_全身面部与试背_360度.mp4'
def paper():
    a=Image.new('RGB',(2560,1440),BG)
    rect(a,(806,0,1770,1439),'#eee8df')
    rect(a,(47,48,53,103),GOLD)
    lit(a,(83,73),'苏月秋',51,690,INK,1)
    lit(a,(279,80),'校服',27,500,DIM)
    lit(a,(856,79),'发型与五官',39,650,INK,1)
    lit(a,(1722,80),'PORTRAIT',25,480,GOLD,3,'rm')
    lit(a,(1821,79),'书包试背',39,650,INK,1)
    lit(a,(2512,80),'FITTING',25,480,GOLD,3,'rm')
    for x,w in [(853,868),(1821,688)]:line(a,x,138,w)
    for i,c in enumerate(PAL):spot(a,869+i*36,1356,10,c)
    lit(a,(1720,1359),'苏月秋    /    SU YUEQIU',24,600,PINE,0,'rm')
    lit(a,(2165,1316),'肩带顺袖窿绕至包底',29,510,PINE,0,'mm')
    lit(a,(2165,1365),'静态试背   ·   后侧起始',23,430,DIM,0,'mm')
    return a
BOXES=[(31,102,746,1304),(808,180,960,1050),(1774,313,782,896)]
def composite(i):
    a=base.copy()
    for (tag,box) in zip(['full','face','bag'],BOXES):
        im=Image.open(VR/(tag+str(i).zfill(3)+'.png'))
        w,h=im.size;l,t,r,b=im.getbbox()
        if tag=='full':assert min(l,t,w-r,h-b)>2,(tag,i,l,t,r,b,w,h)
        if tag=='face':
            # Shoulder fabric can extend off the lower edge of the portrait.
            left,top,right,_=im.crop((0,0,w,int(.83*h))).getbbox()
            assert min(left,top,w-right)>1,(tag,i,left,top,right,w,h)
        if tag=='bag':assert min(l,t,w-r)>1,(tag,i,l,t,r,b,w,h)
        put(a,im,*box)
    # Only the camera turns. Its azimuth is indicated in the heading.
    t=math.radians(i-90)
    draw=ImageDraw.Draw(a)
    draw.ellipse((569,45,635,111),outline='#D8D2C6',width=4)
    draw.arc((569,45,635,111),-90,i-90,fill=GOLD,width=4)
    spot(a,602+33*math.cos(t),78+33*math.sin(t),6,GOLD)
    lit(a,(665,79),str(i).zfill(3)+'°',36,530,PINE,3)
    return a
base=paper()
def sample():
    for f in [0,37,90]:
        im=composite(f)
        im.thumbnail((1152,648));im.save(D/('orbit'+str(f)+'.jpg'),quality=95)
def movie():
    exe=imageio_ffmpeg.get_ffmpeg_exe()
    args=[exe,'-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','2560x1440','-framerate','24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','15','-preset','medium','-g','24','-threads','7','-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-movflags','+faststart','-frames:v','360',str(D/'syq.mp4')]
    p=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        with ThreadPoolExecutor(3) as e:
            for first in range(0,360,9):
                for a in e.map(composite,range(first,first+9)):p.stdin.write(a.tobytes())
                if first%45==0:print('frame',first,flush=True)
    finally:p.stdin.close()
    assert p.wait()==0
    shutil.copy2(D/'syq.mp4',VIDEO)
def verify():
    n,seconds=imageio_ffmpeg.count_frames_and_secs(str(VIDEO));assert n==360 and seconds==15.
    clip=imageio_ffmpeg.read_frames(str(VIDEO),pix_fmt='rgb24',output_params=['-vf','scale=640:360'])
    meta=next(clip)
    assert tuple(meta['source_size'])==(2560,1440)
    samples=[];step=[];color=[]
    for i,frame in enumerate(clip):
        a=Image.frombytes('RGB',tuple(meta['size']),frame)
        if i in (0,19,45,62,90,121,143,170,180,205,225,251,270,304,334,359):samples.append(a)
        ar=np.asarray(a,dtype='f')[:,:,1]
        if i:step.append([float(abs(ar[:,x:y]-prev[:,x:y]).mean()) for x,y in [(0,200),(204,441),(446,640)]])
        else:initial=ar
        prev=ar
        color.append(np.mean(ar,axis=(0,1)))
    step.append([float(abs(initial[:,x:y]-prev[:,x:y]).mean()) for x,y in [(0,200),(204,441),(446,640)]])
    log=dict(frames=i+1,duration=seconds,meta=meta,camera_only=True,step_min=np.min(step,0),step_max=np.max(step,0),step=step)
    assert i==359 and min(log['step_min'])>.11,log['step_min']
    grid(samples,4,gap=3).save(C/'转台抽帧.jpg',quality=95,subsampling=0)
    savejson(C/'转台校验.json',log)
    print('validated',i+1,seconds,log['step_min'],log['step_max'])
if __name__=='__main__':
    for k in sys.argv[1:]:globals()[k]()
