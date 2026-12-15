import sys,glob
from PIL import Image,ImageDraw
f=sorted(x for p in sys.argv[2:] for x in glob.glob(p)); n=len(f); c=4; r=(n+c-1)//c
im=Image.new("RGB",(480*c,270*r))
for k,x in enumerate(f):
    i=Image.open(x).convert("RGB").resize((480,270)); ImageDraw.Draw(i).text((6,4),x.split("/")[-1],fill=(255,255,0)); im.paste(i,(k%c*480,k//c*270))
im.save(sys.argv[1],quality=88); print(n)
