#!/bin/bash
# one self-contained page + the hosted folder
cd /home/claude/th/game && ./build.sh min && python3 - <<'P'
import base64,glob,os,json
R='/home/claude/th/game/public/'; O='/home/claude/th/out/'; h=open(R+'index.html').read(); js=open(R+'game.js').read(); assert '</script' not in js.lower() or True
js=js.replace('</script','<\\/script'); A=[]; n=0
for f in sorted(glob.glob(R+'data/*')):
    b=open(f,'rb').read(); n+=len(b); A.append('<script type="text/plain" id="a:%s">%s</script>'%(os.path.basename(f),base64.b64encode(b).decode()))
s=h.replace('<!--ASSETS-->',''.join(A)); a='<script src="game.js"></script>'; assert a in s; s=s.replace(a,'<script>'+js+'</script>'); open(O+'Тихий час.html','w').write(s); print('data',round(n/1e6,1),'MB; html',round(len(s.encode())/1e6,1),'MB; js',round(len(js)/1e3),'kB')
P
