"""Decode each shipped H.264 file in full and audit presentation time stamps."""
from catalog_i import *
import json,subprocess,sys,re
import imageio_ffmpeg
N=[618,96,100,118,97,207,618,388,304]
def audit(root):
 result={}
 for i,n in enumerate(N):
  f,=list((root/'预览').glob(f'{i:02}_*.mp4'))
  cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-v','info','-xerror','-threads','3','-hide_banner','-nostdin','-i',str(f),'-an','-vf','showinfo','-f','null','-']
  p=subprocess.run(cmd,capture_output=True,check=True)
  info=p.stderr.decode('utf-8','replace')
  ts=re.findall(r'\bn:\s*(\d+)\s+pts:\s*(\d+)\s+pts_time:\s*([\d.]+).*?\bs:(\d+)x(\d+)\s',info)
  assert len(ts)==n,(f,len(ts),n)
  assert len(set(z[1]for z in ts))==n
  assert len(set(int(b[1])-int(a[1])for a,b in zip(ts,ts[1:])))==1
  assert max(abs(float(t[2])-i/30)for i,t in enumerate(ts))<=.0001
  assert all(int(z[3])==1920 and int(z[4])==(664 if i==6 else 988 if i==7 else 1152 if i==8 else 1208)for z in ts)
  result[f.name]=dict(frames=n,width=int(ts[0][3]),height=int(ts[0][4]),seconds=round(n/30,5),fps=30,pts_end=int(ts[-1][1]),pts_step=int(ts[1][1]),bytes=f.stat().st_size)
  print('ok',f.name,n,flush=True)
 return result
if __name__=='__main__':
 p=Path(sys.argv[1])
 p.write_text(json.dumps(audit(release()),ensure_ascii=False,indent=1),'utf-8')
