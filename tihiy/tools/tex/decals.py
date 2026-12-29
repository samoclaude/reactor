import sys; sys.path.insert(0,'/home/claude/th/tex')
from kit import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import json,random,math
F='/home/claude/th/fonts/'; S=2048; IT=[]
def add(n,rgb,a): IT.append((n,np.dstack([np.broadcast_to(np.asarray(rgb,np.float32),a.shape+(3,)) if np.ndim(rgb)==1 else rgb,np.clip(a,0,1)]).astype(np.float32)))
def edge(w,h,p=.12):
    yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(xx/w,1-xx/w),np.minimum(yy/h,1-yy/h)); return ss(0,p,e)
for k in range(4):
    w,h=256,760; yy=(np.arange(h)/h)[:,None]; n=noise(w,h,5,5,k+3,ax=4); d=np.maximum(drips(w,h,k+40,16,0,1.0,(5,34)),0); d2=ss(.35,.9,n)*(1-yy)**.7; a=np.clip(d*.9+d2*.55*(.4+.6*(d>.02)),0,1)*edge(w,h,.10)*ss(0,.03,yy+.01)
    add('leak%d'%k,[(.16,.11,.06),(.10,.085,.06),(.20,.11,.05),(.07,.075,.055)][k],a*.85)
for k in range(4):
    w=h=440; yy,xx=np.mgrid[0:h,0:w]; r=np.hypot(xx-w/2,yy-h/2)/(w/2); n=noise(w,h,4,6,k+20); f=1-r+ (n-.5)*.75; a=ss(.18,.30,f)*(.5+.5*noise(w,h,12,4,k+9)); ring=np.exp(-((f-.24)/.035)**2)*.6; add('stain%d'%k,[(.06,.045,.03),(.10,.03,.018),(.12,.085,.045),(.045,.045,.035)][k],np.clip(a*[.75,.88,.6,.8][k]+ring*.5,0,1)*edge(w,h,.04))
w,h=250,1000; yy,xx=np.mgrid[0:h,0:w]; x=(xx-w/2-26*np.sin(yy/170))/(w/2); n=noise(w,h,26,4,5,ax=14); m=noise(w,h,4,5,8,ax=3); a=np.exp(-(x/.42)**4)*ss(.30,.75,n*.6+m*.5)*edge(w,h,.05); add('drag',(.105,.028,.017),a*.9)
def hand(d,x,y,s,flip=1,rot=0):
    c=lambda a,b:(x+(a*math.cos(rot)-b*math.sin(rot))*s*flip,y+(a*math.sin(rot)+b*math.cos(rot))*s)
    def bl(a,b,r): q=c(a,b); d.ellipse((q[0]-r*s,q[1]-r*s,q[0]+r*s,q[1]+r*s),fill=255)
    for i in range(22): bl(random.uniform(-.24,.24),random.uniform(-.06,.36),.11)
    for fx,fy,l,an in((-.26,-.10,.40,-.22),(-.09,-.16,.50,-.06),(.08,-.15,.47,.07),(.23,-.07,.36,.22),(.36,.20,.26,.85)):
        for t in np.linspace(0,1,9): bl(fx+math.sin(an)*l*t,fy-math.cos(an)*l*t,.062*(1-.15*t))
random.seed(4)
for k in range(2):
    im=Image.new('L',(300,300)); d=ImageDraw.Draw(im); hand(d,150,180,190,1 if k else -1,.1); a=np.asarray(im.filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32)/255; n=noise(300,300,26,4,k+3); a=ss(.35,.6,a)*ss(.25,.62,n+.12)
    if k: 
        for y in range(170,300): a[y]=np.maximum(a[y],a[y-1]*.985*(noise(300,300,40,2,9)[0]>.45))
    add('hand%d'%k,(.095,.026,.017),a*.92)
im=Image.new('L',(300,340)); d=ImageDraw.Draw(im)
for i in range(9): x=30+i*28+random.uniform(-6,6); y=random.uniform(6,60); pts=[(x+i*.0+random.gauss(0,1.5)+t*random.uniform(6,16),y+t*random.uniform(20,30)) for t in range(9)]; pts=sorted(pts,key=lambda p:p[1]); d.line(pts,fill=random.randint(150,255),width=random.choice([1,2,3]))
a=np.asarray(im.filter(ImageFilter.GaussianBlur(.7))).astype(np.float32)/255; add('scr',(.62,.58,.47),a*ss(.2,.6,noise(300,340,30,3,2)+.2))
im=Image.new('L',(440,300)); d=ImageDraw.Draw(im)
for r in range(4):
    for g in range(6):
        x=14+g*70; y=12+r*72
        for i in range(4): d.line((x+i*12+random.gauss(0,1.5),y+random.gauss(0,2),x+i*12+random.gauss(0,2),y+52+random.gauss(0,3)),fill=random.randint(170,255),width=random.choice([2,3]))
        d.line((x-6,y+46+random.gauss(0,3),x+46,y+8+random.gauss(0,3)),fill=230,width=3)
a=np.asarray(im.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255; add('tally',(.60,.56,.46),a*ss(.2,.6,noise(440,300,30,3,2)+.25))
im=Image.new('L',(150,300)); d=ImageDraw.Draw(im); 
for cy,s in((70,1),(228,-1)):
    x=75-s*24; d.ellipse((x-20,cy-8,x+20,cy+36),fill=255); d.ellipse((x-24,cy-54,x+22,cy-4),fill=255); 
    for i in range(5): tx=x-s*20+s*i*10; ty=cy-60-[12,10,7,3,-3][i]; rr=[9,6.5,6,5.5,5][i]; d.ellipse((tx-rr,ty-rr,tx+rr,ty+rr),fill=255)
a=np.asarray(im.filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255; add('foot',(.05,.04,.03),ss(.3,.6,a)*(.35+.6*noise(150,300,14,4,6))*.8)
def txt(n,t,font,size,w,h,col,seed=0,drip=True,al=.9,wt=None):
    im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); f=ImageFont.truetype(F+font,size)
    if wt: f.set_variation_by_axes([wt])
    ls=t.split('\n'); y=h/2-(len(ls)-1)*size*.52
    for i,l in enumerate(ls): 
        L=Image.new('L',(w,h)); ld=ImageDraw.Draw(L); ld.text((w/2,y+i*size*1.02),l,font=f,fill=255,anchor='mm'); im=Image.fromarray(np.maximum(np.asarray(im),np.asarray(L.rotate(random.uniform(-3,3)))))
    a=np.asarray(im).astype(np.float32)/255; mx,my=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); nx=noise(w,h,9,4,seed)-.5; ny=noise(w,h,9,4,seed+1)-.5; a=cv2.remap(a,mx+nx*16,my+ny*14,cv2.INTER_LINEAR); q_=noise(w,h,40,3,seed+2); a=ss(.3,.6,a)*ss(.05,.45,q_+.22)
    if drip:
        o=a.copy(); g=noise(w,4,60,2,seed+7)[0]>.80
        for y in range(1,h): o[y]=np.maximum(o[y],np.where(g,o[y-1]*(.988-.02*(noise(w,4,60,2,seed+8)[0])),0))
        a=np.maximum(a,o*.9)
    add(n,col,a*al)
BR=(.13,.030,.018); CH=(.03,.028,.026); SC=(.66,.62,.50)
txt('t_tiho','ТИХО','RubikWetPaint-Regular.ttf',190,620,270,BR,1); txt('t_slysh','ОНА\nСЛЫШИТ','Neucha.ttf',150,560,360,CH,2,False); txt('t_nespi','НЕ СПИ','AmaticSC-Bold.ttf',210,520,240,SC,3,False,.8); txt('t_dysh','не дыши','Caveat.ttf',170,560,230,CH,4,False,.85,700); txt('t_nespl','я не сплю я не сплю\nя не сплю я не сплю\nя не сплю я не сплю\nя не сплю','Caveat.ttf',74,620,340,CH,5,False,.8,600); txt('t_golos','ЭТО НЕ ОН','Neucha.ttf',150,700,220,BR,6)
for k in range(2):
    a=np.zeros((400,400),np.float32); 
    for _ in range(3): a=np.maximum(a,cracks(400,400,60+k*7+_,3))
    add('crack%d'%k,(.03,.028,.024),cv2.GaussianBlur(a,(0,0),.7)*edge(400,400,.08)*.85)
A=np.zeros((S,S,4),np.float32); C={}; x=y=6; rh=0
IT=[(n,cv2.resize(im,None,fx=.84,fy=.84,interpolation=cv2.INTER_AREA)) for n,im in IT]
for n,im in sorted(IT,key=lambda q:-q[1].shape[0]):
    h,w=im.shape[:2]
    if x+w+6>S: x=6; y+=rh+6; rh=0
    assert y+h+6<=S,(n,y,h); A[y:y+h,x:x+w]=im; C[n]=[x/S,1-(y+h)/S,(x+w)/S,1-y/S,w/h]; x+=w+6; rh=max(rh,h)
# bleed colour outwards
rgb=A[...,:3].copy(); m=(A[...,3]>.01).astype(np.float32); 
for s in(3,9,27): b=cv2.GaussianBlur(rgb*m[...,None],(0,0),s); bm=cv2.GaussianBlur(m,(0,0),s); rgb=np.where((m>0)[...,None],rgb,np.where((bm>.003)[...,None],b/np.maximum(bm,1e-4)[...,None],rgb))
o=np.dstack([rgb[...,::-1],A[...,3]]); cv2.imwrite(OUT+'decals.png',(np.clip(o,0,1)*255+.5).astype(np.uint8)); json.dump(C,open(OUT+'decals.json','w')); print(len(C),y+rh)
bg=np.full((S,S,3),.55,np.float32); v=bg*(1-A[...,3:])+A[...,:3]*A[...,3:]; cv2.imwrite('/tmp/dec.jpg',cv2.resize((v[...,::-1]*255).astype(np.uint8),(1200,1200)),[1,85])
