# print3.py JOB OLDBASE PRINTPHOTO HPRINT.json : the print photo laid into the old photo's frame, cut to the overlay -> over4/JOB-pr.png
import sys,cv2,numpy as np,json
j,old,pr,hp=sys.argv[1:5]
Ho=np.array(json.load(open(f'over4/{j}.H.json'))); Hp=np.array(json.load(open(hp)))
ov=cv2.imread(f'over4/{j}.png',-1); P=cv2.imread(pr)
H=np.diag([2,2,1.0])@Ho@np.linalg.inv(Hp)
W=cv2.warpPerspective(P,H,(ov.shape[1],ov.shape[0]),flags=cv2.INTER_CUBIC)
cv2.imwrite(f'over4/{j}-pr.png',np.dstack([W,ov[:,:,3]]))
