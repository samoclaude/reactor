from geo import *
TILE.update(ceil=4,ceilb=4,fchk=2.4,fparq=3.0,fplank=3.0,ftile=2.4,fconc=4,flino=2.6,dwood=1.0,dwoodb=1.0,wvar=1.0,wcab=1.1,mwhite=.8,mgreen=.8,mgrey=.8,mrust=.8,msteel=.6,fab=.8,fabg=.9,fabs=1.0,fabw=.6,fabc=.6,fabr=.7,leat=.7,porc=1.3,plas=.5,pap=.6,glass=1,emis=1)
W=np.array
CREAM=(1,.97,.86)
def R(a=0,b=1): return float(rng.uniform(a,b))
# ---------------------------------------------------------------- doors / windows
def door_leaf(w=.86,h=2.03,kind='panel',mat='dwood',c=(1,1,1)):
    """hinge at x=0, leaf along +x, thickness centred on y=0"""
    g=G(); t=.042; s=.11
    if kind=='metal':
        g+=box(w,t,h,'mgrey',.004,.35,c,(w/2,0,0))
        for y in(-1,1):
            for z in(.12,h/2,h-.12): g+=box(w-.06,.012,.05,'mgrey',.003,None,c,(w/2,y*(t/2+.005),z-.025))
            for x in(.06,w-.06): g+=box(.05,.012,h-.1,'mgrey',.003,None,c,(x,y*(t/2+.005),.05))
            for z in np.linspace(.12,h-.12,7):
                for x in(.06,w-.06): g+=sphere(.009,'mrust',6,None,(x,y*(t/2+.012),z))
        for y in(-1,1): g+=tube([(w-.11,y*.03,1.0),(w-.11,y*.085,1.0),(w-.11,y*.085,1.18),(w-.11,y*.03,1.18)],.009,'msteel',7,round_=.03)
        return g
    if kind=='grid':
        for x in(.02,w-.02): g+=box(.035,.035,h,'mgreen',.003,.4,c,(x,0,0))
        for z in(.02,.62,1.25,h-.055): g+=box(w-.04,.03,.035,'mgreen',.003,None,c,(w/2,0,z))
        for x in np.linspace(.12,w-.12,7): g+=tube([(x,0,.05),(x,0,h-.05)],.0085,'mgreen',6,c)
        g+=box(.10,.05,.16,'mrust',.004,None,None,(w-.06,0,1.0)); return g
    # stiles and rails
    glass=kind in('glass','dbl'); mid=.86 if glass else .98
    for x in(s/2,w-s/2): g+=box(s,t,h,mat,.004,.45,c,(x,0,0))
    for z,hh in((0,.17),(mid,.12),(h-.12,.12)): g+=box(w-2*s,t,hh,mat,.003,.45,c,(w/2,0,z))
    pw=w-2*s
    def panel(z0,z1):
        q=box(pw+.01,.014,z1-z0+.01,mat,.002,.4,c,(w/2,0,z0-.005))
        for y in(-1,1):
            q+=box(pw-.10,.010,z1-z0-.10,mat,.004,.4,c,(w/2,y*.010,z0+.05))
            for zz in(z0+.006,z1-.018): q+=box(pw,.012,.012,mat,.003,None,c,(w/2,y*.013,zz))
            for xx in(s+.006,w-s-.006): q+=box(.012,.012,z1-z0,mat,.003,None,c,(xx,y*.013,z0))
        return q
    g+=panel(.17,mid)
    if glass:
        z0,z1=mid+.12,h-.12
        g+=grid((s,0,z0),(pw,0,0),(0,0,z1-z0),1,1,'glass',uvs=(0,0,.5,.8))
        if kind=='glass': g+=box(.022,.03,z1-z0,mat,.003,None,c,(w/2,0,z0)); g+=box(pw,.03,.022,mat,.003,None,c,(w/2,0,(z0+z1)/2))
    else: g+=panel(mid+.12,h-.12)
    # handle + lock plate + hinges
    for y in(-1,1):
        g+=box(.045,.006,.17,'msteel',.002,None,(.8,.75,.65),(w-.055,y*(t/2+.003),.93))
        g+=tube([(w-.055,y*.02,1.03),(w-.055,y*.065,1.03),(w-.165,y*.068,1.03)],.0085,'msteel',7,(.8,.75,.65),round_=.018)
    for z in(.2,h-.3): g+=tube([(0,-.024,z),(0,-.024,z+.10)],.009,'mrust',7)
    return g
def door_frame(w,h,t=.24,mat='dwood',c=(1,1,1),transom=None,cas=.09):
    """opening centred x=0, runs along x, wall thickness along y"""
    g=G(); j=.035
    for x in(-1,1): g+=box(j,t+.004,h,mat,.003,.5,c,(x*(w/2-j/2),0,0))
    g+=box(w,t+.004,j,mat,.003,.5,c,(0,0,h-j))
    for y in(-1,1):
        for x in(-1,1): g+=box(cas,.018,h+cas,mat,.004,.5,c,(x*(w/2+cas/2-.012),y*(t/2+.009),0))
        g+=box(w+2*cas-.024,.02,cas,mat,.004,.5,c,(0,y*(t/2+.010),h-.012))
    if transom:
        g+=box(w-.05,.07,.055,mat,.003,.5,c,(0,0,transom)); z0,z1=transom+.055,h-j
        g+=grid((-w/2+j,0,z0),(w-2*j,0,0),(0,0,z1-z0),1,1,'glass',uvs=(.1,.6,.9,.95))
        g+=box(.025,.04,z1-z0,mat,.003,None,c,(0,0,z0))
    g+=box(w,t+.01,.012,'wvar',.003,.4,(.7,.7,.7),(0,0,0)); return g
def window_frame(w,h,t=.4,broken=0,seed=0,mat='dwood',c=(1,1,1),boards=0):
    """opening centred on x, y=0 is the wall centre, +y = outside; bottom z=0"""
    r=np.random.default_rng(seed); g=G(); f=.06
    for ly,yo in enumerate((.03,.13)):
        for x in(-w/2+f/2,0,w/2-f/2): g+=box(f if x else .07,.05,h,mat,.004,.5,c,(x,yo,0))
        for z in(0,h-f): g+=box(w,.05,f,mat,.004,.5,c,(0,yo,z))
        zf=h*.70
        g+=box(w/2,.045,.05,mat,.004,None,c,(-w/4,yo,zf))
        if ly==0: g+=box(.012,.03,.09,'msteel',.002,None,None,(-w/2+.09,yo-.04,h*.45)); g+=box(.012,.03,.09,'msteel',.002,None,None,(.05,yo-.04,h*.45))
        panes=[(-w/2+f,f,w/2-f-.035,zf-f),(-w/2+f,zf+.05,w/2-f-.035,h-f-zf-.05),(.035,f,w/2-f-.035,h-2*f)]
        for k,(x,z,ww,hh) in enumerate(panes):
            if r.random()<broken:
                # jagged leftovers
                pts=[(x,z),(x+ww*r.uniform(.2,.7),z),(x+ww*r.uniform(.05,.3),z+hh*r.uniform(.15,.4)),(x,z+hh*r.uniform(.3,.8))]
                P=W([(a,yo,b) for a,b in pts]); q=G(); q.add(P,np.tile([0,-1.,0],(4,1)),W(pts)*.6,[[0,1,2],[0,2,3]],'glass'); g+=q
                if r.random()<.6:
                    pts=[(x+ww,z+hh),(x+ww*r.uniform(.4,.8),z+hh),(x+ww*r.uniform(.75,.95),z+hh*r.uniform(.6,.85)),(x+ww,z+hh*r.uniform(.3,.7))]
                    P=W([(a,yo,b) for a,b in pts]); q=G(); q.add(P,np.tile([0,-1.,0],(4,1)),W(pts)*.6,[[0,1,2],[0,2,3]],'glass'); g+=q
                continue
            o=r.random(2); g+=grid((x,yo,z),(ww,0,0),(0,0,hh),1,1,'glass',uvs=(o[0],o[1],o[0]+ww*.6,o[1]+hh*.6),n=(0,-1,0))
    g+=box(w+.14,.30,.035,mat,.008,.4,c,(0,-t/2+.02,-.035))           # sill board
    for k in range(boards):
        a=r.uniform(-.16,.16); g+=box(w+.25,.022,.15,'fplank',.003,.4,(.75,.75,.75)).xf(roty(a),(r.uniform(-.05,.05),-t/2-.03-.012*k,h*(k+.55)/boards))
    return g
def radiator(n=8,c=CREAM):
    g=G(); w=.092
    sec=G()
    for y in(-.045,.045): sec+=tube([(0,y,.06),(0,y,.54)],.021,'mwhite',8,c,caps=False)
    for z in(.055,.545): sec+=tube([(0,-.062,z),(0,.062,z)],.032,'mwhite',8,c)
    sec+=box(.055,.05,.44,'mwhite',.012,None,c,(0,0,.08))
    for i in range(n): g+=sec.at((i-(n-1)/2)*w,0,0)
    for z in(.055,.545): g+=tube([(-n*w/2-.02,0,z),(n*w/2+.02,0,z)],.024,'mwhite',8,c)
    for z in(.055,.545): g+=tube([(n*w/2,0,z),(n*w/2+.10,0,z)],.013,'mwhite',7,c)
    for x in(-(n-2)/2*w,(n-2)/2*w): g+=box(.03,.14,.05,'mwhite',.004,None,c,(x,.0,0))
    return g
# ---------------------------------------------------------------- beds and ward
def bed_frame(c=(1,1,1),mesh=True):
    g=G(); w,l,hz=.86,1.93,.42; m='mwhite'
    for y,hh in((-l/2,.98),(l/2,.80)):
        g+=tube([(-w/2,y,0),(-w/2,y,hh),(w/2,y,hh),(w/2,y,0)],.0165,m,8,c,round_=.10)
        g+=tube([(-w/2,y,.50),(w/2,y,.50)],.0125,m,7,c)
        for x in np.linspace(-w/2,w/2,7)[1:-1]: g+=tube([(x,y,.50),(x,y,hh)],.0065,m,6,c)
        for x in(-w/2,w/2): g+=cyl(.024,.03,'plas',8,.004,None,(x,y,0))
    for x in(-w/2+.01,w/2-.01): g+=box(.03,l,.045,m,.004,.5,c,(x,0,hz-.045))
    if mesh:
        for x in np.linspace(-w/2+.04,w/2-.04,9): g+=tube([(x,-l/2+.02,hz-.012),(x,0,hz-.05),(x,l/2-.02,hz-.012)],.0035,'mrust',4,None,round_=.8,rs=5,caps=False)
        for y in np.linspace(-l/2+.05,l/2-.05,17): z=hz-.012-.045*(1-(2*y/l)**2); g+=tube([(-w/2+.02,y,hz-.012),(0,y,z),(w/2-.02,y,hz-.012)],.003,'mrust',4,None,round_=.4,rs=3,caps=False)
    return g
def mattress(seed=0,m='fabs'): return softbox(.84,1.86,.11,m,.045,14,.006,None,seed,.02)
def pillow(seed=0,m='fab'):
    r=np.random.default_rng(seed); g=G(); n=13; k=1/tile(m)
    for sg in(1,-1):
        a=np.linspace(-1,1,n); A,D=np.meshgrid(a,a,indexing='ij'); e=(1-A**4)*(1-D**4); z=sg*.075*np.maximum(e,0)**.5*(1+.18*np.sin(A*3+r.random()*6)*np.cos(D*4+r.random()*6)); sx=.32*(1-.05*D**2*0-.06*(1-A**2)*0); P=np.stack([A*.33*(1-.05*np.abs(D)**3),D*.23*(1-.07*np.abs(A)**3),z+.07],-1)
        I=[]
        for i in range(n-1):
            for j in range(n-1): q=i*n+j; I+=[[q,q+n,q+n+1],[q,q+n+1,q+1]]
        I=np.array(I); I=I if sg>0 else I[:,::-1]; g.add(P,np.tile([0,0,1.*sg],(n*n,1)),P.reshape(-1,3)[:,:2]*k,I,m)
    return smooth_normals(g)
def nightstand(c=(1,1,1),m='dwood',open_=False):
    g=G(); w,d,h=.42,.40,.66
    g+=box(w,d,.022,m,.004,.3,c,(0,0,h-.022)); g+=box(w-.03,d-.03,.02,m,.003,None,c,(0,0,.10))
    for x in(-1,1): g+=box(.02,d-.02,h-.02,m,.003,.3,c,(x*(w/2-.015),0,0))
    g+=box(w-.03,.014,h-.12,m,.002,.3,c,(0,d/2-.02,.10)); g+=box(w-.05,d-.05,.016,m,.002,None,c,(0,0,.46))
    g+=box(w-.055,.018,.125,m,.004,None,c,(0,-d/2+.012,.485)); g+=sphere(.012,'msteel',8,None,(0,-d/2-.008,.545))
    dr=box(w-.055,.018,.335,m,.004,None,c,((w-.055)/2,0,0)); dr+=sphere(.012,'msteel',8,None,(w-.10,-.018,.19)); g+=dr.at(-(w-.055)/2,-d/2+.012,.125,-1.5 if open_ else 0); return g
def stool(c=(1,1,1),m='dwood'):
    g=box(.34,.34,.022,m,.006,None,c,(0,0,.44))
    for x in(-1,1):
        for y in(-1,1): g+=box(.032,.032,.44,m,.003,None,c,(x*.13,y*.13,0))
        g+=box(.02,.23,.03,m,.003,None,c,(x*.13,0,.16)); g+=box(.02,.23,.045,m,.003,None,c,(x*.13,0,.39))
    for y in(-1,1): g+=box(.23,.02,.045,m,.003,None,c,(0,y*.13,.39))
    return g
def bench(l=1.6,c=(1,1,1),m='dwoodb'):
    g=G()
    for i in range(4): g+=box(l,.075,.024,m,.005,.5,c,(0,-.13+i*.087,.43))
    for i in range(3): g+=box(l,.022,.075,m,.005,.5,c,(0,.20+i*.012,.55+i*.10))
    for x in(-l/2+.18,l/2-.18):
        g+=box(.045,.40,.04,m,.004,None,c,(x,0,.39)); g+=box(.045,.045,.39,m,.004,None,c,(x,-.14,0)); g+=box(.045,.045,.86,m,.004,.4,c,(x,.18,0))
    return g
def table(w=1.2,d=.75,h=.75,c=(1,1,1),m='wvar',leg='wvar',top=None):
    g=box(w,d,.028,top or m,.005,.3,c,(0,0,h-.028)); g+=box(w-.12,.022,.09,m,.003,.4,c,(0,-d/2+.06,h-.118)); g+=box(w-.12,.022,.09,m,.003,.4,c,(0,d/2-.06,h-.118))
    for x in(-1,1):
        g+=box(.022,d-.12,.09,m,.003,.4,c,(x*(w/2-.06),0,h-.118))
        for y in(-1,1): g+=box(.05,.05,h-.028,leg,.004,.4,c,(x*(w/2-.06),y*(d/2-.06),0))
    return g
def chair(c=(1,1,1),m='wvar'):
    g=box(.40,.40,.025,m,.012,None,c,(0,0,.435))
    for x in(-1,1): g+=box(.034,.034,.435,m,.004,None,c,(x*.165,-.165,0)); g+=box(.034,.034,.86,m,.004,.4,c,(x*.165,.175,0))
    for z in(.62,.76): g+=box(.30,.018,.07,m,.006,None,c,(0,.178,z))
    for x in(-1,1): g+=box(.018,.31,.025,m,.003,None,c,(x*.165,0,.2)); g+=box(.018,.31,.05,m,.003,None,c,(x*.165,0,.38))
    for y in(-.165,.175): g+=box(.30,.018,.05,m,.003,None,c,(0,y,.38))
    return g
def wheel(r,w,spokes=8,rub='plas',c=None):
    g=tube([(r*math.cos(a),0,r*math.sin(a)) for a in np.linspace(0,2*np.pi,25)[:-1]],w/2,rub,6,c,closed=True)
    g+=tube([(r*.9*math.cos(a),0,r*.9*math.sin(a)) for a in np.linspace(0,2*np.pi,25)[:-1]],w*.28,'msteel',5,None,closed=True)
    for i in range(spokes): a=i*2*np.pi/spokes; g+=tube([(0,0,0),(r*.9*math.cos(a),0,r*.9*math.sin(a))],.0022,'msteel',4,caps=False)
    g+=tube([(0,-w*.8,0),(0,w*.8,0)],.018,'msteel',8); return g
def wheelchair():
    g=G(); m='msteel'
    for x in(-.24,.24):
        g+=wheel(.29,.026,12).at(x*1.18,.06,.30,np.pi/2); g+=wheel(.075,.022,5).at(x*.95,-.42,.085,np.pi/2+R(-.4,.4))
        g+=tube([(x,.12,.93),(x,.10,.45),(x,.06,.30)],.0125,m,8,round_=.05); g+=tube([(x,.12,.93),(x,.24,.95)],.013,'plas',8)
        g+=tube([(x,.10,.68),(x,-.28,.68),(x,-.30,.47),(x,-.40,.12)],.012,m,8,round_=.07); g+=tube([(x,.09,.47),(x,-.30,.47)],.012,m,8); g+=tube([(x,.06,.30),(x,-.33,.24)],.011,m,7)
        g+=box(.055,.26,.028,'plas',.008,None,None,(x,-.10,.69)); g+=box(.13,.10,.012,'msteel',.004,None,None,(x*.60,-.47,.10))
    for y,z in((.10,.46),(-.28,.46),(.06,.30)): g+=tube([(-.24,y,z),(.24,y,z)],.009,m,6)
    s=softbox(.45,.40,.025,'leat',.01,10,.002); g+=s.at(0,-.09,.465); b=softbox(.45,.40,.02,'leat',.009,10,.002).xf(rotx(np.pi/2-.05),(0,.115,.71)); g+=b; return g
def gurney(c=(1,1,1)):
    g=G(); m='mwhite'; w,l,h=.62,1.95,.80
    for x in(-w/2,w/2): g+=tube([(x,-l/2,h),(x,l/2,h)],.016,m,8,c); g+=tube([(x,-l/2+.12,.22),(x,l/2-.12,.22)],.013,m,7,c)
    for y in(-l/2,l/2): g+=tube([(-w/2,y,h),(w/2,y,h)],.016,m,8,c)
    for x in(-w/2,w/2):
        for y in(-l/2+.18,l/2-.18): g+=tube([(x,y,h),(x,y,.12)],.015,m,8,c); g+=wheel(.065,.024,4).at(x,y,.07,R(0,3));
    g+=box(w-.03,l-.03,.02,m,.004,.4,c,(0,0,h-.005)); g+=softbox(w-.05,l-.06,.055,'leat',.02,12,.003,None,3).at(0,0,h+.014); return g
def ivstand():
    g=G()
    for i in range(5): a=i*2*np.pi/5; g+=tube([(0,0,.10),(.27*math.cos(a),.27*math.sin(a),.05)],.011,'msteel',6); g+=sphere(.026,'plas',8,None,(.27*math.cos(a),.27*math.sin(a),.026))
    g+=tube([(0,0,.08),(0,0,1.85)],.0115,'msteel',8); g+=tube([(-.12,0,1.90),(-.10,0,1.84),(.10,0,1.84),(.12,0,1.90)],.005,'msteel',5,round_=.02)
    g+=lathe([(.0,0),(.032,.005),(.038,.03),(.038,.15),(.014,.18),(.014,.20),(0,.20)],'glass',10,None,True,(.10,0,1.62)); g+=tube([(.10,0,1.62),(.10,.02,1.2),(.02,.10,.9),(.06,.06,.55)],.003,'porc',5,None,round_=.3); return g
def medcab(w=.80,h=1.72,d=.36,fill=True,seed=0):
    r=np.random.default_rng(seed); g=G(); m='mwhite'
    g+=box(w,d,.03,m,.004,.3,None,(0,0,h-.03)); g+=box(w,d,.62,m,.004,.3,None,(0,0,.10))
    for x in(-1,1):
        for y in(-1,1): g+=box(.03,.03,h-.03,m,.003,.4,None,(x*(w/2-.015),y*(d/2-.015),0))
        g+=grid((x*(w/2-.012),-d/2+.03,.74),(0,d-.06,0),(0,0,h-.80),1,1,'glass',n=(x,0,0))
    g+=box(w-.02,.012,h-.75,m,.002,.3,None,(0,d/2-.012,.72))
    for s in(0,1,2): g+=grid((-w/2+.02,-d/2+.03,.74+s*.31),(w-.04,0,0),(0,d-.05,0),1,1,'glass',n=(0,0,1))
    for sg in(-1,1):
        x0=0 if sg>0 else -w/2+.03; ww=w/2-.03
        for z in(.74,h-.07): g+=box(ww-.006,.018,.03,m,.003,None,None,(x0+ww/2,-d/2+.005,z))
        for x in(x0+.018,x0+ww-.018): g+=box(.03,.018,h-.78,m,.003,None,None,(x,-d/2+.005,.74))
        if r.random()<.75: g+=grid((x0+.03,-d/2+.005,.77),(ww-.06,0,0),(0,0,h-.84),1,1,'glass',n=(0,-1,0))
        g+=box(ww-.02,.014,.52,m,.004,None,None,(x0+ww/2,-d/2-.004,.15)); g+=sphere(.012,'msteel',7,None,(sg*.035,-d/2-.022,.42))
    if fill:
        for s in range(3):
            for i in range(r.integers(4,9)):
                x=r.uniform(-w/2+.08,w/2-.08); y=r.uniform(-.08,.10); g+=bottle(r.integers(0,1<<30)).at(x,y,.744+s*.31+(.006 if s==0 else 0))
    return g
def bottle(seed=0):
    r=np.random.default_rng(seed); k=r.random(); q=r.uniform(.8,1.25)
    if k<.45: c=[(.42,.20,.07),(.16,.24,.14),(.7,.7,.66)][r.integers(0,3)]; g=lathe([(0,0),(.026,.0),(.028,.006),(.028,.075),(.012,.095),(.012,.112),(.015,.114),(.015,.122),(0,.122)],'glassy',10,c); g+=box(.030,.001,.035,'pap',0,None,None,(0,-.0285,.022)); return g.xf(S=q)
    if k<.7: return (box(.05,.035,.08,'pap',.002,None,[(.9,.85,.7),(.6,.75,.7),(.85,.6,.5)][r.integers(0,3)])).at(0,0,0,r.uniform(-.4,.4))
    g=lathe([(0,0),(.034,0),(.036,.006),(.036,.085),(.030,.095),(.030,.10)],'glassy',10,(.72,.74,.70)); g+=cyl(.031,.016,'mwhite',10,.003,None,(0,0,.098)); return g.xf(S=q)
# ---------------------------------------------------------------- sanitary
def sink():
    g=G(); m='porc'; w,d=.52,.40
    # bowl from grid
    n=14; a=np.linspace(-1,1,n); A,D=np.meshgrid(a,a,indexing='ij'); e=np.clip(1-np.maximum(np.abs(A)/.86,np.abs(D+.06)/.80)**4,0,1)**.55; P=np.stack([A*w/2,D*d/2,.80-.13*e],-1)
    I=[]
    for i in range(n-1):
        for j in range(n-1): q=i*n+j; I+=[[q,q+n,q+n+1],[q,q+n+1,q+1]]
    q=G(); q.add(P,np.tile([0,0,1.],(n*n,1)),P.reshape(-1,3)[:,:2]*.8,I,m); g+=smooth_normals(q)
    g+=box(w,.03,.13,m,.01,None,None,(0,-d/2+.008,.675)); g+=box(w,.03,.20,m,.01,None,None,(0,d/2-.006,.675))
    for x in(-1,1): g+=box(.03,d,.13,m,.01,None,None,(x*(w/2-.008),0,.675))
    g+=lathe([(.10,.56),(.17,.62),(.22,.69)],m,14); g+=tube([(0,0,.60),(0,0,.42),(0,.06,.36),(0,.12,.42),(0,.22,.42)],.018,'msteel',8,round_=.05)
    for x in(-.09,.09): g+=tube([(x,d/2+.02,1.02),(x,d/2-.05,1.02)],.013,'msteel',8); g+=tube([(x-.03,d/2-.055,1.02),(x+.03,d/2-.055,1.02)],.008,'msteel',6); g+=tube([(x,d/2-.055,.99),(x,d/2-.055,1.05)],.008,'msteel',6)
    g+=tube([(-.09,d/2-.02,1.02),(.09,d/2-.02,1.02)],.012,'msteel',8); g+=tube([(0,d/2-.02,1.02),(0,d/2-.04,1.07),(0,d/2-.17,1.09),(0,d/2-.19,1.02)],.010,'msteel',8,round_=.04); return g
def toilet():
    m='porc'; g=lathe([(.10,0),(.12,.02),(.10,.14),(.13,.24),(.185,.36),(.195,.385),(.17,.39),(.12,.30),(.05,.22),(0,.21)],m,18).xf(S=(.95,1.22,1)); g+=box(.20,.16,.30,m,.03,None,None,(0,.20,.03))
    s=tube([(.165*math.cos(a),.215*math.sin(a)-.01,.40) for a in np.linspace(.35,2*np.pi-.35+0,20)],.018,'plas',7,(.5,.45,.4)); g+=s.xf(rotz(np.pi/2),(0,0,0)).xf(S=(1,1,1))
    g+=box(.40,.17,.30,m,.02,None,None,(0,.30,1.62)); g+=tube([(0,.30,1.62),(0,.30,.40)],.018,'mwhite',8); g+=tube([(.16,.26,1.62),(.16,.26,1.15)],.002,'msteel',4); g+=cyl(.012,.06,'plas',7,.003,None,(.16,.26,1.10)); return g
def bathtub():
    g=G(); m='porc'; L,Wd,H=1.62,.72,.60; n=26
    def ring(k,z,ins=0):
        a=np.linspace(0,2*np.pi,n+1); e=3.2; c,s=np.cos(a),np.sin(a); r=(np.abs(c)**e+np.abs(s)**e)**(-1/e); return np.stack([r*c*(Wd/2-ins)*k,r*s*(L/2-ins)*k,np.full(n+1,z)],-1)
    prof_o=[(.70,.13),(.80,.16),(.90,.32),(.96,.52),(1.0,.575),(1.03,.59),(1.03,.605),(1.0,.612)]; prof_i=[(1.0,.612),(.90,.60),(.86,.50),(.80,.28),(.70,.19),(.45,.17),(0.001,.168)]
    for pr in(prof_o,prof_i):
        P=np.stack([ring(k,z) for k,z in pr]); k=len(pr); I=[]
        for i in range(k-1):
            for j in range(n): q=i*(n+1)+j; I+=[[q,q+1,q+n+2],[q,q+n+2,q+n+1]]
        T=np.stack([np.repeat(np.linspace(0,4,n+1)[None],k,0),np.repeat(np.linspace(0,.8,k)[:,None],n+1,1)],-1)/1.3; q=G(); q.add(P,np.zeros((k*(n+1),3)),T,I,m); g+=smooth_normals(q)
    for x in(-.22,.22):
        for y in(-.55,.55): g+=tube([(x*.8,y,.16),(x*1.15,y*1.02,.09),(x*1.2,y*1.03,0)],[.03,.028,.036],'mrust',8)
    for x in(-.08,.08): g+=tube([(x,L/2+.10,0),(x,L/2+.10,.80),(x,L/2-.06,.80)],.012,'msteel',8,round_=.05)
    g+=tube([(-.08,L/2+.02,.80),(.08,L/2+.02,.80)],.014,'msteel',8); g+=tube([(0,L/2+.02,.80),(0,L/2-.13,.82),(0,L/2-.15,.74)],.012,'msteel',8,round_=.05); return g
def mirror(w=.45,h=.60):
    g=box(w+.05,.02,h+.05,'dwood',.004,None,None,(0,.012,-.025)); g+=grid((-w/2,-.001,0),(w,0,0),(0,0,h),1,1,'mirror',uvs=(0,0,1,1),n=(0,-1,0)); return g
# ---------------------------------------------------------------- kitchen, service
def pot(r=.2,h=.24,lid=True,c=(.82,.80,.76)):
    g=lathe([(0,0),(r-.01,0),(r,.012),(r,h),(r+.008,h+.004),(r-.004,h),(r-.006,.014),(0,.012)],'msteel',20,c)
    for x in(-1,1): g+=tube([(x*r,-.04,h*.75),(x*(r+.045),-.04,h*.78),(x*(r+.045),.04,h*.78),(x*r,.04,h*.75)],.006,'msteel',6,c,round_=.02)
    if lid: g+=lathe([(r+.006,h+.006),(r*.6,h+.03),(0,h+.036)],'msteel',20,c); g+=sphere(.018,'plas',8,None,(0,0,h+.052))
    return g
def stove():
    g=box(1.4,.85,.86,'mwhite',.008,.35); g+=box(1.38,.83,.03,'mgrey',.004,.35,(.5,.5,.5),(0,0,.86))
    for x in(-.34,.34):
        for y in(-.19,.19): g+=box(.56,.33,.018,'mrust',.004,None,(.45,.42,.42),(x,y,.885))
        g+=box(.60,.02,.42,'mgrey',.008,None,None,(x,-.435,.16)); g+=tube([(x-.22,-.44,.52),(x-.22,-.485,.52),(x+.22,-.485,.52),(x+.22,-.44,.52)],.009,'msteel',7,round_=.02)
    for i in range(6): g+=lathe([(.028,0),(.026,.02),(0,.022)],'plas',10).xf(rotx(np.pi/2),(-.5+i*.2,-.427,.74))
    g+=tube([(-.7,-.50,.93),(.7,-.50,.93)],.011,'msteel',7); return g
def shelf(w=1.2,h=1.9,d=.42,n=4,m='mgrey',c=(1,1,1)):
    g=G()
    for x in(-1,1):
        for y in(-1,1): g+=box(.035,.035,h,m,.003,.5,c,(x*(w/2-.018),y*(d/2-.018),0))
    for i in range(n): g+=box(w,d,.022,m,.003,.4,c,(0,0,.12+i*(h-.16)/(n-1)))
    return g
def shelfz(h,n): return [.12+i*(h-.16)/(n-1)+.022 for i in range(n)]
def folders(w,d=.24,h=.30,seed=0,m='pap'):
    r=np.random.default_rng(seed); g=G(); x=-w/2
    pal=[(.74,.62,.42),(.55,.42,.27),(.62,.60,.50),(.40,.30,.22),(.46,.52,.42),(.60,.40,.28)]
    while x<w/2-.02:
        t=r.uniform(.008,.045)
        if r.random()<.93: q=box(t*.93,d*r.uniform(.88,1),h*r.uniform(.86,1),m,0,None,W(pal[r.integers(0,6)])*r.uniform(.6,1.05)); g+=q.xf(roty(r.uniform(-.05,.05) if r.random()<.85 else r.uniform(-.25,.25)),(x+t/2,r.uniform(-.015,.015),0))
        else: x+=r.uniform(.03,.10)
        x+=t
    return g
def lockers(n=3,c=(1,1,1),openi=-1):
    g=G(); w,d,h=.42,.50,1.85; m='mgreen'
    for i in range(n):
        x=(i-(n-1)/2)*w
        for s in(-1,1): g+=box(.012,d,h-.10,m,.002,.35,c,(x+s*(w/2-.006),0,.10))
        g+=box(w,.012,h-.10,m,.002,.35,c,(x,d/2-.006,.10));
        for z in(.10,h-.012): g+=box(w,d,.012,m,.002,.35,c,(x,0,z))
        for y in(-.2,.2): g+=box(.04,.04,.10,m,.003,None,c,(x+(w/2-.03),y,0)); g+=box(.04,.04,.10,m,.003,None,c,(x-(w/2-.03),y,0))
        if i!=openi: g+=locker_door(c).at(x-w/2+.008,-d/2,.105)
    return g
def locker_door(c=(1,1,1)):
    w,h=.404,1.735; g=box(w,.018,h,'mgreen',.004,.35,c,(w/2,0,0))
    for z in np.linspace(h-.30,h-.12,5): g+=box(.22,.012,.012,'plas',.002,None,(.2,.2,.2),(w/2,-.007,z))
    for z in np.linspace(.12,.24,3): g+=box(.22,.012,.012,'plas',.002,None,(.2,.2,.2),(w/2,-.007,z))
    g+=box(.03,.03,.09,'msteel',.004,None,None,(w-.045,-.018,.86)); g+=box(.12,.003,.05,'pap',0,None,None,(w/2,-.0105,h-.42)); return g
def coatrack(l=2.6):
    g=G()
    for x in(-l/2,l/2): g+=box(.06,.06,1.75,'wvar',.004,.5,None,(x,0,0)); g+=box(.06,.55,.05,'wvar',.004,None,None,(x,0,0))
    g+=box(l,.05,.09,'wvar',.004,.5,None,(0,0,1.62)); g+=box(l,.05,.05,'wvar',.004,.5,None,(0,0,.30))
    for i,x in enumerate(np.linspace(-l/2+.12,l/2-.12,16)):
        for y in(-1,1): g+=tube([(x,y*.025,1.68),(x,y*.09,1.67),(x,y*.10,1.72)],.0045,'msteel',5,round_=.02)
    return g
def globe_lamp(cord=.25,on=True):
    g=lathe([(0,0),(.05,0),(.055,-.02),(.055,-.03)],'plas',12,None,True,(0,0,0)).xf(S=(1,1,1)); g+=tube([(0,0,0),(0,0,-cord)],.006,'plas',6); g+=lathe([(.045,-cord-.05),(.05,-cord-.01),(.03,-cord),(0,-cord)],'plas',12)
    g+=lathe([(.045,-cord-.05),(.10,-cord-.09),(.135,-cord-.16),(.135,-cord-.20),(.10,-cord-.27),(.04,-cord-.305),(0,-cord-.31)][::-1],'lampglass',18); return g
def tube_lamp(l=1.24):
    g=box(l,.14,.05,'mwhite',.006,None,None,(0,0,-.05));
    for y in(-.035,.035): g+=tube([(-l/2+.05,y,-.075),(l/2-.05,y,-.075)],.013,'lampglass',8);
    for x in(-l/2+.03,l/2-.03): g+=box(.04,.12,.045,'mwhite',.004,None,None,(x,0,-.095))
    return g
def valve_wheel(r=.11):
    g=tube([(r*math.cos(a),0,r*math.sin(a)) for a in np.linspace(0,2*np.pi,21)[:-1]],.011,'fabr',7,(1.3,.6,.5),closed=True)
    for i in range(4): a=i*np.pi/2; g+=tube([(0,0,0),(r*math.cos(a),0,r*math.sin(a))],.008,'mrust',6)
    g+=tube([(0,-.03,0),(0,.09,0)],.014,'mrust',8); return g
def flange(r,m='mrust'): return cyl(r*1.55,.022,m,14,.003)
def boiler():
    g=G(); R0=.85; L=2.6
    a=np.linspace(0,2*np.pi,33); b=lathe([(0,0),(R0-.08,0),(R0,.06),(R0,L-.06),(R0-.08,L),(0,L)],'mgrey',28,(.8,.8,.82)).xf(rotx(np.pi/2),(0,L/2,1.12)); g+=b
    for y in(-L/2+.15,0,L/2-.15): g+=tube([((R0+.012)*math.cos(t),y,1.12+(R0+.012)*math.sin(t)) for t in a[:-1]],.022,'mrust',6,closed=True)
    for y in(-.9,.9): g+=box(1.5,.22,.42,'mrust',.01,.4,None,(0,y,0))
    f=lathe([(0,0),(.34,0),(.36,.03),(.36,.05),(.30,.09),(0,.11)],'mrust',22).xf(rotx(np.pi/2),(0,-L/2,.98)); g+=f; g+=tube([(-.20,-L/2-.10,.98),(.20,-L/2-.10,.98)],.014,'msteel',7); g+=box(.10,.05,.62,'mrust',.006,None,None,(-.38,-L/2-.03,.67))
    g+=lathe([(0,0),(.10,0),(.105,.02),(.105,.045),(.09,.05),(0,.05)],'msteel',16).xf(rotx(np.pi/2),(.38,-L/2-.0,1.62)); g+=lathe([(0,0),(.085,0)],'pap',16).xf(rotx(np.pi/2),(.38,-L/2-.052,1.62))
    g+=tube([(0,.6,1.9),(0,.6,2.62)],.11,'mrust',12); g+=tube([(0,-.5,1.95),(0,-.5,2.3),(1.3,-.5,2.3)],.055,'mrust',10,round_=.12); return g
def tv():
    g=box(.62,.42,.48,'wvar',.02,None,None,(0,0,0)); g+=box(.44,.02,.36,'plas',.02,None,(.5,.5,.5),(-.06,-.212,.06)); g+=box(.10,.015,.38,'plas',.006,None,(1.4,1.3,1.1),(.235,-.213,.05))
    for z in(.34,.24): g+=lathe([(.03,0),(.028,.025),(0,.026)],'msteel',12).xf(rotx(np.pi/2),(.235,-.22,z))
    for i in range(7): g+=box(.07,.005,.006,'msteel',.001,None,None,(.235,-.222,.07+i*.014))
    for x in(-.26,.26):
        for y in(-.15,.15): g+=tube([(x*.9,y*.9,0),(x*1.05,y*1.1,-.48)],[.018,.011],'wvar',8)
    g+=tube([(-.05,.08,.48),(-.32,.10,.98)],.003,'msteel',4); g+=tube([(.05,.08,.48),(.30,.10,.95)],.003,'msteel',4); g+=box(.12,.08,.03,'plas',.008,None,None,(0,.08,.48)); return g
def tv_screen():
    n=9; a=np.linspace(-1,1,n); A,D=np.meshgrid(a,a,indexing='ij'); P=np.stack([A*.19-.06,-.228+.016*(A**2+D**2)/2,D*.145+.245],-1); I=[]
    for i in range(n-1):
        for j in range(n-1): q=i*n+j; I+=[[q,q+n,q+n+1],[q,q+n+1,q+1]]
    g=G(); g.add(P,np.tile([0,-1.,0],(n*n,1)),np.stack([(A+1)/2,(D+1)/2],-1),I,'screen'); return g
def reeldeck():
    g=box(.44,.36,.17,'wvar',.01); g+=box(.42,.34,.012,'msteel',.004,None,(.7,.7,.68),(0,0,.17))
    for x in(-.105,.105):
        g+=lathe([(0,.19),(.088,.19),(.09,.192),(.09,.194),(0,.195)],'plas',20,(3,2.6,2.0),True,(x,.05,0)); g+=lathe([(.02,.196),(.06,.196),(.062,.205),(.02,.206)],'wvar',18,(.6,.4,.3),True,(x,.05,0)); g+=cyl(.016,.03,'msteel',10,.003,None,(x,.05,.19))
    for i in range(5): g+=box(.035,.025,.012,'plas',.003,None,(2,1.9,1.6) if i else (4,.6,.4),(-.12+i*.06,-.12,.182))
    return g
def shoe(c=(.35,.22,.16)):
    # slipper
    g=softbox(.095,.255,.022,'leat',.01,8,0,c); n=9; a=np.linspace(0,np.pi,n); ys=np.linspace(-.125,.0,6); P=[]
    for y in ys: k=math.sqrt(max(0.05,1-((y+.02)/-.115)**2)) if y<-.02 else 1; P.append(np.stack([np.cos(a)*.047*k,np.full(n,y),.018+np.sin(a)*(.045+(y+.125)*.12)],-1))
    P=np.array(P); I=[]
    for i in range(5):
        for j in range(n-1): q=i*n+j; I+=[[q,q+1,q+n+1],[q,q+n+1,q+n]]
    q=G(); q.add(P,np.zeros((6*n,3)),P.reshape(-1,3)[:,:2]*1.4,I,'fabw',W(c)*4); g+=smooth_normals(q); return g
def paper(w=.21,h=.297,curl=.01,uv=None,m='pap',c=(1,1,1),seed=0):
    r=np.random.default_rng(seed); n=3; a=np.linspace(-.5,.5,n); A,D=np.meshgrid(a,a,indexing='ij'); z=curl*(np.abs(A*2)**2*r.uniform(-.3,1)+np.abs(D*2)**2*r.uniform(-.3,1)+A*D*r.uniform(-2,2)); z-=z.min(); P=np.stack([A*w,D*h,z+.001],-1); I=[]
    for i in range(n-1):
        for j in range(n-1): q=i*n+j; I+=[[q,q+n,q+n+1],[q,q+n+1,q+1]]
    t=np.stack([A+.5,D+.5],-1) if uv is None else np.stack([uv[0]+(A+.5)*(uv[2]-uv[0]),uv[1]+(D+.5)*(uv[3]-uv[1])],-1); g=G(); g.add(P,np.zeros((n*n,3)),t*(.4 if uv is None else 1),I,m,c); return smooth_normals(g)
def chunk(s=.05,m='wbasec',seed=0):
    r=np.random.default_rng(seed); g=sphere(1,'pap',6,(.86,.83,.75));
    for x in g.b: k=np.round(x['p'],3); x['p']=x['p']*(1+.45*np.sin(k@r.uniform(-4,4,3)+r.random()*6))[:,None]*W([1,r.uniform(.5,1),r.uniform(.25,.6)])*s
    g=smooth_normals(g); return g
def rubble(rad=.5,n=30,seed=0,s=(.012,.07)):
    r=np.random.default_rng(seed); g=G()
    for i in range(n): d=r.random()**.7*rad; a=r.random()*6.28; k=s[0]+(s[1]-s[0])*r.random()**3; g+=chunk(k,seed=r.integers(0,1<<30)).at(d*math.cos(a),d*math.sin(a),k*.2,r.random()*6)
    return g
def shards(rad=.5,n=26,seed=0):
    r=np.random.default_rng(seed); g=G()
    for i in range(n):
        d=r.random()**.7*rad; a=r.random()*6.28; k=r.uniform(.012,.06); p=W([(math.cos(t)*k*r.uniform(.5,1),math.sin(t)*k*r.uniform(.5,1),0) for t in(0,2.1,4.2)]); q=G(); n_=nz(W([r.normal(0,.12),r.normal(0,.12),1])); q.add(p,np.tile(n_,(3,1)),p[:,:2]*2,[[0,1,2]],'shard'); g+=q.at(d*math.cos(a),d*math.sin(a),.004+r.random()*.004,r.random()*6)
    return g
def stairs(w=2.1,n=11,rise=.168,run=.30,m='fconc'):
    """climbs along +y from y=0,z=0"""
    g=G()
    for i in range(n):
        g+=box(w,run+.03,.05,m,.006,.5,None,(0,i*run+run/2-.015,(i+1)*rise-.05)); g+=grid((-w/2,i*run,i*rise),(w,0,0),(0,0,rise-.045),4,1,m,n=(0,-1,0))
    L=n*run; H=n*rise; a=math.atan2(H,L)
    g+=grid((-w/2,.12,-.02),(0,L,H),(w,0,0),6,3,'ceil',n=(0,1,-1.5)) # soffit
    for x in(-w/2,w/2):
        P=W([(x,0,0),(x,L,H),(x,L,H-.26),(x,.30,-.03)]); q=G(); q.add(P,np.tile([np.sign(x),0,0.],(4,1)),P[:,1:]*.3,[[0,1,2],[0,2,3]] if x<0 else [[0,2,1],[0,3,2]],'fconc'); g+=q
        for i in range(n): P=W([(x,i*run,i*rise),(x,i*run,(i+1)*rise-.02),(x,(i+1)*run,(i+1)*rise-.02)]); q=G(); q.add(P,np.tile([np.sign(x),0,0.],(3,1)),P[:,1:]*.3,[[0,1,2]] if x<0 else [[0,2,1]],'fconc'); g+=q
    return g
def railing(L,H,n=11,h=.92):
    g=G();
    for i in range(n+1):
        t=(i+.0)/n; g+=tube([(0,t*L,t*H),(0,t*L,t*H+h)],.009,'mgreen',6)
    for q in(.12,.80): g+=tube([(0,0,q),(0,L,H+q)],.010,'mgreen',6)
    g+=box(.055,math.hypot(L,H)+.05,.04,'wvar',.012,.5).xf(rotx(math.atan2(H,L)),(0,L/2,H/2+h)); return g
def clock():
    g=lathe([(0,0),(.155,0),(.165,.012),(.165,.04),(.15,.048),(.145,.03)],'plas',26,(1.5,1.3,1.1)).xf(rotx(np.pi/2)); g+=grid((-.15,-.030,-.15),(.30,0,0),(0,0,.30),1,1,'clock',uvs=(0,0,1,1),n=(0,-1,0)); return g
def panelbox(w=.7,h=1.0,d=.22):
    g=G(); m='mgrey'
    g+=box(w,.012,h,m,.002,.3,None,(0,d/2,0))
    for x in(-1,1): g+=box(.014,d,h,m,.002,.3,None,(x*w/2,0,0))
    for z in(0,h-.014): g+=box(w,d,.014,m,.002,.3,None,(0,0,z))
    g+=box(w-.08,.02,h-.10,'plas',.003,None,(2.6,2.3,1.9),(0,d/2-.03,.05))
    for r_ in range(3):
        for i in range(4):
            x=-.22+i*.145; z=.68-r_*.20
            if r_<2: g+=cyl(.022,.05,'porc',10,.004).xf(rotx(np.pi/2),(x,d/2-.04,z)); g+=cyl(.017,.02,'mrust',10,.003).xf(rotx(np.pi/2),(x,d/2-.09,z))
            else: g+=box(.06,.05,.10,'plas',.005,None,None,(x,d/2-.06,z-.05)); g+=box(.018,.03,.035,'plas',.004,None,(3,2.8,2.4),(x,d/2-.10,z-.01))
    for i in range(9): x=R(-.28,.28); g+=tube([(x,d/2-.05,.92),(x+R(-.08,.08),d/2-.07,R(.45,.8)),(x+R(-.1,.1),d/2-.05,R(.1,.5))],.004,'plas',5,[(3,.7,.5),(.6,.9,3),(3,2.6,1)][i%3],round_=.12)
    return g
def sofa():
    g=G(); m='leat'
    g+=softbox(1.7,.78,.24,m,.05,12,.004).at(0,0,.18);
    for x in(-.42,.42): g+=softbox(.82,.66,.15,m,.05,10,.006,None,int(x*10)+9,.012).at(x,-.04,.40)
    g+=softbox(1.72,.20,.56,m,.08,12,.006).at(0,.32,.36)
    for x in(-.90,.90): g+=softbox(.17,.80,.50,m,.07,10,.004).at(x,0,.14)
    for x in(-.8,.8):
        for y in(-.3,.3): g+=cyl(.03,.16,'wvar',8,.004,None,(x,y,0))
    return g
def safe():
    g=box(.55,.50,.80,'mgreen',.012,None,(.75,.8,.75)); g+=box(.47,.03,.70,'mgreen',.01,None,(.75,.8,.75),(0,-.262,.05)); g+=valve_wheel(.07).at(.02,-.32,.42); g+=cyl(.03,.03,'msteel',14,.004).xf(rotx(np.pi/2),(-.12,-.275,.50))
    for z in(.14,.62): g+=tube([(-.25,-.27,z),(-.25,-.27,z+.07)],.014,'msteel',7)
    return g
def blackboard(w=1.5,h=1.0,uv=(0,0,1,1),m='poster'):
    g=box(w+.06,.025,h+.06,'wvar',.005,None,None,(0,.013,-.03)); g+=grid((-w/2,-.001,0),(w,0,0),(0,0,h),1,1,m,uvs=uv,n=(0,-1,0)); return g
def wardrobe(c=(1,1,1),m='wcab',doors=True):
    w,d,h=1.05,.62,2.08; g=G()
    for x in(-1,1): g+=box(.024,d,h-.08,m,.003,.4,c,(x*(w/2-.012),0,.08))
    g+=box(w+.05,d+.03,.03,m,.006,.4,c,(0,0,h-.03)); g+=box(w,d,.024,m,.003,.4,c,(0,0,.08)); g+=box(w,.012,h-.10,m,.002,.4,(.7,.7,.7),(0,d/2-.008,.08))
    for x in(-1,1):
        for y in(-1,1): g+=box(.05,.05,.08,m,.003,None,c,(x*(w/2-.04),y*(d/2-.05),0))
    g+=box(w-.05,d-.06,.018,m,.002,None,(.6,.6,.6),(0,.01,h-.32)); g+=tube([(-w/2+.02,0,h-.40),(w/2-.02,0,h-.40)],.013,'msteel',7)
    if doors:
        g+=wardrobe_door(c,m).at(-w/2+.004,-d/2-.012,.11); g+=wardrobe_door(c,m,True).at(w/2-.004,-d/2-.012,.11)
    return g
def wardrobe_door(c=(1,1,1),m='wcab',flip=False,open_=False):
    """hinge x=0; leaf to +x (or -x when flip); slats at eye height"""
    w,h=.518,1.93; g=G(); s=-1 if flip else 1; t=.022
    for x in(.035,w-.035): g+=box(.07,t,h,m,.003,.4,c,(s*x,0,0))
    for z,hh in((0,.10),(.95,.09),(h-.10,.10)): g+=box(w-.14,t,hh,m,.003,.4,c,(s*w/2,0,z))
    g+=box(w-.13,.010,.86,m,.002,.4,c,(s*w/2,0,.095)); 
    for z in (np.arange(1.05,h-.11,.060) if open_ else np.arange(1.05,h-.11,.052)): g+=box(w-.13,.006 if open_ else .008,.036 if open_ else .040,m,0,None,c,skip='x+x-').xf(rotx(1.02 if open_ else .62),(s*w/2,0,z))
    g+=tube([(s*(w-.035),-.012,.93),(s*(w-.035),-.045,.94),(s*(w-.035),-.045,1.04),(s*(w-.035),-.012,1.05)],.006,'msteel',6,(.8,.7,.5),round_=.015); return g
def coatstand_hook(): return G()
def crate(s=.45): 
    g=G()
    for z in(0,.15,.30):
        for y in(-1,1): g+=box(s,.014,.11,'fplank',.003,None,(.9,.9,.9),(0,y*s*.36,z))
        for x in(-1,1): g+=box(.014,s*.7,.11,'fplank',.003,None,(.9,.9,.9),(x*s*.49,0,z))
    g+=box(s,s*.7,.012,'fplank',.002,None,(.8,.8,.8)); return g
def serving_counter(l=3.6):
    g=box(l,.65,.05,'wvar',.008,.4,None,(0,0,.98)); g+=box(l-.04,.05,.98,'dwoodb',.004,.4,None,(0,-.27,0)); 
    for x in np.linspace(-l/2+.03,l/2-.03,5): g+=box(.05,.55,.98,'dwoodb',.004,.4,None,(x,0,0))
    g+=box(l-.08,.55,.022,'dwoodb',.003,.4,None,(0,.02,.55)); return g
