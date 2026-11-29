# print2old.py JOB OLDPHOTO PRINTPHOTO "drawing>old pairs" "H drawing->print (json)": the print photo laid into the old photo's frame,
# cut to the label (alpha of over4/JOB.png) -> over4/JOB-pr.png (2x, like the overlays): the third layer of the 3-level slider
import sys,cv2,numpy as np,json
j,old,pr,pairs,hp=sys.argv[1:6]
pp=[[list(map(float,s.split(','))) for s in p.split('>')] for p in pairs.split(';')]
Ho,_=cv2.findHomography(np.float32([p[0] for p in pp]),np.float32([p[1] for p in pp]),0)
Hp=np.array(json.loads(hp)); H=np.diag([2,2,1.0])@Ho@np.linalg.inv(Hp)
O=cv2.imread(old); P=cv2.imread(pr); ov=cv2.imread(f'over4/{j}.png',-1)
W=cv2.warpPerspective(P,H,(ov.shape[1],ov.shape[0]),flags=cv2.INTER_CUBIC)
out=np.dstack([W,ov[:,:,3]]); cv2.imwrite(f'over4/{j}-pr.png',out)
