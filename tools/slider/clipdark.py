# clipdark.py IN OUT: clip an overlay to the outer edge of its dark border (labels whose edge steps in, e.g. Tap Drill Sizes)
import sys,cv2,numpy as np
O=cv2.imread(sys.argv[1],-1); dk=((O[:,:,:3].max(2)<70)&(O[:,:,3]>200)).astype(np.uint8)*255
dk=cv2.morphologyEx(dk,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
cs,_=cv2.findContours(dk,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea)
M=np.zeros(dk.shape,np.uint8); cv2.drawContours(M,[c],-1,255,-1)
print('kept',round(M.sum()/255/(O[:,:,3]>0).sum(),3)); O[:,:,3]=np.minimum(O[:,:,3],M); cv2.imwrite(sys.argv[2],O)
