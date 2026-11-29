# pointfit.py JOB BASE MAT "dx,dy>px,py;..."  (3 pairs: affine; 4: perspective) drawing px -> photo px. Mask = inside cut line.
import cv2,numpy as np,sys
from PIL import Image
V='/tmp/claude-0/-home-user-Design/5faa9533-746d-59bf-90d9-bd9ae018b784/scratchpad/vec/'
j,base,mat=sys.argv[1:4]; pairs=[[list(map(float,s.split(','))) for s in p.split('>')] for p in sys.argv[4].split(';')]
src=np.float32([p[0] for p in pairs]); dst=np.float32([p[1] for p in pairs])
P=cv2.imread(base); ph,pw=P.shape[:2]; K=2
D=cv2.imread(V+f'drawT/{j}.png',cv2.IMREAD_UNCHANGED); h,w=D.shape[:2]; a=D[:,:,3]
H=cv2.getAffineTransform(src,dst) if len(pairs)==3 else cv2.getPerspectiveTransform(src,dst)
if H.shape[0]==2: H=np.vstack([H,[0,0,1]])
HK=np.diag([K,K,1.0])@H
b,g,r=[D[:,:,i].astype(int) for i in range(3)]; pk=(r>150)&(g<110)&(b>80)&(b>0.4*r)&(a>40)
cs,_=cv2.findContours(cv2.morphologyEx(pk.astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
inside=np.zeros((h,w),np.uint8)
if cs and cv2.contourArea(max(cs,key=cv2.contourArea))>0.3*h*w: cv2.drawContours(inside,[max(cs,key=cv2.contourArea)],-1,255,-1); inside=cv2.erode(inside,np.ones((3,3),np.uint8))
else:
  ys,xs=np.nonzero((a>100)&~pk); cv2.fillPoly(inside,[cv2.convexHull(np.stack([xs,ys],1).astype(np.int32))],255)
W=cv2.warpPerspective(D,HK,(pw*K,ph*K),flags=cv2.INTER_AREA); M=cv2.warpPerspective(inside,HK,(pw*K,ph*K))
base_c={'white':(255,255,255),'silver':(200,200,198),'gold':(70,165,205),'yellow':(25,215,250)}[mat]
S=np.full((ph*K,pw*K,3),base_c,np.float32)
al=W[:,:,3:]/255.0; Dc=W[:,:,:3].astype(np.float32)
if mat not in ('white',):
  mn=Dc.min(2); mx=Dc.max(2); al=al*(1-(np.clip((mn-200)/40,0,1)*(mx-mn<25))[...,None])
rgb=(Dc*al+S*(1-al)).astype(np.uint8); out=cv2.cvtColor(rgb,cv2.COLOR_BGR2BGRA); out[:,:,3]=M
bb,gg,rr=[out[:,:,k].astype(int) for k in range(3)]; out[:,:,3][cv2.dilate(((rr>150)&(gg<110)&(bb>80)&(bb>0.4*rr)).astype(np.uint8),np.ones((3,3),np.uint8))>0]=0
cv2.imwrite(V+f'over4/{j}.png',out)
Pi=Image.open(base).convert('RGBA'); Oi=Image.open(V+f'over4/{j}.png').convert('RGBA').resize(Pi.size,Image.LANCZOS); w2,h2=Pi.size
A=Pi.copy(); A.alpha_composite(Oi.crop((w2//2,0,w2,h2)),(w2//2,0))
B=Pi.copy(); o2=Oi.copy(); o2.putalpha(o2.split()[3].point(lambda v:int(v*0.55))); B.alpha_composite(o2)
s=Image.new('RGB',(2*w2+10,h2)); s.paste(A.convert('RGB'),(0,0)); s.paste(B.convert('RGB'),(w2+10,0)); s.thumbnail((1200,560)); s.save(f'/tmp/claude-0/{j}o.png')
