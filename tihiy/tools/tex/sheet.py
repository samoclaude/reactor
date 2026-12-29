import sys,math
from PIL import Image,ImageDraw,ImageFont
paths=[l.strip() for l in open(sys.argv[1]) if l.strip()]
out=sys.argv[2]; s=int(sys.argv[3]) if len(sys.argv)>3 else 200; cols=int(sys.argv[4]) if len(sys.argv)>4 else 10
rows=math.ceil(len(paths)/cols)
im=Image.new('RGB',(cols*s,rows*(s+16)),(20,20,20)); d=ImageDraw.Draw(im)
for i,p in enumerate(paths):
    try: t=Image.open(p).convert('RGB').resize((s,s))
    except Exception as e: print(p,e); continue
    x=(i%cols)*s; y=(i//cols)*(s+16); im.paste(t,(x,y)); d.text((x+2,y+s+2),p.split('/')[-2][:28],fill=(255,255,255))
im.save(out,quality=88)
print(im.size)
