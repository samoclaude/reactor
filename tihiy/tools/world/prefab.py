import sys; sys.path.insert(0,'/home/claude/th/world')
from props import *; from pack import *
import json,pickle
from dress import handset
Z=pickle.load(open('/home/claude/th/world/out/geo.pkl','rb')); AT=json.load(open('/home/claude/th/tex/out/atlas.json'))
OUT='/home/claude/th/game/public/data/'; P=Pack(); M={}
def add(name,g):
    lo,hi=g.bounds(); by={}
    for x in g.b: by.setdefault(x['m'],[]).append(x)
    ms=[]
    for m,L in by.items():
        p=np.concatenate([x['p'] for x in L]); n=np.concatenate([x['n'] for x in L]); t=np.concatenate([x['t'] for x in L]); c=np.concatenate([x['c'] for x in L]); o=0; I=[]
        for x in L: I.append(np.asarray(x['i'])+o); o+=len(x['p'])
        I=np.concatenate(I).reshape(-1); k=f'{name}.{m}'; P.add(k+'.p',y3(p).astype(np.float32)); P.add(k+'.n',oct8(y3(n))); P.add(k+'.t',t.astype(np.float32)); P.add(k+'.c',np.clip(np.round(c*85),0,255).astype(np.uint8)); P.add(k+'.i',I.astype(np.uint16)); ms.append(m)
    M[name]=dict(m=ms,lo=y3(np.array([lo[0],hi[1],lo[2]])).round(4).tolist(),hi=y3(np.array([hi[0],lo[1],hi[2]])).round(4).tolist())
# door leaves
DO={}
for o in Z['O']:
    if 'id' not in o: continue
    j=.035; W_=o['w']-2*j; h=o['lh']-.012; k='metal' if o['leaf']=='metal' else o['leaf']
    if o['kind']=='dbl': w=W_/2-.004
    else: w=W_-.008
    key=f"L_{k}_{round(w*1000)}_{round(h*1000)}_{o['mat']}"
    if key not in M: add(key,door_leaf(w,h,k,o['mat']) if k!='dbl' or o['mat']!='mgrey' else door_leaf(w,h,'metal',o['mat']))
    DO[o['id']]=dict(p=key,w=w,h=h)
P.meta['doors']=DO
add('wd_l',wardrobe_door(open_=True)); add('wd_r',wardrobe_door(flip=True,open_=True))
def lkd():
    w,h=.404,1.735; g=G(); m='mgreen'; z0,z1=h-.33,h-.09; sx=.075
    g+=box(w,.018,z0,m,.003,.35,None,(w/2,0,0)); g+=box(w,.018,h-z1,m,.003,.35,None,(w/2,0,z1))
    for x in(sx/2,w-sx/2): g+=box(sx,.018,z1-z0,m,.002,.35,None,(x,0,z0))
    n=6; st=(z1-z0)/n
    for i in range(n): g+=box(w-2*sx,.004,.030,m,0,None,None).xf(rotx(.75),(w/2,0,z0+i*st+.004))
    g+=box(.03,.03,.09,'msteel',.004,None,None,(w-.045,-.018,.86)); g+=box(.12,.003,.05,'pap',0,None,None,(w/2,-.0105,h-.45)); return g
add('lk_d',lkd()); add('wheelchair',wheelchair()); add('chair',chair()); add('stool',stool()); add('valve',valve_wheel(.15)); add('handset',handset()); add('slippers',(lambda g:(g.__iadd__(shoe((.55,.20,.16)).at(-.07,0,0,.06)),g.__iadd__(shoe((.55,.20,.16)).at(.07,.01,0,-.05)))[1])(G()))
def key_(c=(1,.9,.6),tag=(.55,.36,.2)):
    g=tube([(.012*math.cos(a),.012*math.sin(a),0) for a in np.linspace(0,2*np.pi,13)[:-1]],.0022,'msteel',6,c,closed=True); g+=tube([(.012,0,0),(.062,0,0)],.0026,'msteel',6,c)
    for x,l in((.050,.012),(.056,.009),(.061,.013)): g+=box(.0032,l,.0022,'msteel',0,None,c,(x,-l/2,-.0011))
    g+=tube([(-.022+.013*math.cos(a),.013*math.sin(a)*.8,.001) for a in np.linspace(0,2*np.pi,15)[:-1]],.0012,'msteel',5,None,closed=True); g+=box(.055,.026,.004,'dwoodb',.001,None,tag,(-.060,0,-.002)); return g
add('key',key_().xf(None,(0,0,.004),1.5)); add('key2',key_((.7,.75,.8),(.5,.08,.06)).xf(None,(0,0,.004),1.5))
g=box(.045,.030,.070,'plas',.004,None,(.55,.55,.58)); g+=box(.032,.0008,.030,'pap',0,None,(.75,.8,.85),(0,-.0155,.030)); g+=box(.012,.003,.006,'msteel',0,None,(1.2,1,.5),(-.010,0,.0695)); g+=box(.012,.003,.006,'msteel',0,None,(1.2,1,.5),(.010,0,.0695)); add('batt',g)
g=tube([(0,0,.012),(0,0,.078)],.018,'porc',14,(.95,.92,.85)); 
for z in(0,.076): g+=cyl(.021,.014,'msteel',14,.002,(1.1,1.,.75)).at(0,0,z)
for z in(-.022,.088): g+=box(.004,.022,.024,'msteel',.001,None,(1.1,1.,.75),(0,0,z))
add('fuse',g.xf(rotx(np.pi/2),(0,.04,.022),1.25))
g=box(.100,.064,.010,'plas',.002,None,(1.3,1.2,1.1)); g+=box(.090,.040,.0008,'pap',0,None,None,(0,.006,.0098)); 
for x in(-.021,.021): g+=cyl(.0075,.0012,'plas',10,0,(.2,.2,.2)).at(x,0,.0100)
add('cass',g)
g=G()
for s in(1,-1):
    g+=box(.085,.007,.0022,'msteel',.0008,None,(1.1,1.1,1.15)).at(.045*math.cos(.10*s),.045*math.sin(.10*s),.001*(s+1),.10*s); g+=tube([(0,0,.002+.001*s),(-.05,-s*.012,.002)],.0022,'msteel',5,(1.1,1.1,1.15)); g+=tube([(-.066+.017*math.cos(a),-s*.018+.012*math.sin(a),.002) for a in np.linspace(0,2*np.pi,15)[:-1]],.0024,'msteel',5,(1.1,1.1,1.15),closed=True)
add('sciss',g.xf(None,(0,0,.002),1.5))
g=box(.058,.034,.115,'plas',.006,None,(.8,.8,.75)); g+=tube([(.018,0,.113),(.018,0,.235)],[.0055,.004],'plas',8,(.5,.5,.5)); g+=cyl(.007,.012,'plas',10,.001,(1.2,1.2,1.2)).at(-.012,0,.114); 
for i in range(6): g+=box(.036,.002,.0025,'plas',0,None,(.2,.2,.2),(0,-.0175,.018+i*.0065))
g+=box(.036,.0015,.022,'glassy',0,None,(.3,.4,.3),(0,-.0178,.074)); g+=box(.010,.004,.040,'plas',.001,None,(1.6,.5,.2),(-.031,0,.055)); add('radio',g.xf(None,(0,0,0),1.15))
g=box(.058,.115,.062,'plas',.010,None,(.75,.75,.8)); g+=tube([(0,-.055,.036),(0,-.085,.036)],.024,'plas',16,(.5,.5,.5)); g+=cyl(.019,.001,'glassy',16,0,(.2,.2,.35)).xf(rotx(np.pi/2),(0,-.0858,.036)); g+=box(.006,.075,.052,'plas',.002,None,(.6,.6,.6),(.045,.0,.005)); g+=box(.0008,.062,.040,'glassy',0,None,(.1,.12,.15),(.0495,0,.011)); g+=tube([(-.031,-.045,.03),(-.047,-.02,.036),(-.047,.03,.036),(-.031,.05,.03)],.006,'fabg',6,(.5,.5,.5)); add('camc',g)
g=box(.055,.015,.16,'plas',.003,None,(.4,.4,.4)); g+=box(.075,.045,.022,'plas',.004,None,(2.,.4,.3),(0,-.025,.13)); add('lever',g)
add('sheetp',paper(.21,.297,.012,None,'pap',(1.05,1.02,.95),3)); add('tvscr',tv_screen())
g=box(.09,.055,.15,'mwhite',.012,None,(.9,.9,.9)); add('mug',lathe([(0,0),(.036,0),(.04,.01),(.04,.09),(.036,.09),(.034,.012),(0,.01)],'porc',14))
TC_=(.26,.26,.30)
g=tube([(-.085,0,.022),(.045,0,.022)],.0155,'msteel',18,TC_)
for i in range(8): g+=tube([(-.070+i*.011,0,.022),(-.065+i*.011,0,.022)],.0168,'plas',16,(.35,.35,.38))
g+=tube([(.040,0,.022),(.058,0,.022),(.074,0,.022),(.096,0,.022)],[.0155,.0215,.0225,.0225],'msteel',20,TC_); g+=tube([(.088,0,.022),(.0945,0,.022)],.0236,'plas',20,(.4,.4,.42)); g+=tube([(.0955,0,.022),(.0968,0,.022)],.0190,'glassy',18,(1.6,1.5,1.2)); g+=tube([(-.094,0,.022),(-.084,0,.022)],.0140,'plas',14,(.3,.3,.3)); g+=box(.016,.009,.004,'plas',.001,None,(2.,.5,.25),(.022,0,.0375)); add('torch',g.xf(None,(0,0,0),1.15))
# ---- the inside of a wide locker. x right, y out of the door
g=G(); X0,X1,Y0,Y1,H_=-.29,.72,-.27,.262,1.93
g+=grid((X1,Y0,0),(X0-X1,0,0),(0,0,H_),4,8,'mgreen',uvs=(0,0,.7,1.3)); g+=grid((X1,Y1,0),(0,Y0-Y1,0),(0,0,H_),2,8,'mgreen',uvs=(.2,0,.55,1.3)); g+=grid((X0,Y0,0),(0,Y1-Y0,0),(0,0,H_),2,8,'mgreen',uvs=(.6,0,.95,1.3)); g+=grid((X0,Y0,H_),(0,Y1-Y0,0),(X1-X0,0,0),2,4,'mgreen',uvs=(0,0,.4,.7)); g+=grid((.215,Y1,0),(X1-.215,0,0),(0,0,H_),2,8,'mgreen',uvs=(.3,0,.65,1.3)); g+=grid((X0,Y1,0),(.075,0,0),(0,0,H_),1,8,'mgreen',uvs=(.3,0,.36,1.3))
g+=tube([(X0,-.02,1.80),(X1,-.02,1.80)],.010,'msteel',8)
for x in(-.12,.52): g+=tube([(x,-.02,1.80),(x,-.02,1.74),(x+.02,-.02,1.72),(x+.035,-.02,1.735)],.003,'msteel',5)
add('lk_in',g)
# ---- a car from the inside. x right, y forward
g=G(); LE=(.55,.52,.50); PL_=(.42,.42,.44)
for x in(-.37,.37):
    g+=softbox(.50,.52,.15,'leat',.05,10,.012,LE).at(x,-.28,.30); b=softbox(.50,.62,.13,'leat',.05,12,.012,LE).xf(rotx(np.pi/2+.22),(x,-.60,.72)); g+=b; g+=softbox(.27,.17,.09,'leat',.035,8,.006,LE).xf(rotx(np.pi/2+.12),(x,-.72,1.13))
    for q in(-.06,.06): g+=tube([(x+q,-.70,1.00),(x+q,-.72,1.10)],.007,'msteel',6)
g+=softbox(1.30,.50,.16,'leat',.05,14,.012,LE).at(0,-1.22,.30); g+=softbox(1.30,.62,.14,'leat',.05,16,.012,LE).xf(rotx(np.pi/2+.30),(0,-1.55,.74))
g+=box(1.46,.42,.30,'plas',.05,.2,PL_,(0,.52,.62)); g+=box(1.44,.20,.05,'plas',.02,None,PL_,(0,.30,.86)); g+=box(.24,.05,.14,'plas',.01,None,(.25,.25,.27),(.02,.30,.66)); g+=tube([(-.37+.175*math.cos(a),.12+.05*math.sin(a),.82+.17*math.sin(a)) for a in np.linspace(0,2*np.pi,25)[:-1]],.016,'leat',8,(.4,.4,.4),closed=True); g+=box(.30,.05,.05,'plas',.02,None,PL_,(-.37,.13,.80)); g+=box(.20,.55,.20,'plas',.03,None,PL_,(0,-.25,.22)); g+=tube([(0,-.06,.42),(0,-.02,.60)],.011,'msteel',7); g+=lathe([(0,-.02),(.026,-.012),(.028,.01),(0,.03)],'plas',12,(.4,.4,.4)).at(0,-.02,.61)
for x in(-1,1):
    g+=box(.05,2.1,.52,'plas',.02,.3,PL_,(x*.76,-.62,.26)); g+=box(.07,.62,.05,'leat',.015,None,LE,(x*.71,-.30,.62)); g+=box(.07,.55,.05,'leat',.015,None,LE,(x*.71,-1.15,.62)); g+=box(.04,2.1,.03,'plas',.01,None,(.6,.6,.6),(x*.755,-.62,.78))
    g+=tube([(x*.74,.62,.90),(x*.62,.10,1.33)],.035,'plas',7,PL_); g+=box(.045,.10,.56,'plas',.015,None,PL_,(x*.735,-.72,.78)); g+=tube([(x*.72,-1.55,.80),(x*.60,-1.40,1.33)],.045,'plas',7,PL_); g+=box(.06,1.7,.05,'plas',.02,None,PL_,(x*.62,-.62,1.31))
    g+=grid((x*.752,.55,.80),(0,-1.22,0),(-x*.11,0,.52),1,1,'glass',uvs=(0,0,.4,.3)); g+=grid((x*.752,-.77,.80),(0,-.72,0),(-x*.11,0,.52),1,1,'glass',uvs=(.4,0,.7,.3))
g+=box(1.30,1.75,.035,'fabg',.015,.2,(.62,.60,.56),(0,-.62,1.335)); g+=box(1.5,2.4,.04,'fabg',.0,.4,(.25,.25,.25),(0,-.55,.10)); g+=box(1.36,.40,.03,'plas',.01,None,PL_,(0,-1.86,.80)); g+=grid((-.66,-2.02,.82),(1.32,0,0),(0,.48,.52),1,1,'glass',uvs=(0,.3,.5,.6)); g+=grid((-.70,.72,.90),(1.40,0,0),(0,-.62,.44),1,1,'glass',uvs=(.1,.3,.6,.6)); g+=box(.26,.02,.075,'plas',.01,None,(.3,.3,.3),(0,.12,1.22)); g+=box(.9,.05,.42,'mgrey',.01,None,(.2,.2,.22),(0,-2.10,.34))
add('car',g)
P.meta['P']=M; P.save(OUT+'prefab.bin'); print(len(M),{k:len(v['m']) for k,v in M.items()})
