"""Encode original rendered sequences and read every encoded frame back for QC."""
from delivery_h import *
import subprocess as sp
from imageio_ffmpeg import get_ffmpeg_exe,read_frames
from PIL import Image
from pathlib import Path
FF=get_ffmpeg_exe()
CWD=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
filenames=['01_托腮与微露齿.mp4','02_转身正背面.mp4','03_衣发摆动对比.mp4','04_抬手全身竖版.mp4','05_眉眼与微笑近景.mp4']
M='drawbox=x={}:y=0:w=2:h=ih:color=0xd4cfc1:t=fill'
A='[0:v]scale=844:1500:flags=lanczos,setsar=1,pad=848:1500:0:0:0xf5f3ee[left];[left][1:v]hstack=inputs=2,'+M.format(845)
B='[0:v][1:v]hstack=inputs=2,'+M.format(959)
C="[0:v][1:v]hstack=inputs=2,pad=2080:1168:0:88:color=0x29372e,"+M.format(1039)
for x,chin,lat in [(40,'关闭摆动','01     /     OFF'),(1080,'开启摆动','02     /     ON')]:
 C+=",drawtext=fontfile=msyh.ttc:text='"+chin+"':fontsize=34:fontcolor=0xfcf7e9:x="+str(x)+":y=26,drawtext=fontfile=msyh.ttc:text='"+lat+"':fontsize=19:fontcolor=0xd4c192:x="+str(x+826)+":y=36"
entries=[(137,['G/act','G/glance'],A,(2048,1500)),(144,['T/step','T/retour'],B,(1920,1664)),(144,['T/silk_off','T/silk'],C,(2080,1168)),(137,['G/act'],'[0:v]null',(1080,1920)),(137,['G/glance'],'[0:v]null',(1200,1500))]
def encode(j):
 n,inputs,filt,wh=entries[j]
 out=FILM/filenames[j];out.parent.mkdir(exist_ok=True,parents=True)
 cmd=[FF,'-hide_banner','-loglevel','error','-nostdin','-y']
 for k in inputs:
  base=TMP/'renders'/k
  assert all((base/f'{i:04d}.png').exists()for i in range(1,n+1)),k
  cmd+=['-threads','3','-framerate','30','-start_number','1','-i',str(base/'%04d.png')]
 cmd+=['-filter_complex_threads','4','-filter_complex',filt+',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[out]','-map','[out]','-frames:v',str(n),'-an','-c:v','libx264','-threads','6','-profile:v','high','-crf','14','-preset','medium','-g','30','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
 sp.run(cmd,cwd=CWD,check=True)
 print('Saved',out,flush=True)
def qc(j):
 n,inputs,_,wh=entries[j];path=FILM/filenames[j];gen=read_frames(str(path),pix_fmt='rgb24',input_params=['-threads','3'])
 meta=next(gen)
 assert meta['fps']==30. and meta['size']==wh and meta['codec']=='h264',meta
 s=[];matches=[];last=None;fps=meta['fps']
 for i,v in enumerate(gen,1):
  pix=np.frombuffer(v,np.uint8).reshape(wh[1],wh[0],3)
  prev=pix[::8,::8,:].astype(float)
  if last is not None:s.append(float(np.abs(prev-last).mean()))
  last=prev
  if i in (1,19,42,70,76,94,111,n):
   # Compare each decoded panel, full size. Scaled-down panel at left in the double gesture has a separate full-size master check.
   vals=[]
   for q,name in enumerate(inputs):
    if j==0 and q==0:continue
    ref=np.array(Image.open(TMP/'renders'/name/f'{i:04d}.png').convert('RGB'))
    H,W=ref.shape[:2]
    x=0 if q==0 else wh[0]-W
    loc=pix[-H:,x:x+W,:];d=abs(loc[:,3:-3].astype('i')-ref[:,3:-3])
    vals.append(round(float(d.mean()),4))
   matches.append([i,vals])
 assert i==n and max(max(t[1])for t in matches)<3.,(i,matches)
 result=dict(file=path.name,codec=meta['codec'],fps=fps,frames=i,size=wh,bytes=path.stat().st_size,sha256=sha(path),duration=i/fps,decoded_error_RGB8=matches,frame_difference_range=[min(s),max(s)],peak_frame=int(np.argmax(s))+2)
 print(result,flush=True)
 writej(TMP/f'reel{j+1}.json',result)
if __name__=='__main__':
 items=[int(a)-1 for a in sys.argv[1:]if a.isnumeric()]or range(len(entries))
 for j in items:
  if 'read' not in sys.argv:encode(j)
  qc(j)
