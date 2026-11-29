# cornerfit.py JOB BASE x0 y0 x1 y1 x2 y2 x3 y3 [material]: drawing's plate (black/ink bbox) corners -> photo corners
import cv2,numpy as np,sys
from PIL import Image
V='/tmp/claude-0/-home-user-Design/5faa9533-746d-59bf-90d9-bd9ae018b784/scratchpad/vec/'
j,base=sys.argv[1],sys.argv[2]; q=np.float32(list(map(float,sys.argv[3:11]))).reshape(4,2)
P=cv2.imread(base); ph,pw=P.shape[:2]
D=cv2.imread(V+f'drawT/{j}.png',cv2.IMREAD_UNCHANGED); a=D[:,:,3]
b,g,r=[D[:,:,i].astype(int) for i in range(3)]; pk=(r>150)&(g<110)&(b>80)&(b>0.4*r)
ys,xs=np.nonzero((a>100)&~pk); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
src=np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]])
K=2; H=cv2.getPerspectiveTransform(src,q*K)
W=cv2.warpPerspective(D,H,(pw*K,ph*K),flags=cv2.INTER_AREA)
inside=np.zeros(a.shape,np.uint8); cv2.fillPoly(inside,[cv2.convexHull(np.stack([xs,ys],1).astype(np.int32))],255); inside=cv2.erode(inside,np.ones((9,9),np.uint8)); M=cv2.warpPerspective(inside,H,(pw*K,ph*K))
yy,xx=np.mgrid[0:ph*K,0:pw*K].astype(np.float32)
S=np.clip(np.float32((200,200,198))*(0.9+0.16*np.sin((xx/(pw*K)*1.3+yy/(ph*K)*0.7)*np.pi))[...,None],0,255)
if len(sys.argv)>11 and sys.argv[11]=='white': S=np.full((ph*K,pw*K,3),255,np.float32)
al=W[:,:,3:]/255.0; Dc=W[:,:,:3].astype(np.float32); mn=Dc.min(2); mx=Dc.max(2); wt=(np.clip((mn-200)/40,0,1)*(mx-mn<25))[...,None]; al=al*(1-wt) if not (len(sys.argv)>11 and sys.argv[11]=='white') else al
rgb=(Dc*al+S*(1-al)).astype(np.uint8); out=cv2.cvtColor(rgb,cv2.COLOR_BGR2BGRA); out[:,:,3]=M
bb,gg,rr=[out[:,:,k].astype(int) for k in range(3)]; out[:,:,3][(rr>150)&(gg<110)&(bb>80)&(bb>0.4*rr)]=0
cv2.imwrite(V+f'over4/{j}.png',out)
Pi=Image.open(base).convert('RGBA'); Oi=Image.open(V+f'over4/{j}.png').convert('RGBA').resize(Pi.size,Image.LANCZOS); w,h=Pi.size
A=Pi.copy(); A.alpha_composite(Oi.crop((w//2,0,w,h)),(w//2,0))
B=Pi.copy(); o2=Oi.copy(); o2.putalpha(o2.split()[3].point(lambda v:int(v*0.55))); B.alpha_composite(o2)
s=Image.new('RGB',(2*w+10,h)); s.paste(A.convert('RGB'),(0,0)); s.paste(B.convert('RGB'),(w+10,0)); s.thumbnail((1200,500)); s.save(f'/tmp/claude-0/{j}o.png')
