"""Create an original, fictional waterfront for a train-free V3 example."""
from pathlib import Path
import json,math,random,sys
import numpy as np
work=Path(sys.argv[1])
scene=work/'story.json'
if not scene.exists() or json.loads(scene.read_text())['mode']!='place':
    raise SystemExit('Run produce.py prepare FOLDER --place first.')
if (work/'meshes.npz').exists():
    raise SystemExit('Use a fresh working directory for the example.')
rng=random.Random(31)
tri=[]
def face(a,b,c,color,material=0):
    tri.append([*a,*b,*c,int(color,16),material,0])
def quad(a,b,c,d,color,m=0):
    face(a,b,c,color,m)
    face(c,d,a,color,m)
def block(x,y,z,w,d,h,color,m=0):
    base=[(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    top=[(u,v,z+h) for u,v,_ in base]
    quad(*top,color,m)
    for i in range(4):quad(base[i-1],base[i],top[i],top[i-1],color,m)
def roof(x,y,z,w,d,h,color):
    a,b,c,e=[(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    p,q=(x-w*.32,y,z+h),(x+w*.32,y,z+h)
    quad(a,b,q,p,color,1);quad(c,e,p,q,color,1)
    face(e,a,p,color,1);face(b,c,q,color,1)
def tree(x,y):
    h=rng.uniform(4,7)
    block(x,y,1,.38,.38,h*.68,'6A4834')
    for k in range(2):
        r=h*(.33-.07*k)
        z=1+h*(.61+.24*k)
        pts=[(x+r*math.cos(j*math.pi/4),y+r*math.sin(j*math.pi/4),z) for j in range(8)]
        for j in range(8):
            face(pts[j-1],pts[j],(x,y,z+r*1.2),'51864B' if k else '38674A',2)
            face(pts[j],pts[j-1],(x,y,z-r*.84),'34583F',2)
block(53,-19,-2,1350,1350,2,'3E8D9A',7)
for cy,dep in [(295,730),(-458,644)]:
    block(53,cy,0,1340,dep,1,'B9B4A1',3)
for y in (-65,-141):
    block(53,y,1,1300,9,.12,'E1CEAD',8)
    for x in range(-580,685,10):
        if abs(x-84)>10 and abs(x-20)>6:tree(x,y)
for i in range(-13,16):
    for j in range(-15,17):
        x,y=20+46*i,-8+41*j
        if -158<y<-8:continue
        block(x,y,1,3.8,42,.05,'737777',3)
        block(x,y,1.06,46,4,.03,'737777',3)
        for dx in [-11,11]:
            for dy in [-10,10]:
                u,v=x+dx,y+dy
                if abs(u-20)<14 and -65<v<1:continue
                if abs(u-84)<16 and -205<v<-140:continue
                h=rng.uniform(6,16)
                w,l=rng.uniform(12,18),rng.uniform(11,15)
                block(u,v,1,w,l,h,rng.choice(['E9DBC6','D9B68B','EFE9D5','DFA992','CFCAB6']),5)
                roof(u,v,h+1,w+.6,l+.6,3,rng.choice(['994B37','C66B42','AC5137','8E5146','647787']))
        if rng.random()<.8:tree(x+3,y+4)
for x in (-280,84,296):
    block(x,-103,1,15,98,2.25,'D1B99B',8)
    for px in (x-7,x+7):
        block(px,-103,3.25,.45,98,.9,'F4DFBA')
        for y in range(-144,-59,6):
            block(px,y,3.25,.9,.9,1.18,'FAEDD4')
    for y in (-127,-79):
        for px in (x-6,x+6):
            block(px,y,0,3.6,3.6,13,'D4AF80',5)
            roof(px,y,13,4.6,4.6,3.3,'43676D')
for y in [-38,-50]:
    for x in [10,30]:
        block(x,y,1,9,9,10,'F2D6AF',5)
        roof(x,y,11,10,10,3,'BA593A')
np.savez_compressed(work/'meshes.npz',waterfront=np.asarray(tri,dtype=np.float32))
s=json.loads(scene.read_text())
s.update(region='PORT AZURE    /    FICTIONAL CITY',title='The River Walk',closing='Port Azure',subtitle='Old Town   •   The Four Towers')
s['pins']=[['01','Old Town',[-32,-8,2]],['02','Four Towers',[84,-80,14]]]
s['captions']=[['OLD TOWN','Tiled Rooftops'],['THE PROMENADE','By the Water'],['RIVER CROSSING','Four Towers'],['WALKING ROUTE','To the Bridge']]
s['route']=[[-32,-8,2],[20,-8,2],[20,-64,2],[84,-64,4],[84,-80,4]]
s['endpoints']=['Old Town','Four Towers']
s['views'][1]=[[-64,-68,57],[24,-69,47],[-35,-8,5],[47,-8,6],1.24,1.24]
s['views'][2]=[[20,-52,5],[20,-63,4],[60,-92,5],[82,-95,4],.78,1.12]
s['views'][3]=[[159,-145,43],[141,-115,18],[84,-103,5],[84,-103,5],1.04,.86]
scene.write_text(json.dumps(s,indent=2,ensure_ascii=False))
