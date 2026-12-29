import sys; sys.path.insert(0,'/home/claude/th/world')
from pack import *
import pickle,cv2,math
from props import TILE
OUT='/home/claude/th/game/public/data/'; os.makedirs(OUT,exist_ok=True); W0='/home/claude/th/world/out/'
Z=pickle.load(open(W0+'geo.pkl','rb')); R,FL,L,O,ARCH,PROP,PG,PB,SOL=[Z[k] for k in('R','FL','L','O','ARCH','PROP','PG','PB','SOL')]
E=np.load(W0+'v_E.npy'); BE=np.load(W0+'b_E.npy'); k=0; tot=0
MW=np.array([.62,.76,1.])/np.mean([.62,.76,1.])
packs={f:Pack() for f in range(3)}; [p.meta.update(rooms={}) for p in packs.values()]
LG=[(np.array([l['x'],l['y'],FL[l['f']]['z']+l['bz']]),l['g'],l['f']) for l in L]
HC=[]
for h in Z['HIDE']:
    c,s_=math.cos(-h['rz']),math.sin(-h['rz']); HC.append((h['r'],h['x'],h['y'],c,s_,FL[h['f']]['z'],h['kind']))
def hidecut(r,p,I):
    keep=np.ones(len(I),bool)
    for (rr,hx,hy,c,s_,z0,kd) in HC:
        if rr!=r: continue
        u=c*(p[:,0]-hx)-s_*(p[:,1]-hy); v=s_*(p[:,0]-hx)+c*(p[:,1]-hy); z=p[:,2]-z0
        m=(np.abs(u)<.535)&(v>-.40)&(v<-.297)&(z>.10)&(z<2.045) if kd=='wardrobe' else (np.abs(u)<.2065)&(v>-.32)&(v<-.2385)&(z>.104)&(z<1.842)
        keep&=~m[I].all(1)
    return I[keep]
for r in R:
    f=R[r]['f']; P=packs[f]; ms=[]; allp=[]
    for m,d in ARCH[r].items():
        n=f'{r}.a.{m}'; P.add(n+'.p',y3(d['p']).astype(np.float32)); P.add(n+'.n',oct8(y3(d['n']))); P.add(n+'.t',d['t'].astype(np.float32)); P.add(n+'.l',d['l'].astype(np.float32)); P.add(n+'.i',d['i'].astype(np.uint16)); ms.append([m,'a']); allp.append(d['p'])
    for m in sorted(PROP[r]):
        d=PROP[r][m]; e=E[k:k+len(d['p'])]; k+=len(d['p']); p=d['p']; lo=p.min(0); hi=p.max(0); sz=np.maximum(hi-lo,1e-4); q=np.round((p-lo)/sz*65535).astype(np.uint16); t=d['t']; tl=np.floor(t.min(0)); ts=max(1.,float((t-tl).max())); 
        e7=np.concatenate([(e[:,:3]@np.array([1,1,1])/3)[:,None],e[:,3:9]],1)
        if m=='lampglass':
            c=p; D=np.stack([np.linalg.norm(p-a,axis=1)+(0 if ff==f else 99) for a,_,ff in LG],1); g=np.array([g for _,g,_ in LG])[D.argmin(1)]; e7[:]=0; e7[np.arange(len(p)),1+g]=4.
        # weld identical vertices to save space
        a=np.concatenate([q.astype(np.int64),np.round(d['n']*60).astype(np.int64),np.round((t-tl)/ts*65535).astype(np.int64),np.round(d['c']*255).astype(np.int64)],1); _,fi,inv=np.unique(a,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); cnt=np.bincount(inv); em=np.stack([np.bincount(inv,e7[:,c])/cnt for c in range(7)],1); o=np.argsort(fi); rk=np.empty_like(o); rk[o]=np.arange(len(o)); fi=fi[o]; em=em[o]; I0=np.asarray(d['i']).reshape(-1,3); I1=hidecut(r,p,I0) if m in('wcab','msteel','mgreen','plas','pap') else I0; cut_=len(I0)-len(I1); I=rk[inv[I1]]
        if cut_: print('cut',r,m,cut_)
        us=np.unique(I); rm_=np.full(len(fi),-1); rm_[us]=np.arange(len(us)); fi=fi[us]; em=em[us]; I=rm_[I]
        n=f'{r}.p.{m}'; q=q[fi]; P.add(n+'.p',np.column_stack([q[:,0],q[:,2],65535-q[:,1]]).astype(np.uint16)); P.meta.setdefault('q',{})[n]=[*y3(np.array([lo[0],hi[1],lo[2]])).round(5).tolist(),*np.array([sz[0],sz[2],sz[1]]).round(6).tolist(),*tl.tolist(),ts]
        P.add(n+'.n',oct8(y3(d['n'][fi]))); P.add(n+'.t',np.round((t[fi]-tl)/ts*65535).astype(np.uint16)); P.add(n+'.c',np.clip(np.round(d['c'][fi]*85),0,255).astype(np.uint8)); P.add(n+'.e',enc(np.concatenate([em,np.zeros((len(em),1))],1))); P.add(n+'.i',I.reshape(-1).astype(np.uint16 if len(fi)<65536 else np.uint32)); ms.append([m,'p']); allp.append(p); tot+=len(fi)
    A=np.concatenate(allp); P.meta['rooms'][r]=dict(m=ms,lo=y3(np.array([A[:,0].min(),A[:,1].max(),A[:,2].min()])).round(3).tolist(),hi=y3(np.array([A[:,0].max(),A[:,1].min(),A[:,2].max()])).round(3).tolist())
print('prop verts',tot,k,len(E))
for f in range(3): packs[f].save(OUT+f'w{f}.bin')
# lightmaps -> 3 webp per floor
for f in range(3):
    a=np.load(W0+f'lm{f}.npy').astype(np.float32); q=np.cbrt(np.clip(a,0,4)/4)
    for j in range(3): q[...,j*3:j*3+3]=cv2.bilateralFilter(q[...,j*3:j*3+3].copy(),7,.035,1.8)
    q=q+(np.random.default_rng(1).random(q.shape)-.5)/255*.9
    for j,n in enumerate('mab'): im=(np.clip(q[...,j*3:j*3+3],0,1)*255+.5).astype(np.uint8)[::-1,:,::-1]; cv2.imwrite(OUT+f'lm{f}{n}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,93])
# collision: signed distance fields per level, 10 cm cells
C=Pack(); CS=.1; T=.24
def ras(shape,x0,y0,cx,cy,hx,hy,rot,m,pad=0):
    r=math.hypot(hx,hy)+pad+.1; i0,i1=max(0,int((cx-r-x0)/CS)),min(shape[1],int((cx+r-x0)/CS)+2); j0,j1=max(0,int((cy-r-y0)/CS)),min(shape[0],int((cy+r-y0)/CS)+2)
    if i1<=i0 or j1<=j0: return
    X,Y=np.meshgrid(x0+(np.arange(i0,i1)+.5)*CS-cx,y0+(np.arange(j0,j1)+.5)*CS-cy); c,s=math.cos(-rot),math.sin(-rot); u=c*X-s*Y; v=s*X+c*Y; m[j0:j1,i0:i1]|=(np.abs(u)<=hx+pad)&(np.abs(v)<=hy+pad)
for f in range(3):
    x0,y0,x1,y1=(-.5,-.5,46.5,20.5) if f else (-.5,-.5,65,22.5); H,W=int(round((y1-y0)/CS)),int(round((x1-x0)/CS)); wall=np.ones((H,W),bool); rid=np.full((H,W),255,np.uint8)
    names=[r for r in R if R[r]['f']==f]; X,Y=np.meshgrid(x0+(np.arange(W)+.5)*CS,y0+(np.arange(H)+.5)*CS)
    for i,r in enumerate(names): a,b,c,d=R[r]['r']; m=(X>a+T/2)&(X<c-T/2)&(Y>b+T/2)&(Y<d-T/2); wall[m]=False; rid[(X>a)&(X<c)&(Y>b)&(Y<d)]=i
    for o in O:
        if o['f']!=f or o['kind']=='win' or o['z0']>.05: continue
        w=o['w']/2-.03; m=(np.abs(X-o['u'])<w)&(np.abs(Y-o['c'])<T/2+.03) if o['ax']=='y' else (np.abs(Y-o['u'])<w)&(np.abs(X-o['c'])<T/2+.03); wall[m]=False
    if f==1: wall[(np.abs(X-17)<.92)&(Y<.13)]=True
    if f==0: wall[(X>64.6)]=True
    sol=wall.copy(); low=wall.copy()
    for s in SOL[f]:
        cx,cy,hx,hy,rot,z0,z1,tag=s
        if z1<.30 or z0>1.5: continue
        ras(sol.shape,x0,y0,cx,cy,hx,hy,rot,sol)
        if z1>.55 and tag not in('bed',): ras(sol.shape,x0,y0,cx,cy,hx,hy,rot,low)
    sdf=lambda m: np.clip((cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5))*CS*50+100,0,255).round().astype(np.uint8)
    C.add(f's{f}',sdf(sol)); C.add(f'w{f}',np.packbits(wall).astype(np.uint8)); C.add(f'r{f}',rid); C.meta[f'g{f}']=dict(x0=x0,y0=y0,w=W,h=H,cs=CS,rooms=names); print('col',f,H,W,round(float((~sol).mean()),3))
# probes
C.add('pb',y3(np.array([p[2:5] for p in PB])).astype(np.float32)); b=BE.reshape(len(PB),6,9); C.add('pe',np.clip(np.round(np.cbrt(np.clip(b,0,4)/4)*65535),0,65535).astype(np.uint16).reshape(-1,9)); C.add('pf',np.array([list(R).index(p[1]) for p in PB],np.uint8))
def cl(o): return {k:(v if not isinstance(v,(np.floating,np.integer)) else float(v)) for k,v in o.items()}
C.meta.update(R={r:dict(f=q['f'],r=q['r'],h=q['h'],fl=q['floor'],w=q['wall']) for r,q in R.items()},RL=list(R),FL=FL,O=[cl(o) for o in O],L=[cl(l) for l in L],SPOT=Z['SPOT'],HIDE=Z['HIDE'],INST=Z['INST'],TILE=TILE,MOON=[.46,-.55,.70])
C.save(OUT+'col.bin')
