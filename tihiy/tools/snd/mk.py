import sys,os,subprocess,numpy as np,json,re,glob
sys.path.insert(0,'/home/claude/th/tts'); sys.path.insert(0,'/home/claude/th/world')
from concurrent.futures import ThreadPoolExecutor
SR=48000; O='/tmp/snd/'; os.makedirs(O,exist_ok=True); rng=np.random.default_rng(5)
def dec(f,ch=1): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); return x.reshape(-1,ch).copy()
C={}
def R(i,a=0,b=None,ch=1):
    k=(i,ch); 
    if k not in C: C[k]=dec(f'raw/{i}.mp3' if not str(i).endswith('.wav') else '/home/claude/th/dl/ESC-50/audio/'+i,ch)
    x=C[k]; return x[int(a*SR):int(b*SR) if b else None].copy()
def ff(x,flt): # run an ffmpeg audio filter
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac',str(x.shape[1]),'-i','-','-af',flt,'-ar',str(SR),'-ac',str(x.shape[1]),'-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True); 
    if p.stderr: print('ff',flt,p.stderr[:200])
    return np.frombuffer(p.stdout,np.float32).reshape(-1,x.shape[1]).copy()
def fade(x,i=.005,o=.03):
    x=x.copy(); n=min(len(x),int(i*SR)); m=min(len(x),int(o*SR)); 
    if n: x[:n]*=np.linspace(0,1,n)[:,None]
    if m: x[-m:]*=np.linspace(1,0,m)[:,None]**1.5
    return x
def lev(x,db,win=.35): # loudest window to a target level, soft clip above
    w=max(1,int(win*SR)); e=np.convolve((x**2).mean(1),np.ones(w)/w,'same' if len(x)>w else 'full'); g=10**(db/20)/np.sqrt(e.max()+1e-12); y=x*g; p=np.abs(y).max(); return np.tanh(y*.98)/.98*.98 if p>.96 else y
def mix(*L):
    n=max(int(t*SR)+len(x) for t,_,x in L); ch=max(x.shape[1] for _,_,x in L); y=np.zeros((n,ch),np.float32)
    for t,g,x in L: k=int(t*SR); y[k:k+len(x)]+=x*g
    return y
def loop(x,xf=1.2): # equal-power cross fade of the tail into the head
    n=int(xf*SR); a=x[:-n].copy(); t=np.linspace(0,np.pi/2,n)[:,None]; a[:n]=x[:n]*np.sin(t)+x[-n:]*np.cos(t); return a
S={}
def put(n,x,db,i=.004,o=.04,win=.35,br=None,lp=False): S[n]=(fade(lev(x,db,win),0 if lp else i,0 if lp else o),br,lp)
def steps(name,i,n,dur,db,a=0,b=None,flt=None,gap=.32,pre=.035):
    x=R(i,a,b); w=int(.01*SR); m=len(x)//w; e=np.sqrt((x[:m*w].reshape(m,w,-1)**2).mean((1,2))); k=np.argsort(-e); P=[]
    med=np.percentile(e,99.2)
    for j in k:
        if all(abs(j-q)>gap/.01 for q in P) and e[j]<med*2.5: P.append(j)
        if len(P)>=n: break
    for q,j in enumerate(sorted(P)):
        s=max(0,j*w-int(pre*SR)); y=x[s:s+int(dur*SR)]; y=ff(y,flt) if flt else y; put(f'{name}_{q+1}',y,db,.004,.09,win=.12)
# ---- frights
put('scream_1',R(322706,5.33,7.8),-7.5); put('scream_2',R(268488,.45,2.9),-7.5); put('scream_a',R(268488,.45,2.4),-7.5); put('scream_b',R(190428,.12,2.6),-7); put('scream_c',R(213549,.85,2.9),-7.5)
put('scream_h1',mix((0,1,lev(R(322706,8.33,10.4),-7)),(0,.75,lev(R(94984,0,2.4),-8)),(.02,.55,lev(R(6333,.15,2.6),-9))),-6,o=.25)
put('scream_h2',mix((0,1,lev(R(6333,.12,3.2),-7)),(0,.6,lev(R(71194,.62,1.3),-8)),(0,.6,lev(R(154489,.02,2.2),-9))),-6,o=.25)
put('scream_h4',mix((0,1,lev(R(187949,.03,1.7),-7)),(0,.7,lev(R(502917,0,1.8),-9)),(0,.6,lev(R(335600,.05,2.6),-9))),-6.5,o=.2)
put('screech_1',R(502917,0,1.9),-10,o=.2); put('screech_2',R(502919,0,3.2),-10,o=.6); put('scream_far',ff(R(346596,1.6,8.8),'lowpass=f=2600'),-12,o=.8)
put('scream_drag',mix((0,.9,lev(R(47678,0,9.4),-15)),(.1,.8,ff(lev(R(67846,5.7,6.4),-12),'highpass=f=120')),(2.2,.7,lev(R(67846,14.7,15.3),-13))),-14,o=.5)
put('boom',mix((0,1,R(645942,.05,3.4)),(0,.5,lev(R(656084,.05,4),-9))),-7,o=.9,win=.5); put('grab',mix((0,1,lev(R(82831,.05,1.5),-8)),(0,.8,lev(R(352446,.42,1.4),-9))),-7.5,o=.2)
put('crash',mix((0,1,lev(R(515261,.02,2.4),-6)),(.05,.9,lev(R(504033,.05,2.4),-8)),(.6,.6,lev(R(454859,.05,1.6),-10)),(0,.6,lev(R(101485,.2,1.3),-9))),-6,o=.5)
# ---- body
put('fall',R(352446,.38,1.7),-9,o=.2); put('tumble',mix((0,1,lev(R(636880,.05,1.1),-10)),(.45,.8,lev(R(352446,.4,1.2),-12)),(.95,.9,lev(R(636880,.05,1.1),-10)),(1.5,.7,lev(R(352446,.4,1.2),-12)),(2.05,1,lev(R(515261,.02,1.5),-13))),-9,o=.4)
put('drag',R(265185,5.2,6.6),-15,o=.3); put('drag_loop',loop(mix((0,1,lev(R(38459,.5,6.9),-15)),(0,.8,lev(R(265185,.4,6.6),-16))),.5),-14,lp=True); put('metal_fall',R(27617,3.05,4.4),-13,o=.5); put('chair',R(481166,.02,3.4),-13,o=.3); put('scrape',ff(R(36782,1.55,2.9),'highpass=f=700'),-20,o=.2); put('squeak',R(91858,2.85,5.8),-20,o=.3); put('roll',ff(R(27617,5.25,6.3),'highpass=f=500'),-20,o=.3)
put('cloth_1',R(106346,.05,1.2),-21,o=.3); put('cloth_2',R(625141,5.0,6.6),-21,o=.4); put('hug',R(625141,7.0,8.6),-22,o=.4); put('cut',mix(*[(t,.8,lev(R(106346,.1+.1*k,.42+.1*k),-20)) for k,t in enumerate((0,.42,.86,1.3,1.75))]),-20,o=.2); put('bed_1',R(77352,2.0,4.2),-18,o=.4); put('bed_2',R(77352,9.0,11.2),-18,o=.4)
put('grunt',R(67846,3.45,3.9),-16)
# ---- steps
steps('st_conc',6752,6,.30,-23,2.0,30,'highpass=f=60'); steps('st_tile',39202,6,.32,-23,3.3,None,'highpass=f=90'); steps('st_wood',422586,4,.34,-22,0,None); steps('st_lino',268453,6,.26,-25,.4,None,'highpass=f=80,lowpass=f=5200'); steps('st_glass',67303,5,.62,-18,0,None,None,.9,.05); steps('st_bare',33546,7,.24,-24,.6,None,'lowpass=f=5000,highpass=f=70'); steps('snow_step',499652,4,.42,-20,1.4,13)
b=[S[f'st_bare_{k+1}'][0] for k in range(7)]; put('scuttle',mix(*[(k*.082+rng.uniform(-.012,.012),.8+.4*rng.random(),b[k%7]) for k in range(15)]),-17,o=.1)
put('steps_up',ff(R(23228,2.45,9.0),'lowpass=f=700'),-20,o=.6)
# ---- doors
put('door_open',R(86871,.5,2.2),-17,o=.3); put('door_shut',R(86871,5.55,6.9),-15,o=.4); put('door_soft',R(38423,.05,2.5),-26,o=.4); 
for k,(a,c) in enumerate(((3.35,5.0),(9.15,11.1),(15.6,17.3))): put(f'creak_{k+1}',R(28759,a,c),-18,o=.3)
put('slam_1',R(172171,.04,1.2),-8,o=.3); put('slam_2',R(46791,.04,1.0),-9,o=.3); put('door_metal',R(98518,.45,2.5),-16,o=.3); put('door_metal_shut',R(172172,0,1.3),-13,o=.4); put('grid',R(98981,.05,3.3),-15,o=.7); put('grid_shut',R(172172,0,1.4),-11,o=.4); put('far_door',ff(R(172171,.04,1.2),'lowpass=f=900,apad=pad_dur=1.6,aecho=.8:.75:90|170|310:.5|.35|.2'),-12,o=.8)
put('lock',R(82228,.08,1.6),-15,o=.2); put('lockm',R(104302,.28,2.0),-14,o=.3); put('key',R(99745,1.35,2.4),-17,o=.2); put('keys',R(92480,.65,1.95),-20,o=.3); put('ward_open',R(98801,0,1.2),-20,o=.2); put('ward_shut',R(79934,.62,1.3),-19,o=.25); put('locker',R(101485,.17,1.8),-8,o=.5); put('pound',R(637240,.05,1.9),-9,o=.3); steps('knock',505142,3,.34,-15,0,3,None,.3,.02)
# ---- things
steps('pick',625141,3,.34,-24,4.8,12,None,1.2,.06); put('paper_1',R(46380,1.5,2.2),-24,o=.1); put('paper_2',R(46380,5.8,6.45),-24,o=.1); put('paper_3',R(40894,1.95,2.9),-24,o=.2); put('switch',R(105809,.08,.42),-24,o=.1); put('torch_on',R(457506,.05,.45),-24,o=.1); put('torch_die',mix((0,1,lev(R(102792,.17,.5),-25)),(.02,.8,lev(R(60352,.4,1.0),-27))),-24,o=.15); put('batt',mix((0,1,lev(R(172758,0,.62),-19)),(.72,.9,lev(R(105092,4.2,4.9),-19)),(1.12,.8,lev(R(105809,.08,.4),-22))),-19,o=.1)
put('fuse_in',R(386435,.38,1.0),-15,o=.1); put('breaker',mix((0,1,lev(R(386435,4.45,5.2),-10)),(.05,.9,lev(R(45684,.05,.6),-10)),(.09,.5,lev(R(386180,.05,.9),-12))),-9,o=.3); put('lamp_on',R(65028,.05,1.6),-19,o=.5); put('lamp_off',R(7103,0,1.7),-13,o=.3); put('bulb',R(199063,.05,1.2),-14,o=.3); put('beep',R(104060,.08,.24),-20,win=.1); put('beep_low',mix((0,1,R(104060,.08,.24)),(.19,1,R(104060,.08,.24))),-19,win=.1)
# ---- telephone / radio / tape / tv
put('phone',R(191761,.05,5.45),-10,lp=True); put('phone_up',R(644774,.05,.6),-18); put('phone_down',R(33208,7.15,7.8),-17,o=.1); put('phone_hiss',loop(ff(R(6382,.2,5.0),'highpass=f=350,lowpass=f=3000'),.6),-33,lp=True); put('phone_dead',ff(R(32471,6.9,9.6),'highpass=f=300,lowpass=f=3300'),-26,o=.1)
put('radio_on',R(83500,0,.26),-18,o=.05); put('radio_off',R(627673,.38,.85),-22,o=.12); put('radio_noise',R(26831,4,7.2),-22,i=.05,o=.4); put('static',R(323620,.1,2.4),-17,o=.1); put('tv_hiss',loop(R(323620,.15,2.38),.45),-18,lp=True); put('tape_in',R(105092,2.65,5.6),-17,o=.3); put('tape_run',loop(R(63635,6,14),.6),-30,lp=True); put('tape_cut',R(172758,0,.3),-20,o=.06)
# ---- air
A=lambda n,i,a,c,db,xf=2.5,flt=None: put(n,loop(ff(R(i,a,c,2),flt) if flt else R(i,a,c,2),xf),db,lp=True,br=64)
A('amb_wind',20263,4,44,-24); A('amb_room',75082,1,44,-25); A('amb_low',66708,2,43,-22,4); A('amb_base',61175,1,40,-24); A('amb_tape',577992,.5,13.3,-28,1.2); A('buzz',98373,.1,3.7,-26,.5); A('drip',6785,.3,50,-23,1.5); put('wind_door',loop(R(70595,.5,34),2),-16,lp=True)
x=R(352288,0,None)[:,0]; e=np.abs(x); w=480; q=e[:len(e)//w*w].reshape(-1,w).mean(1); q-=q.mean(); ac=np.correlate(q,q,'full')[len(q)-1:]; k=60+int(np.argmax(ac[60:180])); per=k*w; print('clock period',per/SR); put('clock',x[int(.02*SR):int(.02*SR)+per*12][:,None],-27,lp=True)
put('hum',loop(R(444075,1.4,40.0),.25),-17,lp=True,br=72); put('heart',loop(R(549797,.12,8.1),.12),-14,lp=True); put('breath',loop(R(14431,.3,14.4),1),-27,lp=True); put('steam',loop(R(29600,6.6,15.0),1),-20,lp=True); put('valve',loop(R(389397,.05,4.1),.4),-16,lp=True); put('chase',loop(mix((0,1,lev(R(540992,.2,11.6),-15)),(0,.9,lev(ff(R(549797,.12,8.3),'atempo=1.45'),-15)),(5.65,.9,lev(ff(R(549797,.12,8.3),'atempo=1.45'),-15))),.8),-14,lp=True); put('car_in',loop(R(339218,14,34),1.5),-19,lp=True); put('pass',fade(R(20263,20,22.2),.9,1.1),-26,i=.6,o=.9)
put('breath_m_1',R(107236,.15,3.4),-19,o=.5); put('breath_m_2',R(540992,.15,3.6),-19,o=.6); put('gasp_1',R(93891,.12,1.1),-18,o=.1); put('gasp_2',R(47750,.85,2.7),-19,o=.3); put('whisper_1',R(472369,.12,2.5),-21,o=.2); put('whisper_2',R(351569,.6,4.4),-22,o=.5); put('whisper_3',R(430175,3,6.2),-23,i=.3,o=.6); put('whisper_4',R(193087,4,7),-23,i=.3,o=.6); put('cry_f',ff(R(291098,3.55,7.7),'highpass=f=250,lowpass=f=3600'),-20,o=.4); put('wolf',R(6310,1.0,7.5),-20,o=.8)
E_='/home/claude/th/dl/ESC-50/audio/'; have=[f for f in ('5-','4-','3-','2-','1-')]
L=[l.split(',') for l in open('/home/claude/th/dl/ESC-50/meta/esc50.csv')][1:]; best={}
for c in('snoring','breathing','coughing'):
    B=[]
    for l in L:
        if l[3]!=c or not os.path.exists(E_+l[0]): continue
        x=dec(E_+l[0])[:,0]; q=np.sqrt((x[:len(x)//2400*2400].reshape(-1,2400)**2).mean(1)); on=(q>1e-4).mean(); B.append((on,float(np.percentile(q,20)/(q.max()+1e-9)),l[0]))
    B.sort(key=lambda t:(-round(t[0],1),t[1])); best[c]=[b[2] for b in B[:6]]; print(c,best[c][:4],B[:2])
if best['snoring']: put('sleep_a',loop(ff(R(best['snoring'][0]),'lowpass=f=2400'),.6),-24,lp=True)
if best['breathing']: put('sleep_b',loop(R(best['breathing'][0]),.6),-26,lp=True)
if best['coughing']: put('cough',ff(R(best['coughing'][0],0,2.4),'highpass=f=250,lowpass=f=3600'),-18,o=.3)
if __name__=='__main__' or 0:
    if '--voices' in sys.argv or 1:
        import pickle; V=pickle.load(open('/tmp/voices.pkl','rb')) if os.path.exists('/tmp/voices.pkl') else {}
        for k,(x,db) in V.items(): put(k,x,db,o=.05,win=.5,br=56)
    from pack import Pack; P=Pack(); M={}; tot=0
    def enc(n):
        x,br,lp=S[n]; f=O+n+'.ogg'; b=br or (48 if x.shape[1]==1 else 64); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(x.shape[1]),'-i','-','-c:a','libopus','-b:a',f'{b}k','-application','audio',f],input=np.clip(x,-1,1).astype(np.float32).tobytes(),check=True); return n,open(f,'rb').read(),len(x)/SR,lp
    with ThreadPoolExecutor(2) as ex:
        for n,d,l,lp in ex.map(enc,sorted(S)): P.add(n,np.frombuffer(d,np.uint8)); M[n]={'d':round(l,3),**({'l':[0,round(l,4)]} if lp else {})}; tot+=len(d)
    P.meta['s']=M; P.save('/home/claude/th/game/public/data/snd.bin'); print(len(S),'sounds',round(tot/1e6,2),'MB',round(sum(m['d'] for m in M.values())),'s')
