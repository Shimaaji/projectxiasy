from parts import *
def grid(m,tag,cam,H,w,h,az,step):
 v,q,_=m.flatten()
 t=tris(q);pix,tri,Z,b=show(v,t,w,h,az=az,center=cam,height=H,extra=True)
 x0,y0,z0=cam;s=h/H;screen=Image.fromarray(pix);dr=ImageDraw.Draw(screen,'RGBA')
 font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13)
 xlim=int(w/s*.5)//step
 for l in range(-xlim,xlim+1):
  x2=l*step;a=x2*s+.5*w
  dr.line((a,12,a,h),fill=(4,54,133,55))
  dr.text((a,1),str(x2+x0),fill=(20,40,130,230),font=font,anchor='mt')
  dr.text((a,h-15),str(x2+x0),fill=(20,40,130,230),font=font,anchor='mt')
 for z in np.arange(z0-H//2,z0+H//2+1,step):
  b=h*.5-(z-z0)*s
  dr.line((24,b,w-24,b),fill=(13,90,90,57))
  dr.text((1,b),str(z),fill=(60,30,110,230),font=font,anchor='lm')
  dr.text((w-1,b),str(z),fill=(60,30,110,230),font=font,anchor='rm')
 screen.save(TEMP/(tag+'.png'))
if __name__=='__main__':
 m=Model().load('maps');c=Model()
 for k,a in m.items():
  if a['mat']=='coat':c[k]=a
 grid(c,'lapel',(0,0,900),200,1060,1100,0,10)
 grid(c,'bod',(0,0,738),256,870,880,0,16)
 grid(c,'shoulder',(0,0,916),208,720,714,138,16)

