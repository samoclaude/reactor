import sys; sys.path.insert(0,'/home/claude/th/tex')
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np, json, random, math, os
from kit import noise,ss,drips,cracks
F='/home/claude/th/fonts/'
def ft(n,s,w=None):
    f=ImageFont.truetype(F+n+'.ttf',s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
S=2048; cells={}; X=[4,4,0]
def cell(n,w,h):
    x,y,rh=X
    if x+w+4>S: x=4; y+=rh+4; rh=0
    assert y+h+4<=S,(n,y,h); X[0]=x+w+4; X[1]=y; X[2]=max(rh,h); cells[n]=(x,y,w,h); return x,y
A=Image.new('RGB',(S,S),(90,84,70)); 
def paperbg(w,h,c=(196,182,146),seed=0,st=.5):
    n1=noise(w,h,3,5,seed); n2=noise(w,h,9,5,seed+1); im=np.ones((h,w,3),np.float32)*np.array(c)/255; im*=(.80+.24*n1)[...,None]; q=np.abs(n1-.62); im*=1-(np.exp(-(q/.018)**2)*.35*st)[...,None]*np.array([.4,.7,1.]); im*=1-(ss(.55,1,n2)*.30*st)[...,None]*np.array([.6,.8,1.])
    yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))/min(w,h); im*=(.72+.28*ss(0,.08,e+.03*n2))[...,None]; return Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8))
def worn(im,seed,amt=.5):
    w,h=im.size; a=np.asarray(im).astype(np.float32)/255; n=noise(w,h,30,4,seed); m=ss(1-amt*.35,1-amt*.35+.06,n*.7+.3*noise(w,h,4,4,seed+3)); a=a*(1-m[...,None])+np.array([.70,.66,.55])*m[...,None]; d=drips(w,h,seed,8,0,.8,(4,18)); a*=1-(d*.4*amt)[...,None]*np.array([.6,.8,1.]); return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
def ctext(d,cx,y,t,f,fill,sp=0): 
    w=d.textlength(t,font=f); d.text((cx-w/2,y),t,font=f,fill=fill); return y+f.size+sp
ITEMS=[]
def put(n,im): ITEMS.append((n,im.convert('RGB')))
def pack():
    for n,im in sorted(ITEMS,key=lambda q:-q[1].size[1]): x,y=cell(n,*im.size); A.paste(im,(x,y))
# --- signs
def sign(n,t,num=None,w=400,h=104,bg=(214,208,188),fg=(38,34,30)):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle((5,5,w-6,h-6),outline=fg,width=3); s=60
    while d.textlength(t,font=ft('Oswald',s,500))>w-40: s-=2
    f=ft('Oswald',s,500); d.text((w/2,h/2-2),t,font=f,fill=fg,anchor='mm')
    for x in(14,w-15): d.ellipse((x-3,h/2-3,x+3,h/2+3),fill=(120,105,80))
    put(n,worn(im,sum(map(ord,n)),.75))
for n,t in dict(s_proc='ПРОЦЕДУРНАЯ',s_hydro='ВОДОЛЕЧЕБНИЦА',s_din='СТОЛОВАЯ',s_kit='КУХНЯ',s_shield='ЩИТОВАЯ',s_reg='РЕГИСТРАТУРА',s_chief='ГЛАВНЫЙ ВРАЧ',s_ord='ОРДИНАТОРСКАЯ',s_garde='ГАРДЕРОБ',s_w1='ПАЛАТА № 1',s_w2='ПАЛАТА № 2',s_w3='ПАЛАТА № 3',s_w4='ПАЛАТА № 4',s_w5='ПАЛАТА № 5',s_w6='ПАЛАТА № 6',s_wc='УМЫВАЛЬНАЯ',s_tv='КОМНАТА ОТДЫХА',s_slp='КАБИНЕТ СНА',s_linen='БЕЛЬЕВАЯ',s_nan='НЯНЯ',s_lau='ПРАЧЕЧНАЯ',s_arch='АРХИВ',s_boil='КОТЕЛЬНАЯ',s_quiet='ТИХАЯ КОМНАТА',s_iso='ИЗОЛЯТОР').items(): sign(n,t)
sign('s_1f','1 ЭТАЖ',w=260,h=104); sign('s_2f','2 ЭТАЖ',w=260,h=104); sign('s_up','ПАЛАТЫ — 2 ЭТАЖ',w=400)
im=Image.new('RGB',(400,150),(22,70,40)); d=ImageDraw.Draw(im); d.text((200,72),'ВЫХОД',font=ft('Oswald',104,600),fill=(214,232,206),anchor='mm'); d.rectangle((6,6,393,143),outline=(200,220,190),width=5); put('exit',worn(im,3,.5))
# --- posters
def poster(w,h,bg,seed): return paperbg(w,h,bg,seed)
im=poster(420,600,(186,172,132),11); d=ImageDraw.Draw(im); y=ctext(d,210,26,'РЕЖИМ ДНЯ',ft('Oswald',58,600),(120,28,22),12); ctext(d,210,y-4,'отделения нарушений сна',ft('PT_Sans-Web-Regular',22),(50,44,38))
rows=[('7:00','Подъём'),('7:30','Температура'),('8:30','Завтрак'),('9:30','Процедуры, ванны'),('12:30','Обед'),('13:00','ТИХИЙ ЧАС'),('16:00','Полдник'),('17:00','Прогулка'),('19:00','Ужин'),('21:00','Обход няни'),('22:00','ТИХИЙ ЧАС')]
y=146
for a,b in rows:
    r=b.isupper(); d.text((46,y),a,font=ft('PT_Sans-Web-Bold',26),fill=(120,28,22) if r else (42,38,34)); d.text((140,y),b,font=ft('PT_Sans-Web-Bold' if r else 'PT_Sans-Web-Regular',26),fill=(120,28,22) if r else (42,38,34)); d.line((44,y+35,376,y+35),fill=(120,108,84),width=1); y+=38.5
put('p_day',worn(im,12,.5))
im=poster(420,600,(150,60,44),21); d=ImageDraw.Draw(im); d.rectangle((20,20,399,579),outline=(226,212,176),width=5); put('p_quiet',im)     # nurse portrait is painted in later
im=poster(620,190,(176,160,118),31); d=ImageDraw.Draw(im); ctext(d,310,22,'КОГДА Я ЕМ —',ft('Oswald',66,600),(110,30,22)); ctext(d,310,98,'Я ГЛУХ И НЕМ',ft('Oswald',66,600),(110,30,22)); put('p_eat',worn(im,33,.7))
im=poster(400,540,(148,166,160),41); d=ImageDraw.Draw(im); y=ctext(d,200,30,'СОН —',ft('Oswald',86,600),(28,44,56),10); y=ctext(d,200,y,'ЛУЧШЕЕ',ft('Oswald',72,600),(28,44,56),6); ctext(d,200,y,'ЛЕКАРСТВО',ft('Oswald',58,600),(28,44,56)); d.ellipse((130,330,270,470),fill=(214,206,170)); d.ellipse((160,312,300,452),fill=(120,140,136)); 
for i,(x,yy,s) in enumerate(((96,340,34),(70,390,26),(110,430,20))): d.text((x,yy),'z',font=ft('Oswald',s+20,600),fill=(28,44,56))
ctext(d,200,490,'Не шуми! Рядом спят.',ft('PT_Sans-Web-Bold',26),(28,44,56)); put('p_sleep',worn(im,42,.6))
im=poster(560,400,(196,190,164),51); d=ImageDraw.Draw(im); ctext(d,280,12,'ПЛАН ЭВАКУАЦИИ. 1 ЭТАЖ',ft('Oswald',30,600),(40,36,32))
sys.path.insert(0,'/home/claude/th/world')
import layout as Y
def plan(d,f,ox,oy,k,col=(40,36,32),lab=True):
    for i,q in Y.R.items():
        if q['f']!=f: continue
        x0,y0,x1,y1=q['r']; d.rectangle((ox+x0*k,oy-y1*k,ox+x1*k,oy-y0*k),outline=col,width=2)
    for o in Y.O:
        if o['f']==f and o['kind'] in('door','dbl','gap') and o['z0']<.05:
            a=o['w']/2; c=o['c']; u=o['u']
            if o['ax']=='y': d.line((ox+(u-a)*k,oy-c*k,ox+(u+a)*k,oy-c*k),fill=(196,190,164),width=4)
            else: d.line((ox+c*k,oy-(u-a)*k,ox+c*k,oy-(u+a)*k),fill=(196,190,164),width=4)
plan(d,1,30,330,10.8)
for t,x,y in (('Процедурная',4,16),('Ванны',13,16),('Столовая',26,16),('Кухня',37.5,16),('Щит.',43.5,14),('Гардероб',8,4.5),('Вестибюль',17,4.5),('Регистр.',25.5,4.5),('Гл. врач',31.5,4.5),('Ордин.',38,4.5),('Лест.',2.5,4.5),('Лест.',43.5,4.5)): d.text((30+x*10.8,330-y*10.8),t,font=ft('PT_Sans-Web-Regular',12),fill=(40,36,32),anchor='mm')
d.text((30+17*10.8,346),'ВЫХОД',font=ft('Oswald',20,600),fill=(20,110,50),anchor='mm'); d.line((30+17*10.8,300,30+17*10.8,332),fill=(20,110,50),width=3); put('p_plan',worn(im,52,.4))
im=poster(300,380,(206,196,166),61); d=ImageDraw.Draw(im); ctext(d,150,14,'ФЕВРАЛЬ',ft('Oswald',44,600),(120,28,22)); ctext(d,150,66,'1987',ft('Oswald',34,500),(42,38,34))
for i in range(28):
    x=34+(i+6)%7*36; y=130+(i+6)//7*44; d.text((x,y),str(i+1),font=ft('PT_Sans-Web-Bold',24),fill=(120,28,22) if (i+6)%7>4 else (42,38,34))
    if i<17: d.line((x-4,y+4,x+28,y+26),fill=(60,20,16),width=3)
put('p_cal',worn(im,62,.4))
# portrait with scratched-out face
im=Image.new('RGB',(260,340),(58,50,42)); d=ImageDraw.Draw(im); d.rectangle((0,0,259,339),outline=(96,66,36),width=16); d.ellipse((90,80,170,190),fill=(118,104,86)); d.polygon([(40,330),(70,220),(130,195),(190,220),(220,330)],fill=(34,32,34)); r=random.Random(3)
for i in range(60): a=r.random()*6.28; x,y=130+r.gauss(0,16),134+r.gauss(0,20); d.line((x-math.cos(a)*36,y-math.sin(a)*36,x+math.cos(a)*36,y+math.sin(a)*36),fill=(168,154,130),width=1)
put('p_port',im.filter(ImageFilter.GaussianBlur(.7)))
# noticeboard
im=Image.new('RGB',(600,400),(74,52,34)); d=ImageDraw.Draw(im); r=random.Random(9)
for i in range(11):
    w,h=r.choice([(120,160),(150,110),(100,140),(130,90)]); q=paperbg(w,h,r.choice([(206,196,166),(190,186,170),(202,180,140)]),i+70); qd=ImageDraw.Draw(q); y=12
    while y<h-12: qd.line((10,y,10+(w-20)*r.uniform(.5,1),y),fill=(70,64,56),width=2); y+=9
    im.paste(q.rotate(r.uniform(-5,5),expand=True,fillcolor=(74,52,34)),(r.randrange(10,600-w-20),r.randrange(10,400-h-16)))
put('p_board',im)
# patient cards & tape labels
names=['Жанна О.','Виктор Л.','Сауле Н.','Пётр А.','Айгуль М.','Борис Т.','Нина К.','Ерлан С.','Зинаида Г.','Марат Ж.','Ольга Р.','Тимофей Д.']
im=poster(480,300,(198,184,146),81); d=ImageDraw.Draw(im)
for i in range(12):
    x=8+(i%3)*158; y=8+(i//3)*73; d.rectangle((x,y,x+148,y+63),fill=(216,206,176),outline=(90,80,64),width=2); d.text((x+74,y+20),names[i],font=ft('BadScript-Regular',22),fill=(28,30,64),anchor='mm'); d.text((x+74,y+47),'%02d.%02d.87'%(i*2+3,i%3+1),font=ft('BadScript-Regular',15),fill=(28,30,64),anchor='mm')
put('p_tapes',im)
im=Image.new('RGB',(256,256),(206,200,180)); d=ImageDraw.Draw(im)
for i in range(60): a=i*math.pi/30; r0=112 if i%5 else 100; d.line((128+math.sin(a)*r0,128-math.cos(a)*r0,128+math.sin(a)*120,128-math.cos(a)*120),fill=(30,28,26),width=4 if i%5==0 else 1)
for i in range(1,13): a=i*math.pi/6; d.text((128+math.sin(a)*84,128-math.cos(a)*84),str(i),font=ft('PT_Sans-Web-Bold',26),fill=(30,28,26),anchor='mm')
put('clock',worn(im,91,.4))
pack(); A.save('/home/claude/th/tex/out/atlas_raw.png'); json.dump({n:[x/S,1-(y+h)/S,(x+w)/S,1-y/S,w/h] for n,(x,y,w,h) in cells.items()},open('/home/claude/th/tex/out/atlas.json','w')); print(len(cells),X)
