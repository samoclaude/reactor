import numpy as np, json, gzip, os
TY={'uint8':'u8','int8':'i8','uint16':'u16','int16':'i16','uint32':'u32','float32':'f32'}
class Pack:
    def __init__(s): s.a={}; s.b=[]; s.o=0; s.meta={}
    def add(s,n,x):
        x=np.ascontiguousarray(x); assert str(x.dtype) in TY,(n,x.dtype); r=x.tobytes(); pad=(-len(r))%4; s.a[n]=[TY[str(x.dtype)],s.o,int(x.size),int(x.shape[-1]) if x.ndim>1 else 1]; s.b.append(r+b'\0'*pad); s.o+=len(r)+pad; return n
    def save(s,p):
        h=json.dumps(dict(a=s.a,m=s.meta),ensure_ascii=False,separators=(',',':')).encode(); h+=b' '*((-len(h))%4); raw=len(h).to_bytes(4,'little')+h+b''.join(s.b); z=gzip.compress(raw,7); open(p,'wb').write(z); print(os.path.basename(p),round(len(raw)/1e6,1),'->',round(len(z)/1e6,2),'MB')
def y3(p): p=np.asarray(p); return np.stack([p[...,0],p[...,2],-p[...,1]],-1)      # z-up -> three
def oct8(n): return np.clip(np.round(np.concatenate([n,np.zeros((len(n),1))],1)*127),-127,127).astype(np.int8)
def enc(e): return np.clip(np.round(np.cbrt(np.clip(e,0,4)/4)*255),0,255).astype(np.uint8)
