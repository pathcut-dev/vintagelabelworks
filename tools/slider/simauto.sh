# simauto.sh JOB PHOTO MAT: automatic drawing->photo fit, move/turn/size only, then pointfit
J=$1; P=$2; M=$3; shift 3
python3 fitH.py drawT/$J.png $P over4/$J.auto.json >/dev/null
F=$(python3 -c "
import json,numpy as np,cv2
H=np.array(json.load(open('over4/$J.auto.json'))); h,w=cv2.imread('drawT/$J.png',-1).shape[:2]
g=np.float32([[x,y] for x in np.linspace(0,w,8) for y in np.linspace(0,h,8)])
q=cv2.perspectiveTransform(g.reshape(-1,1,2),H).reshape(-1,2); A,_=cv2.estimateAffinePartial2D(g,q)
c=np.float32([[0,0],[w,0],[0,h]]); d=cv2.transform(c.reshape(-1,1,2),A).reshape(-1,2)
print(';'.join(f'{a},{b}>{x:.2f},{y:.2f}' for (a,b),(x,y) in zip(c,d)))")
python3 pointfit.py $J $P $M "$F" >/dev/null; echo "$F" > over4/$J.fit
