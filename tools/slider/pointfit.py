# pointfit.py JOB BASE MAT "dx,dy>px,py;..."  (3 pairs: affine; 4: perspective) drawing px -> photo px. Mask = inside cut line.
# CUTMIN=0.1: accept a cut line enclosing less of the drawing's box (curved labels; default 0.3)
import cv2,numpy as np,sys,os
from PIL import Image
V='/home/user/vintagelabelworks/tools/slider/'
j,base,mat=sys.argv[1:4]; pairs=[[list(map(float,s.split(','))) for s in p.split('>')] for p in sys.argv[4].split(';')]
src=np.float32([p[0] for p in pairs]); dst=np.float32([p[1] for p in pairs])
P=cv2.imread(base); ph,pw=P.shape[:2]; K=2
D=cv2.imread(V+f'drawT/{j}.png',cv2.IMREAD_UNCHANGED); h,w=D.shape[:2]; a=D[:,:,3]
H=cv2.getAffineTransform(src,dst) if len(pairs)==3 else (cv2.getPerspectiveTransform(src,dst) if len(pairs)==4 else cv2.findHomography(src,dst,0)[0])
if H.shape[0]==2: H=np.vstack([H,[0,0,1]])
import os
if os.environ.get('REFINE'):   # fine-tune: match the drawing's edges to the photo's (ECC), starting from the hand points
  def gm(x):
    x=cv2.GaussianBlur(x.astype(np.float32),(0,0),float(os.environ.get('BLUR','2'))); gx=cv2.Sobel(x,cv2.CV_32F,1,0); gy=cv2.Sobel(x,cv2.CV_32F,0,1); m=cv2.magnitude(gx,gy); return m/(m.max()+1e-6)
  Dw=D[:,:,:3].astype(np.float32)*(D[:,:,3:]/255.0)+255*(1-D[:,:,3:]/255.0); dg=cv2.cvtColor(Dw.astype(np.uint8),cv2.COLOR_BGR2GRAY)
  wd=cv2.warpPerspective(dg,H,(pw,ph),borderValue=255); wm=cv2.warpPerspective(np.full(dg.shape,255,np.uint8),H,(pw,ph))
  wm=cv2.erode(wm,np.ones((9,9),np.uint8))
  pg=cv2.cvtColor(cv2.imread(base),cv2.COLOR_BGR2GRAY)
  Wc=np.eye(3,dtype=np.float32)
  mt=cv2.MOTION_AFFINE if os.environ.get('REFINE')=='affine' else cv2.MOTION_HOMOGRAPHY
  if mt==cv2.MOTION_AFFINE: Wc=Wc[:2]
  try:
    cc,Wc=cv2.findTransformECC(gm(pg),gm(wd),Wc,mt,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6),wm,1)
    if Wc.shape[0]==2: Wc=np.vstack([Wc,[0,0,1]])
    H=np.linalg.inv(Wc.astype(np.float64))@H; print('ECC',round(cc,3)); print('H',H.tolist())
  except cv2.error as e: print('ECC failed',e)
import json as _js; _js.dump(np.asarray(H).tolist(),open(V+f'over4/{j}.H.json','w'))
HK=np.diag([K,K,1.0])@H
b,g,r=[D[:,:,i].astype(int) for i in range(3)]; pk=(r>150)&(g<110)&(b>80)&(b>0.4*r)&(a>40)
if os.environ.get('PINKLOOSE'): pk=pk|((r>200)&(g<40)&(b>35)&(a>40))   # thin cut line over red ink, blended
_ck=int(os.environ.get('CUTCLOSE','7'))   # bigger closes gaps in a broken cut line
cs,_=cv2.findContours(cv2.morphologyEx(pk.astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((_ck,_ck),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
inside=np.zeros((h,w),np.uint8)
if cs and cv2.contourArea(max(cs,key=cv2.contourArea))>float(os.environ.get('CUTMIN','0.3'))*h*w: cv2.drawContours(inside,[max(cs,key=cv2.contourArea)],-1,255,-1); inside=cv2.erode(inside,np.ones((3,3),np.uint8))
else:
  ys,xs=np.nonzero((a>100)&~pk); cv2.fillPoly(inside,[cv2.convexHull(np.stack([xs,ys],1).astype(np.int32))],255)
if os.environ.get('RIMFROMRED'):   # cut line too broken to trace: the label is the red ink grown outward by N drawing px (its bare rim)
  _red=((r-g>100)&(b<90)&(a>200)).astype(np.uint8)*255; _red=cv2.morphologyEx(_red,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8))
  _cs,_=cv2.findContours(_red,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); inside=np.zeros((h,w),np.uint8); cv2.drawContours(inside,[max(_cs,key=cv2.contourArea)],-1,255,-1)
  _n=int(os.environ['RIMFROMRED']); inside=cv2.dilate(inside,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*_n+1,2*_n+1)))
if os.environ.get('CUTWHITE'):   # cut line drawn as a white outline: the label is what lies inside it
  wl=((D[:,:,:3].min(2)>225)&(a>100)).astype(np.uint8)*255; wl=cv2.morphologyEx(wl,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
  cw,_=cv2.findContours(wl,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); inside=np.zeros((h,w),np.uint8); cv2.drawContours(inside,[max(cw,key=cv2.contourArea)],-1,255,-1)
  inside=cv2.erode(inside,np.ones((5,5),np.uint8))
if os.environ.get('ALPHAINSIDE'): inside=(a>128).astype(np.uint8)*255   # the drawing's own alpha is the label outline
# holes: small closed cut-line rings inside the label stay open
pkm=pk.astype(np.uint8)*255; hs,_=cv2.findContours(pkm,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
for c in (hs if not os.environ.get('NOHOLES') else []):
  ar=cv2.contourArea(c); pe=cv2.arcLength(c,True)
  if 200<ar<0.05*h*w and 4*np.pi*ar/(pe*pe+1e-6)>0.7: cv2.drawContours(inside,[c],-1,0,-1); cv2.drawContours(inside,[c],-1,0,3)
  elif os.environ.get('ARCHOLES') and len(c)>20:   # hole line only partly visible: fit a circle to the arc
    x,y,ww,hh=cv2.boundingRect(c)
    if 30<ww<300 and 20<hh<300:
      (cx,cy),(ea,eb),_=cv2.fitEllipse(c); rr=(ea+eb)/4
      if 0.4*ww<rr<0.7*ww: cv2.circle(inside,(int(cx),int(cy)),int(rr+1),0,-1)
for r in filter(None,os.environ.get('CLEAR','').split(';')):   # drawing areas left open (part not in the drawing, e.g. a printed picture)
  x0,y0,x1,y1=map(int,r.split(',')); inside[y0:y1,x0:x1]=0
for r in filter(None,os.environ.get('BARE','').split(';')):   # drawing areas shown as bare material (e.g. a window left unprinted)
  x0,y0,x1,y1=map(int,r.split(',')); D[y0:y1,x0:x1,3]=0
if os.environ.get('BARECOLOR'):   # this color in the file stands for the bare material (b,g,r)
  bc=np.array(list(map(int,os.environ['BARECOLOR'].split(','))));  D[(np.abs(D[:,:,:3].astype(int)-bc).sum(2)<60),3]=0
if os.environ.get('TPS'):   # bent label: smooth bend through all the point pairs (thin plate), photo px -> drawing px
  from scipy.interpolate import RBFInterpolator
  rb=RBFInterpolator(dst.astype(np.float64)*K,src.astype(np.float64),kernel='thin_plate_spline',smoothing=float(os.environ.get('TPS')) if os.environ.get('TPS')!='1' else 0)
  gy,gx=np.mgrid[0:ph*K:8,0:pw*K:8]; pts=np.stack([gx.ravel(),gy.ravel()],1).astype(np.float64)
  mp=rb(pts).astype(np.float32).reshape(gy.shape+(2,))
  mp=cv2.resize(mp,(pw*K,ph*K),interpolation=cv2.INTER_LINEAR)
  W=cv2.remap(D,mp[...,0],mp[...,1],cv2.INTER_LINEAR,borderValue=(0,0,0,0)); M=cv2.remap(inside,mp[...,0],mp[...,1],cv2.INTER_NEAREST,borderValue=0)
else:
  W=cv2.warpPerspective(D,HK,(pw*K,ph*K),flags=cv2.INTER_AREA); M=cv2.warpPerspective(inside,HK,(pw*K,ph*K))
if os.environ.get('FLOW'):   # fine-tune a bent label: smooth local shift of the drawing onto the photo's own lines (optical flow)
  wa=W[:,:,3:]/255.0; wg=cv2.cvtColor((W[:,:,:3]*wa+255*(1-wa)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
  pg=cv2.resize(cv2.cvtColor(cv2.imread(base),cv2.COLOR_BGR2GRAY),(pw*K,ph*K),interpolation=cv2.INTER_CUBIC)
  pg=cv2.createCLAHE(3.0,(8,8)).apply(pg); wg=cv2.createCLAHE(3.0,(8,8)).apply(wg)
  fl=cv2.calcOpticalFlowFarneback(pg,wg,None,0.5,4,int(os.environ.get('FLOW')),5,7,1.5,0)
  sg=float(os.environ.get('FLOWS','25')); fl[...,0]=cv2.GaussianBlur(fl[...,0],(0,0),sg); fl[...,1]=cv2.GaussianBlur(fl[...,1],(0,0),sg)
  if os.environ.get('FLOWEDGE'):   # keep the outer edge straight: no local bend near the label's edge
    dt=cv2.distanceTransform((M>0).astype(np.uint8),cv2.DIST_L2,5); wt=np.clip(dt/float(os.environ['FLOWEDGE']),0,1)
    fl*=wt[...,None]
  print('flow max',np.abs(fl).max())
  yy,xx=np.mgrid[0:ph*K,0:pw*K].astype(np.float32); mx_=xx+fl[...,0]; my_=yy+fl[...,1]
  W=cv2.remap(W,mx_,my_,cv2.INTER_LINEAR,borderValue=(0,0,0,0)); M=cv2.remap(M,mx_,my_,cv2.INTER_NEAREST,borderValue=0)
base_c={'white':(255,255,255),'silver':(200,200,198),'gold':(70,165,205),'yellow':(25,215,250)}[mat]
S=np.full((ph*K,pw*K,3),base_c,np.float32)
al=W[:,:,3:]/255.0; Dc=W[:,:,:3].astype(np.float32)
if mat not in ('white',) and not os.environ.get('KEEPWHITE'):
  mn=Dc.min(2); mx=Dc.max(2); al=al*(1-(np.clip((mn-200)/40,0,1)*(mx-mn<25))[...,None])
rgb=(Dc*al+S*(1-al)).astype(np.uint8); out=cv2.cvtColor(rgb,cv2.COLOR_BGR2BGRA); out[:,:,3]=M
bb,gg,rr=[out[:,:,k].astype(int) for k in range(3)]; out[:,:,3][cv2.dilate(((rr>150)&(gg<110)&(bb>80)&(bb>0.4*rr)).astype(np.uint8),np.ones((3,3),np.uint8))>0]=0
if os.environ.get('INKONLY'):   # stencil / paint: only the drawing's ink shows, in this color (b,g,r); the rest stays clear
  ink=(255-cv2.cvtColor(W[:,:,:3],cv2.COLOR_BGR2GRAY)).astype(np.float32)*(W[:,:,3]/255.0)
  out=np.zeros_like(out); out[:,:,:3]=tuple(map(int,os.environ['INKONLY'].split(','))); out[:,:,3]=np.clip(ink,0,255).astype(np.uint8)
if os.environ.get('ALPHAMASK'): out[:,:,3]=np.minimum(out[:,:,3],W[:,:,3])   # cut-out letters: only the drawing itself shows
if os.environ.get('ERODE'): out[:,:,3]=cv2.erode(out[:,:,3],np.ones((int(os.environ['ERODE']),)*2,np.uint8))   # pull the edge in off a faint cut line
cv2.imwrite(V+f'over4/{j}.png',out)
Pi=Image.open(base).convert('RGBA'); Oi=Image.open(V+f'over4/{j}.png').convert('RGBA').resize(Pi.size,Image.LANCZOS); w2,h2=Pi.size
A=Pi.copy(); A.alpha_composite(Oi.crop((w2//2,0,w2,h2)),(w2//2,0))
B=Pi.copy(); o2=Oi.copy(); o2.putalpha(o2.split()[3].point(lambda v:int(v*0.55))); B.alpha_composite(o2)
s=Image.new('RGB',(2*w2+10,h2)); s.paste(A.convert('RGB'),(0,0)); s.paste(B.convert('RGB'),(w2+10,0)); s.thumbnail((1200,560)); s.save(V+f'prev/{j}o.png')
