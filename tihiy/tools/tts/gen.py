import sherpa_onnx,numpy as np,soundfile as sf,sys,os,json
B='/home/claude/th/tts/'; T={}
def tts(v,ls=1.0,ns=.667,nw=.8):
    k=(v,ls,ns,nw)
    if k not in T:
        d=f'{B}vits-piper-ru_RU-{v}-medium/'; T[k]=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{d}ru_RU-{v}-medium.onnx',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',length_scale=ls,noise_scale=ns,noise_scale_w=nw),num_threads=2)))
    return T[k]
def say(v,t,ls=1.,ns=.667,nw=.8): a=tts(v,ls,ns,nw).generate(t,sid=0,speed=1.0); return np.array(a.samples,np.float32),a.sample_rate
def f0(x,sr):
    out=[]
    for i in range(0,len(x)-2048,1024):
        s=x[i:i+2048]; 
        if np.sqrt((s**2).mean())<.03: continue
        c=np.correlate(s,s,'full')[2047:]; lo,hi=int(sr/320),int(sr/70); k=lo+int(np.argmax(c[lo:hi])); 
        if c[k]>.4*c[0]: out.append(sr/k)
    return np.median(out) if out else 0,np.std(out) if out else 0
if __name__=='__main__':
    for v in('dmitri','denis','ruslan','irina'):
        x,sr=say(v,'Приём. Есть кто? Это ты? Слава богу. Я наверху, на втором.'); sf.write(f'/tmp/v_{v}.wav',x,sr); print(v,sr,round(len(x)/sr,2),'s f0',[round(float(q),1) for q in f0(x,sr)],'peak',round(float(np.abs(x).max()),2))
