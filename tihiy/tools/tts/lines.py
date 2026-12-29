import sys; sys.path.insert(0,'.')
from gen import *
import re
L={}
src=open('/home/claude/th/game/src/texts.js').read()
for m in re.finditer(r"^(\w+):\['(\w)','(.*?)'\]",src,re.M): L[m[1]]=(m[2],m[3])
PH={'t5':'Нет! Нет, нет, нет!','r1':'Приём. Есть кто? Это ты? Слава богу.','t2':'Блин, порезался. Стекло тут везде. Левую ладонь прям насквозь.','p1':'Алло. Ты почему не спишь?','e3':'Бежим! Бежим!'}
os.makedirs('/tmp/vo',exist_ok=True)
for k,(w,t) in L.items():
    t=PH.get(k,t); ls={'t5':.82,'e3':.82,'t3':1.1,'t4':1.08,'r8':1.2,'r10':1.2,'r11':1.25,'r12':1.25,'r13':1.15,'a1':1.15,'a2':1.1,'a3':.95,'a4':.95,'e1':1.15}.get(k,1.02) if w!='z' else 1.35
    x,sr=say('irina' if w=='z' else 'ruslan',t,ls,.7 if w!='z' else .5,.85 if w!='z' else .6); sf.write(f'/tmp/vo/{k}.wav',x,sr)
    if k in('r12','w1'): y,sr=say('irina',t,1.3,.5,.6); sf.write(f'/tmp/vo/{k}_z.wav',y,sr)
print(len(L),sorted(os.listdir('/tmp/vo'))[:6])
