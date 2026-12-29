# 4x upscale of 512px PBR maps with Real-ESRGAN (compact model, fast on CPU). tile-safe via wrap padding
import torch,torch.nn as nn,numpy as np,sys,os,glob,time
from PIL import Image
torch.set_num_threads(2)
class SRVGG(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); s.up=up
        b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b+=[nn.Conv2d(nf,3*up*up,3,1,1)]; s.body=nn.ModuleList(b); s.ups=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.ups(o)+nn.functional.interpolate(x,scale_factor=s.up,mode='nearest')
def load(p):
    d=torch.load(p,map_location='cpu',weights_only=True); return d.get('params',d.get('params_ema'))
a=load('/home/claude/th/dl/sr/gen.pth'); b=load('/home/claude/th/dl/sr/wdn.pth'); w=0.75
sd={k:a[k]*w+b[k]*(1-w) for k in a}
m=SRVGG(); m.load_state_dict(sd); m.eval().to(memory_format=torch.channels_last)
@torch.inference_mode()
def up(im,pad=16):
    x=np.pad(im,((pad,pad),(pad,pad),(0,0)),mode='wrap').astype(np.float32)/255
    t=torch.from_numpy(x).permute(2,0,1)[None].to(memory_format=torch.channels_last)
    y=m(t)[0].permute(1,2,0).numpy(); p=pad*4
    return np.clip(y[p:-p,p:-p]*255+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    os.makedirs('up',exist_ok=True)
    fs=sys.argv[1:] or sorted(glob.glob('raw/*.png'))
    for f in fs:
        o='up/'+os.path.basename(f)
        if os.path.exists(o): continue
        t=time.time(); im=np.array(Image.open(f).convert('RGB'))
        Image.fromarray(up(im)).save(o,compress_level=1)
        print(o,im.shape,round(time.time()-t,1),flush=True)
