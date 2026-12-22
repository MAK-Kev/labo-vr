# Textures repetables (CC0 ambientCG + textures generees ici)
import numpy as np, cv2, os
O='/home/claude/av/app/public/tex/';os.makedirs(O,exist_ok=True);S='/home/claude/av/src3d/'
rng=np.random.default_rng(4)
def noise(n,b,seed=0,ax=1.0,ay=1.0):
    g=np.random.default_rng(seed);f=np.fft.fft2(g.standard_normal((n,n)));u=np.fft.fftfreq(n)*n;X,Y=np.meshgrid(u,u);k=np.sqrt((X*ax)**2+(Y*ay)**2);k[0,0]=1
    r=np.real(np.fft.ifft2(f*k**-b));r-=r.mean();return r/r.std()
def nrm(h,s):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s
    n=np.dstack([-gx,gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return (n*.5+.5)
def save(name,rgb=None,rough=None,normal=None,ao=None,metal=None,q=88):
    W=lambda f,a:cv2.imwrite(O+f,cv2.cvtColor((np.clip(a,0,1)*255+.5).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,q])
    if rgb is not None:W(name+'_c.webp',rgb);print(name,(rgb.reshape(-1,3).mean(0)).round(3))
    if normal is not None:W(name+'_n.webp',normal)
    if rough is not None:
        o=np.ones_like(rough) if ao is None else ao;m=np.zeros_like(rough) if metal is None else metal;W(name+'_r.webp',np.dstack([o,rough,m]))
rd=lambda f:cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB).astype(np.float32)/255
# bois
w=S+'wood-floor-43/WoodFloor043_1K_';c=rd(w+'Color.jpg');print('bois taille',c.shape)
save('bois',c,rd(w+'Roughness.jpg')[...,0],rd(w+'Normal.jpg'),rd(w+'AmbientOcclusion.jpg')[...,0])
r=S+'rock/Rock020_1K_';save('pierre',rd(r+'Color.jpg'),rd(r+'Roughness.jpg')[...,0],rd(r+'Normal.jpg'),rd(r+'AmbientOcclusion.jpg')[...,0])
n=1024
# beton use
a=noise(n,1.6,1);b=noise(n,.9,2);d=noise(n,2.1,3);h=.6*a+.25*b
pits=np.clip(noise(n,.5,9)-2.4,0,1);cr=np.exp(-(noise(n,1.9,12)/.012)**2)*np.clip(noise(n,2,13),0,1)
v=.36+.045*a+.018*b-.12*pits-.10*cr;col=np.dstack([v*1.0,v*1.01,v*1.04]);wet=1/(1+np.exp(-(d-.15)*5))
jt=np.zeros((n,n));yy,xx=np.mgrid[0:n,0:n]
for k in (0,n//2):
    for q in (xx,yy):jt=np.maximum(jt,np.exp(-(np.minimum(abs(q-k),n-abs(q-k))/2.2)**2))
h=h-6*jt;col=col*(1-.55*jt[...,None])
save('beton',col*(1-.20*wet[...,None]),np.clip(.62-.47*wet+.05*b,.1,1),nrm((h*(1-.85*wet)-3*pits-2*cr),.10))
# panneaux metal peint
H=np.zeros((n,n));yy,xx=np.mgrid[0:n,0:n];line=lambda t,w:np.exp(-(((t+w*4)%n-w*4)/w)**2)
g=np.zeros((n,n))
for y0 in (0,n//2):
    g=np.maximum(g,np.exp(-(np.minimum(abs(yy-y0),n-abs(yy-y0))/3.)**2))
for k,(y0,y1) in enumerate(((0,n//2),(n//2,n))):
    for x0 in ((0,) if k==0 else (n//3,)):
        m=np.exp(-(np.minimum(abs(xx-x0),n-abs(xx-x0))/3.)**2)*((yy>=y0)&(yy<y1));g=np.maximum(g,m)
bol=np.zeros((n,n))
for (cx,cy) in [(x,y) for y in (40,n//2-40) for x in (40,n//2,n-40)]+[(x,y) for y in (n//2+40,n-40) for x in (n//3-40,n//3+40,n//3+n//2)]:
    bol=np.maximum(bol,np.clip(1-np.hypot(xx-cx,yy-cy)/9,0,1)**.5)
sc=np.clip(noise(n,.7,21,1,.12)-1.7,0,1);wear=np.clip(noise(n,1.3,22)-1.3,0,1)*.8
base=.235+.018*noise(n,1.5,23);col=np.dstack([base*.92,base*.98,base*1.12])+(sc*.16+wear*.1)[...,None];col*=(1-.75*g)[...,None]
save('panneau',col,np.clip(.46+.05*noise(n,1.4,24)-.12*wear+.3*g,.2,1),nrm(-7*g+5*bol+.10*noise(n,1.4,25),.35),metal=np.clip(.15+sc+wear,0,1))
# metal brosse
b1=noise(n,.55,31,.02,1);b2=noise(n,1.5,32);v=.55+.035*b1+.02*b2;save('brosse',np.dstack([v,v*1.005,v*1.02]),np.clip(.34+.05*b1+.04*b2,.15,.7),nrm(b1,.05),metal=np.ones((n,n)))
# laine tricotee
t=16;u=xx/n*t*2*np.pi;vv=yy/n*t*2*np.pi;st=np.abs(np.sin(u/2*1.0))**.6;zz=np.sin(vv*2+2.6*np.abs(np.sin(u/2)));hh=st*(.62+.38*zz)+.10*noise(n,.8,41,.3,1)*.5
save('laine',np.clip(np.dstack([hh*.42+.5]*3),0,1),np.full((n,n),.95),nrm(hh,3.2),ao=np.clip(.45+.65*hh,0,1))
# tissu
u=xx/n*96*np.pi;vv=yy/n*96*np.pi;hh=np.where((np.floor(xx/n*96)+np.floor(yy/n*96))%2==0,np.abs(np.sin(u)),np.abs(np.sin(vv)))+.12*noise(n,.7,51);v=.72+.16*hh+.03*noise(n,1.5,52)
save('tissu',np.clip(np.dstack([v]*3),0,1),np.full((n,n),.92),nrm(hh,1.6),ao=np.clip(.6+.4*hh,0,1))
# tapis : motif geometrique original
n2=2048;yy,xx=np.mgrid[0:n2,0:n2]/n2;cx=np.abs(xx-.5)*2;cy=np.abs(yy-.5)*2;hexc=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)])
C=[hexc(x) for x in ('6e2a26','e7d8bd','b9793f','2f3a40','8b4a36')];im=np.tile(C[0],(n2,n2,1));edge=np.maximum(cx,cy)
def put(m,k):im[m]=C[k]
put(edge>.93,3);put((edge>.86)&(edge<.885),1);zig=.80+.028*np.abs(((np.where(cx>cy,yy,xx)*36)%2)-1);put((edge>zig)&(edge<zig+.02),2)
dia=(cx*1.0+cy*1.0);tile=np.abs(((xx*6)%1)-.5)+np.abs(((yy*6)%1)-.5);inn=edge<.76
put(inn&(tile<.42),4);put(inn&(tile<.30),1);put(inn&(tile<.20),3);put(inn&(tile<.09),2);put(inn&(np.abs(tile-.5)<.022),2);put((edge>.755)&(edge<.77),1)
nz=noise(n2,.8,61);ft=np.abs(np.sin(xx*n2*np.pi/8))*np.abs(np.sin(yy*n2*np.pi/8));im=np.clip(im*(.80+.16*ft[...,None]+.05*nz[...,None]),0,1)
save('tapis',im,None,nrm(ft+.25*nz,.9))
