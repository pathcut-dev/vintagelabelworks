# print_ov.py OVERLAY PRINTPHOTO OUT [x0,y0,x1,y1]: lay the print photo onto an existing overlay (matched to the overlay itself), straight
import sys,cv2,numpy as np
O=cv2.imread(sys.argv[1],-1); P=cv2.imread(sys.argv[2])
if len(sys.argv)>4: x0,y0,x1,y1=map(int,sys.argv[4].split(',')); P=P[y0:y1,x0:x1]
a=O[:,:,3:]/255.0; og=cv2.cvtColor((O[:,:,:3]*a+255*(1-a)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
cl=cv2.createCLAHE(2.0,(8,8)); s=cv2.SIFT_create(8000)
ko,do=s.detectAndCompute(cl.apply(og),(O[:,:,3]>128).astype(np.uint8)*255); kp,dp=s.detectAndCompute(cl.apply(cv2.cvtColor(P,cv2.COLOR_BGR2GRAY)),None)
m=[x for x,y in cv2.BFMatcher().knnMatch(dp,do,k=2) if x.distance<0.8*y.distance]
H,inl=cv2.findHomography(np.float32([kp[x.queryIdx].pt for x in m]),np.float32([ko[x.trainIdx].pt for x in m]),cv2.RANSAC,6)
print('matches',len(m),'inliers',int(inl.sum()))
W=cv2.warpPerspective(P,H,(O.shape[1],O.shape[0]),flags=cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[3],np.dstack([W,O[:,:,3]]))
