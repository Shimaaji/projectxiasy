"""Repeatable render tests from the actual saved project."""
import sys,bpy,numpy as np,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from look_f import *
from paths import *
def cm(x,y,z,h,a=0,e=0,w=1160,H=900):
 return (w,H),((x/(K*1000.),y/(K*1000.),z/(K*1000.)),h/(K*1000.),a,e)
shots.update(
 foot=cm(0,-13,132,299,0,0,1300,960),
 pair=cm(0,-12,124,341,32,15,1380,1000),
 instep=cm(0,-22,124,326,0,13,1312,991),
 ankle=cm(114,0,167,187,18,19,1050,1220),
 solo=cm(116,-18,106,298,51,19,1000,970),
 side=cm(116,-19,118,262,90,0,1280,1030),
 under=cm(116,-20,62,213,108,-57,1320,860),
 shoetop=cm(116,-15,105,355,-7,67,810,1190),
 heel=cm(0,12,114,267,165,6,1450,994),
 half=cm(116,-1,146,352,119,24,1050,1020),
 leg=cm(0,-1,403,851,8,3,725,1424),
 sock=cm(116,-5,166,231,44,18,880,1080),
 footmed=cm(116,-19,118,262,-90,0,1280,1030),
 iris=cm(42,-80,1475.5,44,12,0,1346,762),
 both=cm(0,-80,1477,72,0,0,1660,738),
 ob=cm(15,-80,1473,113,33,3,1400,980),
 face=cm(0,0,1508,308,0,0,1040,1170),
 aura=cm(0,14,1226,931,0,0,801,1410),
 lock=cm(0,67,1108,651,0,0,990,1320),
 ends=cm(0,150,967,342,0,0,1421,860),
 blazer=cm(0,-10,1126,596,0,0,1460,1090),
 lapel=cm(21,-45,1221,380,25,3,950,1100),
 wrist=cm(310,-9,933,247,14,12,950,1040),
 sidearm=cm(325,-8,968,279,90,0,976,1140),
 sidearmR=cm(-325,-8,968,279,-90,0,976,1140),
 frontcuff=cm(332,-4,939,161,0,0,960,1080),
 edgecuff=cm(332,-4,939,161,90,0,960,1080),
 lookcuff=cm(337,-3,933,141,79,21,960,1080),
 frontcuffR=cm(-334,-4,939,161,0,0,960,1080),
 edgecuffR=cm(-334,-4,939,161,-90,0,960,1080),
 lookcuffR=cm(-339,-3,933,141,-79,21,960,1080),
 grin=cm(0,-84,1431,69,0,0,1350,1010),
 grinL=cm(0,-81,1431,69,38,2,1080,936),
 grinR=cm(0,-81,1431,69,-38,2,1080,936),
 direct=cm(0,-73,1462,158,0,0,1157,996),
 obR=cm(-15,-80,1473,113,-33,3,1400,980),
 obL=cm(15,-80,1473,113,33,3,1400,980),
 quarter=cm(0,-8,1507,302,33,2,1040,1170),
 quarterR=cm(0,-8,1507,302,-33,2,1040,1170),
 cuffout=cm(337,-3,931,155,85,5,977,1130),
 revwrist=cm(324,-4,959,227,145,-17,1010,1170),
 fingers=cm(384,0,834,121,16,3,1250,1030),
 index=cm(376,-11,846,148,-41,-3,927,1080),
 palm3=cm(364,0,863,204,136,-6,945,1110),
 palm4=cm(366,0,861,184,209,0,1000,1150),
 silver=cm(398,0,831,49,15,3,1290,983),
 hand=cm(366,-3,863,217,0,-4,892,1100),
 palm=cm(366,-3,863,227,178,-4,892,1100),
 fold=cm(0,2,830,360,0,0,1440,1040),
 fall=cm(0,2,830,360,154,2,1430,1040),
 dart=cm(0,-50,996,314,-27,20,1320,1040),
 placket=cm(-1,-51,1157,270,-10,3,954,1020),
 bounce=cm(5,0,838,302,73,8,1240,985),
 edge=cm(37,-109,716,125,0,0,1335,855),
 skirt=cm(0,2,839,421,28,1,1130,930),
 elbow=cm(267,-7,1123,405,29,4,918,1110),
 chest=cm(0,0,1246,430,-42,-5,1050,1200),
 collar=cm(-2,-60,1291,268,0,-11,1210,1040),
 thread=cm(86,-88,1210,75,24,1,1070,1170),
 cuff=cm(348,-6,926,129,31,8,977,1130),
 brooch=cm(82,-83,1216,98,0,2,1020,1170),
 shield=cm(86,-89,1211,78,67,1,1030,1180),
 badge=cm(88,-93,1213,147,27,2,1050,1160),
 forehand=cm(0,-13,1188,1022,0,0,978,1101),
 backcoat=cm(0,0,1139,600,172,6,1390,1050))
def dep(args):
 tag,sam,ratio,keys=args[:4]
 s=bpy.context.scene
 modes=args[4:]
 for ent in modes:
  if '=' in ent:
   arg,num=ent.split('=')
   s[arg]=float(num)
 if 'ee' in args:
  s.render.engine='BLENDER_EEVEE'
  if hasattr(s,'eevee'):s.eevee.taa_render_samples=int(sam)
 for o in s.objects:
  if o.type!='MESH':continue
  if ('only' in modes and o.get('分类')!='hair' or 'bald' in modes and o.get('分类')=='hair'
        or 'noshoes' in modes and o.name[:2] in ('11','12','13') or 'barefeet' in modes and o.name[:2] in ('11','12','13','14') or 'justshoes' in modes and o.name[:2] not in ('11','12','13','14')
        or 'left' in modes and o.name.endswith('.R') or 'socks' in modes and '袜' not in o.name):o.hide_render=True
 bpy.context.view_layer.update()
 observe(tag,keys.split(','),int(sam),float(ratio),'raw' not in modes)
if __name__=='__main__':dep(sys.argv[sys.argv.index('--')+1:])