from mk import *
import pickle
def whisper(x,sr=SR,order=22):
    y=ff(x,'aresample=16000,aresample=48000')[:,0]; import math
    z=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-ar','16000','-f','f32le','-'],input=x[:,0].astype(np.float32).tobytes(),capture_output=True).stdout,np.float32); n=400; h=100; w=np.hanning(n); o=np.zeros(len(z)+n); nz=np.random.default_rng(3).normal(0,1,len(z)+n); pre=np.append(z[0],z[1:]-.9*z[:-1])
    for i in range(0,len(z)-n,h):
        s=pre[i:i+n]*w; r=np.correlate(s,s,'full')[n-1:n+order]; e=r[0]*1.0001+1e-9; a=np.zeros(order+1); a[0]=1; E=e
        for q in range(1,order+1):
            k=-(r[q]+np.dot(a[1:q],r[q-1:0:-1]))/E; a[1:q+1]=a[1:q+1]+k*a[q-1::-1][:q] if q>1 else np.array([k]); E*=1-k*k
        ex=nz[i:i+n]*math.sqrt(max(E,1e-12)/n); # all-pole filter
        out=np.zeros(n)
        from_=[0.]*order
        for t in range(n):
            v=ex[t]-sum(a[1+j]*from_[j] for j in range(order)) if False else 0
        import scipy.signal as ss; out=ss.lfilter([1],a,ex); o[i:i+n]+=out*w
    o=o[:len(z)]; p=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','16000','-ac','1','-i','-','-ar','48000','-af','highpass=f=260','-f','f32le','-'],input=o.astype(np.float32).tobytes(),capture_output=True).stdout,np.float32); return p[:,None].copy()
rd=lambda k: dec(f'/tmp/vo/{k}.wav'); young=lambda x: ff(x,'rubberband=pitch=1.10:formant=shifted'); V={}
import scipy.io
rng=np.random.default_rng(2)
def radio(x,g=.045):
    y=ff(lev(x,-14),'highpass=f=380,highpass=f=380,lowpass=f=2900,lowpass=f=2900,acompressor=threshold=-24dB:ratio=6:attack=3:release=60:makeup=4'); y=np.tanh(y*3.4)/2.0; n=ff(rng.normal(0,1,(len(y)+int(.16*SR),1)).astype(np.float32),'highpass=f=700,lowpass=f=3600')*g; m=np.interp(np.arange(len(n)),np.arange(0,len(n),2400),.7+.6*rng.random(len(range(0,len(n),2400))))[:,None]; n=n*m; n[int(.05*SR):int(.05*SR)+len(y)]+=y; 
    for _ in range(max(1,len(n)//SR//2)): k=rng.integers(0,len(n)-3000); n[k:k+rng.integers(400,2200)]*=.25
    return n
room=lambda x: ff(np.concatenate([x,np.zeros((int(.35*SR),1),np.float32)]),'aecho=.85:.6:23|41|67:.22|.16|.10')
for f in sorted(glob.glob('/tmp/vo/*.wav')):
    k=os.path.basename(f)[:-4]
    if k.endswith('_z'): continue
    x=rd(k); c=k[0]
    if c=='r':
        y=young(x)
        if k=='r12': # the voice changes in the middle of the sentence
            z=ff(rd('r12_z'),'rubberband=pitch=0.80'); w=whisper(rd('r12_z')); n=max(len(y),len(z),len(w)); A_=np.zeros((n,1),np.float32); A_[:len(y)]+=lev(y,-14)*np.interp(np.arange(len(y)),[0,len(y)*.42,len(y)*.62],[1,1,.25])[:,None]; A_[:len(z)]+=lev(z,-14)*np.interp(np.arange(len(z)),[0,len(z)*.40,len(z)*.60],[0,.05,1])[:,None]; A_[:len(w)]+=lev(w,-19)*np.interp(np.arange(len(w)),[0,len(w)*.4,len(w)*.6],[0,.1,1])[:,None]; y=A_
        V['v_'+k]=(radio(y,.05 if k!='r8' else .06),-15)
    elif c=='t': w=whisper(young(x)); y=mix((0,1,lev(w,-16)),(0,.42 if k!='t5' else 1.,lev(young(x),-18))); V['v_'+k]=(room(ff(y,'highpass=f=180,lowpass=f=5200')),-17)
    elif c in 'ae': y=young(x); y=mix((0,.8,lev(y,-16)),(0,.55,lev(whisper(y),-18))) if c=='a' else y; V['v_'+k]=(room(ff(y,'highpass=f=110,lowpass=f='+('3600' if c=='a' else '7000'))),-16)
    elif c=='w': z=ff(rd('w1_z'),'rubberband=pitch=0.78'); V['v_'+k]=(room(mix((0,.9,lev(young(x),-16)),(.03,.9,lev(z,-16)),(.0,.6,lev(whisper(rd('w1_z')),-19)))),-15)
    else:
        z=ff(x,'rubberband=pitch=0.86'); y=mix((0,.62,lev(z,-17)),(.012,1.,lev(whisper(x),-15))); y=ff(y,'highpass=f=140,lowpass=f=7500'); V['v_'+k]=(ff(y,'highpass=f=320,lowpass=f=3100') if k=='p1' else room(y),-16)
pickle.dump(V,open('/tmp/voices.pkl','wb')); print(len(V),{k:round(len(v[0])/SR,1) for k,v in V.items()})
