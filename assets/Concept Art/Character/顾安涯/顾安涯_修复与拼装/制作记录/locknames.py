"""Shared correspondence names. Positive x is character left."""
def lockname(i):
 if i==40:return '00 面部 · 扫描余面'
 if i==1:return '21 后发 00'
 if i<10:
  k=abs(i-1);s='.L' if i>1 else '.R'
  return ('21 后发 %02d'%k if k<7 else '23 耳前长束')+s
 if i==30:return '24 鬓角.R'
 if i==31:return '24 鬓角.L'
 if i in [20,28]:return '22 贴脸弧'+('.L' if i==28 else '.R')
 return '22 刘海 %02d'%(i-20)

