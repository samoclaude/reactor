from anim import *
import sys
N=pickle.load(open('nanny.pkl','rb'))
class BB: pass
B=BB(); B.names=N['names']; B.par=N['par']; B.head=N['head']; B.tail=N['tail']; B.floor=N['floor']; B.fk=lambda rot,root=(0,0,0): Body.fk(B,rot,root)
if __name__=='__main__':
    rows=[]
    for f in ['133/133_01','133/133_02','111/111_03','140/140_01','140/140_08','139/139_16','139/139_17']:
        try: c=retarget(B,C+f+'.bvh')
        except Exception as e: print(f,e); continue
        o=cut(c,0,c.n-1,loopit=False); o.root=c.root.copy(); ks=[int(x) for x in np.linspace(0,c.n-2,12)]; xy=c.root[:,:2].copy(); o.root[:,:2]=0; im=draw(B,o,ks,w=130,h=230); cv2.putText(im,f'{f} n {c.n} fps {c.fps:.0f} hipz '+' '.join(f'{c.root[k,2]+B.head["pelvis"][2]-B.floor:.2f}' for k in ks)+' xy '+' '.join(f'{np.linalg.norm(xy[k]-xy[0]):.1f}' for k in ks),(4,12),0,.36,(255,255,255),1); rows.append(im)
    cv2.imwrite('/tmp/an2.png',np.vstack(rows))
