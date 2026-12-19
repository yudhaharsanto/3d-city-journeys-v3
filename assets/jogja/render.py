from shot import *
from PIL import ImageFilter
import sys,ctypes as ct,time,os
from PIL import Image, ImageDraw,ImageFont

lib=ct.CDLL('./view.so')
parts=dict(np.load('meshes.npz',allow_pickle=False))
main=np.concatenate([v for k,v in parts.items() if not k.startswith('KRL')])
cars=[v for k,v in sorted(parts.items()) if k.startswith('KRL')]
if story['mode']!='rail':cars=[]
for obj in parts.values():
 if obj.dtype!=np.float32 or obj.ndim!=2 or obj.shape[1]!=12 or len(obj)==0 or not np.isfinite(obj).all():
  raise ValueError('Each mesh needs finite float32 rows of length 12.')
main=np.ascontiguousarray(main)
cars=[np.ascontiguousarray(a) for a in cars]
def ptr(a):return ct.c_void_p(a.ctypes.data)
t=time.time()
lib.setup.restype=None;lib.render.restype=None
lib.setup(ptr(main),len(main));print('setup',time.time()-t,flush=True)
def get(f,S):
 i,cam,tar,lens=shot(f)
 d=np.linalg.norm(cam-tar)
 view=np.ascontiguousarray(np.vstack([cam,basis(cam,tar)]),dtype='f')
 objs=[]
 for j,car in enumerate(cars):
  x,y,a=position(f,j)
  v=car.copy()
  for k in [0,3,6]:
   v[:,k]=car[:,k]*cos(a)-car[:,k+1]*sin(a)+x
   v[:,k+1]=car[:,k+1]*cos(a)+car[:,k]*sin(a)+y
  objs.append(v)
 obj=np.concatenate(objs) if objs else np.empty((0,12),dtype=np.float32)
 H,W=int(1280*S),int(720*S)
 pix=np.empty((H,W,3),'uint8');depth=np.empty((H,W),'f')
 lib.render(ptr(obj),len(obj),ptr(view),W,H,ct.c_float(lens),ptr(pix),ptr(depth),int(i))
 if S!=1:
  pix=np.asarray(Image.fromarray(pix).resize((720,1280),Image.Resampling.BOX))
  depth=np.asarray(Image.fromarray(depth).resize((720,1280),Image.Resampling.NEAREST))
 if i in (1,2,3):
  strength=[0,1.65,2.27,1.2][i]
  val=np.clip((np.abs(d/depth-1)-.11)*strength,0,1)
  fat=np.asarray(Image.fromarray(pix).filter(ImageFilter.GaussianBlur(2.38)))
  amt=((np.asarray(Image.fromarray((val*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.35)))/255.)*.87)[:,:,None]
  pix=(fat*amt+pix*(1-amt)).astype('uint8')
 return pix
