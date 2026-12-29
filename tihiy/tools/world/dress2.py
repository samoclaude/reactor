from dress import *
WB=-np.pi/2; EB=np.pi/2     # heads to the west / east wall
def beds(r,L,seed=0):
    x0,_,x1,_=R[r]['r']
    for k,(side,y,kind) in enumerate(L):
        x=x0+T/2+1.02 if side=='W' else x1-T/2-1.02; ward_bed(r,x,y,WB if side=='W' else EB,kind,seed+k)
        nx=x0+.36 if side=='W' else x1-.36
        if k%2==0: put(r,nightstand(open_=rng.random()<.4),nx,y+.78,np.pi/2 if side=='W' else -np.pi/2)
def ward_common(r,n,u=None):
    x0,y0,x1,y1=R[r]['r']; cx=(x0+x1)/2; cy=(y0+y1)/2; cdec(r,cx+R_(-1,1),cy+R_(-1,1),['stain2','stain0','crack0'][n%3],2.6,R_(0,6)); fdec(r,cx+R_(-.5,.5),cy+R_(-1,1),['stain3','stain0'][n%2],2.2,R_(0,6)); debris(r,cx+R_(-1,1),cy+R_(-2,2),.6,26,.06,n); papers(r,cx,cy,7,1.6); wdec(r,'E',cy+R_(-2,2),2.0,'leak%d'%(n%4),2.1); wdec(r,'W',cy+R_(-2,2),2.0,'leak%d'%((n+1)%4),2.1)
def d_w1():
    r='w1'; beds(r,[('W',1.6,'cov'),('W',3.7,'mesh'),('W',5.8,'sheet'),('E',1.6,'mat'),('E',3.7,'cov'),('E',5.8,'roll')],1); ward_common(r,1); put(r,wardrobe(),5.46+.02,8.05,np.pi/2,tag='wardrobe'); hide('h_w1',r,5.48,8.05,np.pi/2,'wardrobe'); put(r,ivstand(),7.35,2.3,.3); put(r,stool(),8.4,4.4,.4); tapki(r,7.35,1.5,np.pi/2); tapki(r,8.65,3.8,-np.pi/2); wdec(r,'S',8.1,1.6,'tally',.6); put(r,cloth('curt0.5','fab'),6.1,.30,0,2.62,False); put(r,cloth('curt1.5','fab'),8.8,.3,0,2.62,False)
    spot('n_w1',r,5.36,2.4,.68,np.pi/2); spot('b5',r,10.62,2.4,.68)
def d_w2():
    r='w2'; beds(r,[('W',1.6,'mat'),('W',3.7,'cov'),('W',5.8,'cov'),('E',1.6,'cov'),('E',3.7,'cov'),('E',5.8,'mesh')],3); ward_common(r,2); put(r,wheelchair(),14.2,7.4,2.6); put(r,nightstand(),14.0,.45,np.pi); tapki(r,13.35,3.7,np.pi/2); tapki(r,13.35,5.8,np.pi/2); tapki(r,14.65,1.6,-np.pi/2); wdec(r,'W',7.6,1.5,'t_nespl',.62); put(r,cloth('curt1.5','fab'),12.2,.30,0,2.62,False); put(r,stool(),14.0,2.7)
    spot('w2_c',r,14,5)
def d_post():
    r='post'; put(r,serving_counter(3.0),19.9,8.35,np.pi); put(r,glb('office-writing-desk'),18.05,6.6,np.pi/2); put(r,lampdesk(),17.9,6.75,np.pi/2,.72,False); put(r,glb('open-leather-journal'),18.12,6.35,np.pi/2,.72,False); put(r,phone(),17.95,6.12,np.pi/2,.72,False); put(r,chair(),18.85,6.55,-np.pi/2+.2)
    onwall(r,'E',6.8,1.55,glb('wall-key-cabinet').at(0,-.05,-.14),0); put(r,medcab(.86,1.75,.36,True,33),21.6,5.0,-np.pi/2); put(r,medcab(.86,1.75,.36,True,34),21.6,4.0,-np.pi/2); put(r,softbox(1.85,.66,.12,'leat',.04,12,.004),17.9,2.6,np.pi/2,.42,False); put(r,box(1.85,.62,.42,'dwood',.01,.4),17.9,2.6,np.pi/2); put(r,glb('steel-filing-cabinet'),21.6,2.6,-np.pi/2); put(r,glb('file-magazine-holder'),20.9,8.3,.2,1.03,False); put(r,glb('clipboard-notes'),19.6,8.35,.5,1.03,False); put(r,ivstand(),21.2,1.0)
    onwall(r,'W',4.8,1.7,pic('p_day',.8,1)); onwall(r,'E',7.7,2.2,clock().at(0,-.03,0)); onwall(r,'W',7.8,1.65,pic('p_cal',.46)); ward_common(r,4); spot('post_key',r,21.7,6.8,1.46,-np.pi/2); spot('n_post',r,18.12,6.35,.765,np.pi/2); spot('save2',r,18.3,7.3,.72)
def d_w3():
    r='w3'; beds(r,[('W',1.6,'cov'),('W',3.7,'mat'),('W',5.8,'cov'),('E',1.6,'made'),('E',3.7,'cov'),('E',5.8,'sheet')],7); ward_common(r,5); put(r,wardrobe(),27.52,8.05,-np.pi/2,tag='wardrobe'); hide('h_w3',r,27.52,8.05,-np.pi/2,'wardrobe'); put(r,nightstand(open_=True),25.0,.45,np.pi); tapki(r,24.35,1.6,np.pi/2); tapki(r,24.35,5.8,np.pi/2); tapki(r,25.65,3.7,-np.pi/2); put(r,cloth('curt0.5','fab'),23.1,.3,0,2.62,False); put(r,ivstand(),26.3,4.5,1.)
    spot('b6',r,25.0,.5,.68); spot('w3_c',r,25,5)
def d_w4():
    r='w4'; beds(r,[('W',1.8,'cov'),('W',4.2,'mat'),('E',1.8,'cov'),('E',4.2,'mat')],11); ward_common(r,6); put(r,wardrobe(),28.48,7.2,np.pi/2,tag='wardrobe'); hide('h_w4',r,28.48,7.2,np.pi/2,'wardrobe'); put(r,gurney(),32.0,6.3,.3); put(r,chair(),30.6,1.4,.4); tapki(r,30.4,4.2,np.pi/2); wdec(r,'S',31.6,1.6,'t_nespi',.5); put(r,screen_fold(),31.6,3.2,.1); put(r,shards(.7,40,11),30.1,.9,0,0,False)
    spot('underbed',r,33.85,4.2,.02,EB); spot('w4_c',r,31.6,5.2)
def d_nan():
    r='nan'; ward_bed(r,36.15,2.2,WB*0+np.pi,'made',2) if False else None
    put(r,bed_frame(),36.0,2.3,np.pi*0); put(r,mattress(9),36.0,2.3,0,.40,False); put(r,cloth('bedmade.5','fabw'),36.0,2.3,0,0,False); put(r,pillow(3,'fab'),36.0,1.62,0,.51,False); put(r,pillow(4,'fab'),36.0,1.66,.08,.62,False)
    put(r,nightstand(),36.75,1.2-.2,np.pi*0+np.pi); put(r,glb('midcentury-sideboard',1.,(.8,.8,.8)),40.42,2.6,-np.pi/2); put(r,reeldeck(),40.42,2.9,-np.pi/2,.76,False); put(r,reeldeck(),40.42,2.2,-np.pi/2,.76,False)
    put(r,shelf(1.7,2.05,.32,6,'wvar'),40.55,5.0,-np.pi/2)
    for i,z in enumerate(shelfz(2.05,6)[:-1]):
        n=0; y=4.25
        while y<5.8:
            w=R_(.028,.034); put(r,box(.19,w*.95,.19,'pap',.002,None,W([(.74,.62,.42),(.60,.40,.28),(.46,.52,.42),(.62,.60,.50)][rng.integers(0,4)])*R_(.6,1.)),40.55,y,0,z,False); y+=w+(0 if rng.random()<.96 else .05)
    onwall(r,'E',7.1,1.55,pic('p_tapes',.56)); onwall(r,'W',4.6,1.6,mirror(.5,.9),.0); put(r,wardrobe((.9,.85,.8)),35.5,7.6,np.pi/2,tag='wardrobe'); hide('h_nan',r,35.5,7.6,np.pi/2,'wardrobe'); put(r,glb('oak-cafe-chair-walnut'),39.6,2.55,np.pi/2); put(r,box(2.0,1.4,.012,'fabr',.003,.5,(.8,.7,.6)),38.0,4.2,0,0,False); put(r,glb('round-pedestal-table'),38.0,1.0); put(r,glb('porcelain-teapot'),38.1,1.05,.6,.72,False); put(r,glb('hand-mirror'),37.8,.85,1.,.72,False); put(r,cloth('curt0.5','fabg'),37.0,.3,0,2.62,False); put(r,cloth('curt1.5','fabg'),38.4,.3,0,2.62,False)
    for i in range(6): tapki(r,36.2+i*.30,8.55,0)
    put(r,glb('floor-coat-rack'),40.3,8.2); put(r,cloth('coat0.5','fab').xf(S=(1.,1.,2.3)),40.3,8.0,.3,1.62,False); fdec(r,38,5.6,'stain1',1.2); cdec(r,38,4,'stain2',2.4); wdec(r,'S',39.6,1.9,'leak0',2.0)
    spot('n_nan',r,40.42,1.65,.765,-np.pi/2); spot('tape_player',r,40.42,2.9,.96,-np.pi/2); spot('b7',r,38.0,1.25,.725); spot('mirror',r,35.12,4.6,2.05,np.pi/2)
def d_wc():
    r='wc'
    for y in(12.9,13.8,14.7,15.6): put(r,sink(),.36,y,np.pi/2,zr=(0,.8)); onwall(r,'W',y,1.30,mirror(.46,.62))
    for i,x in enumerate((1.2,2.6,4.0,5.4)):
        for xx in((x-.7,) if i<3 else (x-.7,x+.7)): put(r,box(.035,1.35,1.75,'dwoodb',.004,.4),xx,19.18,0,.18); 
        put(r,toilet(),x,19.42,0,zr=(0,.8)); g=box(.62,.03,1.62,'dwoodb',.004,.4,None,(.31,0,0)); put(r,g,x-.33,18.50,[-1.2,.0,-2.0,-.35][i],.22,False); put(r,box(.09,.035,1.75,'dwoodb',.004,.4),x-.66,18.50,0,.18,False); put(r,box(.40,.035,1.75,'dwoodb',.004,.4),x+.49,18.50,0,.18,False)
    put(r,tube([(.2,19.8,2.2),(6.8,19.8,2.2)],.03,'mwhite',8,CREAM),0,0,0,0,False); put(r,bathtub().at(0,0,0,0),6.35,15.2,0,tag='tub'); put(r,glb('bath-water-bucket',1.2),5.5,13.2); put(r,shards(.6,30,21),1.0,14.0,0,0,False); fdec(r,3,16,'stain3',2.6); fdec(r,1.6,14.2,'stain0',2.0); wdec(r,'E',13.4,2.0,'leak1',2.1); wdec(r,'W',17.2,2.0,'leak2',2.1); cdec(r,3.4,15.8,'stain2',3.0); wdec(r,'S',5.6,1.55,'t_slysh',.62) if False else None; debris(r,4.4,16.8,.5,26)
    onwall(r,'N',3.4,2.45,G()) if False else None; spot('wc_mirror',r,.13,13.8,1.60,np.pi/2); spot('b8',r,.4,15.58,.83); spot('wc_c',r,3.6,16.6)
def d_w5():
    r='w5'; beds(r,[('W',13.4,'mat'),('E',13.4,'mesh'),('W',18.7,'cov')],17); ward_common(r,7)
    put(r,bed_frame().xf(rotx(np.pi/2-.12),(0,0,.95)),12.7,18.6,.3); put(r,bed_frame().xf(roty(np.pi/2),(0,0,.45)),11.6,18.2,.5); put(r,bed_frame().xf(rotx(np.pi/2-.3),(0,0,.95)),12.9,16.9,-.4); put(r,mattress(3).xf(rotx(1.1),(0,0,.85)),10.7,19.0,-.2); put(r,nightstand().xf(roty(np.pi/2),(0,0,.2)),12.1,15.9,.8); put(r,wardrobe(),7.48,15.8,np.pi/2,tag='wardrobe'); hide('h_w5',r,7.48,15.8,np.pi/2,'wardrobe'); wdec(r,'N',10.5,1.5,'t_nespl',.62); put(r,shards(.7,40,31),9.4,19.2,0,0,False); put(r,ivstand().xf(rotx(np.pi/2),(0,0,.27)),9.6,15.0,.9,0,False)
    spot('b9',r,7.36,14.18,.68); spot('w5_c',r,10.2,15.0)
def d_w6():
    r='w6'; ward_bed(r,17.5,16.6,0,'mat',5); put(r,chair(),18.6,16.4,np.pi/2); wdec(r,'N',17.5,1.65,'t_tiho',.95); wdec(r,'W',15.4,1.6,'t_nespi',.55); wdec(r,'E',15.6,1.55,'t_slysh',.66); wdec(r,'E',18.2,1.5,'tally',.75); wdec(r,'W',17.8,1.5,'tally',.75); cdec(r,17.5,16.4,'stain0',3.4); fdec(r,17.5,16.6,'stain3',3.0); fdec(r,17.5,13.6,'drag',2.6,.05); wdec(r,'S',19.4,1.2,'hand0',.26,.2); wdec(r,'S',19.7,1.3,'hand1',.26,-.2); papers(r,17.5,15,14,2.2)
    spot('w6_radio',r,17.5,16.75,.52); spot('n_bro',r,18.6,16.4,.47,.3); spot('w6_c',r,17.5,14.2)
def d_tv():
    r='tv'; put(r,tv(),27,19.0,0,.48,zr=(0,1.)); put(r,box(3.2,2.2,.012,'fabr',.003,.5),27,17.2,0,0,False)
    for j,y in enumerate((12.9+.2,14.2,15.4,16.5)):
        for i,x in enumerate((24.6,25.4,26.2,27.8,28.6,29.4)):
            if rng.random()<.9: put(r,chair((.85,.8,.75)),x+R_(-.05,.05),y+R_(-.05,.05),np.pi+R_(-.12,.12))
    put(r,glb('midcentury-sideboard'),32.55,17.6,-np.pi/2); put(r,glb('vintage-cassette-radio'),32.5,17.5,-np.pi/2,.76,False); put(r,glb('lounge-armchair-linen'),22.0,18.8,-.8+np.pi*0); put(r,glb('round-pedestal-table'),22.9,17.4); put(r,glb('hardcover-book-stack'),22.9,17.4,.4,.72,False); put(r,shelf(1.5,2.1,.32,6,'wvar'),21.32,14.6,np.pi/2); [put(r,folders(1.36,.2,.25,900+i,'leat' if i%2 else 'pap'),21.32,14.6,np.pi/2,z,False) for i,z in enumerate(shelfz(2.1,6)[:-1])]
    onwall(r,'S',27.2,1.7,pic('p_board',.86)); onwall(r,'E',14.4,1.75,pic('p_sleep',.86)); onwall(r,'W',17.6,2.2,clock().at(0,-.03,0)); 
    for x in(22.0,25.0,28.0,30.6): put(r,cloth('curt0.5','fabr',(.8,.7,.7)),x,19.66,0,2.75,False)
    cdec(r,27,15.4,'stain2',3.6); cdec(r,23.4,13.8,'crack0',2.4); fdec(r,30.8,14.6,'stain0',2.4); debris(r,31.2,13.4,.6,30); papers(r,23.4,15.6,8,1.2); wdec(r,'E',18.8,2.0,'leak3',2.0); spot('tvset',r,27,19.0,.48); spot('tv_c',r,27,15.9); spot('b10',r,22.9,17.2,.725)
def d_slp():
    r='slp'; put(r,table(3.4,.75,.76,(.8,.8,.8)),35.7,15.0,0); put(r,reeldeck(),34.5,15.0,0,.76,False); put(r,glb('retro-crt-monitor'),35.4,15.05,.1,.76,False); put(r,glb('retro-crt-monitor'),36.0,15.05,-.1,.76,False); put(r,glb('open-leather-journal'),36.9,14.9,.1,.76,False); put(r,glb('desk-fan-retro'),37.2,15.1,.3,.76,False); put(r,glb('oak-cafe-chair'),35.6,14.1,np.pi-.3); put(r,glb('oak-cafe-chair'),36.8,14.0,np.pi+.4)
    g=box(1.0,.6,1.75,'mgrey',.008,.35); 
    for i in range(4):
        for j in range(3): g+=lathe([(.045,0),(.048,.012),(0,.013)],'pap',14).xf(rotx(np.pi/2),(-.33+i*.22,-.30,.75+j*.28)); g+=cyl(.016,.03,'plas',8).xf(rotx(np.pi/2),(-.33+i*.22,-.30,.62+j*.28))
    put(r,g,40.5,14.6,-np.pi/2); put(r,g,40.5,13.5,-np.pi/2); put(r,shelf(1.3,2.0,.34,5,'wvar'),33.36,13.6,np.pi/2); [put(r,folders(1.16,.21,.28,700+i),33.36,13.6,np.pi/2,z,False) for i,z in enumerate(shelfz(2.0,5)[:-1])]
    onwall(r,'S',35,1.7,pic('p_day',.8,1)); papers(r,36,13.2,12,1.2); cdec(r,37,13.6,'stain0',2.0); fdec(r,38.4,13.6,'stain3',1.7); spot('n_sleep',r,36.9,14.88,.785,.0); spot('slp_c',r,36.2,13.4)
    r='slpc'
    for i,x in enumerate((34.9,37.3)):
        ward_bed(r,x,18.7,np.pi,'mat' if i else 'cov',20+i)
        for y in(18.1,19.0): put(r,tube([(-.44,0,.40),(-.42,0,.56),(.42,0,.56),(.44,0,.40)],.02,'leat',5,None,round_=.06).xf(S=(1,1.8,1)),x,y,0,0,False)
        put(r,nightstand(),x+.85,19.6,0)
    put(r,ivstand(),36.2,17.8,.4)
    for i in range(7): put(r,tube([(0,0,.62),(.2,-.3,.9),(.05+i*.04,-1.2,1.35),(.1+i*.05,-2.2,1.5)],.004,'plas',5,[(3,.7,.5),(.6,.9,3),(3,2.6,1)][i%3],round_=.4),37.3,18.0,0,0,False)
    fdec(r,36.2,17.6,'stain1',1.8); wdec(r,'E',17.8,1.6,'t_nespi',.5); cdec(r,37,18,'stain2',2.6); wdec(r,'W',17.6,2.0,'leak2',2.0); spot('slpc_c',r,38.9,17.0); spot('b11',r,38.15,19.55,.68)
def d_linen():
    r='linen'
    for y in(13.4,15.0,16.6): 
        put(r,shelf(1.5,2.1,.45,5,'wvar'),45.55,y,-np.pi/2)
        for z in shelfz(2.1,5)[:-1]:
            for q in(-.48,-.1,.3): 
                if rng.random()<.8: put(r,softbox(.32,.36,R_(.10,.30),'fab',.03,6,.004,W([1,1,1])*R_(.7,1.05),int(rng.integers(0,99))),45.5,y+q,R_(-.1,.1),z,False)
    for y in(13.4,15.0): put(r,shelf(1.5,2.1,.45,5,'wvar'),41.45,y,np.pi/2); [put(r,softbox(.34,1.1,R_(.10,.26),'fab',.03,8,.006,W([1,1,1])*R_(.7,1.),i),41.5,y,0,z,False) for i,z in enumerate(shelfz(2.1,5)[:-1])]
    for k,(x,y) in enumerate(((43.2,18.6),(44.3,18.9),(42.4,19.2))): put(r,softbox(.75,.7,.65,'fabg',.25,10,.03,None,k),x,y,R_(0,3))
    put(r,table(1.0,.55,.76),43.6,16.4,.1); cdec(r,43.5,15.6,'stain2',2.4); fdec(r,43.4,14.6,'stain0',1.8); papers(r,43.4,17.4,4,.6); spot('b12',r,43.6,16.4,.765); spot('linen_c',r,43.4,14.0)
def d_cor2():
    r='cor2'
    for n,s,u in (('s_w1','S',8.95),('s_w2','S',14.95),('s_w3','S',25.95),('s_w4','S',32.45),('s_nan','S',38.95),('s_wc','N',4.45),('s_w5','N',11.45),('s_w6','N',18.45),('s_tv','N',25.8),('s_tv','N',31.6),('s_slp','N',37.95),('s_linen','N',44.45),('s_2f','S',4.6),('s_2f','S',41.6)): onwall(r,s,u,1.86,signp(n))
    onwall(r,'N',14.0,1.72,pic('p_quiet',1.0,1)); onwall(r,'N',34.0,1.72,pic('p_quiet',1.0,1)); onwall(r,'S',28.6,1.7,pic('p_day',.86,1)); onwall(r,'S',11.2,1.7,pic('p_sleep',.86)); onwall(r,'N',21.6,1.7,pic('p_board',.7))
    put(r,bench(1.7),6.6,9.42-.0,np.pi) if False else put(r,bench(1.7),7.6,11.36,0); put(r,bench(1.7),28.0,11.36,0); put(r,bench(1.7),35.2,9.42,np.pi); put(r,ivstand(),22.6,9.5,.6); put(r,wheelchair(),16.4,9.55,.4); put(r,glb('office-wastebasket'),21.9,11.3); 
    for x,k in ((3,'stain3'),(9.8,'stain0'),(17.6,'stain2'),(25,'stain3'),(33,'stain0'),(41,'stain3')): fdec(r,x,10.4+R_(-.4,.4),k,2.3,R_(0,6))
    for s,u,k in (('N',2.4,'leak0'),('S',12.0,'leak1'),('N',15.4,'leak2'),('S',23.4,'leak3'),('N',28.8,'leak1'),('S',29.8,'leak2'),('N',39.6,'leak0'),('S',36.4,'leak1')): wdec(r,s,u,2.0,k,2.1)
    for x in(5.5,13.2,22,30,38.5): cdec(r,x,10.4,['stain2','stain0','crack1','stain2'][int(x)%4],2.4,R_(0,6))
    debris(r,13.6,10.9,.7,46,.09); debris(r,29.6,10.1,.6,34); papers(r,19.5,10.4,14,2.2); papers(r,33.6,10.5,10,1.6); put(r,tube([(.2,11.55,2.80),(45.8,11.55,2.80)],.022,'mwhite',7,CREAM),0,0,0,0,False)
    for x in np.arange(1.2,45.8,2.4): put(r,box(.04,.08,.12,'mrust',.004),x,11.60,0,2.74,False)
    spot('cor2_w',r,1.8,10.4); spot('cor2_e',r,44.4,10.4); spot('cor2_c',r,22,10.4)
# =================================================================== BASEMENT
def pipes(r,pts,rad=.06,m='mrust',c=None,fl=True):
    put(r,tube(pts,rad,m,10,c,round_=rad*2.2),0,0,0,0,False)
    if fl:
        for a,b in zip(pts[:-1],pts[1:]):
            a,b=W(a),W(b); L=np.linalg.norm(b-a); d=(b-a)/L
            for q in np.arange(.8,L-.4,2.6): R0=rotz(math.atan2(d[1],d[0]))@roty(np.pi/2) if abs(d[2])<.5 else np.eye(3); g=cyl(rad*1.5,.03,m,12,.004,c).xf(R0,a+d*q); PR[r]+=g.at(0,0,fz(r))
def d_bsA():
    r='bsA'; debris(r,3.6,7.6,.6,34); pipes(r,[(.35,8.7,2.6),(4.7,8.7,2.6)],.05); wdec(r,'E',5.2,1.6,'t_tiho',.6); fdec(r,2.5,7.8,'stain1',1.8); put(r,crate(),4.5,1.0,.3); put(r,crate(),4.4,1.6,.1); put(r,glb('bath-water-bucket',1.3),.6,8.4)
def d_bc1():
    r='bc1'
    for y,z,a in((9.35,2.55,.075),(9.55,2.62,.045),(10.85,2.5,.09),(10.62,2.66,.035)): pipes(r,[(.2,y,z),(29.8,y,z)],a,'mrust' if a>.05 else 'mgrey')
    for x in(6.2,14.8,23.6): pipes(r,[(x,10.95,0),(x,10.95,2.45)],.05); put(r,valve_wheel(.09),x,10.86,0,1.2,False)
    put(r,gurney(),17.0,9.62,np.pi/2); put(r,gurney(),25.2,9.62,np.pi/2-.05); put(r,cloth('cov1','fabg'),25.2,9.62,np.pi/2-.05,.36,False); put(r,lockers(2),7.4,10.78-.0,0,tag='locker'); hide('h_bc1',r,7.19,10.78,0,'locker'); put(r,crate(),22.4,10.8,.2); 
    onwall(r,'N',9.0-.0,1.86,signp('s_quiet')) if False else onwall(r,'N',11.4,1.86,signp('s_quiet')); onwall(r,'N',21.4,1.86,signp('s_quiet')); onwall(r,'S',13.5,1.86,signp('s_lau')); onwall(r,'S',21.5,1.86,signp('s_arch')); onwall(r,'S',29.05,1.86,signp('s_boil')); onwall(r,'N',27.95,1.86,signp('s_iso'))
    for x,k in ((3,'stain3'),(9,'stain0'),(15,'stain1'),(21,'stain3'),(27,'stain0')): fdec(r,x,10.1,k,1.8,R_(0,6))
    fdec(r,5.6,10.0,'drag',4.2,np.pi/2); fdec(r,9.6,10.1,'drag',4.2,np.pi/2+.05); fdec(r,13.4,10.1,'drag',4.0,np.pi/2-.03); wdec(r,'N',16.6,1.6,'t_slysh',.62); wdec(r,'S',17.6,1.35,'hand1',.26,-.3); debris(r,18.8,10.4,.6,34); spot('bc1_w',r,1.4,10.1); spot('bc1_e',r,28.8,10.1)
def d_laundry():
    r='laundry'; k=0
    for y in(2.1,3.7,5.3,6.9):
        put(r,tube([(5.15,y,2.32),(11,y,2.20),(16.85,y,2.32)],.004,'msteel',5,None,round_=5.,rs=10),0,0,0,0,False)
        for x in np.arange(6.2,16.4,1.72):
            if rng.random()<.80: put(r,cloth('hang%d.5'%(k%3),['fab','fabg','fab'][k%3],W([1,1,1])*R_(.75,1.05)),x+R_(-.1,.1),y,R_(-.05,.05)+(np.pi if rng.random()<.5 else 0),2.22,False)
            k+=1
    for x in(6.2,8.0): 
        g=lathe([(0,0),(.62,0),(.66,.05),(.66,.95),(.62,1.0),(0,1.0)],'mwhite',22).xf(rotx(np.pi/2),(0,.5,.95)); g+=lathe([(.24,0),(.30,.02),(.30,.05),(.24,.07)],'msteel',20).xf(rotx(np.pi/2),(0,-.48,.95)); g+=lathe([(0,0),(.24,0)],'glass',20).xf(rotx(np.pi/2),(0,-.53,.95)); g+=box(.9,.8,.34,'mgrey',.01,.4); put(r,g,x,.75,np.pi)
    put(r,bathtub(),16.3,1.4,0,tag='tub'); put(r,glb('bath-water-bucket',1.4),14.6,.9); put(r,table(1.6,.8,.85,(1,1,1),'mwhite','mwhite'),10.4,.75,0); put(r,softbox(.7,.6,.4,'fabg',.15,10,.03,None,4),10.3,.75,.3,.85,False); pipes(r,[(5.3,8.6,2.6),(16.7,8.6,2.6)],.06); fdec(r,11,4.5,'stain0',3.4); fdec(r,8,2.9,'stain3',2.4); fdec(r,14,6.1,'stain1',2.0); wdec(r,'W',3.2,1.8,'leak1',2.0); cdec(r,11,4.5,'stain2',3.6); debris(r,15.8,7.9,.5,24); spot('b13',r,10.8,.75,.86); spot('lau_c',r,11,4.5); spot('scissors',r,10.05,.95,.865)
def d_archive():
    r='archive'
    for i,x in enumerate((18.3,20.2,22.1,24.0-.1)):
        for y in(1.4,2.9,4.4,5.9):
            if (i,y) in((1,2.9),(2,5.9)): continue
            put(r,shelf(1.45,2.2,.56,6,'mgrey'),x,y,np.pi/2)
            for q,z in enumerate(shelfz(2.2,6)[:-1]):
                for s in(-1,1):
                    if rng.random()<.88: put(r,folders(1.30,.22,.29,int(x*31+y*7+q*3+s)),x+s*.14,y,np.pi/2*s,z,False)
    put(r,table(1.5,.7,.76,(.8,.8,.8)),25.2,7.7,-np.pi/2+np.pi); put(r,glb('retro-crt-monitor'),25.35,7.6,-np.pi/2*1,.76,False); put(r,glb('oak-cafe-chair'),24.5,7.7,np.pi/2); put(r,glb('clipboard-notes'),25.0,8.15,1.2,.76,False); papers(r,21,7.4,30,2.4); papers(r,19.2,3.4,16,1.2); debris(r,22,7.8,.5,24); fdec(r,21,7.4,'stain3',2.0); cdec(r,21.5,5,'stain0',2.6); wdec(r,'W',7.4,1.6,'t_nespi',.5); pipes(r,[(17.2,8.6,2.6),(25.8,8.6,2.6)],.05); spot('n_arch',r,25.15,7.25,.765,-np.pi/2); spot('crt',r,25.35,7.6,.76); spot('b14',r,24.9,7.95,.77); spot('arch_c',r,21,7.6)
def d_boiler():
    r='boiler'; put(r,boiler(),30.6,3.9,0,shrink=.25); put(r,boiler(),35.2,3.9,0,shrink=.25); pipes(r,[(31.9,3.4,2.3),(33.3,3.4,2.3),(33.3,8.6,2.3),(39.6,8.6,2.3)],.075); pipes(r,[(36.5,3.4,2.45),(38.4,3.4,2.45),(38.4,8.5,2.45)],.075); pipes(r,[(26.4,8.65,2.5),(33,8.65,2.5)],.09); pipes(r,[(39.7,6.6,0),(39.7,6.6,2.2)],.07); put(r,box(.3,.25,.3,'mrust',.02),39.55,6.6,0,1.0,False)
    s=sphere(1,'plas',16,(1.6,1.5,1.5),z0=0); 
    for x in s.b: x['p']=x['p']*W([1.3,.9,.6])*(1+.10*np.sin(x['p']@W([9,7,5])))[:,None]
    put(r,smooth_normals(s),27.6,1.4,0); debris(r,28.0,2.4,1.0,60,.08,5); put(r,tube([(0,0,0),(0,.35,1.2)],.016,'wvar',7),28.7,1.0,.4,0,False)
    put(r,lockers(3),36.9,8.48,0,tag='locker'); hide('h_boil',r,36.9,8.48,0,'locker'); put(r,glb('steel-toolbox-red'),38.4,5.8,.4); put(r,glb('jerrycan-steel-olive'),39.4,1.0,.4); put(r,glb('jerrycan-steel-olive'),39.0,.8,-.3); put(r,crate(),33.0,.7,.2); put(r,crate(),32.95,.7,.05,.43,False); put(r,table(1.3,.6,.8,(.7,.7,.7)),33.0,8.3-.0,0) if False else None
    fdec(r,33,6.4,'stain0',3.4); fdec(r,37.5,5.4,'stain3',2.4); fdec(r,29,6.6,'stain1',2.2); wdec(r,'N',34.0,1.8,'leak1',2.0); wdec(r,'S',33,1.7,'leak2',2.2); cdec(r,33,5,'stain2',4.0); spot('valve',r,39.45,6.6,1.15,np.pi/2); spot('boil_c',r,33,6.4); spot('b15',r,33.0,.7,.86)
def d_quiet():
    r='quiet'
    for x in(12.2,17.8):
        for y in(16.55,): column(r,x,y,.5)
    k=0
    for i,x in enumerate((7.6,10.4,13.9,16.1,19.6,22.4)):
        for j,y in enumerate((13.1,15.4,17.9,20.3)):
            if (i,j) in((5,0),(1,0),(4,0)): continue
            empty=(i,j) in((2,3),(4,2),(0,1)); bro=(i,j) in((3,3),(5,2)); ward_bed(r,x,y,np.pi,'mat' if empty or bro else 'cov',k+30); k+=1
            if (i+j)%3==0: put(r,nightstand(),x+.72,y+.72,0)
            if not empty and rng.random()<.7: tapki(r,x-.62,y-.1,0)
    put(r,ivstand(),14.8,18.6); put(r,ivstand(),21.4,20.4); put(r,ivstand(),8.5,16.0); pipes(r,[(6.2,21.6,2.5),(23.8,21.6,2.5)],.08); pipes(r,[(15,11.4,2.6),(15,21.6,2.6)],.05); onwall(r,'N',15,1.75,pic('p_quiet',1.3,1)); wdec(r,'W',16.6,1.6,'t_tiho',1.1); wdec(r,'E',18.8,1.6,'t_nespl',.7); fdec(r,15,14.2,'stain3',2.8); fdec(r,9,16.6,'stain0',2.4); fdec(r,20.8,18,'stain1',2.2); fdec(r,10.2,12.8,'drag',3.0,.1); cdec(r,15,16,'stain0',4.2); debris(r,18.6,12.6,.6,30); spot('bedA',r,16.1,20.3,.52,np.pi); spot('bedB',r,22.4,17.9,.52,np.pi); spot('quiet_c',r,15,14.4); spot('n_quiet',r,8.32,13.82,.68)
def d_iso():
    r='iso'; put(r,bed_frame(),27.0,14.4,np.pi); put(r,mattress(2),27.0,14.4,np.pi,.40,False)
    for y in(13.8,14.6,15.2): put(r,tube([(-.44,0,.40),(-.50,.0,.30),(-.52,0,.05)],.02,'leat',5,None,round_=.06).xf(S=(1,1.8,1)),27.0,y,0,0,False); put(r,tube([(.44,0,.40),(.50,.0,.30),(.52,0,.05)],.02,'leat',5,None,round_=.06).xf(S=(1,1.8,1)),27.0,y,0,0,False)
    put(r,medcab(.86,1.75,.36,True,61),29.6,16.0,-np.pi/2); put(r,ivstand(),28.0,15.3); put(r,table(.9,.5,.8,(1,1,1),'mwhite','mwhite'),24.6,16.6,0) ; put(r,tray_tools(),24.6,16.6,.1,.80,False); fdec(r,27,13.0,'stain1',1.8); fdec(r,26,14.6,'drag',2.6,1.4); wdec(r,'N',27,1.6,'t_golos',.62); wdec(r,'S',25.4,1.9,'leak1',2.0); cdec(r,27,14,'stain2',2.6); spot('wake',r,27.0,14.4,.52,np.pi); spot('b16',r,24.7,16.55,.815)
def d_lock():
    r='lock'; put(r,lockers(4),1.3,16.55,0,tag='locker'); put(r,lockers(4),4.3-.4,16.55,0,tag='locker'); hide('h_lock',r,4.11-.4+.21,16.55,0,'locker'); put(r,lockers(3),5.55,13.6,-np.pi/2,tag='locker'); put(r,bench(1.8,(1,1,1),'dwood'),2.6,14.4,0); put(r,sink(),.36,13.2,np.pi/2,zr=(0,.8)); onwall(r,'W',13.2,1.3,mirror()); tapki(r,2.2,15.0); tapki(r,3.0,15.0); fdec(r,3,13.4,'stain3',2.0); wdec(r,'W',15,1.9,'leak1',1.9); cdec(r,3,14,'stain0',2.2); spot('b17',r,2.4,14.4,.46); spot('lock_c',r,3,13.6)
def d_tunnel():
    r='tunnel'; pipes(r,[(40.2,5.45,1.9),(63.8,5.45,1.9)],.09); pipes(r,[(40.2,5.5,1.6),(63.8,5.5,1.6)],.06); pipes(r,[(40.2,3.5,2.1),(63.8,3.5,2.1)],.05)
    for x in(43,48.5,55,60): fdec(r,x,4.5,['stain0','stain3','stain1','stain0'][int(x)%4],2.0,R_(0,6)); debris(r,x+1.4,4.3,.6,34,.09,int(x))
    for x in(45,51,57): wdec(r,'S',x,1.4,'leak%d'%(int(x)%4),1.7)
    s=sphere(1,'snow',12,None,z0=0).xf(None,(0,0,0),(1.6,.9,.14)); put(r,s,63.0,4.4,0,0,False); put(r,s.xf(None,(0,0,0),(.8,.7,.8)),61.4,4.9,.4,0,False); spot('exit',r,63.2,4.5); spot('tun_w',r,41.2,4.5)
def all_():
    openings()
    for r in R: shell(r)
    stairwell('A',[('bsA',1,0),('stA1',1,1),('stA2',0,1)]); stairwell('B',[('stB1',1,0),('stB2',0,1)])
    for fn in(d_hall,d_garde,d_reg,d_chief,d_ord,d_proc,d_hydro,d_dining,d_kitchen,d_shield,d_store,d_cor1,d_stairs,d_w1,d_w2,d_post,d_w3,d_w4,d_nan,d_wc,d_w5,d_w6,d_tv,d_slp,d_linen,d_cor2,d_bsA,d_bc1,d_laundry,d_archive,d_boiler,d_quiet,d_iso,d_lock,d_tunnel): fn()
    for l in L:
        r=[i for i,q in R.items() if q['f']==l['f'] and q['r'][0]<=l['x']<=q['r'][2] and q['r'][1]<=l['y']<=q['r'][3]][0]; l['room']=r; k=l['kind']; z=l['z']
        if k=='pend': put(r,glb('industrial-pendant-light',1.15),l['x'],l['y'],0,z-.655,False); l['bz']=z-.655+.10
        elif k=='globe': put(r,globe_lamp(.18),l['x'],l['y'],0,z,False); l['bz']=z-.36
        elif k=='cage':
            g=lathe([(0,0),(.07,0),(.075,-.03),(.06,-.06)][::-1],'mrust',14); g+=lathe([(0,-.20),(.045,-.18),(.055,-.12),(.05,-.06)],'lampglass',12)
            for i in range(6): a=i*np.pi/3; g+=tube([(.065*math.cos(a),.065*math.sin(a),-.05),(.075*math.cos(a),.075*math.sin(a),-.14),(.03*math.cos(a),.03*math.sin(a),-.23),(0,0,-.235)],.004,'mrust',4,round_=.03)
            put(r,g,l['x'],l['y'],0,z,False); l['bz']=z-.13
        elif k=='red': g=box(.12,.08,.12,'plas',.01); g+=sphere(.055,'lampglass',12,(1,.1,.05),(0,-.05,.06)); onwall(r,'S',l['x'],z-.06,g); l['bz']=z
        else: l['bz']=z
if __name__=='__main__':
    all_(); n=sum(g.ntri() for g in PR.values()); print('static tris',n,'charts',len(CH),'arch quads',sum(len(a) for a in AR.values())); print({r:g.ntri() for r,g in PR.items()}); print('lm area',sum(c['w']*c['h'] for c in CH))
    print(sorted({x['m'] for g in PR.values() for x in g.b}))
