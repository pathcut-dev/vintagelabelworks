# refine_ov.py OVERLAY PHOTO OUT [flow]: nudge an existing overlay (already in the photo's frame) onto the photo:
# whole-label correction (ECC homography on edges), then optional gentle local bend (optical flow, faded at the edge).
# Prints the edge match before and after; writes OUT only if it got better.
import sys,cv2,numpy as np
ov,ph,out=sys.argv[1:4]; flow=len(sys.argv)>4 and sys.argv[4]=='flow'
O=cv2.imread(ov,-1); P=cv2.imread(ph); H0,W0=O.shape[:2]
Pb=cv2.resize(P,(W0,H0),interpolation=cv2.INTER_CUBIC)
def gray(X):
    a=X[:,:,3:]/255.0; return cv2.cvtColor((X[:,:,:3]*a+128*(1-a)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
def gm(x,s=2):
    x=cv2.GaussianBlur(x.astype(np.float32),(0,0),s); g=cv2.magnitude(cv2.Sobel(x,cv2.CV_32F,1,0),cv2.Sobel(x,cv2.CV_32F,0,1)); return g/(g.max()+1e-6)
pg=cv2.createCLAHE(3.0,(8,8)).apply(cv2.cvtColor(Pb,cv2.COLOR_BGR2GRAY))
def score(X):
    m=cv2.erode((X[:,:,3]>128).astype(np.uint8),np.ones((9,9),np.uint8))>0
    return np.corrcoef(gm(gray(X))[m],gm(pg)[m])[0,1]
s0=score(O); best=O
sc=0.5; small=lambda x:cv2.resize(x,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
m=cv2.erode((O[:,:,3]>128).astype(np.uint8)*255,np.ones((15,15),np.uint8))
try:
    cc,Wc=cv2.findTransformECC(small(gm(pg,3)),small(gm(gray(O),3)),np.eye(3,dtype=np.float32),cv2.MOTION_HOMOGRAPHY,(3,300,1e-7),small(m),1)
    S=np.diag([sc,sc,1.0]); Hc=np.linalg.inv(S)@Wc.astype(np.float64)@S
    O1=cv2.warpPerspective(O,np.linalg.inv(Hc),(W0,H0),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    s1=score(O1)
    if s1>s0: best,s0b=O1,s1
    else: s0b=s0
except cv2.error: s1=None; s0b=s0
s2=None
if flow:
    g1=gray(best); g1=cv2.createCLAHE(3.0,(8,8)).apply(g1)
    fl=cv2.calcOpticalFlowFarneback(pg,g1,None,0.5,4,21,5,7,1.5,0)
    for k in range(2): fl[...,k]=cv2.GaussianBlur(fl[...,k],(0,0),15)
    dt=cv2.distanceTransform((best[:,:,3]>0).astype(np.uint8),cv2.DIST_L2,5); fl*=np.clip(dt/60,0,1)[...,None]
    yy,xx=np.mgrid[0:H0,0:W0].astype(np.float32)
    O2=cv2.remap(best,xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR,borderValue=(0,0,0,0)); s2=score(O2)
    if s2>s0b+0.01: best=O2
print(f'before {s0:.3f} ecc {s1 if s1 is None else round(s1,3)} flow {s2 if s2 is None else round(s2,3)}')
cv2.imwrite(out,best)
