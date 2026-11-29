# Flat scans: start from the current overlay's fit, then search size + ECC (move/turn only) on edge maps.
import cv2,numpy as np,sys,json
V='/tmp/claude-0/-home-user-Design/5faa9533-746d-59bf-90d9-bd9ae018b784/scratchpad/vec/'
def emap(g):
    g=cv2.GaussianBlur(g,(3,3),0); gx=cv2.Sobel(g,cv2.CV_32F,1,0); gy=cv2.Sobel(g,cv2.CV_32F,0,1)
    m=cv2.magnitude(gx,gy); m/=m.max()+1e-6; return cv2.GaussianBlur(m,(0,0),2)
for j in sys.argv[1:]:
    P=cv2.imread(f'images/work/{j}-old.jpg'); ph,pw=P.shape[:2]
    O=cv2.imread(V+f'over4/{j}.png',cv2.IMREAD_UNCHANGED); O=cv2.resize(O,(pw,ph),interpolation=cv2.INTER_AREA)
    a=O[:,:,3:]/255.0; ink=(O[:,:,:3]*a+255*(1-a)).astype(np.uint8)
    ep=emap(cv2.cvtColor(P,cv2.COLOR_BGR2GRAY).astype(np.float32)); ed=emap(cv2.cvtColor(ink,cv2.COLOR_BGR2GRAY).astype(np.float32))
    c=np.array([pw/2,ph/2]); best=None
    for sc in np.arange(0.92,1.085,0.01):
        S=cv2.getRotationMatrix2D(tuple(c),0,sc); S=np.vstack([S,[0,0,1]]).astype(np.float32)
        W0=cv2.warpPerspective(ed,S,(pw,ph))
        try:
            cc,Wm=cv2.findTransformECC(ep,W0,np.eye(2,3,dtype=np.float32),cv2.MOTION_EUCLIDEAN,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,100,1e-6),None,5)
        except cv2.error: continue
        T=np.linalg.inv(np.vstack([Wm,[0,0,1]]))@S
        if best is None or cc>best[0]: best=(cc,sc,T)
    cc,sc,T=best; print(j,'cc',round(cc,3),'scale',round(sc,2),'shift',np.round(T[:2,2]-(np.eye(2)*1-0)@[0,0],1))
    K=2; TK=np.diag([K,K,1.0])@T@np.diag([1/K,1/K,1.0])
    O2=cv2.imread(V+f'over4/{j}.png',cv2.IMREAD_UNCHANGED)
    O3=cv2.warpPerspective(O2,TK.astype(np.float64),(O2.shape[1],O2.shape[0]),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    cv2.imwrite(V+f'over4/{j}.png',O3)
