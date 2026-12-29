import sys; sys.path.insert(0,'/home/claude/th/nanny'); sys.path.insert(0,'/home/claude/th/tex')
from rigkit import *
from kit import noise,ss
import cv2
A='armslegs/@-'
def shape():
    H=Human(); H.add('macrodetails/caucasian-female-old',1.); H.add('macrodetails/universal-female-old-minmuscle-minweight',1.); H.add('macrodetails/height/female-old-minmuscle-minweight-maxheight',.72)
    H.lr(A+'lowerarm-scale-vert-incr',.9); H.lr(A+'upperarm-scale-vert-incr',.55); H.lr(A+'hand-fingers-length-incr',1.0); H.lr(A+'hand-fingers-diameter-decr',.75); H.lr(A+'hand-scale-incr',.35); H.lr(A+'lowerarm-fat-decr',.8); H.lr(A+'upperarm-fat-decr',.8); H.add('neck/neck-scale-vert-incr',.75); H.add('neck/neck-scale-horiz-decr',.55); H.add('neck/neck-scale-depth-decr',.3)
    # skull-like face
    H.add('head/head-fat-decr',.9); H.add('head/head-scale-vert-incr',.45); H.add('head/head-age-incr',.8); H.lr('cheek/@-cheek-volume-decr',1.); H.lr('cheek/@-cheek-inner-decr',.7); H.lr('cheek/@-cheek-bones-incr',.55); H.lr('eyes/@-eye-push1-in',.55); H.lr('eyes/@-eye-bag-incr',.5); H.lr('eyes/@-eye-scale-incr',.35); H.add('forehead/forehead-temple-decr',.8); H.add('nose/nose-scale-horiz-decr',.35); H.add('nose/nose-point-down',.4); H.add('nose/nose-hump-incr',.35); H.add('mouth/mouth-scale-horiz-incr',.55); H.add('mouth/mouth-upperlip-volume-decr',.7); H.add('mouth/mouth-lowerlip-volume-decr',.7); H.add('mouth/mouth-angles-down',.45); H.add('chin/chin-width-decr',.35); H.add('chin/chin-jaw-drop-incr',.25)
    H.add('asym/asym-mouth-1-l',.35); H.add('asym/asym-eye-3-r',.4); H.add('asym/asym-jaw-2-l',.35); H.add('asym/asym-brown-1-l',.4)
    H.lr('ears/@-ear-scale-incr',.55); H.lr('ears/@-ear-wing-incr',.7)
    return H
EX='expression/units/caucasian/'
def morphs(H,B):
    """name -> vertex delta (metres, z-up)"""
    out={}
    d=lambda L: bl(sum(H.delta(EX+n)*w for n,w in L))-0
    out['blink']=d([('eye-left-closure',1.),('eye-right-closure',1.)])
    out['wide']=d([('eye-left-opened-up',1.25),('eye-right-opened-up',1.25),('eyebrows-left-up',.6),('eyebrows-right-up',.6),('eyebrows-left-inner-up',.5),('eyebrows-right-inner-up',.5)])
    out['grin']=d([('mouth-retraction',.9),('mouth-corner-puller',1.),('mouth-part-later',.5)])
    # scream: jaw swing + drop, mouth corners pulled in
    M=np.zeros((len(B.names),3,4)); M[:,:3,:3]=np.eye(3); j=B.names.index('jaw'); hd=B.names.index('head'); p=B.head['jaw']; Rj=axang([1,0,0],math.radians(37)); M[j,:3,:3]=Rj; M[j,:,3]=p-Rj@p+np.array([0,.006,-.034])
    I,WW=neighbours(H,H.nbody); jw=B.W[:H.nbody,j].copy(); lip=set(); lips=[bn for bn in WD if bn.startswith('oris')]
    lv=np.zeros(H.nbody,bool); [lv.__setitem__([i for i,w in WD[bn] if w>.35 and i<H.nbody],True) for bn in lips]
    ref=jw.copy()
    for _ in range(26): jw=np.where(lv,ref,(jw[I]*WW).sum(1)*.7+jw*.3)
    W2=B.W.copy(); tot=B.W[:H.nbody,j]+B.W[:H.nbody,hd]; W2[:H.nbody,j]=np.minimum(jw,1)*np.where(tot>0,1,0)*tot.clip(0,1); W2[:H.nbody,hd]=tot-W2[:H.nbody,j]
    V=B.skin(M,None,W2); dv=V-B.V; dv=dv+d([('eyebrows-left-inner-up',.8),('eyebrows-right-inner-up',.8),('nose-left-elevation',.5),('nose-right-elevation',.5)])
    out['scream']=dv; return out
if __name__=='__main__':
    H=shape(); B=Body(H); V=B.V; mo=morphs(H,B); n=H.nbody; print('height',V[:n,2].max()-V[:n,2].min(),'hand low',V[H.gv['joint-l-finger-3-4']].mean(0))
    import bpy,mathutils
    bpy.ops.wm.read_factory_settings(use_empty=True)
    exec(open('/home/claude/th/nanny/bkit.py').read())
    skin=imgmat('skin','/home/claude/th/nanny/skin_c.webp' if os.path.exists('/home/claude/th/nanny/skin_c.webp') else '/home/claude/th/dl/skinmaker/static/compositor/old_lightskinned_female_diffuse.png',.5,sss=.15)
    body=[x for x,g in zip(H.f,H.fg) if g=='body']; views=[]
    eye=H.proxy(MH+'eyes/high-poly/high-poly.mhclo'); te=H.proxy(AS+'teeth/teeth_shape03/teeth_shape03.mhclo'); tc=te['v'].mean(0); te['v']=(te['v']-tc)*[.80,1.,.86]+tc+[0,.0,-.03]; to=H.proxy(AS+'tongue/tongue01/tongue01.mhclo')
    hz=V[:n,2].max(); W3=lambda pr,D: (D[pr['bind'][0]]*pr['bind'][1][:,:,None]).sum(1)
    me=imgmat('eye',TX+'eyes/materials/ice_eye.png',.15); mt=imgmat('teeth',TX+'teeth/materials/teeth.png',.35); mtg=imgmat('tongue',TX+'tongue/tongue01/tongue01_diffuse.png',.4)
    objs=[]
    for k,mix in enumerate([{},{'blink':1.},{'scream':1.,'wide':1.}]):
        D=sum(mo[a]*b for a,b in mix.items()) if mix else np.zeros_like(V); Vm=V+D; s=np.array([k*.5,0,0])
        for nme,pr,m in(('b',None,skin),('e',eye,me),('t',te,mt),('g',to,mtg)):
            if pr is None: o=mesh(nme+str(k),Vm[:n]+s,body,H.vt,m); sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1
            else: o=mesh(nme+str(k),bl(pr['v'])+W3(pr,D)+s,pr['f'],pr['vt'],m)
    cam_light(560); S=bpy.context.scene; S.render.resolution_x=1100; S.render.resolution_y=560
    look(lo,(.9,-1.2,hz+.35),(.5,0,hz-.15)); l.energy=34; l.size=.25; look(co,(.5,-2.2,hz-.16),(.5,0,hz-.17)); cam.lens=62
    render('/tmp/n3.png',20)
