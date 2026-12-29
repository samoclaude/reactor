import sys; sys.path.insert(0,'/home/claude/th/world')
from build import *
AT=json.load(open('/home/claude/th/tex/out/atlas.json')); DC=json.load(open('/home/claude/th/tex/out/decals.json'))
GL={}
def glb(n,s=1.,c=(1,1,1)):
    if n not in GL: d=np.load('/home/claude/th/models/npz/'+n+'.npz'); GL[n]={k:d[k] for k in d.files}
    d=GL[n]; g=G(); g.add(d['p']*s,d['n'],d['t'],d['i'],'props',c); return g
DEC={i:G() for i in R}
def wside(r,side):
    x0,y0,x1,y1=R[r]['r']; t=T/2
    return dict(S=((0,y0+t),0,(0,1)),N=((0,y1-t),np.pi,(0,-1)),W=((x0+t,0),-np.pi/2,(1,0)),E=((x1-t,0),np.pi/2,(-1,0)))[side]
def onwall(r,side,u,z,g,off=.0,solid=False,dec=False,rot=0):
    """g is modelled facing -y; wall hangs behind it"""
    (px,py),_,n=wside(r,side); rz={'S':np.pi,'N':0,'W':np.pi/2,'E':-np.pi/2}[side]
    x,y=(u,py) if side in 'SN' else (px,u); x+=n[0]*off; y+=n[1]*off
    if rot: g=g.xf(roty(rot))
    if dec: DEC[r]+=g.at(x,y,fz(r)+z,rz)
    else: put(r,g,x,y,rz,z,solid)
def pic(n,h,frame=0):
    u=AT[n]; w=h*u[4]; g=G()
    if frame: g+=box(w+.05,.022,h+.05,'wvar',.004,None,None,(0,-.012,-h/2-.025)); g+=grid((-w/2,-.0245,-h/2),(w,0,0),(0,0,h),2,2,'poster',uvs=u[:4],n=(0,-1,0))
    else: g+=grid((-w/2,-.006,-h/2),(w,0,0),(0,0,h),2,3,'poster',uvs=u[:4],n=(0,-1,0))
    return g
def signp(n,h=.115): u=AT[n]; w=h*u[4]; g=box(w+.006,.008,h+.006,'mwhite',.002,None,None,(0,-.004,-h/2-.003)); g+=grid((-w/2,-.0095,-h/2),(w,0,0),(0,0,h),1,1,'poster',uvs=u[:4],n=(0,-1,0)); return g
def dq(n,h,c=(1,1,1),w=None): u=DC[n]; w=w or h*u[4]; return grid((-w/2,-.004,-h/2),(w,0,0),(0,0,h),4,4,'decal',uvs=u[:4],n=(0,-1,0),c=c)
def wdec(r,side,u,z,n,h,rot=0,w=None): onwall(r,side,u,z,dq(n,h,w=w),dec=True,rot=rot)
def fdec(r,x,y,n,h,rz=0,w=None,z=.0035): u=DC[n]; w=w or h*u[4]; DEC[r]+=grid((-w/2,-h/2,0),(w,0,0),(0,h,0),4,4,'decal',uvs=u[:4],n=(0,0,1)).at(x,y,fz(r)+z+R_(0,.002),rz)
def cdec(r,x,y,n,h,rz=0): u=DC[n]; w=h*u[4]; DEC[r]+=grid((-w/2,-h/2,0),(w,0,0),(0,h,0),4,4,'decal',uvs=u[:4],n=(0,0,-1)).at(x,y,fz(r)+R[r]['h']-.004,rz)
def column(r,x,y,s=.46):
    h=R[r]['h']; g=G(); m=R[r]['wall']
    for i,(ux,uy) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):
        nx,ny=uy,-ux; g+=grid((x-ux*s/2+nx*s/2,y-uy*s/2+ny*s/2,0),(ux*s,uy*s,0),(0,0,h),1,8,m,n=(nx,ny,0),uvs=(.13+i*.21,0,.13+i*.21+s/4,h/3.3))
    PR[r]+=g.at(0,0,fz(r)); SOL[R[r]['f']].append((x,y,s/2,s/2,0,0,h,'col'))
def phone():
    g=box(.21,.19,.05,'plas',.012); g+=box(.17,.14,.05,'plas',.03,None,None,(0,.015,.045)); g+=lathe([(0,0),(.052,0),(.052,.006),(.03,.012),(0,.013)],'plas',20,(3.,2.8,2.4)).xf(rotx(.75),(0,-.045,.075))
    for x in(-.07,.07): g+=box(.03,.05,.03,'plas',.006,None,None,(x,.03,.09))
    return g
def handset(): g=tube([(-.10,0,.012),(-.05,0,.038),(.05,0,.038),(.10,0,.012)],.013,'plas',8,None,round_=.05); g+=lathe([(0,0),(.026,0),(.030,.01),(.026,.03),(0,.034)],'plas',12).xf(None,(-.10,0,-.012)); g+=lathe([(0,0),(.026,0),(.030,.01),(.026,.03),(0,.034)],'plas',12).xf(None,(.10,0,-.012)); return g
def lampdesk(): return glb('brass-bankers-lamp')
def screen_fold():
    g=G()
    for i,x in enumerate((-.62,0,.62)):
        a=[.35,-.35,.35][i]; q=G()
        for sx in(-.29,.29): q+=tube([(sx,0,.03),(sx,0,1.72)],.011,'mwhite',7)
        for z in(.22,1.70): q+=tube([(-.29,0,z),(.29,0,z)],.009,'mwhite',6)
        n=8; aa=np.linspace(-1,1,n); A,D=np.meshgrid(aa,np.linspace(0,1,6),indexing='ij'); P=np.stack([A*.28,.012*np.sin(A*9+i)*(1-.3*D),.24+D*1.45],-1); I=[]
        for u in range(n-1):
            for v in range(5): k=u*6+v; I+=[[k,k+6,k+7],[k,k+7,k+1]]
        w=G(); w.add(P,np.zeros((n*6,3)),np.stack([A*.35,D*1.8],-1),I,'fab'); q+=smooth_normals(w); g+=q.at(x,0,0,a)
    return g
def scale_(): g=box(.36,.50,.09,'mwhite',.01); g+=box(.30,.40,.012,'plas',.003,None,None,(0,0,.09)); g+=box(.05,.05,1.05,'mwhite',.004,.4,None,(0,.20,.09)); g+=box(.42,.05,.09,'mwhite',.006,None,None,(0,.20,1.12)); return g
def tray_tools():
    g=box(.34,.24,.015,'msteel',.004)
    for i in range(5): x=-.12+i*.055; g+=tube([(x,-.08,.022),(x+R_(-.01,.01),.07,.022)],.004,'msteel',5)
    return g
# =================================================================== FIRST FLOOR
def d_hall():
    r='hall'
    for x in(14.0,20.0): column(r,x,4.6)
    put(r,bench(1.9),12.5,1.35,0+np.pi); put(r,bench(1.9),22.35,2.3,np.pi/2*1); put(r,bench(1.7),11.6,8.2,-np.pi/2*0+np.pi*0.5) if False else None
    onwall(r,'E',7.6,1.72,pic('p_day',.86,1)); onwall(r,'W',6.6,1.66,pic('p_quiet',1.05,1)) if False else onwall(r,'W',1.7,1.74,pic('p_quiet',1.10,1)); onwall(r,'E',1.2,1.7,pic('p_sleep',.80)); onwall(r,'E',5.0,2.42,signp('s_reg',.17)); onwall(r,'W',4.2,2.5,signp('s_garde',.17)); onwall(r,'S',17,2.92,signp('exit',.26))
    onwall(r,'E',3.1,2.30,clock().at(0,-.03,0)); onwall(r,'W',8.35,1.62,pic('p_plan',.60,1))
    g=glb('fiddle-leaf-planter') if False else lathe([(0,0),(.17,0),(.21,.36),(.23,.38),(.20,.38),(.19,.33),(0,.32)],'mrust',18,(.9,.8,.7)); 
    b=g
    for i in range(7): a=R_(0,6.28); b=b+G() if False else b; k=tube([(0,0,.3),(.05*math.cos(a),.05*math.sin(a),.7),(R_(.1,.35)*math.cos(a),R_(.1,.35)*math.sin(a),R_(1.0,1.5))],[.012,.008,.004],'wvar',5,(.7,.6,.5)); b+=k
    put(r,b,22.4,.7,0); put(r,b.at(0,0,0,2.2),11.6,.65,0)
    put(r,serving_counter(2.3),23.45,5,np.pi/2) if False else None
    debris(r,18.8,6.6,.8,46); debris(r,13.0,3.6,.5,26); papers(r,17.4,5.2,16,2.4); papers(r,21.8,5.0,9,1.0); put(r,glb('oak-cafe-chair-walnut'),21.4,6.4,2.4); 
    fdec(r,17,2.2,'stain3',2.6,.4); fdec(r,15.2,6.4,'stain2',1.9,2.); fdec(r,20.5,7.2,'stain0',1.6,1.); wdec(r,'W',7.6-1.2,2.3,'leak1',1.9); wdec(r,'E',.6,2.2,'leak0',2.0); cdec(r,17.4,5.4,'stain2',2.4,1.); cdec(r,13.2,2.4,'crack0',2.2); wdec(r,'S',15.2,1.9,'crack1',1.6)
    # snow blown under the door
    s=sphere(1,'snow',12,None,z0=0).xf(None,(0,0,0),(1.1,.55,.05)); put(r,s,17,.35,0,0,False); put(r,s.xf(None,(0,0,0),(.6,.7,.8)),16.2,.9,.5,0,False)
    inst('wheelchair','wc1',r,20.9,8.2,0,2.3); spot('start',r,17,1.1,0,0); spot('phone1',r,22.75,5.55,1.06,np.pi/2)
def d_garde():
    r='garde'; k=0
    for y in(1.35,3.35,5.35):
        put(r,coatrack(3.0),7.35,y,0,zr=(0,1.7),shrink=.12)
        for x in np.linspace(5.98,8.72,8):
            for s in(-1,1):
                if rng.random()<.42: n='coat%d.5'%(k%3); k+=1; m=['fabc','fabw','leat','fabr','fabc'][k%5]; put(r,cloth(n,m,W([1,1,1])*R_(.7,1.3)).xf(S=(1.0,1.0,R_(1.5,2.0))),x,y+s*.13,R_(-.2,.2)+(0 if s<0 else np.pi),1.60,False)
    for i in range(7): tapki(r,6.0+i*.42+R_(-.05,.05),7.3,R_(-.4,.4)) if i not in(3,) else None
    put(r,shelf(1.8,.62,.34,2,'wvar'),6.4,7.75,0); put(r,glb('floor-coat-rack'),10.4,.7,0); onwall(r,'S',10.3,1.6,pic('p_board',.62)); put(r,glb('office-wastebasket'),10.5,2.6); debris(r,9.6,4.6,.5,20); papers(r,9.6,6.4,6,.8); cdec(r,8.4,5.2,'stain0',2.2); wdec(r,'W',4.4,2.1,'leak2',2.1)
    spot('coat_man',r,8.4,1.38,0,0)
def d_reg():
    r='reg'
    t=table(1.9,.62,.76); put(r,t,23.52,5.0,np.pi/2); put(r,phone(),23.42,5.55,np.pi/2+.2,.76,False); put(r,glb('reception-call-bell'),23.36,4.75,0,.76,False); put(r,glb('open-leather-journal'),23.5,4.35,np.pi/2,.76,False); put(r,glb('letter-inbox-trays'),23.55,5.95-.1,np.pi/2,.76,False) if False else None; put(r,chair(),24.35,4.9,-np.pi/2-.3)
    for y in(1.0,2.35,3.7): put(r,shelf(1.25,2.15,.36,6,'wvar'),27.62,y,-np.pi/2); [put(r,folders(1.12,.24,.30,int(y*10)+i),27.60,y,-np.pi/2,z,False) for i,z in enumerate(shelfz(2.15,6)[:-1])]
    for y in(1.2,2.55): put(r,shelf(1.25,2.0,.36,5,'wvar'),25.5,y,np.pi/2); [put(r,folders(1.12,.24,.30,int(y*17)+i),25.5,y,np.pi/2 if i%2 else -np.pi/2,z,False) for i,z in enumerate(shelfz(2.0,5)[:-1])]
    put(r,glb('steel-filing-cabinet'),27.5,5.5,-np.pi/2); put(r,glb('steel-filing-cabinet'),27.5,6.2,-np.pi/2); put(r,glb('hardcover-book-stack'),27.5,5.6,.5,.72,False); papers(r,24.6,3.4,22,1.3); papers(r,26.4,6.4,10,.9); debris(r,25,7.6,.5,24); onwall(r,'W',7.6,1.6,pic('p_cal',.46)); cdec(r,25.5,4.5,'stain2',2.6); wdec(r,'S',24.0,2.0,'leak3',2.0); fdec(r,25,5.4,'stain3',1.7)
    spot('n_rules',r,23.50,4.05,.765,np.pi/2); spot('k_kitchen',r,27.3,5.45,.725,0)
def d_chief():
    r='chief'
    g=table(1.75,.85,.77,(.8,.8,.8)); g+=box(.42,.70,.62,'wvar',.006,.35,(.8,.8,.8),(-.60,0,.05)); g+=box(.42,.70,.62,'wvar',.006,.35,(.8,.8,.8),(.60,0,.05)); put(r,g,31.6,2.6,np.pi); put(r,glb('brass-bankers-lamp',1.1),31.0,2.55,np.pi,.77,False); put(r,glb('vintage-globe-brass'),32.3,2.8,.4,.77,False); put(r,glb('letter-inbox-trays'),32.15,2.35,np.pi,.77,False); put(r,glb('open-leather-journal'),31.6,2.8,.1,.77,False); put(r,glb('lounge-armchair-linen',1.05,(.35,.2,.14)),31.6,1.45,np.pi); put(r,chair((.7,.7,.7)),31.2,4.1,.2); put(r,chair((.7,.7,.7)).xf(rotx(np.pi/2),(0,0,.2)),32.5,4.5,1.2)
    put(r,sofa(),34.25,5.2,-np.pi/2); put(r,safe(),28.62,.72,np.pi); 
    for y in(2.6,3.95,5.3): put(r,shelf(1.3,2.3,.34,6,'wvar',(.7,.7,.7)),28.36,y,np.pi/2); [put(r,folders(1.16,.21,.27,int(y*31)+i,'leat' if i%2 else 'pap'),28.36,y,np.pi/2,z,False) for i,z in enumerate(shelfz(2.3,6)[:-1])]
    put(r,box(3.4,2.4,.012,'fabr',.003,.5),31.6,3.2,.03,0,False); onwall(r,'S',31.65,1.95,pic('p_port',.78)); onwall(r,'E',2.6,1.75,pic('p_port',.52)); put(r,glb('steel-filing-cabinet'),34.45,8.2,-np.pi/2); put(r,glb('floor-coat-rack'),28.7,8.3); papers(r,31.0,4.6,14,1.4); debris(r,33.4,7.0,.5,24); cdec(r,32,5,'stain1',2.2); wdec(r,'E',7.0,2.0,'leak0',2.2); fdec(r,30.2,6.6,'stain3',1.6)
    put(r,cloth('curt0.5','fabr'),29.45,.30,0,2.72,False); put(r,cloth('curt0.5','fabr').xf(S=(-1,1,1)) if False else cloth('curt1.5','fabr'),33.45,.30,0,2.72,False)
    spot('n_doctor',r,31.55,2.95,.785,np.pi); spot('safe',r,28.62,1.05,.45)
def d_ord():
    r='ord'
    put(r,glb('office-writing-desk'),36.5,1.75,np.pi/2); put(r,lampdesk(),36.35,2.05,np.pi/2,.72,False); put(r,glb('open-leather-journal'),36.62,1.62,np.pi/2,.72,False); put(r,glb('ceramic-mug-speckled'),36.3,1.32,1.,.72,False); put(r,glb('hardcover-book-stack'),36.35,2.32-.02,.2,.72,False) if False else None; put(r,glb('oak-cafe-chair-walnut'),37.25,1.75,-np.pi/2+.25)
    put(r,sofa(),40.25,4.6,-np.pi/2); put(r,wardrobe(),35.50,6.9,np.pi/2,tag='wardrobe'); hide('h_ord','ord',35.50,6.9,np.pi/2,'wardrobe'); put(r,glb('round-pedestal-table'),39.0,3.4,0); put(r,glb('porcelain-teapot'),39.05,3.5,.8,.72,False); put(r,glb('ceramic-mug-speckled'),38.8,3.2,2,.72,False); put(r,glb('ceramic-mug-speckled'),39.25,3.2,4,.72,False); put(r,medcab(.8,1.72,.36,True,5),40.6,7.7,-np.pi/2); put(r,glb('midcentury-sideboard',1.,(.7,.7,.7)),38.0-.0,8.55-.0,0) if False else put(r,glb('midcentury-sideboard',1.,(.75,.75,.75)),40.42,1.4,-np.pi/2); put(r,glb('vintage-cassette-radio'),40.4,1.3,-np.pi/2+.2,.76,False)
    put(r,box(2.6,1.8,.012,'fabr',.003,.5,(.6,.75,.6)),38.4,3.6,.05,0,False); onwall(r,'W',4.6,1.72,pic('p_cal',.46)); onwall(r,'E',6.2,1.7,pic('p_board',.55)); onwall(r,'N',36.5,1.7,pic('p_sleep',.66)); put(r,cloth('curt0.5','fab'),37.0,.30,0,2.72,False); put(r,cloth('curt1.5','fab'),38.35,.30,0,2.72,False); onwall(r,'W',3.4,2.2,clock().at(0,-.03,0)); papers(r,37.6,4.8,5,.7); cdec(r,38.6,5.5,'stain2',1.8); tapki(r,39.45,4.2,np.pi/2)
    spot('note_h1',r,36.62,1.95,.735,np.pi/2); spot('save1',r,40.4,1.3,.80); spot('ord_c',r,38.2,2.9); hide('h_sofa','ord',0,0,0,'none') if False else None
def d_proc():
    r='proc'; put(r,gurney(),4.1,15.4,.12); put(r,cloth('sheetmess.5','fabg').xf(S=(.8,1,1)),4.1,15.4,.12,.33,False); 
    for y in(13.2,14.15,15.1): put(r,medcab(.86,1.75,.36,True,int(y*7)),.40,y,np.pi/2)
    put(r,sink(),7.62,14.2,-np.pi/2,zr=(0,.8)); put(r,sink(),7.62,15.2,-np.pi/2,zr=(0,.8)); onwall(r,'E',14.2,1.35,mirror(.42,.55)); onwall(r,'E',15.2,1.35,mirror(.42,.55)); put(r,ivstand(),5.1,16.3,.4); put(r,ivstand(),3.0,14.6,1.4); put(r,screen_fold(),5.9,17.4,.2); put(r,table(1.1,.6,.78,(1,1,1),'mwhite','mwhite'),1.9,17.9,0); put(r,tray_tools(),1.8,17.9,.2,.78,False); put(r,glb('alcohol-burner'),2.2,17.9,0,.78,False); put(r,glb('vial-rack'),1.45,18.0,.3,.78,False); put(r,scale_(),6.9,18.6,np.pi); put(r,stool(),3.0,16.6,.5)
    fdec(r,4.2,14.2,'stain1',1.5,.6); fdec(r,3.4,17.4,'stain3',1.8); debris(r,6.6,13.0,.6,30); put(r,shards(.7,40,3),1.1,16.3,0,0,False); papers(r,2.6,13.2,7,.7); wdec(r,'N',4.0,2.0,'leak1',2.0); cdec(r,4,16,'stain0',2.6); wdec(r,'W',17.6,1.5,'hand0',.26,.3)
    spot('b1',r,2.0,17.75,.80); spot('proc_c',r,4.1,13.4)
def d_hydro():
    r='hydro'
    for i,x in enumerate((9.9,13.0,16.1)): put(r,bathtub(),x,18.2,0,tag='tub')
    put(r,grid((-.30,-.70,0),(.60,0,0),(0,1.40,0),4,8,'water',n=(0,0,1)),13.0,18.2,0,.50,False); put(r,grid((-.28,-.66,0),(.56,0,0),(0,1.32,0),4,8,'water',n=(0,0,1)),9.9,18.2,0,.24,False)
    for x in(11.45,14.55): put(r,tube([(0,1.5,2.2),(0,-1.35,2.2),(0,-1.35,3.3)],.014,'mrust',7,round_=.05),x,18.4,0,0,False)
    for k in range(3): put(r,cloth('curt%d.5'%(k%2),'fabg'),11.45,17.1+k*.62,np.pi/2,2.19,False) if k<2 else None
    put(r,cloth('curt1.5','fab'),14.55,18.4,np.pi/2,2.19,False)
    # Charcot shower stand
    g=box(.9,.55,1.05,'wtile',.0,.4) if False else box(.9,.55,1.05,'mwhite',.01,.4); g+=valve_wheel(.08).at(-.25,-.33,.85); g+=valve_wheel(.08).at(.25,-.33,.85)
    for x in(-.25,.25): g+=tube([(x,0,1.05),(x,0,1.35),(x,-.25,1.35)],.02,'msteel',8,round_=.08); g+=tube([(x,-.25,1.35),(x+.1,-.55,1.0),(x-.05,-.6,.3),(x+.2,-.9,.05)],.014,'plas',7,round_=.25)
    put(r,g,9.0,14.1,np.pi/2); put(r,tube([(0,0,0),(0,0,2.5),(0,-.45,2.55),(0,-.45,2.4)],.018,'mrust',8,round_=.1),17.7,14.6,np.pi/2,0,False); put(r,bench(1.8,(1,1,1),'dwood'),13.2,12.35,np.pi); put(r,glb('bath-water-bucket',1.2),15.0,16.6); 
    for x in np.linspace(8.4,17.6,2): put(r,tube([(x-9 if False else 0,0,0),(0,0,3.3)],.03,'mrust',8),x,19.7,0,0,False)
    put(r,tube([(8.2,19.72,2.9),(17.8,19.72,2.9)],.035,'mrust',9),0,0,0,0,False)
    for i in range(12): tapki(r,12.5+i*.0,12.9,0) if i==0 else None
    fdec(r,13,16.0,'stain3',3.0,.7); fdec(r,10.2,15.8,'stain0',2.2); wdec(r,'N',11.5,2.0,'leak1',2.0); wdec(r,'N',14.6,2.1,'leak2',2.0); wdec(r,'E',17.4,2.0,'leak1',2.1); wdec(r,'W',17.0,1.7,'t_dysh',.34); fdec(r,13.0,16.4,'foot',.62,.1); fdec(r,12.7,15.5,'foot',.62,.05); fdec(r,12.4,14.6,'foot',.62,.3); cdec(r,13,16,'stain2',3.2); debris(r,16.7,13.2,.5,24)
    spot('b2',r,16.3,17.3,.0); spot('tub',r,13.0,18.2,.5)
def d_dining():
    r='dining'
    tx=[(20.3,14.3),(23.9,14.5),(27.6,14.2),(31.2,14.4),(20.2,17.3),(23.8,17.4),(27.4,17.3),(31.0,17.2)]
    for k,(x,y) in enumerate(tx):
        a=R_(-.06,.06)
        if k==5: put(r,table(1.5,.85,.75,(.95,.9,.85)).xf(rotx(np.pi/2),(0,.35,.43)),x,y,a+.4); continue
        put(r,table(1.5,.85,.75,(.95,.9,.85)),x,y,a)
        for q,(dx,dy,rz) in enumerate(((-.4,-.62,np.pi),(.4,-.62,np.pi),(-.4,.62,0),(.4,.62,0))):
            v=rng.random()
            if v<.52: put(r,chair((.9,.85,.8)),x+dx,y+dy*R_(.85,1.25),rz+R_(-.25,.25))
            elif v<.68: put(r,chair((.9,.85,.8)).xf(rotx(np.pi/2*(1 if rng.random()<.5 else -1)),(0,0,.20)),x+dx*1.3,y+dy*1.5,R_(0,6.28))
        if rng.random()<.6: put(r,glb('ceramic-mug-speckled'),x+R_(-.5,.5),y+R_(-.25,.25),R_(0,6),.75,False)
        for _ in range(3): put(r,lathe([(0,.0),(.055,.002),(.105,.022),(.108,.024),(.055,.008),(0,.006)],'porc',18,(.95,.93,.88)),x+R_(-.6,.6),y+R_(-.3,.3),0,.75,False)
    # stacked chairs in the corner
    for s,(x,y) in enumerate(((18.7,12.5),(19.3,12.5))):
        for z in range(4-s): put(r,chair((.85,.8,.75)),x,y,np.pi,z*.13,z==0)
    onwall(r,'E',14.2,2.42,pic('p_eat',.42)); onwall(r,'W',15.9,1.75,pic('p_day',.9,1)); onwall(r,'S',27,1.75,pic('p_board',.9)); onwall(r,'W',18.2,2.3,clock().at(0,-.03,0))
    for x in(19.05,24.05,30.1): put(r,cloth('curt0.5','fab',(.8,.78,.7)),x,19.66,0,2.98,False)
    for x in(20.4,26.4,31.9): put(r,cloth('curt1.5','fab',(.8,.78,.7)),x,19.66,0,2.98,False)
    debris(r,26,16,1.0,60,.09); debris(r,22,18.6,.6,30); papers(r,29,15.8,10,1.6); put(r,shards(1.1,60,8),23.4,19.2,0,0,False); put(r,shards(.8,40,9),29.4,19.2,0,0,False)
    fdec(r,26,16,'stain3',3.2,1.); fdec(r,21.4,15.9,'stain0',2.4,2.); wdec(r,'S',19.8,2.0,'leak2',2.3); wdec(r,'S',34-1.2,2.0,'leak0',2.3); cdec(r,26,16,'stain2',4.2,.4); cdec(r,21,14,'stain0',2.6); cdec(r,31,18,'crack1',2.6); wdec(r,'S',24.6,1.55,'t_tiho',.62) if False else None
    s=sphere(1,'snow',12,None,z0=0).xf(None,(0,0,0),(1.0,.45,.06)); put(r,s,23,19.55,0,0,False); put(r,s,29,19.55,.1,0,False)
    inst('chairfall','ch1',r,25.6,15.6,0,.4); spot('din_c',r,26,15.9); spot('n_letter',r,27.7,14.1,.762,.2)
def d_kitchen():
    r='kitchen'; put(r,stove(),37.4,15.3,0); put(r,stove(),37.4,16.2,np.pi)
    P=[(37.0,15.1,.17,.22),(37.75,15.05,.22,.30),(37.1,16.35,.20,.26),(37.8,16.3,.14,.16)]
    for x,y,a,h in P: put(r,pot(a,h),x,y,R_(0,6),.905,False)
    put(r,pot(.27,.42),34.7,12.5,.2); put(r,pot(.24,.36,False),35.25,12.45,.6); put(r,glb('cast-iron-skillet'),37.5,15.55,.4,.905,False)
    for y in(13.4,15.0): put(r,shelf(1.4,1.9,.42,4,'mgrey'),40.62,y,-np.pi/2); [put(r,pot(R_(.10,.17),R_(.12,.2),i%2==0),40.6,y+dx,0,z,False) for i,(dx,z) in enumerate((q,zz) for zz in shelfz(1.9,4)[:3] for q in(-.4,.0,.42))]
    put(r,table(1.8,.7,.85,(1,1,1),'mwhite','mwhite'),35.6,19.2,0); put(r,sink(),37.6,19.65,0,zr=(0,.8)); put(r,sink(),38.3,19.65,0,zr=(0,.8)); put(r,table(1.5,.65,.85,(1,1,1),'mwhite','mwhite'),40.4,17.0-.2,np.pi/2) if False else None
    put(r,box(.72,.68,1.7,'mwhite',.05,.4),34.6,19.45-.0,0) if False else put(r,box(.74,.68,1.62,'mwhite',.06,.35),39.9,19.5,0); put(r,box(.03,.05,.22,'msteel',.008),39.62,19.13,0,1.05,False)
    for i in range(6): put(r,lathe([(0,.0),(.055,.002),(.105,.022),(.108,.024),(.055,.008),(0,.006)],'porc',18),35.2+R_(-.02,.02),19.2,0,.85+i*.012,False)
    put(r,glb('porcelain-teapot',1.2),36.1,19.2,1.1,.85,False); put(r,crate(),34.6,16.0,.1); put(r,crate(),34.65,16.0,.3,.42); put(r,crate(),34.7,16.6,-.2); debris(r,38.9,13.0,.6,34); put(r,shards(.5,30,5),36.3,18.2,0,0,False); fdec(r,37.4,13.4,'stain1',1.8,.3); fdec(r,36,17.6,'stain3',2.0); wdec(r,'E',12.6,2.0,'leak1',2.1); cdec(r,37.5,16,'stain2',2.8); 
    for i,x in enumerate(np.linspace(36.6,38.2,6)): put(r,tube([(0,0,.35),(0,0,.0)],.004,'msteel',5) ,x,14.5,0,1.95,False); put(r,lathe([(0,0),(.06,.01),(.075,.05)],'msteel',12).xf(rotx(np.pi/2)),x,14.5,0,1.92,False)
    put(r,tube([(36.4,14.5,2.31),(38.4,14.5,2.31)],.012,'msteel',7),0,0,0,0,False); put(r,tube([(36.45,14.5,2.31),(36.45,14.5,3.3)],.008,'msteel',6),0,0,0,0,False); put(r,tube([(38.35,14.5,2.31),(38.35,14.5,3.3)],.008,'msteel',6),0,0,0,0,False)
    spot('fuse',r,35.95,19.05,.87); spot('kit_c',r,36.0,17.8)
def d_shield():
    r='shield'; onwall(r,'E',13.4,.75,panelbox(.9,1.3,.26).at(0,-.135,0),solid=True); g=box(.7,.5,1.9,'mgrey',.008,.4); g+=box(.6,.02,1.7,'mgrey',.006,.4,None,(0,-.255,.10)); put(r,g,45.6,14.9,-np.pi/2); put(r,g,41.55,12.7,np.pi/2) ; put(r,glb('steel-toolbox-red'),44.6,15.55,.2); put(r,glb('jerrycan-steel-olive'),43.9,15.6,.6); put(r,glb('jerrycan-steel-olive'),43.45,15.6,-.3)
    for i in range(6): x=45.2-i*.06; put(r,tube([(45.6,13.05+i*.13,2.05),(45.6,13.05+i*.13,2.9),(45.4-i*.35,13.05+i*.13,3.25),(41.3,13.05+i*.13,3.25)],.014,'plas',6,round_=.2),0,0,0,0,False)
    onwall(r,'N',42.4,1.6,pic('p_board',.5)); debris(r,42.3,14.8,.5,24); fdec(r,43.6,13.8,'stain3',1.8); wdec(r,'W',14.6,1.75,'t_slysh',.62); put(r,shelf(1.2,1.7,.36,4,'mgrey'),42.4,15.7,np.pi)
    spot('panel',r,45.42,13.4,1.3,np.pi/2); spot('b3',r,42.4,15.6,.70)
def d_store():
    r='store'; put(r,shelf(1.6,1.9,.42,4,'mgrey'),45.6,17.4,-np.pi/2); put(r,shelf(1.6,1.9,.42,4,'mgrey'),45.6,19.0,-np.pi/2)
    for y in(17.0,17.7,18.6,19.3):
        for z in shelfz(1.9,4)[:3]: put(r,crate(.34) if rng.random()<.35 else pot(R_(.1,.15),R_(.1,.2)),45.6,y,R_(0,1),z,False)
    for x,y,z in((43.0,19.5,0),(43.5,19.5,0),(43.2,19.5,.43),(41.6,16.5,0)): put(r,crate(),x,y,R_(-.2,.2),z,z==0)
    put(r,glb('bath-water-bucket',1.3),42.0,19.6); debris(r,43.6,17.4,.6,30); fdec(r,43.5,17.8,'stain1',1.6); spot('b4',r,45.45,18.1,.71)
def d_cor1():
    r='cor1'
    for n,s,u,k in (('s_proc','N',4.95,0),('s_hydro','N',11.55,0),('s_din','N',23.4,0),('s_din','N',32.4,0),('s_kit','N',38.45,0),('s_shield','N',44.5,0),('s_reg','S',26.95,0),('s_chief','S',32.5,0),('s_ord','S',38.98,0),('s_garde','S',8.95,0),('s_1f','S',4.6,0),('s_1f','S',41.6,0),('s_up','S',12.0,0)): onwall(r,s,u,1.86,signp(n))
    onwall(r,'S',12.9,1.75,pic('p_plan',.62,1)); onwall(r,'N',7.2,1.72,pic('p_quiet',1.0,1)); onwall(r,'N',28.4,1.72,pic('p_sleep',.86)); onwall(r,'S',22.0,1.72,pic('p_day',.86,1)); onwall(r,'N',18.9,1.7,pic('p_board',.72)); onwall(r,'S',35.0,1.72,pic('p_quiet',1.0,1)); onwall(r,'W',10.4,2.95,signp('exit',.18)) if False else None
    put(r,bench(1.7),13.3,9.42,np.pi); put(r,bench(1.7),20.6,11.36,0); put(r,bench(1.7),34.0,11.36,0); put(r,gurney(),29.0,9.55,np.pi/2+.03); put(r,cloth('bedmade','fabg').xf(S=(.72,1,1)),29.0,9.55,np.pi/2,.32,False) if False else None
    put(r,ivstand(),30.2,9.45,.3); put(r,glb('office-wastebasket'),23.4,9.35); debris(r,26.4,10.7,.8,60,.10); debris(r,9.6,10.9,.6,34); debris(r,40.6,10.4,.6,34); papers(r,16.8,10.4,16,2.2); papers(r,31,10.4,12,2.0); papers(r,40,10.6,8,1.2); put(r,shards(.8,46,2),45.2,10.4,0,0,False); put(r,crate(),45.3,9.5,.3); put(r,crate(),45.35,9.5,.1,.43,False)
    put(r,tube([(.2,11.55,2.98),(45.8,11.55,2.98)],.022,'mwhite',7,CREAM),0,0,0,0,False); put(r,tube([(.2,11.60,2.88),(45.8,11.60,2.88)],.016,'mwhite',7,CREAM),0,0,0,0,False)
    for x in np.arange(1.2,45.8,2.4): put(r,box(.04,.08,.16,'mrust',.004),x,11.62,0,2.86,False)
    for x,k,h in ((2.6,'stain3',2.2),(9.6,'stain0',2.4),(18.5,'stain2',2.2),(26.4,'stain3',2.8),(33.6,'stain0',2.2),(41,'stain2',2.4)): fdec(r,x,10.4+R_(-.4,.4),k,h,R_(0,6))
    for s,u,k in (('N',2.2,'leak1'),('S',10.6,'leak2'),('N',14.0,'leak0'),('S',24.2,'leak3'),('N',26.6,'leak2'),('N',35.6,'leak1'),('S',29.8,'leak0'),('N',41.6,'leak3')): wdec(r,s,u,2.1,k,2.2)
    for x in(6.5,15,26.2,36.5): cdec(r,x,10.4,['stain2','stain0','crack0','stain2'][int(x)%4],2.4,R_(0,6))
    wdec(r,'S',28.0-.0,1.45,'scr',.5); wdec(r,'N',30-.6,1.2,'hand1',.26,-.4) if False else None
    fdec(r,20.0,10.3,'drag',3.6,np.pi/2); fdec(r,16.7,10.35,'drag',3.6,np.pi/2+.06); fdec(r,13.4,10.45,'drag',3.6,np.pi/2-.04) if False else None
    spot('cor1_w',r,1.6,10.4); spot('cor1_e',r,44.6,10.4); spot('cor1_c',r,22,10.4)
def d_stairs():
    for r in('stA1','stB1','stA2','stB2'):
        x=R[r]['r'][0]; onwall(r,'E' if 'A' in r else 'W',7.6,1.7,pic('p_sleep' if r[-1]=='1' else 'p_quiet',.86)); debris(r,x+2.4,8.0,.5,24)
        onwall(r,'W' if 'A' in r else 'E',7.8,1.0,box(.5,.16,.6,'fabr',.01,None,(1.6,.7,.5)).at(0,-.08,0))
    papers('stA1',2.4,7.6,6,.9); put('stB1',crate(),45.2,.8,.2); put('stB1',crate(),44.7,.7,.5); put('stB1',crate(),45.0,.75,.1,.43,False); put('stB1',glb('floor-coat-rack').xf(roty(1.45),(0,0,.25)),43.8,1.6,.5,0,False)
    # barricade: stB2 flight is free, stA2 too. broken furniture on the first landing of stA1
    wdec('stA1','W',2.0,3.0,'leak1',2.4); wdec('stB1','E',2.4,3.0,'leak2',2.4); wdec('stB2','W',3.4,1.7,'t_tiho',.62); wdec('stA2','E',4.0,1.7,'tally',.8)
