# hfit.sh JOB PHOTO MAT [extra env]: automatic drawing->photo fit (fitH.py), then pointfit from the 4 corners it gives
J=$1; P=$2; M=$3
python3 fitH.py drawT/$J.png $P over4/$J.auto.json >/dev/null
F=$(python3 -c "
import json,numpy as np,cv2
H=np.array(json.load(open('over4/$J.auto.json'))); h,w=cv2.imread('drawT/$J.png',-1).shape[:2]
c=np.float32([[0,0],[w,0],[w,h],[0,h]]).reshape(-1,1,2); q=cv2.perspectiveTransform(c,H).reshape(-1,2)
print(';'.join(f'{a},{b}>{x:.2f},{y:.2f}' for (a,b),(x,y) in zip(c.reshape(-1,2),q)))")
python3 pointfit.py $J $P $M "$F" >/dev/null; echo "$J $P $M \"$F\""
