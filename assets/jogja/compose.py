from shot import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import numpy as np,sys,time,os
W,H=720,1280
@lru_cache(None)
def font(size,b):
 return ImageFont.truetype('fonts/'+['inter/Inter_400Regular.ttf','inter/Inter_700Bold.ttf','dm-mono/DMMono_400Regular.ttf'][b],size*2)
ink='#0F2435'; orange='#F66B35'; yellow='#FFB632'; blue='#1979CF';white='#FCFDFE'
Y,X=np.mgrid[0:H,0:W].astype('f');x=(X-360)/360;y=(Y-640)/640
vig=1-.076*x**2-.042*y**2
def sat(a):return np.clip(a,0,1)
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
def label(f):
 i=shot(f)[0]; layer=Image.new('RGBA',(1440,2560));g=ImageDraw.Draw(layer)
 def text(x,y,s,size=22,b=0,anchor='lm',color=white,opacity=1):
  width=2*min(x-20,700-x) if anchor=='mm' else 680-x
  while size>12 and font(size,b).getlength(s)>width*2:size-=1
  g.text((round(x*2),round(y*2)),s,font=font(size,b),fill=color+'%02x'%int(255*opacity),anchor=anchor)
 def rect(x,y,w,h,r,c):
  g.rounded_rectangle((2*x,2*y,2*(x+w),2*(y+h)),2*r,fill=c)
 def dot(x,y,r,c):
  g.ellipse((2*x-2*r,2*y-2*r,2*x+2*r,2*y+2*r),fill=c)
 def pin(pt,pref,place,c,delay):
  if f<delay:return
  px,py=project(f,pt);r=smooth((f-delay)/9)
  pin_size=25
  while pin_size>14 and font(pin_size,1).getlength(place)>1120:pin_size-=1
  w=79+font(pin_size,1).getlength(place)/2
  cx=min(max(px,w/2+25),695-w/2);top=py-98*r
  dot(px,py,10*r,ink);dot(px,py,8*r,white);dot(px,py,6*r,c)
  if r>.1:
   g.line([(2*px,2*(py-9*r)),(2*px,2*top)],ink,width=7)
   g.line([(2*px,2*(py-9*r)),(2*px,2*top)],white,width=3)
  if r<.6:return
  rect(cx-w/2,top-25,w,50,7,ink);rect(cx-w/2+6,top-18,55,36,4,c)
  text(cx-w/2+33,top,pref,17,1,'mm');text(cx-w/2+68,top,place,pin_size,1)
 if i==0:
  text(45,105,story['region'],19,2);text(41,161,story['title'],78,1)
  for j,(code,name,point) in enumerate(story['pins']):
   pin(point,code,name,[orange,blue,yellow][j%3],10+7*j)
 if i in [1,2,3,4]:
  start=[0,105,229,325,420][i]
  a=smooth((f-start+1)/8)
  desc,title=story['captions'][i-1]
  c=[orange,blue,orange,yellow][i-1]
  if a>0:
   yo=(1-a)*10
   rect(46,1056+yo,47*a,7,3,c)
   text(46,1092+yo,desc,21,2,opacity=a)
   text(44,1140+yo,title,63,1,opacity=a)
 if i==4 and len(route)>1:
  pct=smooth((f-423)/58)
  pts=project(f,route)
  ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
  line=[tuple(2*p) for p,d in zip(pts,ds) if d<=pct*ds[-1]]
  target=np.array([np.interp(pct*ds[-1],ds,a) for a in pts.T]);line.append(tuple(target*2))
  for clr,w in [(ink,24),('#FDF2CC',15),('#FFAD1F',10)]:g.line(line,clr,width=w,joint='curve')
  for p in [target,pts[0]]:
   for r,col in [(11,ink),(8.7,white),(5.6,orange)]:dot(*p,r,col)
  for j,(p,t) in enumerate(zip([pts[0],pts[-1]],story['endpoints'])):
   if j==1 and f<478:continue
   w=font(21,1).getlength(t)/2+27
   xx,yy=p
   yy+=39 if j else -39
   xx=min(700-w/2,max(20+w/2,xx))
   rect(xx-w/2,yy-19,w,38,6,ink);text(xx,yy,t,21,1,'mm')
 if i==5:
  a=smooth((f-504)/10)
  text(360,139,story['region'],19,2,'mm',opacity=a)
  text(360,206,story['closing'],77,1,'mm',opacity=a)
  text(360,1066,story['subtitle'],29,1,'mm',opacity=a)
  text(360,1128,story['credit'][0],20,0,'mm','#E4E9EB',a)
  text(360,1159,story['credit'][1],18,0,'mm','#D7DDE0',a)
 return np.asarray(layer.resize((720,1280),Image.Resampling.LANCZOS))
def compose(f,img):
 i=shot(f)[0]
 a=img.astype('f')/255
 a=(a-.49)*1.085+.485
 a=a*.94+a.mean(2)[:,:,None]*.06
 a=a*vig[:,:,None]
 if i==0:mask=.94*(1-smooth(Y/415))
 elif i==5:
  mask=0
  k=(img[:,:,0]==15)&(img[:,:,1]==26)&(img[:,:,2]==36)
  v=(15+8*(1-x*x)+4*y+2.3*np.exp(-((y-.25)**2)*8))
  lines=((np.mod(X*.91+Y*.47,91)<1)|(np.mod(-X*.56+Y*.82,91)<1))*(smooth((Y-456)/300)*4.3)
  for j in range(3):a[:,:,j][k]=((v+lines-5+j*9)*vig/255)[k]
 else:
  mask=.94*smooth((Y-890)/382)
  if i==4:mask=1-(1-mask)*(1-.87*(1-smooth(Y/297)))
 if i!=5:a=a*(1-mask[:,:,None])+np.array([.024,.061,.095],dtype='f')*mask[:,:,None]
 over=label(f);alpha=over[:,:,3:4].astype('f')/255
 return np.clip(a*255*(1-alpha)+over[:,:,:3]*alpha,0,255).astype(np.uint8)
