from plates import *
from PIL import ImageColor
import imageio_ffmpeg,subprocess
def strip():
    im=Image.new('RGBA',(2304,1440),(0,0,0,0))
    d=ImageDraw.Draw(im)
    d.line([(869,44),(869,1396)],'#D1DEDB',2)
    word(im,(53,76),'林雪歌',46,LUX,590,'serif',spacing=6)
    word(im,(55,129),'基础校服',23,MID,470,spacing=6)
    return im
def dial(i):
    im=Image.new('RGBA',(520,260),(0,)*4)
    d=ImageDraw.Draw(im);r=64
    d.ellipse((22,56,150,184),outline=PALE,width=5)
    d.arc((22,56,150,184),-90,i-90,TEAL,5)
    t=np.deg2rad(i-90.);x,y=86+r*np.cos(t),120+r*np.sin(t)
    d.ellipse((x-8,y-8,x+8,y+8),TEAL)
    flake(im,(86,120),36,MID,4)
    word(im,(185,118),str(i).zfill(3)+'°',55,MID,400,'number')
    return im.resize((260,130),Image.Resampling.LANCZOS)
def example():
    im=Image.new('RGB',(2304,1440),(247,249,248))
    put(im,Image.open(TURN/'全身000.png'),(8,0,862,1440))
    put(im,Image.open(TURN/'头像000.png'),(878,0,2296,1440))
    l=strip();im.paste(l,(0,0),l);d=dial(0);im.paste(d,(39,1279),d)
    save(im,'turn_test.jpg',C)
def movie():
    exe=imageio_ffmpeg.get_ffmpeg_exe()
    for tag in ['全身','头像']:
        assert all((TURN/(tag+str(i).zfill(3)+'.png')).stat().st_size>30000 for i in range(360))
    png=TURN/'mark.png';strip().save(png)
    dest=P/'00_林雪歌_双视角转台.mp4'
    args=[exe,'-y','-hide_banner','-loglevel','error','-framerate','24','-i',str(TURN/'全身%03d.png'),'-framerate','24','-i',str(TURN/'头像%03d.png'),'-i',str(png),'-f','rawvideo','-pix_fmt','rgba','-s','260x130','-framerate','24','-i','pipe:0',
      '-filter_complex','[0:v]scale=854:1440:flags=lanczos,setsar=1,format=rgb24,pad=2304:1440:8:0:color=0xF7F9F8[left];[1:v]scale=1418:1440:flags=lanczos,format=rgb24[right];[left][right]overlay=878:0:format=rgb[base];[base][2:v]overlay=0:0:format=rgb[labels];[labels][3:v]overlay=39:1279:shortest=1:format=rgb,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]',
      '-map','[v]','-an','-c:v','libx264','-crf','15','-preset','medium','-g','24','-threads','7','-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-movflags','+faststart','-frames:v','360',str(dest)]
    p=subprocess.Popen(args,stdin=subprocess.PIPE)
    for i in range(360):p.stdin.write(dial(i).tobytes())
    p.stdin.close();assert p.wait()==0
    print('size',dest.stat().st_size)
    print('validation',imageio_ffmpeg.count_frames_and_secs(str(dest)))
    r=imageio_ffmpeg.read_frames(str(dest),pix_fmt='rgb24',output_params=['-vf','scale=576:360'])
    meta=next(r);print(meta)
    samples=[];bounds=[];step=[]
    for i,frame in enumerate(r):
        im=Image.frombytes('RGB',tuple(meta['size']),frame)
        if i in [0,19,37,59,75,90,123,144,165,180,217,236,272,304,328,359]:samples.append(im)
        ar=np.array(im)[:,:,1].astype(float)
        bounds.append([float(np.min(ar[:3])),float(np.min(ar[-4:,:215])),float(np.min(ar[:265,223:226])),float(np.min(ar[:265,-3:]))])
        if i:step.append(float(np.mean(abs(ar-old))))
        else:first=ar.copy()
        old=ar
    step.append(float(np.mean(abs(first-old))))
    a=np.array(bounds)
    print(i+1,'min green of margin',a.min(0),'step',np.percentile(step,[0,25,75,100]))
    assert i==359 and np.min(step)>.11
    (C/'movie.json').write_text(json.dumps(dict(width=2304,height=1440,fps=24,frames=i+1,mode='orbit',degrees=np.arange(360).tolist(),green_margin_min=a.min(0).tolist(),motion=step),indent=1),'utf8')
    grid(samples,4,gap=3).save(C/'turn_qc.jpg',quality=95,subsampling=0)
if __name__=='__main__':example();movie()