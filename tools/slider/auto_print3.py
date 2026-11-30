# auto_print3.py OUTDIR: for every slider on an old photo, find the photo of the new print that matches its overlay best
# (SIFT + straight homography + edge fine-tune), lay it into the old photo's frame cut to the overlay -> OUTDIR/<key>.png
# and OUTDIR/list.json [{key, job, slot, print, inliers, ecc}]
import sys,json,cv2,numpy as np,os
OUT=sys.argv[1]; R='/home/user/vintagelabelworks/'
OLDON={"p052","p178","p074","p039","p041","p022","p003","p062","p110","p153","p200","p020","p070b","p070c","p070d","p070e"}
sift=cv2.SIFT_create(6000); cl=cv2.createCLAHE(2.0,(8,8)); bf=cv2.BFMatcher()
def gm(x):
    x=cv2.GaussianBlur(x.astype(np.float32),(0,0),2); g=cv2.magnitude(cv2.Sobel(x,cv2.CV_32F,1,0),cv2.Sobel(x,cv2.CV_32F,0,1)); return g/(g.max()+1e-6)
res=[]
for l in open(R+'assets/js/data.js'):
    l=l.strip().rstrip(',')
    if not l.startswith('{"id"'): continue
    d=json.loads(l)
    if d.get('overlays'): sl=d['overlays']
    elif d.get('overlay'): sl=[{'on':d.get('overlayOn') or d.get('before'),'overlay':d['overlay']}]
    else: continue
    for k,s in enumerate(sl):
        if s.get('print3') or not s.get('on'): continue
        on=s['on']; is_old = (on==d.get('before')) or (d['id'] in OLDON) or ('/sl/' in on and not d.get('overlayOn')) or (d.get('overlays') and not s.get('print'))
        if d.get('overlayOn') and d['id'] not in OLDON: is_old=False
        if not is_old: continue
        O=cv2.imread(R+s['overlay'],-1)
        if O is None or O.ndim<3 or O.shape[2]<4: continue
        a=O[:,:,3:]/255.0; og=cv2.cvtColor((O[:,:,:3]*a+255*(1-a)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
        sc=min(1.0,1600/max(og.shape)); ogs=cv2.resize(og,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); ms=cv2.resize(O[:,:,3],None,fx=sc,fy=sc)
        ko,do=sift.detectAndCompute(ogs,(ms>128).astype(np.uint8)*255)
        if do is None: continue
        best=None
        for ph in [d.get('after')]+(d.get('more') or []):
            if not ph or ph==on or not os.path.exists(R+ph): continue
            P=cv2.imread(R+ph); pg=cl.apply(cv2.cvtColor(P,cv2.COLOR_BGR2GRAY))
            kp,dp=sift.detectAndCompute(pg,None)
            if dp is None or len(kp)<10: continue
            m=[x for x,y in bf.knnMatch(dp,do,k=2) if x.distance<0.75*y.distance]
            if len(m)<12: continue
            H,inl=cv2.findHomography(np.float32([kp[x.queryIdx].pt for x in m]),np.float32([ko[x.trainIdx].pt for x in m]),cv2.RANSAC,4)
            if H is None: continue
            n=int(inl.sum())
            if best is None or n>best[0]: best=(n,ph,H,P)
        if not best: continue
        n,ph,H,P=best; Hs=np.diag([1/sc,1/sc,1.0])@H   # print px -> overlay px
        W=cv2.warpPerspective(P,Hs,(O.shape[1],O.shape[0]),flags=cv2.INTER_CUBIC)
        # edge fine-tune (straight only)
        cc=0
        try:
            m=cv2.erode((O[:,:,3]>128).astype(np.uint8)*255,np.ones((15,15),np.uint8)); f=0.5
            sm=lambda x:cv2.resize(x,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
            cc,Wc=cv2.findTransformECC(sm(gm(og)),sm(gm(cv2.cvtColor(W,cv2.COLOR_BGR2GRAY))),np.eye(3,dtype=np.float32),cv2.MOTION_HOMOGRAPHY,(3,200,1e-6),sm(m),1)
            Sf=np.diag([f,f,1.0]); W=cv2.warpPerspective(W,np.linalg.inv(Sf)@Wc.astype(np.float64)@Sf,(O.shape[1],O.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
        except cv2.error: pass
        key=d['id']+('' if len(sl)==1 else f'.{k}')
        cv2.imwrite(f'{OUT}/{key}.png',np.dstack([W,O[:,:,3]]))
        res.append({'key':key,'job':d['id'],'slot':k,'n':len(sl),'print':ph,'inliers':n,'ecc':round(float(cc),3),'on':on,'overlay':s['overlay']})
        print(key,n,round(float(cc),3),ph,flush=True)
json.dump(res,open(f'{OUT}/list.json','w'),indent=0)
