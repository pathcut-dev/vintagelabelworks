# simfit.py OVERLAY_ORIG OVERLAY_STRAIGHT PHOTO OUT [PRINT_ORIG] : move/turn/size the straight overlay to fit the photo's edges best
# (keeps its shape); the same move is applied to the print layer (made from PRINT_ORIG via the M saved by undistort).
import sys,cv2,numpy as np
from scipy.optimize import minimize
so,ss,ph,out=sys.argv[1:5]
O=cv2.imread(ss,-1); P=cv2.imread(ph); h,w=O.shape[:2]; f=min(1.0,700/max(h,w))
Os=cv2.resize(O,None,fx=f,fy=f,interpolation=cv2.INTER_AREA); Ps=cv2.resize(P,(Os.shape[1],Os.shape[0]),interpolation=cv2.INTER_AREA)
def gm(x):
    x=cv2.GaussianBlur(x.astype(np.float32),(0,0),1.5); g=cv2.magnitude(cv2.Sobel(x,cv2.CV_32F,1,0),cv2.Sobel(x,cv2.CV_32F,0,1)); return g
pg=gm(cv2.createCLAHE(3.0,(8,8)).apply(cv2.cvtColor(Ps,cv2.COLOR_BGR2GRAY)))
a=Os[:,:,3:]/255.0; og=cv2.cvtColor((Os[:,:,:3]*a+128*(1-a)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
ys,xs=np.nonzero(Os[:,:,3]>128); cx,cy=xs.mean(),ys.mean(); sz=max(np.ptp(xs),np.ptp(ys))
def M(p):
    dx,dy,th,ls=p; s=np.exp(ls); c,sn=s*np.cos(th),s*np.sin(th)
    return np.float32([[c,-sn,cx-c*cx+sn*cy+dx],[sn,c,cy-sn*cx-c*cy+dy]])
def cost(p):
    Mm=M(p); g=cv2.warpAffine(og,Mm,(og.shape[1],og.shape[0]),borderValue=128); m=cv2.warpAffine((Os[:,:,3]>128).astype(np.uint8),Mm,(og.shape[1],og.shape[0]))
    m=cv2.erode(m,np.ones((5,5),np.uint8))>0
    if m.sum()<500: return 1
    return -np.corrcoef(gm(g)[m],pg[m])[0,1]
best=None
for st in [(0,0,0,0),(sz*.01,0,0,0),(-sz*.01,0,0,0),(0,sz*.01,0,0),(0,-sz*.01,0,0)]:
    r=minimize(cost,np.array(st,float),method='Nelder-Mead',options=dict(xatol=0.05,fatol=1e-4,maxiter=400,initial_simplex=np.array(st)+np.diag([sz*.02,sz*.02,0.02,0.02]).tolist()+[[0]*4] if False else None))
    if best is None or r.fun<best.fun: best=r
p=best.x; p0=-cost(np.zeros(4)); p1=-best.fun
Mf=M(p); Mf[:,2]/=f   # full res
print(f'start {p0:.3f} fitted {p1:.3f} move {p[0]/f:.1f},{p[1]/f:.1f} turn {np.degrees(p[2]):.2f} size {np.exp(p[3]):.4f}')
for src,dst in [(ss,out)]+([(sys.argv[5],out.replace('.png','-pr.png'))] if len(sys.argv)>5 else []):
    X=cv2.imread(src,-1); cv2.imwrite(dst,cv2.warpAffine(X,Mf,(X.shape[1],X.shape[0]),flags=cv2.INTER_CUBIC,borderValue=(0,0,0,0)))
