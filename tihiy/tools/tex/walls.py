import sys; sys.path.insert(0,'/home/claude/th/tex')
from kit import *
W=H=2048; MX,MY=4.0,3.3      # metres covered
def z(row): return MY*(1-row/H)
Z=np.repeat((MY*(1-(np.arange(H)+.5)/H)).astype(np.float32)[:,None],W,1)
def layer(n,mpt,sx=0,sy=0,rgh=None):
    rx,ry=MX/mpt,MY/mpt; rx=max(1,round(rx)); 
    c=rep(shift(load(n),sx,sy),rx,ry,W,H); nn=load(n,'n'); nn=dec(rep(shift(nn,sx,sy),rx,ry,W,H)); r=load(n,'r',g=True); r=np.full((H,W),.7,np.float32) if r is None else rep(shift(r,sx,sy),rx,ry,W,H)
    return c,nn,r
def wall(name,lo,hi,stripe,seed,h=1.56,peel=.5,mold=.35,brick=.25,lowgloss=.38,dirt=.8):
    n1=noise(W,H,3,6,seed); n2=noise(W,H,7,5,seed+1); n3=noise(W,H,24,4,seed+2); fine=noise(W,H,120,3,seed+3)
    # --- upper whitewash
    a=layer('worn_plaster_wall',2.0,.13*seed,.2); b=layer('white_rough_plaster',1.33,.4,.1*seed); c=layer('worn_mossy_plasterwall',2.0,.3,.07*seed)
    ca=recolor(a[0],hi,.35,.9); cb=recolor(b[0],np.array(hi)*1.03,.1); cc=recolor(c[0],np.array(hi)*.82,.45,.8)
    m1=ss(.35,.7,n1); up=mix(ca,cb,m1); un=ncomb(mix(a[1],b[1],m1),b[1],.3); ur=mix(a[2],b[2],m1)*.25+.7
    mm=ss(.62,.95,n2*.6+n1*.4)*ss(2.0,3.2,Z)*mold*1.6; up=mix(up,cc,np.clip(mm,0,1)); un=un/np.linalg.norm(un,axis=-1,keepdims=True)
    # --- lower oil paint
    d=layer('painted_concrete',2.0,.21*seed,.35); e=layer('PaintedPlaster011',2.0,.5,.15*seed)
    cd=recolor(d[0],lo,.0,.75); worn=ss(.35,.62,lum(d[0])); cd=mix(cd,np.array(hi,np.float32)*.78*np.ones_like(cd),worn*.55)
    ce=recolor(e[0],np.array(lo)*.96,.0,.55); m2=ss(.3,.62,n2); low=mix(cd,ce,m2); ln=mix(d[1],e[1],m2); lr=np.clip(lowgloss+worn*.35*(1-m2)+(n3-.5)*.18,.18,.95)
    # --- boundary with brushed stripe
    edge=h+(noise(W,H,60,3,seed+9)[0:1,:]-.5)*.006
    isl=ss(edge+.002,edge-.002,Z)                       # 1 = lower paint
    st=np.exp(-((Z-(edge+.012))/.011)**4)*(fine*.5+.6).clip(0,1)
    col=mix(up,low,isl); nor=mix(un,ln,isl); rgh=mix(ur,lr,isl); hgt=isl*.35
    col=mix(col,np.array(stripe,np.float32)*np.ones_like(col)*(.8+.3*n3[...,None]),np.clip(st,0,1)); rgh=mix(rgh,np.full_like(rgh,.45),np.clip(st,0,1))
    # --- peeling: paint skin broken, plaster below, brick at the deepest spots
    p=layer('rough_plaster_broken',2.0,.3,.1*seed); q=layer('damaged_plaster',2.0,.1*seed,.6)
    pc=recolor(p[0],(.52,.48,.42),.45); pn=p[1]; pr=p[2]*.3+.68
    f=n1*.42+n2*.36+n3*.16+fine*.06; bias=.10*np.exp(-Z/.35)+.05*np.exp(-((Z-h)/.12)**2)+.07*ss(2.6,3.3,Z)
    t=.80-peel*.22; pm=ss(t,t+.012,f+bias); rim=ss(t-.035,t,f+bias)*(1-pm)
    bm=ss(t+.10,t+.125,f+bias)*(brick>0)
    col=mix(col,np.minimum(col*1.12+.02,1),rim*.7)      # curled lighter paint lip
    col=mix(col,pc,pm); rgh=mix(rgh,pr,pm); nor=mix(nor,pn,pm); hgt=hgt+(1-pm)*1.0+rim*.8
    if brick>0: col=mix(col,recolor(q[0],(.42,.30,.24),.65),bm); nor=mix(nor,q[1],bm); rgh=mix(rgh,q[2]*.3+.68,bm); hgt=hgt-bm*1.2
    # hairline cracks
    ck=cv2.GaussianBlur(cracks(W,H,seed,5),(0,0),.7)*ss(.15,.6,n3); col=col*(1-.5*ck[...,None]); hgt=hgt-ck*.9
    # --- grime
    dr=drips(W,H,seed,46,0,.75,(5,34)); col=mix(col,col*np.array([.55,.46,.33],np.float32),np.clip(dr*dirt,0,1)*.75)
    bot=np.exp(-Z/.22)*(.55+.6*n2)+np.exp(-Z/.7)*.25*n1; col=mix(col,col*np.array([.33,.29,.24],np.float32),np.clip(bot*dirt,0,.92)); rgh=np.clip(rgh+bot*.35,0,1)
    top=np.exp(-(MY-Z)/.25)*n2*.6; col=mix(col,col*np.array([.45,.42,.36],np.float32),np.clip(top*dirt,0,.8))
    sc=noise(W,H,18,4,seed+20,.6)*np.exp(-((Z-.95)/.35)**2); col=mix(col,col*.72,ss(.55,.9,sc)*.6)
    col=col*(.88+.2*n1[...,None])
    nor=ncomb(nor/np.linalg.norm(nor,axis=-1,keepdims=True),h2n(cv2.GaussianBlur(hgt,(0,0),1.0),2.2)*np.array([1,1,0],np.float32),1.0)
    ao=1-.45*cv2.GaussianBlur(np.maximum(0,cv2.GaussianBlur(hgt,(0,0),9)-hgt),(0,0),1.5).clip(0,1)
    save(name,np.clip(col,0,1),nor,rgh,0,ao); return col
if __name__=='__main__':
    a=wall('wcor1',(.235,.335,.285),(.70,.67,.585),(.10,.16,.13),1,peel=.55)
    b=wall('wcor2',(.235,.345,.40),(.72,.70,.63),(.11,.17,.22),2,peel=.62)
    c=wall('wroom',(.45,.38,.255),(.70,.68,.61),(.24,.16,.10),3,h=1.45,peel=.7)
    cv2.imwrite('/tmp/walls.jpg',(np.clip(np.hstack([cv2.resize(x,(900,742),interpolation=cv2.INTER_AREA) for x in(a,b)]),0,1)*255)[:,:,::-1].astype(np.uint8),[1,90])
    cv2.imwrite('/tmp/walls2.jpg',(np.clip(np.hstack([cv2.resize(c,(900,742),interpolation=cv2.INTER_AREA),a[900:1642,500:1400]]),0,1)*255)[:,:,::-1].astype(np.uint8),[1,90])
