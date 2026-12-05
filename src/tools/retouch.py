import sys,os,numpy as np,cv2
from PIL import Image,ImageEnhance,ImageFilter
def go(p,mode):
    im0=Image.open(p); 
    if im0.mode not in('RGB','L'): im0=im0.convert('RGB')
    a=np.asarray(im0.convert('RGB')).astype(np.float32); h,w=a.shape[:2]
    if min(h,w)<120: return
    L=a.mean(2); hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2HSV); S=hsv[...,1]
    frac=0
    if mode=='prod':
        cand=((S<38)&(L>np.percentile(L,55))&(L>120)).astype(np.uint8)
        n,lab=cv2.connectedComponents(cand)
        b=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
        bg=np.isin(lab,list(b)) if b else np.zeros((h,w),bool); frac=bg.mean()
    if 0.12<frac<0.85:
        g=np.clip(242/np.maximum(a[bg].mean(0),1),0.85,1.5)
    else:
        # 흰색 기준점(밝은 무채색) 있으면 그걸로, 없으면 약한 그레이월드
        m=(S<30)&(L>np.percentile(L,85))
        ref=a[m].mean(0) if m.sum()>h*w*0.01 else a.reshape(-1,3).mean(0)
        g=np.clip(ref.mean()/np.maximum(ref,1),0.92,1.08)
    a=a*g
    lo,hi=np.percentile(a,0.4),np.percentile(a,99.6)
    if hi-lo>60: a=(a-lo*0.6)*255/max(hi-lo*0.6,1)  # 약한 레벨 보정
    a=np.clip(a,0,255)
    if 0.12<frac<0.85:
        k=max(3,int(min(h,w)*0.012))|1
        mm=cv2.erode(cv2.morphologyEx(bg.astype(np.uint8),cv2.MORPH_OPEN,np.ones((k,k),np.uint8)),np.ones((k,k),np.uint8))
        mm=cv2.GaussianBlur(mm.astype(np.float32),(0,0),k*1.2)[...,None]
        a=a*(1-mm*0.85)+250*mm*0.85
    x=a/255; a=255*np.clip(x+0.06*(x-0.5)*(1-np.abs(2*x-1)),0,1)
    im=Image.fromarray(a.astype(np.uint8)); im=ImageEnhance.Color(im).enhance(1.07)
    if mode!='frame': im=im.filter(ImageFilter.UnsharpMask(radius=1.1,percent=40,threshold=3))
    q=86 if max(h,w)>900 else 82
    t=p+'.tmp.jpg'; im.save(t,quality=q,optimize=True,progressive=True); os.replace(t,p)
mode=sys.argv[1]
for p in sys.argv[2:]:
    try: go(p,mode)
    except Exception as e: print('ERR',p,e)
