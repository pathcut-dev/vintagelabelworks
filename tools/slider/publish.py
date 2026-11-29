# publish.py NN job:onphoto[:old] ...  -> images/work/<job>-overlayNN.webp, sets overlay/overlayOn in data.js
# onphoto '-' = the job's before photo (no overlayOn). ':old' = the photo is of the old label (adds to OLDON in site.js).
import sys,re,json
from PIL import Image
R='/home/user/vintagelabelworks/'; NN=sys.argv[1]
js=open(R+'assets/js/data.js').read(); site=open(R+'assets/js/site.js').read()
for a in sys.argv[2:]:
    p=a.split(':'); j,on=p[0],p[1]; old=len(p)>2
    out=f'images/work/{j}-overlay{NN}.webp'
    Image.open(R+f'tools/slider/over4/{j}.png').save(R+out,'WEBP',quality=82,method=6)
    i=js.index(f'{{"id": "{j}"'); e=js.index('\n',i); line=js[i:e]
    line=re.sub(r', "overlay": "[^"]*"','',line); line=re.sub(r', "overlayOn": "[^"]*"','',line)
    add=f', "overlay": "{out}"'+(f', "overlayOn": "{on}"' if on!='-' else '')
    k=line.rindex('}'); line=line[:k]+add+line[k:]
    js=js[:i]+line+js[e:]
    if old and f'"{j}"' not in site.split('OLDON')[1].split(')')[0]:
        site=site.replace('const OLDON = new Set([',f'const OLDON = new Set(["{j}", ',1)
    print(j,out,on,'old' if old else '')
open(R+'assets/js/data.js','w').write(js); open(R+'assets/js/site.js','w').write(site)
# overlays: python3 publish.py NN --multi JOB piece:onphoto[:old] ... (pieces = over4/<piece>.png; print flag set unless :old)
