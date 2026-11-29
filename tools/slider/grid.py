# grid.py IMG OUT [step] [x0,y0,x1,y1]: image with a labelled grid (original pixel coords) for reading point positions
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED)
if im.ndim==3 and im.shape[2]==4:
    a=im[:,:,3:]/255.0; im=(im[:,:,:3]*a+255*(1-a)).astype(np.uint8)
st=int(sys.argv[3]) if len(sys.argv)>3 else 100
x0,y0=0,0
if len(sys.argv)>4:
    x0,y0,x1,y1=map(int,sys.argv[4].split(',')); im=im[y0:y1,x0:x1]
h,w=im.shape[:2]; s=max(1,1000/max(h,w)); im=cv2.resize(im,(int(w*s),int(h*s)))
for gx in range((x0//st)*st,x0+w+1,st):
    X=int((gx-x0)*s); cv2.line(im,(X,0),(X,im.shape[0]),(0,0,255) if gx%(st*5)==0 else (0,200,0),1); cv2.putText(im,str(gx),(X+2,12),0,0.4,(255,0,0),1)
for gy in range((y0//st)*st,y0+h+1,st):
    Y=int((gy-y0)*s); cv2.line(im,(0,Y),(im.shape[1],Y),(0,0,255) if gy%(st*5)==0 else (0,200,0),1); cv2.putText(im,str(gy),(2,Y-2),0,0.4,(255,0,0),1)
cv2.imwrite(sys.argv[2],im)
