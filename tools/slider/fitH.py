# fitH.py DRAWING.png PHOTO OUT.json : drawing -> photo homography from matching details (SIFT), then edge fine-tune (ECC)
import sys,cv2,numpy as np,json
D=cv2.imread(sys.argv[1],-1); P=cv2.imread(sys.argv[2])
a=D[:,:,3:]/255.0; dg=cv2.cvtColor((D[:,:,:3]*a+255*(1-a)).astype(np.uint8),cv2.COLOR_BGR2GRAY); pg=cv2.cvtColor(P,cv2.COLOR_BGR2GRAY)
cl=cv2.createCLAHE(2.0,(8,8)); s=cv2.SIFT_create(8000)
kd,dd=s.detectAndCompute(dg,None); kp,dp=s.detectAndCompute(cl.apply(pg),None)
m=[x for x,y in cv2.BFMatcher().knnMatch(dd,dp,k=2) if x.distance<0.75*y.distance]
H,inl=cv2.findHomography(np.float32([kd[x.queryIdx].pt for x in m]),np.float32([kp[x.trainIdx].pt for x in m]),cv2.RANSAC,4)
print('matches',len(m),'inliers',int(inl.sum()))
def gm(x):
    x=cv2.GaussianBlur(x.astype(np.float32),(0,0),2); g=cv2.magnitude(cv2.Sobel(x,cv2.CV_32F,1,0),cv2.Sobel(x,cv2.CV_32F,0,1)); return g/(g.max()+1e-6)
ph,pw=pg.shape; wd=cv2.warpPerspective(dg,H,(pw,ph),borderValue=255); wm=cv2.erode(cv2.warpPerspective(np.full(dg.shape,255,np.uint8),H,(pw,ph)),np.ones((9,9),np.uint8))
try:
    cc,W=cv2.findTransformECC(gm(pg),gm(wd),np.eye(3,dtype=np.float32),cv2.MOTION_HOMOGRAPHY,(3,200,1e-6),wm,1); H=np.linalg.inv(W.astype(np.float64))@H; print('ECC',round(cc,3))
except cv2.error: print('ECC failed')
json.dump(H.tolist(),open(sys.argv[3],'w'))
