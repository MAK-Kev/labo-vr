import cv2,numpy as np
O='/home/claude/av/app/public/mondes/'
for nom,f in(('ville','0ceed30f'),('vallee','25deb9d8')):
    im=cv2.imread(f'/mnt/user-data/uploads/{f}-image.png')[:,:,:3];W,H=4096,2048;w=int(W*150/180);h=round(w*im.shape[0]/im.shape[1]);a=cv2.resize(im,(w,h),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);b=cv2.GaussianBlur(a,(0,0),1.6);a=np.clip(a+.55*(a-b),0,255)
    y0=(H-h)//2;x0=(W-w)//2;p=cv2.copyMakeBorder(a,y0,H-h-y0,x0,W-w-x0,cv2.BORDER_REFLECT_101)
    small=cv2.resize(p,(W//8,H//8),interpolation=cv2.INTER_AREA);fl=cv2.resize(cv2.GaussianBlur(small,(0,0),14),(W,H),interpolation=cv2.INTER_CUBIC);Y=np.arange(H)[:,None,None].astype(np.float32);s=lambda a_,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a_)/(b_-a_),0,1))
    haut=1-s(y0-260,y0+60,Y);bas=s(y0+h-60,y0+h+300,Y);p=p*(1-haut)+fl*.85*haut;p=p*(1-bas)+fl*(.75-.45*s(y0+h,H,Y))*bas
    X=np.arange(W)[None,:,None];c=np.minimum(s(0,x0*1.1,X),s(0,x0*1.1,W-1-X));p=p*(.35+.65*c)+fl*.65*(1-c)*.8
    p=np.clip(p+np.random.default_rng(1).uniform(-.6,.6,p.shape),0,255).astype(np.uint8);cv2.imwrite(O+nom+'_g.webp',p,[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(O+nom+'_m.webp',cv2.resize(p,(3072,1536),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88])
