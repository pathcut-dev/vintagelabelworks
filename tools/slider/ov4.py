# Align each drawing to its old label photo: overall tilt (homography) from matching details, then a gentle
# local bend (smoothed from the details that still disagree), so the drawing sits on the label edge to edge.
import cv2,numpy as np,json,sys
from scipy.interpolate import RBFInterpolator
V='/tmp/claude-0/-home-user-Design/5faa9533-746d-59bf-90d9-bd9ae018b784/scratchpad/vec/'
J={j['id']:j for j in json.load(open(V+'gallery/jobs.json'))}
jobs=sys.argv[1:] or [m['job'] for m in json.load(open(V+'finalT.json'))]
MAT={'p078':'white','p054':'gold','p095':'white','p123':'white','p139':'white','p159':'white','p129':'white','p142':'white','p052':'gold','p058':'white','p126':'white','p168':'white','p173':'white','p016':'white','p120':'gold','p057':'gold','p097':'white','p187':'white','p188':'gold','p190':'white','p048b':'white','p007c':'white','p007a':'white','p007b':'white','p009':'gold','p014':'gold','p183':'white','p015':'white','p165':'gold','p148':'yellow','p141':'gold','p103':'gold','p104':'cream','p157':'white','p071':'white','p183':'white','p151':'white','p047':'white','p163':'white'}; HOLES={}; CLEARFILM={'p079','p174'}; LOWN={'p075'}; HULLFILL={'p050','p090','p105','p140'}; NOCUT={'p050'}; CUTOK=set(); FORCEH={'p041':[[0.6506,0,9.77],[0,0.6655,10.5],[0,0,1]],'p107':[[0.6925,0,22],[0,0.6995,30],[0,0,1]],'p068':[[0.45385850903137964, 0.0022317850381931956, 42.0], [0.003096789718075286, 0.4476438058253102, 106.0], [8.173462065450544e-06, 6.462849301239513e-06, 1.0]],'p050':[[0.662,0,-33.6],[0,0.662,21.5],[0,0,1]]}; SOLID=set(); QUAD=set(); FELL=set(); NOFLAT={'p068','p067','p161'}; HOLEJOBS={'p041','p107','p023','p148'}; FLAT={'p007a','p009','p022','p153p','gj010','p041','p047','p050','p090','p023','p043','p172'}; BASE={'p154':'images/work/sl/p154.jpg','p178':'images/work/sl/p178.jpg','p155':'images/work/sl/p155.jpg','p078':'images/work/sl/p078.jpg','p020':'images/work/sl/p020.jpg','p054':'images/work/sl/p054.jpg','p070':'images/work/sl/p070.jpg','p095':'images/work/sl/p095.jpg','p123':'images/work/sl/p123.jpg','p139':'images/work/sl/p139.jpg','p159':'images/work/sl/p159.jpg','p162':'images/work/sl/p162.jpg','p167':'images/work/sl/p167.jpg','p092a':'images/work/sl/p092a.jpg','p108':'images/work/sl/p108.jpg','p121':'images/work/sl/p121.jpg','p129':'images/work/sl/p129.jpg','p142':'images/work/sl/p142.jpg','p028':'images/work/sl/p028.jpg','p052':'images/work/sl/p052.jpg','p058':'images/work/sl/p058.jpg','p060':'images/work/sl/p060.jpg','p126':'images/work/sl/p126.jpg','p150':'images/work/sl/p150.jpg','p168':'images/work/sl/p168.jpg','p173':'images/work/sl/p173.jpg','p180':'images/work/sl/p180.jpg','p051':'images/work/sl/p051.jpg','p016':'images/work/sl/p016.jpg','p040':'images/work/sl/p040.jpg','p073':'images/work/sl/p073.jpg','p118':'images/work/sl/p118.jpg','p120':'images/work/sl/p120.jpg','p006':'images/work/sl/p006.jpg','p021':'images/work/sl/p021.jpg','p037':'images/work/sl/p037.jpg','p057':'images/work/sl/p057.jpg','p072':'images/work/sl/p072.jpg','p097':'images/work/sl/p097.jpg','p100':'images/work/sl/p100.jpg','p106':'images/work/sl/p106.jpg','p131':'images/work/sl/p131.jpg','p187':'images/work/sl/p187.jpg','p188':'images/work/sl/p188.jpg','p190':'images/work/sl/p190.jpg','p194':'images/work/sl/p194.jpg','gj011':'images/work/sl/gj011.jpg','gj014':'images/work/sl/gj014.jpg','gj015':'images/work/sl/gj015.jpg','gj016':'images/work/sl/gj016.jpg','gj009':'images/work/sl/gj009.jpg','p048b':'images/work/p048-2.jpg','p007c':'images/work/p007-new.jpg','p074':'images/work/p074-4.jpg','p039':'images/work/p039-2.jpg','p007a':'images/work/p007-part1.jpg','p007b':'images/work/p007-part2.jpg','p009':'images/work/p009-print.jpg','p110':'images/work/p110-plate.jpg','p062':'images/work/p062-plate.jpg','p022':'images/work/p022-orig-plate.jpg','p003':'images/work/p003-orig-plate.jpg','p153p':'images/work/p153-plate.jpg','gj010':'images/work/gj010-new.jpg','p041':'images/work/p041-old.jpg','p079':'images/work/p079-new.jpg','p109':'images/work/p109-print.jpg','p172':'images/work/p172-new.jpg'}; SIM=set()
sift=cv2.SIFT_create(10000); clahe=cv2.createCLAHE(3.0,(8,8)); res={}
def label(job):
    D=cv2.imread(V+f'drawT/{job}.png',cv2.IMREAD_UNCHANGED)
    if job=='p081': D=cv2.rotate(D,cv2.ROTATE_180)
    a=D[:,:,3]; hull=cv2.convexHull(cv2.findNonZero((a>10).astype(np.uint8)))
    M=np.zeros(a.shape,np.uint8); cv2.fillPoly(M,[hull],255)
    # the label is what lies inside its cut line (CutContour, magenta): anything outside it (notes, part numbers) is left off
    b,g,r=D[:,:,0].astype(int),D[:,:,1].astype(int),D[:,:,2].astype(int)
    cut=((r>180)&(g<110)&(b>90)&(a>60)).astype(np.uint8)*255
    if cut.sum()>0 and job not in NOCUT:
        cut=cv2.morphologyEx(cut,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
        cs,_=cv2.findContours(cut,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        if cs:
            c=max(cs,key=cv2.contourArea)
            if cv2.contourArea(c)<0.4*cv2.contourArea(hull):
                # cut line with a gap: its outline is the hull of the cut-line pixels of the largest piece
                n,lab,st,_=cv2.connectedComponentsWithStats(cut)
                k=1+int(np.argmax(st[1:,2]*st[1:,3])) if n>1 else 0
                if k: c=cv2.convexHull(cv2.findNonZero((lab==k).astype(np.uint8)))
            if cv2.contourArea(c)>0.4*cv2.contourArea(hull):
                M=np.zeros(a.shape,np.uint8); cv2.drawContours(M,[c],-1,255,-1); hull=c; CUTOK.add(job)
    al=(a.astype(np.float32)/255)[...,None]
    kind=MAT.get(job,'silver'); base=np.float32({'white':(255,255,255),'silver':(200,200,198),'gold':(70,165,205),'cream':(200,232,240),'yellow':(40,185,240)}[kind])
    hh,ww=a.shape; yy,xx=np.mgrid[0:hh,0:ww].astype(np.float32)
    sheen=1.0 if kind in ('white','cream','yellow') else (0.9+0.16*np.sin((xx/ww*1.3+yy/hh*0.7)*np.pi))[...,None]   # soft metallic sheen
    S=np.clip(base*sheen,0,255)
    if kind not in ('white','cream'):
        Dc=D[:,:,:3].astype(np.float32); mn=Dc.min(2); mx=Dc.max(2)
        wt=np.clip((mn-200)/40,0,1)*(mx-mn<25)            # white ink = the bare material
        al=al*(1-wt[...,None])
    rgb=(D[:,:,:3]*al+S*(1-al)).astype(np.uint8); rgbW=(D[:,:,:3]*al+255*(1-al)).astype(np.uint8)
    inside=M.copy()
    # shown = the artwork's own outline, filled (unprinted parts inside it show white); the strip between it and the cut line stays clear
    b0,g0,r0=D[:,:,0].astype(int),D[:,:,1].astype(int),D[:,:,2].astype(int)
    pinkm=(r0>150)&(g0<110)&(b0>80)&(b0>0.4*r0)
    art=((a>40)&~pinkm&(inside>0)).astype(np.uint8)*255
    art=cv2.morphologyEx(art,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    cs,_=cv2.findContours(art,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    M=np.zeros(a.shape,np.uint8); cv2.drawContours(M,cs,-1,255,-1)
    if M.sum() < 0.75*inside.sum(): M=inside.copy()   # outline not closed: fill everything inside the cut line
    if job in HULLFILL:   # plate with a plain outline: everything inside the artwork's outer hull is solid
        hc=cv2.convexHull(cv2.findNonZero(((a>40)&~pinkm).astype(np.uint8))); M=np.zeros(a.shape,np.uint8); cv2.fillPoly(M,[hc],255)
    if job in CUTOK:   # the cut line is the mask: everything inside it (bleed cut off), the line itself not shown
        M=cv2.erode(inside,np.ones((11,11),np.uint8))
    # holes: round, empty areas fully enclosed by a thin line (screw holes, shaft holes) stay clear
    empty=((a<10)&(M>0)&(job in HOLEJOBS)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(empty,connectivity=4)
    area_lbl=float((M>0).sum()); nh=0
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if ar<30 or ar>0.2*area_lbl: continue
        comp=(lab==i).astype(np.uint8)
        cs2,_=cv2.findContours(comp,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        per=cv2.arcLength(cs2[0],True); circ=4*np.pi*ar/(per*per+1e-6)
        if circ<0.8 or min(w,h)/max(w,h)<0.8: continue
        ring=cv2.dilate(comp,np.ones((5,5),np.uint8))-comp
        if (a[ring>0]>20).mean()<0.6: continue          # must be closed by a line all round
        M[comp>0]=0; nh+=1
    if nh: HOLES[job]=nh
    if False and kind=='silver' and job not in SOLID:
        # bare silver: left clear, so the photo's own metal shows; only the printed ink is laid over it
        M=np.where((M>0)&~pinkm,np.clip(al[...,0]*255,0,255),0).astype(np.uint8)
    if job in CLEARFILM:   # printed on clear: only the ink shows
        Dc=D[:,:,:3].astype(np.float32); mn=Dc.min(2); mx=Dc.max(2); wt=np.clip((mn-200)/40,0,1)*(mx-mn<25)
        M=np.where((inside>0)&~pinkm,a.astype(np.float32)*(1-wt),0).astype(np.uint8); rgb=D[:,:,:3].copy()
    x,y,w,h=cv2.boundingRect(hull); return rgbW[y:y+h,x:x+w],M[y:y+h,x:x+w],inside[y:y+h,x:x+w],rgb[y:y+h,x:x+w]
def okshape(Hx,dshape,ph,pw):
    hh,ww=dshape[:2]; qq=cv2.perspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]).reshape(-1,1,2),Hx).reshape(-1,2)
    fr=cv2.contourArea(qq)/(ph*pw); sd=[np.linalg.norm(qq[i]-qq[(i+1)%4]) for i in range(4)]
    return bool(cv2.isContourConvex(qq.astype(np.float32))) and 0.04<fr<1.8 and min(sd)>1 and min(sd[0],sd[2])/max(sd[0],sd[2])>0.6 and min(sd[1],sd[3])/max(sd[1],sd[3])>0.6

def quadfit(P,D,M):
    """Worn labels: find the plate's outline in the photo (4 corners) and fit the drawing's outline to it;
    of the 4 turns, keep the one whose drawing best matches the photo's light and dark."""
    ph,pw=P.shape[:2]; g=cv2.cvtColor(P,cv2.COLOR_BGR2GRAY)
    quads=[]
    for blur in (5,9,15):
        gb=cv2.GaussianBlur(g,(blur,blur),0)
        for lo,hi in ((30,90),(50,150),(80,200)):
            e=cv2.dilate(cv2.Canny(gb,lo,hi),np.ones((3,3),np.uint8))
            cs,_=cv2.findContours(e,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
            for c in cs:
                ar=cv2.contourArea(c)
                if ar<0.12*ph*pw or ar>0.97*ph*pw: continue
                hull=cv2.convexHull(c); ap=cv2.approxPolyDP(hull,0.02*cv2.arcLength(hull,True),True)
                if len(ap)!=4: 
                    r=cv2.minAreaRect(hull); ap=cv2.boxPoints(r).reshape(-1,1,2)
                    if cv2.contourArea(hull)<0.9*r[1][0]*r[1][1]: continue
                quads.append(ap.reshape(4,2).astype(np.float32))
    if not quads: return None
    hh,ww=D.shape[:2]
    cs,_=cv2.findContours((M>0).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if not cs: return None
    dq=cv2.boxPoints(cv2.minAreaRect(max(cs,key=cv2.contourArea))).astype(np.float32)
    def order(q):
        c=q.mean(0); ang=np.arctan2(q[:,1]-c[1],q[:,0]-c[0]); q=q[np.argsort(ang)]
        k=np.argmin(q.sum(1)); return np.roll(q,-k,0)
    dq=order(dq); gd=cv2.cvtColor(D,cv2.COLOR_BGR2GRAY).astype(np.float32)
    gp=g.astype(np.float32); best=None
    ar_d=np.linalg.norm(dq[0]-dq[1])/max(1,np.linalg.norm(dq[1]-dq[2]))
    for q in quads:
        q=order(q)
        for k in range(4):
            qq=np.roll(q,-k,0)
            ar_p=np.linalg.norm(qq[0]-qq[1])/max(1,np.linalg.norm(qq[1]-qq[2]))
            if not (0.75<ar_p/ar_d<1.33): continue
            H=cv2.getPerspectiveTransform(dq,qq)
            W=cv2.warpPerspective(gd,H,(pw,ph)); m=cv2.warpPerspective((M>0).astype(np.uint8),H,(pw,ph))>0
            if m.sum()<500: continue
            c=np.corrcoef(W[m],gp[m])[0,1]
            sc=abs(c)*np.sqrt(m.mean())
            if best is None or sc>best[0]: best=(sc,H,c)
    if best is None or abs(best[2])<0.15: return None
    return best[1]
for job in jobs:
  try:
    P=cv2.imread(BASE.get(job) or J[job]['before']); D,M,IN,DS=label(job); ph,pw=P.shape[:2]
    s=0.9*max(ph,pw)/max(D.shape[:2]); D0,M0=DS.copy(),M.copy(); D=cv2.resize(D,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); DS=cv2.resize(DS,(D.shape[1],D.shape[0]),interpolation=cv2.INTER_AREA); M=cv2.resize(M,(D.shape[1],D.shape[0]),interpolation=cv2.INTER_LINEAR); IN=cv2.resize(IN,(D.shape[1],D.shape[0]),interpolation=cv2.INTER_NEAREST)
    gp=clahe.apply(cv2.cvtColor(P,cv2.COLOR_BGR2GRAY)); gd=cv2.cvtColor(D,cv2.COLOR_BGR2GRAY)
    k2,d2=sift.detectAndCompute(gp,None); best=None
    for inv in (False,True):
        k1,d1=sift.detectAndCompute(clahe.apply(255-gd if inv else gd),IN)
        if d1 is None or d2 is None or len(k1)<10: continue
        mm=cv2.BFMatcher().knnMatch(d1,d2,k=2)
        good=[a for a,*b in mm if b and a.distance<0.8*b[0].distance]
        if len(good)<10: continue
        src=np.float32([k1[a.queryIdx].pt for a in good]); dst=np.float32([k2[a.trainIdx].pt for a in good])
        cands=[]
        for meth in (cv2.USAC_MAGSAC,cv2.RANSAC):
            Hc,mk=cv2.findHomography(src,dst,meth,5.0,maxIters=20000,confidence=0.999)
            if Hc is not None: cands.append((Hc,mk))
        Ac,mk=cv2.estimateAffinePartial2D(src,dst,method=cv2.RANSAC,ransacReprojThreshold=5.0)
        if Ac is not None: cands.append((np.vstack([Ac,[0,0,1]]),mk))
        for Hc,mk in cands:
            if not okshape(Hc,D.shape,ph,pw): continue
            n=int(mk.sum())
            if not best or n>best[1]: best=(Hc,n,inv,k1,d1)
    viaquad=False
    if job in FORCEH:   # placed by hand from matching points (original drawing pixels -> photo pixels)
        best=(np.array(FORCEH[job],dtype=np.float64)@np.diag([1/s,1/s,1.0]),99,False,None,None); viaquad=True
    if not viaquad and (not best or best[1]<15):
        Hq=quadfit(P,D,IN)
        if Hq is not None:
            if job in FLAT:
                hh,ww=D.shape[:2]; c0=np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]); c1=cv2.perspectiveTransform(c0.reshape(-1,1,2),Hq).reshape(-1,2)
                A_,_=cv2.estimateAffinePartial2D(c0,c1); Hq=np.vstack([A_,[0,0,1]])
            best=(Hq,99,False,None,None); viaquad=True; QUAD.add(job)
    if not best: res[job]={'ok':False,'n':0}; continue
    H,n,inv,k1,d1=best
    H0=H.copy()
    if viaquad:
        src=dst=proj=np.zeros((0,2),np.float32); keep=np.zeros(0,bool); nb=0
    else:
      pass
    if not viaquad:
      # all matches that land near where the tilt puts them (looser test, more points for the bend)
      mm=cv2.BFMatcher().knnMatch(d1,d2,k=2)
      pts=[(k1[a.queryIdx].pt,k2[a.trainIdx].pt) for a,*b in mm if b and a.distance<0.9*b[0].distance]
      src=np.float32([p for p,q in pts]); dst=np.float32([q for p,q in pts])
      proj=cv2.perspectiveTransform(src.reshape(-1,1,2),H).reshape(-1,2)
      tol=0.025*max(ph,pw); keep=np.linalg.norm(proj-dst,axis=1)<tol
      proj,dst=proj[keep],dst[keep]; nb=int(keep.sum())
      if nb>=12:
          H2,_=cv2.findHomography(src[keep],dst,cv2.LMEDS)
          if H2 is not None:
              p2=cv2.perspectiveTransform(src[keep].reshape(-1,1,2),H2).reshape(-1,2)
              if np.median(np.linalg.norm(p2-dst,axis=1))<np.median(np.linalg.norm(proj-dst,axis=1)) and okshape(H2,D.shape,ph,pw): H=H2
          # a flat scan (or a photo taken straight on) needs no perspective: move, turn and resize only, when that fits about as well
          Hb=H; eb=np.median(np.linalg.norm(cv2.perspectiveTransform(src[keep].reshape(-1,1,2),Hb).reshape(-1,2)-dst,axis=1))
          A2,_=cv2.estimateAffinePartial2D(src[keep],dst,method=cv2.LMEDS)
          if A2 is not None:
              Hs=np.vstack([A2,[0,0,1]]); es=np.median(np.linalg.norm(cv2.perspectiveTransform(src[keep].reshape(-1,1,2),Hs).reshape(-1,2)-dst,axis=1))
              if ((es<=1.1*eb+0.15 and job not in NOFLAT) or job in FLAT) and okshape(Hs,D.shape,ph,pw): H=Hs; SIM.add(job)
    def sane(Hx):
        hh,ww=D.shape[:2]; qq=cv2.perspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]).reshape(-1,1,2),Hx).reshape(-1,2)
        fr=cv2.contourArea(qq)/(ph*pw); sd=[np.linalg.norm(qq[i]-qq[(i+1)%4]) for i in range(4)]
        return bool(cv2.isContourConvex(qq.astype(np.float32))) and 0.04<fr<1.8 and min(sd)>0 and min(sd[0],sd[2])/max(sd[0],sd[2])>0.6 and min(sd[1],sd[3])/max(sd[1],sd[3])>0.6
    if not sane(H) and sane(H0): H=H0; FELL.add(job)
    # drawn at twice the photo's size so fine lettering stays sharp (the site shows both at the same size)
    K=2; s2=min(1.0,K*s); D2=cv2.resize(D0,None,fx=s2,fy=s2,interpolation=cv2.INTER_AREA); M2=cv2.resize(M0,(D2.shape[1],D2.shape[0]),interpolation=cv2.INTER_LINEAR)
    HK=np.diag([K,K,1.0])@H@np.diag([s/s2,s/s2,1.0])
    Wp=cv2.warpPerspective(D2,HK,(K*pw,K*ph),flags=cv2.INTER_AREA if s2<K*s else cv2.INTER_LINEAR); A=cv2.warpPerspective(M2,HK,(K*pw,K*ph))
    resid0=float(np.median(np.linalg.norm(proj-dst,axis=1))) if nb else 99
    if False:
        # displacement (photo position - where the drawing detail lands now), smoothed over the label
        disp=dst-proj
        rbf=RBFInterpolator(proj,disp,kernel='thin_plate_spline',smoothing=nb*2.0)
        g=8; ys,xs=np.mgrid[0:ph:g,0:pw:g]; grid=np.stack([xs.ravel(),ys.ravel()],1).astype(np.float64)
        d=rbf(grid).reshape(ys.shape[0],ys.shape[1],2).astype(np.float32)
        lim=0.03*max(ph,pw); d=np.clip(d,-lim,lim)
        d=cv2.resize(d,(pw,ph),interpolation=cv2.INTER_CUBIC)
        # output pixel x takes the drawing from x - disp (inverse map, small-displacement approximation)
        mx,my=np.meshgrid(np.arange(pw,dtype=np.float32),np.arange(ph,dtype=np.float32))
        Wp=cv2.remap(Wp,mx-d[...,0],my-d[...,1],cv2.INTER_LINEAR,borderValue=(0,0,0))
        A=cv2.remap(A,mx-d[...,0],my-d[...,1],cv2.INTER_LINEAR,borderValue=0)
        after=proj+cv2.remap(d,proj[:,0].reshape(-1,1).astype(np.float32),proj[:,1].reshape(-1,1).astype(np.float32),cv2.INTER_LINEAR).reshape(-1,2)
        resid=float(np.median(np.linalg.norm(after-dst,axis=1)))
    else: resid=resid0
    h,w=D.shape[:2]; q=cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]).reshape(-1,1,2),H).reshape(-1,2)
    conv=bool(cv2.isContourConvex(q.astype(np.float32))); frac=cv2.contourArea(q)/(ph*pw)
    res[job]=dict(n=n,nb=nb,r0=round(resid0,1),r=round(resid,1),frac=round(frac,2),conv=conv,ok=bool(n>=(12 if job in LOWN else 15) and conv and 0.04<frac<1.8),quad=viaquad)
    out=cv2.cvtColor(Wp,cv2.COLOR_BGR2BGRA); out[:,:,3]=A; cv2.imwrite(V+f'over4/{job}.png',out)
  except Exception as ex: res[job]={'ok':False,'err':str(ex)[:100]}
old={}
try: old=json.load(open(V+'over4.json'))
except Exception: pass
old.update(res); json.dump(old,open(V+'over4.json','w'),indent=0)
for k,v in res.items():
  if len(res)<10: print(k,v)
print(sum(1 for r in res.values() if r['ok']),'ok of',len(res)); print('flat:',sorted(SIM)); print('holes:',HOLES); print('fell back:',sorted(FELL)); print('by outline:',sorted(QUAD))
