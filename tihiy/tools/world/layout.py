# building plan. metres; x east, y north. walls are centre lines, thickness T
T=.24
FL=[dict(z=-3.7,h=2.9),dict(z=0.,h=3.3),dict(z=3.7,h=3.1)]
R={}   # id -> floor, rect, wall, floor, ceil
def room(i,f,x0,y0,x1,y1,wall,floor,ceil='ceil',h=None): R[i]=dict(f=f,r=(x0,y0,x1,y1),wall=wall,floor=floor,ceil=ceil,h=h or FL[f]['h'])
# --- first floor
room('cor1',1,0,9,46,11.8,'wcor1','fchk'); room('stA1',1,0,0,5,9,'wcor1','fconc'); room('garde',1,5,0,11,9,'wroom','fplank'); room('hall',1,11,0,23,9,'wcor1','fchk'); room('reg',1,23,0,28,9,'wroom','flino')
room('chief',1,28,0,35,9,'wpap','fparq'); room('ord',1,35,0,41,9,'wpap2','fparq'); room('stB1',1,41,0,46,9,'wcor1','fconc')
room('proc',1,0,11.8,8,20,'wtile','ftile'); room('hydro',1,8,11.8,18,20,'wtile','ftile'); room('dining',1,18,11.8,34,20,'wroom','flino'); room('kitchen',1,34,11.8,41,20,'wtile','ftile'); room('shield',1,41,11.8,46,16,'wbase','fconc','ceilb'); room('store',1,41,16,46,20,'wbase','fconc','ceilb')
# --- second floor
room('cor2',2,0,9,46,11.8,'wcor2','flino'); room('stA2',2,0,0,5,9,'wcor2','fconc'); room('stB2',2,41,0,46,9,'wcor2','fconc')
for i,(a,b) in dict(w1=(5,11),w2=(11,17),post=(17,22),w3=(22,28),w4=(28,35)).items(): room(i,2,a,0,b,9,'wcor2','fplank' if i!='post' else 'flino')
room('nan',2,35,0,41,9,'wpap','fplank'); room('wc',2,0,11.8,7,20,'wtile','ftile'); room('w5',2,7,11.8,14,20,'wcor2','fplank'); room('w6',2,14,11.8,21,20,'wcor2','fplank'); room('tv',2,21,11.8,33,20,'wroom','fparq')
room('slp',2,33,11.8,41,15.6,'wroom','flino'); room('slpc',2,33,15.6,41,20,'wtile','flino'); room('linen',2,41,11.8,46,20,'wroom','fplank')
# --- basement
room('bsA',0,0,0,5,9,'wbase','fconc','ceilb'); room('bc1',0,0,9,30,11.2,'wbase','fconc','ceilb'); room('laundry',0,5,0,17,9,'wbase','ftile','ceilb'); room('archive',0,17,0,26,9,'wbase','fconc','ceilb'); room('boiler',0,26,0,40,9,'wbase','fconc','ceilb')
room('quiet',0,6,11.2,24,22,'wbase','fconc','ceilb'); room('iso',0,24,11.2,30,17,'wtile','ftile','ceilb'); room('lock',0,0,11.2,6,17,'wbase','ftile','ceilb'); room('tunnel',0,40,3.2,64,5.8,'wbase','fconc','ceilb',2.4)
O=[]   # openings
def op(f,ax,c,u,w,z0,z1,kind,**k): O.append(dict(f=f,ax=ax,c=c,u=u,w=w,z0=z0,z1=z1,kind=kind,**k)); return O[-1]
def door(id,f,ax,c,u,leaf='panel',w=.94,h=2.09,tr=True,side=1,mat='dwood',**k): return op(f,ax,c,u,w,0,h+(.44 if tr else 0),'door',id=id,leaf=leaf,lh=h,tr=tr,side=side,mat=mat,**k)
def dbl(id,f,ax,c,u,leaf='dbl',w=1.66,h=2.13,tr=True,side=1,mat='dwood',**k): return op(f,ax,c,u,w,0,h+(.44 if tr else 0),'dbl',id=id,leaf=leaf,lh=h,tr=tr,side=side,mat=mat,**k)
def win(f,ax,c,u,w=1.5,z0=.86,z1=2.62,**k): return op(f,ax,c,u,w,z0,z1,'win',**k)
def gap(f,ax,c,u,w,z0=0,z1=2.6,**k): return op(f,ax,c,u,w,z0,z1,'gap',**k)
# 1F  (side: +1 = leaf swings to larger coordinate)
door('d_stA1',1,'y',9,2.5,'grid',1.5,2.3,False,-1,'mgreen'); door('d_stB1',1,'y',9,43.5,'grid',1.5,2.3,False,-1,'mgreen')
door('d_garde',1,'y',9,8,'panel',side=-1); gap(1,'y',9,17,5.0,0,2.75); door('d_reg',1,'y',9,26,'glass',side=-1); door('d_chief',1,'y',9,31.5,'panel',side=-1,mat='wvar'); door('d_ord',1,'y',9,38,'panel',side=-1)
door('d_proc',1,'y',11.8,4,'glass'); door('d_hydro1',1,'y',11.8,10.5,'glass'); door('d_hydro2',1,'y',11.8,16,'panel'); dbl('d_din1',1,'y',11.8,22); dbl('d_din2',1,'y',11.8,31); door('d_kit',1,'y',11.8,37.5,'panel'); door('d_shield',1,'y',11.8,43.5,'metal',tr=False,mat='mgrey')
door('d_gh',1,'x',11,7.7,'panel',side=-1); gap(1,'x',11,4.2,2.6,.98,2.25,counter=1); gap(1,'x',23,5.0,2.2,1.02,2.1,glass=1)
door('d_kd',1,'x',34,17.6,'panel',tr=False,side=1); gap(1,'x',34,14.2,1.7,1.0,2.0); door('d_store',1,'x',41,18.2,'panel',tr=False,side=1)
dbl('d_main',1,'y',0,17,'dbl',1.9,2.35,True,1,'wvar',ext=True); win(1,'y',0,13.1,1.7,ext=1); win(1,'y',0,20.9,1.7,ext=1,boards=0)
win(1,'y',0,8,1.5); win(1,'y',0,25.5,1.4,broken=.2); win(1,'y',0,30.2,1.4); win(1,'y',0,33.1,1.4); win(1,'y',0,38,1.7)
win(1,'y',0,2.5,1.5,2.25,3.28,small=1); win(1,'y',0,43.5,1.5,2.25,3.28,small=1)
for u in(2.4,5.6): win(1,'y',20,u,1.5,1.2,2.75)
for i,u in enumerate((10,13,16)): win(1,'y',20,u,1.6,1.35,2.75,broken=.25)
for i,u in enumerate((20,23,26,29,32)): win(1,'y',20,u,2.0,.72,2.82,broken=[0,.35,0,.2,0][i])
for u in(36,39): win(1,'y',20,u,1.4,1.1,2.7)
win(1,'x',0,10.4,1.6,.8,2.65); win(1,'x',46,10.4,1.6,.8,2.65,boards=4,broken=.6)
# 2F
door('d_stA2',2,'y',9,2.5,'grid',1.5,2.3,False,-1,'mgreen'); door('d_stB2',2,'y',9,43.5,'grid',1.5,2.3,False,-1,'mgreen')
door('d_w1',2,'y',9,8,'glass',side=-1); door('d_w2',2,'y',9,14,'glass',side=-1); gap(2,'y',9,19.5,4.1,0,2.6); door('d_w3',2,'y',9,25,'glass',side=-1); door('d_w4',2,'y',9,31.5,'glass',side=-1); door('d_nan',2,'y',9,38,'panel',side=-1,mat='wvar')
door('d_wc',2,'y',11.8,3.5,'panel'); door('d_w5',2,'y',11.8,10.5,'glass'); door('d_w6',2,'y',11.8,17.5,'panel'); dbl('d_tv',2,'y',11.8,24.5); door('d_tv2',2,'y',11.8,30.6,'panel'); door('d_slp',2,'y',11.8,37,'panel',mat='wvar'); door('d_linen',2,'y',11.8,43.5,'panel')
gap(2,'y',15.6,36.1,3.6,1.0,2.15,glass=1); door('d_slpc',2,'y',15.6,39.7,'metal',tr=False,mat='mgrey')
for u in(6.9,9.3,12.9,15.3,23.9,26.3): win(2,'y',0,u,1.3,.86,2.55)
win(2,'y',0,19.5,1.6,.86,2.55); 
for u in(30.1,33.0): win(2,'y',0,u,1.4,.86,2.55,broken=.3)
win(2,'y',0,38,1.5,.86,2.55); win(2,'y',0,2.5,1.5,1.0,2.5,small=1,dz=-1.85); win(2,'y',0,43.5,1.5,1.0,2.5,small=1,dz=-1.85)
for u in(1.9,5.1): win(2,'y',20,u,1.2,1.5,2.55)
for u in(8.9,12.1,15.9,19.1): win(2,'y',20,u,1.5,.86,2.6)
for u in(23,26,29,31.6): win(2,'y',20,u,1.8,.8,2.65,broken=.12)
win(2,'y',20,43.5,1.2,1.2,2.5); win(2,'x',0,10.4,1.6,.8,2.6); win(2,'x',46,10.4,1.6,.8,2.6)
# basement
gap(0,'y',9,2.5,1.3,0,2.15); door('d_lau1',0,'x',5,7.3,'metal',tr=False,mat='mgrey'); door('d_lau2',0,'y',9,12.5,'metal',tr=False,mat='mgrey',side=-1); door('d_arch',0,'y',9,20.5,'metal',tr=False,mat='mgrey',side=-1); door('d_boil',0,'y',9,28,'metal',1.0,2.09,False,-1,'mgrey')
door('d_ab',0,'x',26,3.6,'metal',tr=False,mat='mgrey'); door('d_lock',0,'y',11.2,3,'panel',tr=False); dbl('d_q1',0,'y',11.2,10,'metal',1.7,2.12,False,1,'mgrey'); dbl('d_q2',0,'y',11.2,20,'metal',1.7,2.12,False,1,'mgrey')
door('d_iso',0,'x',24,14,'metal',tr=False,mat='mgrey',side=-1); door('d_iso2',0,'y',11.2,27,'metal',tr=False,mat='mgrey'); door('d_tun',0,'x',40,4.5,'metal',1.0,2.05,False,1,'mgrey'); gap(0,'x',64,4.5,1.2,0,2.1,ext=1)
for u in(7.5,11,14.5): win(0,'y',0,u,1.2,2.05,2.65,small=1)
# lamps: floor, x, y, z(rel), type, group 0..5, colour, power
L=[]
def lamp(f,x,y,z,kind,g,col=(1,.78,.50),p=1.,**k): L.append(dict(f=f,x=x,y=y,z=z,kind=kind,g=g,col=col,p=p,**k))
for i,x in enumerate((4,11,18,25,32,39)): lamp(1,x,10.4,3.3,'pend',i//2,p=1.)
lamp(1,14.5,4.5,3.3,'pend',3); lamp(1,19.5,4.5,3.3,'pend',3); lamp(1,37.5,15.5,3.3,'pend',3); lamp(1,36.4,2.0,1.1,'desk',4,(1,.70,.36),.55); lamp(1,43.5,12.3,2.7,'red',5,(1,.10,.05),.55); lamp(1,13,16,3.3,'pend',5,(.86,.93,1.))
for i,x in enumerate((4,11,18,25,32,39)): lamp(2,x,10.4,3.1,'globe',i//2,p=.9)
lamp(2,18.3,6.6,1.12,'desk',3,(1,.70,.36),.55); lamp(2,38,4.5,3.1,'globe',4,(1,.66,.36),.6); lamp(2,27,18.4,1.0,'tvglow',5,(.55,.72,1.),.55); lamp(2,37,13.6,3.1,'globe',3,(1,.85,.62),.7)
lamp(0,4,10.1,2.9,'cage',0,(1,.72,.40),.7); lamp(0,16,10.1,2.9,'cage',1,(1,.72,.40),.7); lamp(0,27,10.1,2.9,'cage',1,(1,.72,.40),.7); lamp(0,10.5,16.6,2.9,'cage',2,(1,.16,.08),.6); lamp(0,19.5,16.6,2.9,'cage',2,(1,.16,.08),.6)
lamp(0,33,4.5,2.9,'cage',3,(1,.66,.34),.9); lamp(0,24.7,7.6,1.15,'crt',4,(.6,.8,1.),.45); lamp(0,27,14,2.9,'cage',5,(.80,.92,1.),.8); lamp(0,52,4.5,2.4,'cage',3,(1,.66,.34),.5)
MOON=(.46,-.70,-.55)   # direction of light travel
