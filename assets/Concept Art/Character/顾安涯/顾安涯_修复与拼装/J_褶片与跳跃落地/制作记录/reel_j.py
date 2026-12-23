"""Compose real, time-matched Cycles views with an unobtrusive frame / beat track."""
from catalog_j import *
import os,sys,subprocess,math,json
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
FONT=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
OUT=release()/'预览';TMP=stage();MIX=TMP/'mix'
INDEX={k:f'{j+1:02}'for j,k in enumerate(KEYS)}
VIEWS=dict(hop=('右前','左侧'),leap=('左前','右侧'),side=('正前偏右','左后'),sit=('右前','左侧'),repeat=('左前','右侧'))
SEG=dict(hop=[(1,'准备'),(12,'屈膝蓄力'),(22,'蹬伸'),(28,'腾空'),(36,'下落'),(40,'双脚落地'),(47,'缓冲与回弹'),(63,'回稳')],
 leap=[(1,'准备'),(14,'压低重心'),(25,'向前蹬伸'),(32,'提膝腾空'),(41,'前伸接地'),(46,'左脚落地'),(49,'右脚接重'),(53,'缓冲与回弹'),(69,'回稳')],
 side=[(1,'准备'),(13,'侧向蓄力'),(23,'蹬伸'),(29,'向右腾空'),(40,'右脚落地'),(42,'左脚接重'),(47,'屈膝缓冲'),(55,'重心回正'),(74,'回稳')],
 sit=[(1,'准备'),(16,'屈髋屈膝'),(43,'下蹲停留'),(59,'侧移重心'),(77,'再次下压'),(85,'伸膝起身'),(106,'回稳')],
 repeat=[(1,'准备'),(11,'屈膝蓄力'),(22,'第一次蹬伸'),(26,'小跳'),(33,'落地借力'),(39,'第二次蹬伸'),(44,'高跳'),(52,'下落'),(57,'双脚着地'),(64,'蹲停缓冲'),(79,'再次压低'),(91,'伸膝起身'),(112,'回稳')])
PINE='0x15332f';LIGHT='0xf7f2e7';GOLD='0xe3bf7d';MINT='0xb4d1bd';GRAY='0x637a72';PAPER='0xf6f4ee'
def ff(args):
 subprocess.run([FF,'-y','-nostdin','-hide_banner','-loglevel','error','-filter_complex_threads','2']+list(map(str,args)),cwd=str(FONT),check=True)
def source(file,first=1,rate=30):return ['-threads',2,'-framerate',rate,'-start_number',first,'-i',file]
def txt(s,x,y,fs=26,c=LIGHT,font='msyh',extra=''):
 return "drawtext=fontfile='%s.ttc':text='%s':fontcolor=%s:fontsize=%d:x=%s:y=%s:fix_bounds=1%s"%(font,s,c,fs,x,y,extra)
def box(x,y,w,h,c):return f'drawbox=x={x}:y={y}:w={w}:h={h}:color={c}:t=fill'
def counter(e):return r'%{eif\:'+e+r'\:d\:3}'
def options(out,n):
 return ['-map','[v]','-frames:v',n,'-r',30,'-an','-c:v','libx264','-threads',3,'-crf',15,'-preset','fast',
   '-g',12,'-keyint_min',1,'-sc_threshold',0,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',out]
def film(cmd,prefix,out,n,still=False):
 out.parent.mkdir(parents=True,exist_ok=True)
 if still:
  ff(cmd+['-filter_complex',prefix+'[v]','-map','[v]','-frames:v',1,out.with_suffix('.png')])
  return
 ff(cmd+['-filter_complex',prefix+',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]']+options(out,n))
 size,dt=imageio_ffmpeg.count_frames_and_secs(str(out))
 print(out.name,'frames',size,dt,flush=True)
 assert size==n and abs(dt-n/30.)<.05
def join(paths,name):
 file=MIX/(name+'.lst')
 file.write_text(''.join("file '"+p.resolve().as_posix()+"'\nduration %.9f\n"%(imageio_ffmpeg.count_frames_and_secs(str(p))[0]/30.)for p in paths),'utf-8')
 out=OUT/(name+'.mp4')
 ff(['-f','concat','-safe',0,'-i',file,'-an','-c','copy','-movflags','+faststart',MIX/out.name])
 os.replace(MIX/out.name,out)
 expected=sum(imageio_ffmpeg.count_frames_and_secs(str(p))[0]for p in paths)
 n,dt=imageio_ffmpeg.count_frames_and_secs(str(out))
 assert n==expected,(n,expected)
 print(out.name,n,round(dt,3),flush=True)
 return out
def base(h,k,first,last,mode,left='',right='',subtitle='',slow=False):
 n=last-first+1;tag='I 02' if k=='run' else 'J '+INDEX[k]
 title='高抬膝跑步'if k=='run' else CN[k]
 t=h+38
 expr='floor(n/2)+'+str(first)if slow else 'n+'+str(first)
 cmds=[f'pad=1920:{h+100}:0:0:color={PINE}',box(0,h,1920,2,'0x638274'),
       box(40,h+33,4,37,GOLD),txt('顾安涯',63,h+31,33,GOLD,'msyhbd'),txt(tag,232,t,24,MINT,'msyhbd'),
       txt(title,326,h+33,31,LIGHT,'msyhbd'),txt(mode,1371,t,24,MINT),box(1531,t,1,28,GRAY),
       txt('0.5 ×' if slow else '1.0 ×',1574,t,23,LIGHT),txt('F '+counter(expr)+'  /  '+f'{21 if k=="run" else NFR[k]:03}',1720,t-1,23,GOLD,'msyhbd')]
 if subtitle:cmds.append(txt(subtitle,746,t,24,MINT))
 else:
  for j,(fr,beat)in enumerate(SEG[k]):
   stop=SEG[k][j+1][0]if j+1<len(SEG[k])else NFR[k]+1
   cmds.append(txt(beat,752,t-1,25,MINT,'msyhbd',f":enable='between({expr},{fr},{stop-1})'"))
 if left:
  cmds.append(box(959,0,2,h,'0xd4d8cf'))
  for x,s in [(34,left),(994,right)]:
   cmds.extend([box(x,31,4,24,'0xb49459'),txt(s,x+15,30,22,'0x39574d','msyhbd')])
 return ','.join(cmds)
def clip(k,still=False):
 root=TMP/'rush'/k
 paths=[root/(m+'_%04d.png') for m in 'AB']
 args=source(paths[0])+source(paths[1])
 if not still:assert all((root/f'{m}_{i:04}.png').exists()for i in range(1,NFR[k]+1)for m in 'AB')
 combo='[0:v][1:v]hstack=inputs=2:shortest=1,format=rgb24,'+base(1112,k,1,NFR[k],'双机位',*VIEWS[k])
 out=OUT/(TAG[k]+'.mp4')
 film(args,combo,out,NFR[k],still)
 return out
def all_ab():
 return join([OUT/(TAG[k]+'.mp4') for k in KEYS],'00_顾安涯跳跃落地与下蹲')
from shots_j import WINDOWS,COMPARE
STILL=['leap','side','repeat']
REELS={'ab':('06_展褶前后对照',COMPARE),'detail':('07_发尾与裙摆近景',WINDOWS),'spring':('09_惯性开关对照',WINDOWS),'floor':('08_定机位看落脚',{k:(1,NFR[k])for k in STILL})}
def part(which,k,test=False):
 name,windows=REELS[which]
 a,b=windows[k];half=which!='floor';n=(b-a+1)*(2 if half else 1)
 out=MIX/(which+'_'+k+'.mp4')
 if half:
  files=TMP/'proof2'/k
  duo=('off','on')if which=='ab'else ('S','F')if which=='spring'else ('F','D')
  args=[]
  for m in duo:
   if not test:assert all((files/f'{m}_{i:04}.png').exists()for i in range(a,b+1)),(k,m,a,b)
   args+=source(files/(m+'_%04d.png'),a,15)
  h=892
  prefix='[0:v][1:v]hstack=inputs=2:shortest=1,tpad=stop_mode=clone:stop_duration=0.14,fps=30,format=rgb24,'
  if which=='ab':
   desc={'run':'左右交替提膝','hop':'双脚蹬离　 /　 落地缓冲','side':'横向腾空　 /　 重心回收','leap':'提膝　 /　 腾空　 /　 错步落地','sit':'屈髋　 /　 停留　 /　 起身','repeat':'借力　 /　 第二跳　 /　 蹲停'}[k]
   labels=base(h,k,a,b,'展褶对照',subtitle=desc,slow=True)
   labels+=','+box(959,0,2,h,'0xdee1d9')
   for x,t,col in [(26,'A    原蒙皮','0x615444@0.96'),(986,'B    展开内褶','0x133d31@0.96')]:
    labels+=','+box(x,23,167,47,col)+','+txt(t,x+13,32,22,'0xfffcf5','msyhbd')
  elif which=='spring':
   from quality_j import inertia
   d,_,_=inertia(k)
   labels=base(h,k,a,b,'惯性对照',subtitle='附加位移',slow=True)+','+box(959,0,2,h,'0xdee1d9')
   for x,t,col in [(26,'A    关闭惯性','0x615444@0.96'),(986,'B    开启惯性','0x133d31@0.96')]:
    labels+=','+box(x,23,167,47,col)+','+txt(t,x+13,32,22,'0xfffcf5','msyhbd')
   for i in range(a,b+1):
    v,u=d[i-1]
    mark=f":enable='between(n,{(i-a)*2},{(i-a)*2+1})'"
    labels+=','+txt(f'发尾   {v:4.1f} mm',900,h+38,23,LIGHT,'msyh',mark)+','+txt(f'裙边   {u:4.1f} mm',1108,h+38,23,GOLD,'msyh',mark)
  else:
   labels=base(h,k,a,b,'衣发近景',subtitle='左侧看后发与衣袖　 /　 右侧看裙褶与大腿',slow=True)
   labels+=','+box(959,0,2,h,'0xdee1d9')
 else:
  files=TMP/'rush'/k
  args=source(files/'W_%04d.png',a,30)
  if not test:assert all((files/f'W_{i:04}.png').exists() for i in range(a,b+1))
  h=1112
  prefix='[0:v]scale=1920:1112:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1112:(ow-iw)/2:0:color=0xf6f4ee,format=rgb24,'
  labels=base(h,k,a,b,'定机位')
 film(args,prefix+labels,out,n,test)
 return out
def extra(which,args):
 name,windows=REELS[which]
 if not args or 'join' not in args:
  for k in ([k for k in args if k in windows]or windows):part(which,k,'test'in args)
 if not args or 'join'in args:join([MIX/(which+'_'+k+'.mp4')for k in windows],name)
def cli(items):
 MIX.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
 for item in items:
  k,*args=item.split(':')
  if k in KEYS:clip(k,'test'in args)
  elif k=='all':all_ab()
  else:extra(k,args)
if __name__=='__main__':cli(sys.argv[1:] or KEYS+['all'])
