import sys; sys.path.insert(0,'/home/claude/th/tex')
import numpy as np, json, io
from kit import noise,ss,drips,cracks
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.ndimage as nd
AT=json.load(open('/home/claude/th/tex/out/atlas.json')); src='/home/claude/th/game/public/data/atlas.webp'; import os,shutil
if not os.path.exists('/home/claude/th/tex/out/atlas_orig.webp'): shutil.copy(src,'/home/claude/th/tex/out/atlas_orig.webp')
A=Image.open('/home/claude/th/tex/out/atlas_orig.webp').convert('RGB'); u0,v0,u1,v1,_=AT['p_quiet']; W=2048; x0,x1=round(u0*W),round(u1*W); y0,y1=round((1-v1)*W),round((1-v0)*W); cell=A.crop((x0,y0,x1,y1)); w,h=cell.size; print(w,h)
S=3; bg=np.asarray(cell.resize((w*S,h*S),Image.LANCZOS)).astype(np.float32)/255
f=Image.open('/tmp/p_n0.png').convert('RGB'); m2=Image.open('/tmp/p_n2.png').convert('RGB'); m=m2.convert('L'); m3=Image.open('/tmp/p_n3.png').convert('RGB'); sk0=Image.fromarray(((np.abs(np.asarray(m2).astype(int)-np.asarray(m3).astype(int)).max(-1)<14)&(np.asarray(m3).max(-1)>60)).astype(np.uint8)*255)
# place: 840x1200 -> poster, slightly larger
sc=w*S/840*.945; tw,th=int(840*sc),int(1200*sc); f=f.resize((tw,th),Image.LANCZOS); m=m.resize((tw,th),Image.LANCZOS); m2=m2.resize((tw,th),Image.LANCZOS); ox=int((w*S-tw)/2+.012*w*S); oy=int(.028*h*S)
L=np.zeros((h*S,w*S),np.float32); M=np.zeros_like(L)
def paste(dst,im): 
    a=np.asarray(im).astype(np.float32)/255; a=a if a.ndim==2 else a@np.array([.3,.59,.11],np.float32); yy=slice(max(0,oy),min(h*S,oy+th)); xx=slice(max(0,ox),min(w*S,ox+tw)); dst[yy,xx]=a[yy.start-oy:yy.stop-oy,xx.start-ox:xx.stop-ox]
paste(L,f); paste(M,m); R2=np.zeros_like(L); G2=np.zeros_like(L); B2=np.zeros_like(L); SK=np.zeros_like(L); paste(SK,sk0.resize((tw,th),Image.LANCZOS)); q=m2.split(); paste(R2,q[0]); paste(G2,q[1]); paste(B2,q[2]); mk=nd.binary_fill_holes(nd.binary_closing(M>.20,iterations=5)); lb,n=nd.label(mk); mk=lb==1+np.argmax(nd.sum(mk,lb,range(1,n+1))); fr=int(.052*w*S); mk[:,:fr]=0; mk[:,-fr:]=0; print('mask',mk.mean())
g=nd.gaussian_filter(L,2.2)
sm=lambda x,k: nd.gaussian_filter(x,k); lum=sm(M,1.5); rb=sm(R2-B2,1.5); rg=sm(R2-G2,1.5)
skin=SK>.5; hair=(lum>.12)&(lum<.60)&(np.abs(rb)<.06)&~skin; md=lambda x,k: nd.median_filter(x.astype(np.uint8),k)>0; skin=md(skin&mk,13); hair=md(hair&mk,5)&~skin; cloth=mk&~skin&~hair
mk_s=np.clip(nd.gaussian_filter(nd.binary_dilation(mk,iterations=4).astype(np.float32),1.4)*2-.5,0,1)[...,None]
cream=np.array([.905,.835,.665]); mid=np.array([.70,.44,.33]); dk=np.array([.115,.055,.050]); step=lambda a,b,x: np.clip((x-a)/(b-a),0,1)[...,None]
def tone(g,L):
    o=np.broadcast_to(np.array(L[0][1]),g.shape+(3,)).copy()
    for t,c in L[1:]: k=step(t-.012,t+.012,g); o=o*(1-k)+np.array(c)*k
    return o
c1=tone(g,[(0,dk),(.13,(.50,.40,.30)),(.26,(.78,.66,.49)),(.40,cream)]); c2=tone(g,[(0,dk),(.15,(.48,.17,.13)),(.30,(.76,.41,.29)),(.50,(.94,.78,.60))]); c3=tone(g,[(0,dk),(.24,(.34,.24,.19)),(.42,(.60,.50,.39))])
sf=lambda m: np.clip(nd.gaussian_filter(m.astype(np.float32),1.3)*2-.5,0,1)[...,None]
fig=c1; k=sf(skin); fig=fig*(1-k)+c2*k; k=sf(hair); fig=fig*(1-k)+c3*k
bd_=lambda m,r: nd.binary_dilation(m,iterations=r)&~nd.binary_erosion(m,iterations=1); ln=bd_(skin,3)|bd_(mk,4)|(bd_(hair,1)); ln=np.clip(nd.gaussian_filter(ln.astype(np.float32),1.1)*1.3,0,1)[...,None]; fig=fig*(1-ln)+dk*ln; dg=nd.gaussian_filter(L,2.)-nd.gaussian_filter(L,9); l2=step(.045,.06,-dg)*.85; fig=fig*(1-l2)+dk*l2
pap=bg/np.maximum(nd.gaussian_filter(bg,(60,60,0)),1e-3); out=bg*(1-mk_s)+np.clip(fig*np.clip(pap,.6,1.4)**.8,0,1)*mk_s
im=Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
# bottom band and words
H=h*S; Wd=w*S; bd=int(H*.795); band=np.asarray(im).astype(np.float32); band[bd:]=(bg*255)[bd:]; im=Image.fromarray(band.astype(np.uint8)); d=ImageDraw.Draw(im); F='/home/claude/th/fonts/' if os.path.isdir('/home/claude/th/fonts') else None
def font(n,s,wg=None):
    for p in [x for x in __import__('glob').glob('/home/claude/th/**/'+n+'*.ttf',recursive=True)]:
        ft=ImageFont.truetype(p,s)
        if wg:
            try: ft.set_variation_by_axes([wg])
            except Exception: pass
        return ft
def mid_(t,y,ft,c): b=d.textbbox((0,0),t,font=ft); d.text(((Wd-(b[2]-b[0]))/2-b[0],y-b[1]),t,font=ft,fill=c)
C=(232,214,172); mid_('НЕ ШУМИ!',int(H*.818),font('Oswald',int(H*.128),700),C)
mg=int(.052*Wd); d.line([(mg,bd),(Wd-mg,bd)],fill=C,width=5)
# frame again (it was under the figure)
fr=int(.0465*Wd); d.rectangle([fr,int(.034*H),Wd-fr,H-int(.034*H)],outline=C,width=7)
# somebody scratched the eyes out
rng=np.random.default_rng(5); s=Image.new('L',im.size,0); sd=ImageDraw.Draw(s)
for ex,ey in ((.437,.330),(.566,.330)):
    for i in range(46):
        a=rng.normal(.25,.55) if i%3 else rng.uniform(0,3.14); r=Wd*(.022+.050*rng.random()); cx=Wd*(ex+rng.normal(0,.012)); cy=H*(ey+rng.normal(0,.006)); dx,dy=np.cos(a)*r,np.sin(a)*r; p=[(cx-dx,cy-dy),(cx+dx*.1,cy+dy*.1+rng.normal(0,4)),(cx+dx,cy+dy)]; sd.line(p,fill=int(150+105*rng.random()),width=int(rng.integers(2,5)))
s=np.asarray(s.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32)[...,None]/255; a=np.asarray(im).astype(np.float32); sc_=np.array([205,192,165],np.float32); a=a*(1-s*.92)+sc_*s*.92
# wear: flakes of paint and stains, taken from the plain sheet
r2=np.random.default_rng(9); n=nd.gaussian_filter(r2.normal(0,1,(h,w)),4); n/=n.std(); n=np.asarray(Image.fromarray(n.astype(np.float32)).resize((Wd,H),Image.BICUBIC)); fl=np.clip((n-2.05)*7,0,1)[...,None]; from_=0; a*=np.clip(1-.16*np.clip(nd.gaussian_filter(r2.normal(0,1,(h//4,w//4)),6)[...,None].repeat(4*S,0).repeat(4*S,1)[:H,:Wd]*9,0,1),0,1) if False else 1
o=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((w,h),Image.LANCZOS); exec(open('/home/claude/th/tex/atlas.py').read().split('def ctext')[0].split('A=Image.new')[1].split(chr(10),1)[1],globals()); o=worn(o,41,.45); A.paste(o,(x0,y0)); A.save(src,'WEBP',quality=88,method=6); o.resize((w*2,h*2),Image.LANCZOS).save('/tmp/poster.jpg',quality=90); print(os.path.getsize(src))
