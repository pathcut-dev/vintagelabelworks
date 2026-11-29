# blend.py JOB BASE [x0,y0,x1,y1] [alpha]: 55% blend of over4/JOB.png on the photo, full size (crop optional) -> prev/JOBb.png
import sys
from PIL import Image
j,b=sys.argv[1:3]; P=Image.open(b).convert('RGBA'); O=Image.open(f'over4/{j}.png').convert('RGBA').resize(P.size,Image.LANCZOS)
a=float(sys.argv[4]) if len(sys.argv)>4 else 0.55
O.putalpha(O.split()[3].point(lambda v:int(v*a))); P.alpha_composite(O)
if len(sys.argv)>3 and sys.argv[3]!='-': P=P.crop(tuple(map(int,sys.argv[3].split(','))))
s=min(1400/P.width,1000/P.height); P=P.resize((int(P.width*s),int(P.height*s)),Image.LANCZOS); P.convert('RGB').save(f'prev/{j}b.png')
