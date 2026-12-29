import subprocess,numpy as np,json,glob,os,sys
from concurrent.futures import ThreadPoolExecutor
M=json.load(open('raw/meta.json')); M=M if isinstance(M,dict) else {str(m['id']):m for m in M}
def dec(f,sr=16000): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def an(f):
    i=os.path.basename(f)[:-4]; x=dec(f); sr=16000; w=800; n=len(x)//w; e=np.sqrt((x[:n*w].reshape(n,w)**2).mean(1)+1e-12); db=20*np.log10(e); pk=db.max(); th=max(pk-26,-52); on=db>th; S=[]; k=0
    while k<n:
        if on[k]:
            j=k; gap=0
            while j<n and gap<5: gap=0 if on[j] else gap+1; j+=1
            j-=gap; S.append((k*.05,j*.05,db[k:j].max())); k=j+1
        else: k+=1
    # spectral centroid of the loudest second
    c=int(np.argmax(np.convolve(e,np.ones(20)/20,'same')))*w; s=x[max(0,c-8000):c+8000]; sp=np.abs(np.fft.rfft(s*np.hanning(len(s)))); fr=np.fft.rfftfreq(len(s),1/sr); cen=(sp*fr).sum()/(sp.sum()+1e-9)
    m=M.get(i,{}); return i,f"{i} {m.get('n','')[:46]} | {len(x)/sr:.1f}s pk{20*np.log10(np.abs(x).max()+1e-9):.0f} rms{20*np.log10(np.sqrt((x**2).mean())+1e-9):.0f} c{cen:.0f} | "+' '.join(f'{a:.1f}-{b:.1f}({p:.0f})' for a,b,p in S[:9])+(f' +{len(S)-9}' if len(S)>9 else '')
fs=sorted(glob.glob('raw/*.mp3'))
with ThreadPoolExecutor(2) as ex: R=dict(ex.map(an,fs))
open('an.txt','w').write('\n'.join(R[k] for k in R)); print(len(R))
