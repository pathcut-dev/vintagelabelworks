# sheet.py JOB: every photo of the job + its drawing side by side (names + sizes) -> prev/sheet.png
import sys,re,json
from PIL import Image,ImageDraw
j=sys.argv[1]; R='../../'
l=[x for x in open(R+'assets/js/data.js') if f'"id": "{j}"' in x][0]
fs=[f for f in re.findall(r'images/work/[\w./-]+',l) if not f.endswith('.webp') and not '/sl/' in f]
ims=[]
for f in fs:
    im=Image.open(R+f).convert('RGB'); t=f'{f.split("/")[-1]} {im.size}'; im.thumbnail((420,420)); ims.append((t,im))
d=Image.open(f'drawT/{j}.png').convert('RGBA'); w=Image.new('RGBA',d.size,'white'); w.alpha_composite(d); d=w.convert('RGB'); t=f'drawing {d.size}'; d.thumbnail((420,420)); ims.append((t,d))
W=sum(i.width+8 for _,i in ims); s=Image.new('RGB',(W,440),'#888'); x=0; D=ImageDraw.Draw(s)
for t,i in ims: s.paste(i,(x,18)); D.text((x+2,2),t,fill='black'); x+=i.width+8
s.save('prev/sheet.png')
