import numpy as np,math,json
from pathlib import Path
story=json.loads(Path(__file__).with_name('story.json').read_text(encoding='utf-8'))
from math import atan2,sin,cos,pi
cuts=[1,97,229,321,420,504,577]
def cy(x):return np.interp(x,[-184,31,64,125,172,220,249,366,420,520],[-24.5,-25,-24.1,-22.3,-21.7,-24.1,-25.6,-27.9,-30,-35])
def trainpos(f):
 if f<229:return 56.3+(229-f)*.993
 if f<=320:return 56.3-(f-229)*.84
 t=min(1,(f-320)/100)
 return -20.14-42*t*(2-t)
def position(f,j):
 x=trainpos(f)+j*19.89
 a=atan2(cy(x+19.89)-cy(x),19.89)
 return x,cy(x),a
def shot(f):
 i=max(0,np.searchsorted(cuts,f,side='right')-1)
 t=(f-cuts[i])/(cuts[i+1]-cuts[i]-1)
 if story['mode']=='place' and i<5:
  start,end,a,b,l0,l1=story['views'][i]
  t=t*t*(3-2*t)
  cam=(1-t)*np.array(start)+t*np.array(end)
  tar=(1-t)*np.array(a)+t*np.array(b)
  return i,cam,tar,l0+(l1-l0)*t
 x=trainpos(f);y=cy(x)
 def lerp(a,b):return a+(b-a)*t
 if i==0:
  cam=(lerp(299,187),lerp(-295,-278),lerp(484,412));tar=(86,-27,0);lens=1.52
 elif i==1:
  a=lerp(.387,1.10);d=lerp(18.3,15.9)
  cam=(x-d*cos(a),y-d*sin(a),lerp(9.3,9.65));tar=(x+2.73,y,2.73);lens=1.72
 elif i==2:
  cam=(x-lerp(16.2,11.05),y-lerp(1.59,.64),lerp(3.15,2.33));tar=(x,y,2.52);lens=2.19
 elif i==3:
  cam=(lerp(44.4,29.8),lerp(-4.3,-.18),lerp(13.2,3.7));tar=(0,0,lerp(4.55,5.08));lens=lerp(1.69,1.26)
 elif i==4:
  cam=(lerp(271,232),lerp(-211,-267),lerp(360,479));tar=(115,-47,0);lens=1.15
 else:
  a=lerp(-.93,-1.15);d=lerp(1880,2140);cam=(53+d*.684*cos(a),-19+d*.684*sin(a),d*.7295);tar=(53,-19,0);lens=1.30
 return i,np.array(cam,float),np.array(tar,float),lens
def basis(cam,tar):
 d=tar-cam;d/=np.linalg.norm(d)
 r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);down=np.cross(d,r)
 return np.array([r,down,d])
def project(f,v):
 _,cam,tar,lens=shot(f);q=(np.array(v)-cam)@basis(cam,tar).T
 return q[...,:2]/q[...,2,None]*(lens*720)+[360,640]
route=[(7,-53,1),(7,-65.25,1),(12,-65.25,1),(35,-59.93,1),(54,-55.26,1),(64,-54,1),(123,-53.6,1),(209,-52.4,1),(234,-52,1),(237,-55,1),(237,-77,1),(235,-109,1)]
if story['mode']=='place':route=story.get('route',[])
