"""Join clean Cycles passes at the scene rate. Labels are outside the two live images."""
from catalog_i import *
import sys,math,subprocess,os,json
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
FONT=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
TMP=stage()
OUT=release()/'预览'
SHOW={'walk':96,'run':100,'stop':118,'cut':97,'link':207}
DETAIL={'walk':'左脚落跟   /   右脚通过   /   前掌蹬地','run':'屈膝承重   /   后蹬   /   腾空','stop':'制动   /   脚跟换向   /   重心回稳','cut':'右脚制动   /   左转约 90°   /   续跑','link':'从步行提速   /   进入跑步   /   急停回身'}
def ff(args):
 cmd=[FF,'-y','-loglevel','error','-hide_banner','-nostdin','-filter_complex_threads','2']+list(map(str,args))
 subprocess.run(cmd,cwd=str(FONT),check=True)
def input_seq(file,first=1,rate=30):
 return ['-threads',2,'-framerate',rate,'-start_number',first,'-i',file]
def txt(label,x,y,size=28,col='0xe6e9e0',font='msyh'):
 return "drawtext=fontfile='%s.ttc':text='%s':fontcolor=%s:fontsize=%d:x=%s:y=%s:fix_bounds=1"%(font,label,col,size,x,y)
def box(x,y,w,h,color):
 return f'drawbox=x={x}:y={y}:w={w}:h={h}:color={color}:t=fill'
def counter(e):
 return r'%{eif\:'+e+r'\:d\:3}'
def config(h,k,mode,aux=''):
 compare=mode=='proof';fixed=mode=='W'
 num=TAG[k][:2];name=CN[k];duration=SHOW[k]
 desc='左侧看后发   /   右侧看裙褶' if mode=='RS' else DETAIL[k]
 if compare:
  desc={'sleeve':'后摆的袖子与发束','hem':'抬膝时的裙褶内层','pivot':'制动与回身的惯性'}[aux]
 e='n+1'
 if compare:e='floor(n/2)+'+str(33 if aux=='pivot'else 1)
 elif k in ['walk','run']:e='mod(n\\,'+str(NFR[k]-1)+')+1'
 left='定机位' if fixed else '修正对照' if compare else '衣发近景' if mode=='RS' else '双视角'
 font='msyhbd';t=h+16
 commands=[f'pad=1920:{h+96}:0:0:color=0x172c27',box(0,h,1920,2,'0x879788'),
    box(43,h+31,5,35,'0xe9c37c'),
    txt('顾安涯',67,h+30,32,'0xe7dcb7',font),
    txt(num,229,h+33,25,'0xe7be73',font),
    txt(name,291,h+30,32,'0xfffcf4',font),
    txt(desc,760,h+36,23,'0xc6d0c6'),
    txt(left,1433,h+34,24,'0xe6e9df'),
    box(1575,h+32,1,34,'0x6c8074'),
    txt('0.5 ×' if compare else '1.0 ×',1611,h+34,25,'0xe6e9df'),
    txt('F  '+counter(e),1757,h+33,26,'0xe9cd92',font)]
 if not fixed:
  commands.append(box(959,0,2,h,'0xdddcd4'))
 if compare:
  for x,v in [(30,'H    原绑定直接套用'),(990,'I    修正后')]:
   commands.extend([box(x,22,256 if x==30 else 157,51,'0x172c27@0.94'),txt(v,x+14,32,23,'0xf8f2df',font)])
 return ','.join(commands)
def render(k,mode='AB',aux='',check=False):
 name=f'{k}_{mode}{aux}'
 n=SHOW[k];files=TMP/'rush'/k
 args=[]
 if mode=='AB':
  h=1112
  for p in mode:args+=input_seq(files/(p+'_%04d.png'),1)
  before='[0:v][1:v]hstack=inputs=2:shortest=1'
 elif mode=='W':
  h=568;args+=input_seq(files/'W_%04d.png')
  before='[0:v]scale=1920:568:flags=lanczos'
 elif mode=='RS':
  h=1056;files=TMP/'orbit'/k
  for m in 'RS':args+=input_seq(files/(m+'_%04d.png'))
  before='[0:v][1:v]hstack=inputs=2:shortest=1'
 elif mode=='proof':
  h=892;first=33 if aux=='pivot'else 1;n=114 if first==33 else 40
  for p in ('H','I'):args+=input_seq(TMP/'proof'/p/k/(aux+'_%04d.png'),first,15)
  before='[0:v][1:v]hstack=inputs=2:shortest=1,tpad=stop_mode=clone:stop_duration=0.1,fps=30'
 else:raise KeyError(mode)
 root=TMP/'mix';root.mkdir(exist_ok=True,parents=True);OUT.mkdir(exist_ok=True,parents=True)
 prefix=before+',format=rgb24,'+config(h,k,mode,aux)
 if check:
  ff([*args,'-filter_complex',prefix+'[v]','-map','[v]','-frames:v',1,root/(name+'.png')])
 else:
  suffix=',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]'
  file=OUT/(TAG[k]+'.mp4')if mode=='AB'else root/(name+'.mp4')
  ff([*args,'-filter_complex',prefix+suffix,'-map','[v]','-frames:v',n,'-r',30,'-an','-c:v','libx264','-preset','fast','-crf',15,'-threads',4,
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',file])
  count=imageio_ffmpeg.count_frames_and_secs(str(file))[0]
  if count!=n:raise ValueError((file,count,n))
  print(name,file.name,file.stat().st_size,flush=True)
def join(paths,name,turns=1):
 seq=TMP/'mix'/(name+'.txt')
 seq.write_text(''.join("file '"+p.resolve().as_posix()+"'\nduration %.9f\n"%(imageio_ffmpeg.count_frames_and_secs(str(p))[0]/30.)for p in list(paths)*turns),encoding='utf-8')
 file=OUT/(name+'.mp4')
 ff(['-f','concat','-safe','0','-i',seq,'-an','-c','copy','-movflags','+faststart',file])
 expected=sum(imageio_ffmpeg.count_frames_and_secs(str(a))[0]for a in paths)*turns
 assert imageio_ffmpeg.count_frames_and_secs(str(file))[0]==expected
 print('joined',file,flush=True)
def main(items):
 for s in items:
  if s=='demo':
   for k in KEYS:render(k)
  elif s=='orbit':
   for k in ['link','cut']:render(k,'RS')
   join([TMP/'mix'/(k+'_RS.mp4') for k in ['link','cut']],'08_衣发跟拍')
  elif s=='proof':
   for k,label in [('run','sleeve'),('run','hem'),('stop','pivot')]:render(k,'proof',label)
   join([TMP/'mix'/(s+'.mp4')for s in ['run_proofsleeve','run_proofhem','stop_proofpivot']],'07_穿模修正对照',2)
  elif s=='field':
   for k in KEYS:render(k,'W')
   join([TMP/'mix'/(k+'_W.mp4')for k in KEYS],'06_定机位看落脚')
  elif s=='fixedjoin':join([TMP/'mix'/(k+'_W.mp4')for k in KEYS],'06_定机位看落脚')
  elif s=='join':join([OUT/(TAG[k]+'.mp4')for k in KEYS],'00_顾安涯动作总览')
  elif s=='check':
   render('run',check=True);render('run','proof','hem',True);render('walk','W',check=True)
  else:render(s)
if __name__=='__main__':main(sys.argv[1:])
