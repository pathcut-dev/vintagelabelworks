# depink.py FILE: paint over leftover thin cut-line (pink) pixels inside an overlay with the colors around them
import sys,cv2,numpy as np
O=cv2.imread(sys.argv[1],-1); b,g,r=[O[:,:,i].astype(int) for i in range(3)]
pk=((r-g>25)&(b-g>15)&(r>120)&(O[:,:,3]>0)).astype(np.uint8)*255; pk=cv2.dilate(pk,np.ones((5,5),np.uint8))
O[:,:,:3]=cv2.inpaint(O[:,:,:3],pk,5,cv2.INPAINT_TELEA); cv2.imwrite(sys.argv[1],O); print(sys.argv[1],int(pk.sum()/255))
