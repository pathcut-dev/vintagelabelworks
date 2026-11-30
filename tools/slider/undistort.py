# undistort.py OUTDIR [apply]: for every slider, find how the drawing was placed on the photo (drawing -> overlay, SIFT),
# compare with the closest "move, turn and size only" placement, and report how far apart they are (as % of label size).
# With apply: writes OUTDIR/<key>.png (overlay re-placed move/turn/size only) and OUTDIR/<key>-pr.png (same for the print layer).
import sys,json,cv2,numpy as np,os
OUT=sys.argv[1]; APPLY=len(sys.argv)>2; ONLY=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
R='/home/user/vintagelabelworks/'; sift=cv2.SIFT_create(8000); bf=cv2.BFMatcher(); res=[]
def gray(X):
    if X.ndim==3 and X.shape[2]==4: a=X[:,:,3:]/255.0; X=(X[:,:,:3]*a+255*(1-a)).astype(np.uint8)
    return cv2.cvtColor(X,cv2.COLOR_BGR2GRAY)
for l in open(R+'assets/js/data.js'):
    l=l.strip().rstrip(',')
    if not l.startswith('{"id"'): continue
    d=json.loads(l)
    if not d.get('drawing') or not os.path.exists(R+d['drawing']): continue
    sl=d.get('overlays') or ([{'on':d.get('overlayOn') or d.get('before'),'overlay':d['overlay']}] if d.get('overlay') else [])
    Dimg=cv2.imread(R+d['drawing']); dg=gray(Dimg)
    for k,s in enumerate(sl):
        key=d['id']+('' if len(sl)==1 else f'.{k}')
        if ONLY and key not in ONLY: continue
        O=cv2.imread(R+s['overlay'],-1)
        if O is None or O.shape[2]<4: continue
        og=gray(O); mk=(O[:,:,3]>128).astype(np.uint8)*255
        best=None
        for inv in (0,1):
            g=255-dg if inv else dg
            kd,ddd=sift.detectAndCompute(g,None); ko,do=sift.detectAndCompute(og,mk)
            if ddd is None or do is None: continue
            m=[x for x,y in bf.knnMatch(ddd,do,k=2) if x.distance<0.7*y.distance]
            if len(m)<15: continue
            A=np.float32([kd[x.queryIdx].pt for x in m]); B=np.float32([ko[x.trainIdx].pt for x in m])
            H,inl=cv2.findHomography(A,B,cv2.RANSAC,4)
            if H is not None and (best is None or inl.sum()>best[0]): best=(int(inl.sum()),H,A[inl.ravel()>0],B[inl.ravel()>0])
        if not best or best[0]<20: res.append((key,None)); continue
        n,H,A,B=best
        # the drawing area actually used: the overlay's outline mapped back into the drawing
        ys,xs=np.nonzero(mk); pts=np.float32(np.stack([xs,ys],1)[::max(1,len(xs)//4000)]).reshape(-1,1,2)
        dp=cv2.perspectiveTransform(pts,np.linalg.inv(H)).reshape(-1,2); op=pts.reshape(-1,2)
        Sm,_=cv2.estimateAffinePartial2D(dp,op,method=cv2.LMEDS)
        if Sm is None: res.append((key,None)); continue
        dev=np.linalg.norm(cv2.transform(dp.reshape(-1,1,2),Sm).reshape(-1,2)-op,axis=1)
        diag=np.hypot(xs.max()-xs.min(),ys.max()-ys.min()); pct=100*np.percentile(dev,95)/diag
        res.append((key,round(float(pct),2),n)); print(key,round(float(pct),2),n,flush=True)
        if APPLY:
            Sh=np.vstack([Sm,[0,0,1]]); M=Sh@np.linalg.inv(H)   # overlay px -> new overlay px
            for src,dst in [(s['overlay'],f'{OUT}/{key}.png'),(s.get('print3'),f'{OUT}/{key}-pr.png')]:
                if not src: continue
                X=cv2.imread(R+src,-1); Y=cv2.warpPerspective(X,M,(X.shape[1],X.shape[0]),flags=cv2.INTER_CUBIC,borderValue=(0,0,0,0)); cv2.imwrite(dst,Y)
json.dump(res,open(f'{OUT}/dist.json','w'))
