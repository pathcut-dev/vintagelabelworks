# multitag.py JOB BASE "x,y,w,h:TLx,TLy,TRx,TRy,BRx,BRy,BLx,BLy|..." [sx sy oy]: several drawing pieces (rectangles in the drawing)
# each onto 4 photo corners, all in one overlay (2x photo size). Corners may be given in a scaled grid: photo = c/sx (+oy for y).
import sys,cv2,numpy as np,os
from PIL import Image
V=os.path.dirname(os.path.abspath(__file__))+'/'
j,base,spec=sys.argv[1:4]; sx=float(sys.argv[4]) if len(sys.argv)>4 else 1; oy=float(sys.argv[5]) if len(sys.argv)>5 else 0
P=cv2.imread(base); ph,pw=P.shape[:2]; K=2
D=cv2.imread(V+f'drawT/{j}.png',cv2.IMREAD_UNCHANGED)
if D.shape[2]==3: D=np.dstack([D,np.full(D.shape[:2],255,np.uint8)])
out=np.zeros((ph*K,pw*K,4),np.uint8)
for part in spec.split('|'):
    r,q=part.split(':'); x,y,w,h=map(float,r.split(',')); q=np.float32(list(map(float,q.split(',')))).reshape(4,2)
    q[:,0]/=sx; q[:,1]=q[:,1]/sx+oy
    src=np.float32([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]); H=cv2.getPerspectiveTransform(src,q*K)
    if os.environ.get('REFINE'):   # nudge each piece onto the photo's own tag (edges, ECC)
        def gm(z):
            z=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.5); m_=cv2.magnitude(cv2.Sobel(z,cv2.CV_32F,1,0),cv2.Sobel(z,cv2.CV_32F,0,1)); return m_/(m_.max()+1e-6)
        H1=cv2.getPerspectiveTransform(src,q); dg=cv2.cvtColor(D[:,:,:3],cv2.COLOR_BGR2GRAY)
        wd=cv2.warpPerspective(dg,H1,(pw,ph)); mm=np.zeros(dg.shape,np.uint8); mm[int(y):int(y+h),int(x):int(x+w)]=255
        wm=cv2.dilate(cv2.warpPerspective(mm,H1,(pw,ph)),np.ones((15,15),np.uint8))
        try:
            cc,Wc=cv2.findTransformECC(gm(cv2.cvtColor(P,cv2.COLOR_BGR2GRAY)),gm(wd),np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),wm,1)
            Hc=np.linalg.inv(np.vstack([Wc,[0,0,1]]).astype(np.float64))
            if abs(Hc[0,2])<25 and abs(Hc[1,2])<25: H=np.diag([K,K,1.0])@Hc@H1; print(r,'ECC',round(cc,2),Hc[:2,2].round(1))
            else: print(r,'ECC jump ignored')
        except cv2.error: print(r,'ECC failed')
    m=np.zeros(D.shape[:2],np.uint8); m[int(y):int(y+h),int(x):int(x+w)]=255
    W=cv2.warpPerspective(D,H,(pw*K,ph*K),flags=cv2.INTER_AREA); M=cv2.warpPerspective(m,H,(pw*K,ph*K))
    sel=M>128; out[sel,:3]=W[sel,:3]; out[sel,3]=255
cv2.imwrite(V+f'over4/{j}.png',out)
Pi=Image.open(base).convert('RGBA'); Oi=Image.open(V+f'over4/{j}.png').convert('RGBA').resize(Pi.size,Image.LANCZOS); w2,h2=Pi.size
A=Pi.copy(); A.alpha_composite(Oi.crop((w2//2,0,w2,h2)),(w2//2,0))
B=Pi.copy(); o2=Oi.copy(); o2.putalpha(o2.split()[3].point(lambda v:int(v*0.55))); B.alpha_composite(o2)
s=Image.new('RGB',(2*w2+10,h2)); s.paste(A.convert('RGB'),(0,0)); s.paste(B.convert('RGB'),(w2+10,0)); s.thumbnail((1200,800)); s.save(V+f'prev/{j}o.png')
