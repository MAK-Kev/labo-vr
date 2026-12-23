# Exterieurs de Zeus : trois looks originaux sur le meme squelette. Chaque look est une peau continue, decoupee ensuite en coques.
# usage : python3 looks.py <look> <finesse mm> <dossier de sortie>
import numpy as np, math, sys, time, json, os
from skimage import measure
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
H=np.array([0,-58,5.]); EYE=(29,-56,282); ER=17; A=np.array
HIP,KNEE,FOOT={},{},{}; CLES=['avant_droite','avant_gauche','arriere_droite','arriere_gauche']
for f,yh,dy in (('avant',-32,-1),('arriere',88,1)):
    for s,L in ((-1,'droite'),(1,'gauche')): k=f+'_'+L; HIP[k]=(s*43,yh,152); KNEE[k]=(s*62,yh+(5 if dy<0 else 9),88); FOOT[k]=(s*62,yh-(7 if dy<0 else 5),20)
TAIL=[A(q)+A((0,78,112.)) for q in ((0,60,50),(0,80,58),(0,98,74),(0,111,96),(0,117,121),(0,116,146),(0,110,168))]
sstep=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def sm(k,*D):
    d=D[0]
    for e in D[1:]: d=smin(d,e,k)
    return d
def ell(P,c,r): q=(P-A(c))/A(r); k0=np.linalg.norm(q,axis=-1); k1=np.linalg.norm(q/A(r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-9)
def sq(P,c,r,e): # superellipsoide : entre l'oeuf et la boite arrondie
    q=np.abs(P-A(c))/A(r)+1e-6; k=(q**e).sum(-1)**(1/e); g=q**(e-1)/A(r)*(k**(1-e))[...,None]; return (k-1)/np.maximum(np.linalg.norm(g,axis=-1),1e-6)
def cap(P,a,b,ra,rb): a,b=A(a,float),A(b,float); ba=b-a; t=np.clip(((P-a)@ba)/(ba@ba),0,1); return np.linalg.norm(P-a-t[...,None]*ba,axis=-1)-(ra+(rb-ra)*t)
def chaine(P,T,R,k): return sm(k,*[cap(P,T[i],T[i+1],R[i],R[i+1]) for i in range(len(T)-1)])
def mir(P,s=1): return np.stack([P[...,0]*s,P[...,1],P[...,2]],-1)
def ab(P): return np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
def rainure(v,w,h): return h*np.exp(-(v/w)**2) # sillon de largeur w et profondeur h
def orbite(P,d,r=3.6,k=5): a=ab(P); return -smin(-d,np.linalg.norm(a-A([EYE[0],EYE[1]-12,EYE[2]]),axis=-1)-(ER+r),k)
def objectif(P,d): return np.maximum(d,4.2-np.linalg.norm(np.cross(P-A([0,-50.,320.]),A([0,-.94,.342])),axis=-1)-50*(P[...,1]>-40))
def rot2(x,z,a): c,s=math.cos(a),math.sin(a); return c*x+s*z,-s*x+c*z
C=lambda h:A([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)/255>.04045 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4)])
def mix(c,k,w): return c*(1-w[:,None])+k*w[:,None]
class Look:
    kc,kt,ko,kq,kg,kp=26,9,7,12,9,13 # rondeur des raccords : cou, tete, oreilles, queue, genou, patte-corps
    mat=.74; douce=True
    def champs(s,P):
        Q=P-H; D={'corps':s.corps(P),'cou':s.cou(P),'tete':s.tete(Q),'od':s.oreille(mir(Q,-1)),'og':s.oreille(Q),'queue':s.queue(P)}
        for k in CLES: S=mir(P,1 if HIP[k][0]>0 else -1); D['c_'+k]=s.cuisse(S,k); D['t_'+k]=s.tibia(S,k)
        return D
    def F(s,P):
        D=s.champs(P); d=smin(D['corps'],D['cou'],s.kc); d=smin(d,D['tete'],s.kt)
        for e in ('od','og'): d=smin(d,D[e],s.ko)
        d=smin(d,D['queue'],s.kq)
        for k in CLES: d=smin(d,smin(D['c_'+k],D['t_'+k],s.kg),s.kp)
        return np.maximum(s.grave(P,d),1.5-P[...,2])
    def grave(s,P,d): return d
    def zones(s,V,D): return [] # (champ en mm, positif dedans ; couleur ; rugosite ; lumiere)
    def pres(s,V,k): return (V[:,0]*HIP[k][0]>0)&((V[:,1]<20)==(HIP[k][1]<0))
    def autres(s,D,*n): return np.min([D[k] for k in D if not any(k.startswith(x) for x in n)],axis=0)
    def cou(s,P): t=np.clip((P[...,2]-160)/72,0,1); d=np.hypot(P[...,0],P[...,1]+38+20*t)-(36+3*t-3*np.sin(t*math.pi)); return -smin(-d,40-np.abs(P[...,2]-196),26)

class Nova(Look): # robot compagnon : coques laquees, articulations en caoutchouc, visage en verre noir
    kc,kt,ko,kq,kg,kp=5,1.5,2,4,4,5; mat=.22; douce=False
    B,N,G=C('eef1f5'),C('15181d'),C('9aa4b1')
    def tete(s,P):
        d=sq(P,(0,1,287),(88,81,60),2.7); a=ab(P); d=smin(d,sq(a,(70,10,284),(24,30,30),2.4),12) # tempes
        v=((np.abs(P[...,0])/63)**3.2+(np.abs(P[...,2]-283)/34)**3.2)**(1/3.2); return d+rainure((v-1)*40,1.5,1.7)*(P[...,1]<-25)
    def oreille(s,Q): x,z=rot2(Q[...,0]-52,Q[...,2]-330,-.24); return sq(np.stack([x,Q[...,1]-6-.10*z,z-30],-1),(0,0,0),(15,8.5,43),2.5)
    def cou(s,P): r=35.5+2.8*np.sin(P[...,2]*2*math.pi/8.6); return np.maximum((np.hypot(P[...,0],P[...,1]+58)-r)*.75,np.abs(P[...,2]-208)-28)
    COL=(0,-55.5,201)
    def collier(s,P): z=P[...,2]-s.COL[2]-.10*(P[...,1]-s.COL[1]); return np.hypot(np.hypot(P[...,0],(P[...,1]-s.COL[1])*.98)-41.5,z*.86)-6
    def corps(s,P): d=sq(P,(0,28,160),(62,112,50),2.7); d=smin(d,sq(P,(0,-50,158),(53,54,43),2.5),18); return smin(d,s.collier(P),5)
    def cuisse(s,Q,k): h,n=HIP[k],KNEE[k]; d=sq(Q,(70,h[1]+(2 if 'arr' in k else 0),134),(21,36 if 'arr' in k else 31,40),2.35); return smin(d,cap(Q,(69,h[1],122),(69,n[1],94),19,16),8)
    def tibia(s,Q,k): n,f=KNEE[k],FOOT[k]; d=np.linalg.norm(Q-A([67,n[1],87]),axis=-1)-18; d=smin(d,cap(Q,(68,n[1]+1,72),(64,f[1],32),17.5,14),3); return smin(d,sq(Q,(64,f[1]-9,13.5),(22,31,14),2.6),4)
    def queue(s,P): R=[12,15,16,15.5,14.5,13,12]; d=np.full(P.shape[:-1],1e3); 
    def queue(s,P):
        d=cap(P,TAIL[0],TAIL[1],8,8); d=sm(1.5,d,chaine(P,TAIL,[8]*7,1)); R=[13,16,17,16,14.5,13]
        for i,r in enumerate(R): d=smin(d,ell(P,TAIL[i+1]-A([0,0,2]),(r,r,r*.72)),1.5)
        return d
    def grave(s,P,d):
        body=(np.abs(P[...,0])>0)&(P[...,1]>-108); m=(s.corps(P)<4)&(s.tete(P-H)>8); d=d+rainure(P[...,2]-152,1.5,1.2)*m
        for k in CLES: # disque de hanche
            sg=1 if HIP[k][0]>0 else -1; r=np.hypot(P[...,1]-HIP[k][1],P[...,2]-140); d=d+rainure(r-17,1.5,1.1)*(P[...,0]*sg>78)
        return d
    def couleur(s,V,D): return np.tile(s.B,(len(V),1))
    def zones(s,V,D):
        Q=V-H; mn=np.minimum; x=np.abs(V[:,0]); co=s.autres(D,'corps','cou')-D['corps']; Z=[]; NO=lambda f,r=.62:Z.append((f,s.N,r,0.)); LU=lambda f:Z.append((f,A([.25,.85,.95]),.3,1.))
        NO(mn(mn(D['corps'],D['tete'])-D['cou']+.3,V[:,2]-194)); cz=V[:,2]-s.COL[2]-.10*(V[:,1]-s.COL[1]); cr=np.hypot(V[:,0],V[:,1]-s.COL[1]); LUC=(mn(mn(1.5-np.abs(cz),cr-44),3-s.collier(V))); NO(mn(119-V[:,2],co)); NO(mn(.85-np.abs(V[:,2]-152),co-3)); NO(27-V[:,2]+30*(V[:,1]>112))
        for k in CLES: p=np.where(s.pres(V,k),0,-1e3); NO(19.6-np.linalg.norm(ab(V)-A([67,KNEE[k][1],87]),axis=1)+p); NO(mn(.9-np.abs(np.hypot(V[:,1]-HIP[k][1],V[:,2]-140)-17),x-80)+p)
        t=np.min([np.linalg.norm((V-(TAIL[i+1]-A([0,0,2])))/A([1,1,.72]),axis=1)-r for i,r in enumerate([13,16,17,16,14.5,13])],axis=0); q=s.autres(D,'queue')-D['queue']; NO(mn(t-.45,q))
        v=((np.abs(Q[:,0])/63)**3.2+(np.abs(Q[:,2]-283)/34)**3.2)**(1/3.2); vis=mn((1.02-v)*36,-25-Q[:,1]); vis=np.where(D['tete']<4,vis,-50); NO(vis,.05)
        LU(LUC); LU(mn(2.1-np.abs(V[:,2]-32),100-V[:,1]*0)); LU(mn(13.2-np.linalg.norm((V-(TAIL[6]-A([0,0,2])))/A([1,1,.72]),axis=1),q)); S=ab(Q); a,z=rot2(S[:,0]-52,S[:,2]-330,-.24); od=mn(D['od'],D['og']); LU(mn(mn(mn(3.3-np.abs(a),z-6),62-z),mn(2-S[:,1],1.5-od+0*z))); return Z

class Mochi(Look): # boule toute douce : grosse tete, pattes courtes, oreilles tombantes
    kc,kt,ko,kq,kg,kp=34,14,12,12,14,18; mat=.8; CR,CA,RO,NO=C('fff0dc'),C('d9935a'),C('f4b3a4'),C('8a5230')
    def tete(s,P): a=ab(P); d=ell(P,(0,3,290),(99,85,81)); d=smin(d,ell(a,(48,-28,258),(44,42,32)),28); d=smin(d,ell(P,(0,-80,259),(21,11,12)),20); return smin(d,ell(a,(39,-72,281),(12,9,16)),9)
    def oreille(s,Q):
        x,z=rot2(Q[...,0]-104,Q[...,2]-296,.16); y=Q[...,1]-6+.10*z; d=ell(np.stack([x,y,z],-1),(0,0,0),(14,30-.10*0,57)); return smin(d,ell(Q,(74,8,345),(34,22,15)),18)
    def corps(s,P): d=ell(P,(0,38,152),(77,106,64)); d=smin(d,ell(P,(0,-44,162),(63,54,60)),36); return smin(d,ell(P,(0,10,122),(62,92,32)),22)
    def cou(s,P): t=np.clip((P[...,2]-160)/72,0,1); d=np.hypot(P[...,0],P[...,1]+40+18*t)-(42+4*t); return -smin(-d,40-np.abs(P[...,2]-196),26)
    def cuisse(s,Q,k): h=HIP[k]; return smin(ell(Q,(64,h[1]+(3 if 'arr' in k else 0),134),(30,42 if 'arr' in k else 35,42)),cap(Q,(68,h[1],126),(70,KNEE[k][1],88),27,25),14)
    def tibia(s,Q,k):
        n,f=KNEE[k],FOOT[k]; d=cap(Q,(70,n[1],88),(66,f[1],34),25,23); d=smin(d,ell(Q,(66,f[1]-8,17),(28,34,19)),12)
        for j in (-1,0,1): d=smin(d,ell(Q,(66+15*j,f[1]-33+4*abs(j),14),(11,12,12.5)),4)
        return d
    def queue(s,P): return chaine(P,TAIL,[13,24,36,43,42,33,17],14)
    def couleur(s,V,D):
        Q=V-H; x=np.abs(V[:,0]); c=np.tile(s.CR,(len(V),1)); j=np.exp(-((x-61)/11)**2-((Q[:,2]-256)/7.5)**2)*(Q[:,1]<-15); c=mix(c,s.RO,.8*j*(D['tete']<4)); return c
    def zones(s,V,D):
        Q=V-H; mn,mx=np.minimum,np.maximum; x=np.abs(V[:,0]); Z=[]; CA=lambda f,c=None:Z.append((f,s.CA if c is None else c,s.mat,0.)); leg=np.min([D[k] for k in D if k[1]=='_'],axis=0)
        CA(mn((1-np.sqrt((V[:,0]/66)**2+((V[:,1]-58)/76)**2))*62,mn(V[:,2]-172,D['queue']+1))) # selle
        tt=np.sqrt(((np.abs(Q[:,0]+4)-54)/43)**2+((Q[:,2]-322)/54)**2+((Q[:,1]-8)/92)**2); CA(np.where(D['tete']<5,(1-tt)*42,-50)); od=mn(D['od'],D['og']); CA(np.where(od<9,D['tete']-od,-50),s.CA*.80)
        CA(np.where((D['queue']<4)&(V[:,1]>118),mn(243-V[:,2]+6*np.sin(V[:,0]*.21+.6)+3*np.sin(V[:,1]*.27),D['corps']-7),-50)); k='arriere_gauche'; CA(np.where(s.pres(V,k)&(leg<4),(1-np.sqrt(((V[:,1]-94)/34)**2+((V[:,2]-140)/30)**2))*32,-50)); k='avant_droite'; CA(np.where(s.pres(V,k)&(leg<4),44-V[:,2]+3*np.sin(V[:,0]*.3),-50)); return Z

class Braise(Look): # petit dragon : museau court, cornes, nageoires, crete
    kc,kt,ko,kq,kg,kp=26,9,5,16,9,13; mat=.5; T1,T2,VE,CO,CN=C('35b8b0'),C('1b7f90'),C('ffe2b4'),C('ff7a50'),C('f7e3bd')
    def crane(s,P): d=ell(P,(0,4,292),(95,83,77)); d=smin(d,ell(ab(P),(46,-24,260),(42,42,31)),26); return smin(d,ell(P,(0,-72,259),(29,20,14)),18)
    def tete(s,P):
        a=ab(P); d=s.crane(P); d=smin(d,ell(a,(39,-70,284),(12,9,16)),9)
        for c,r in (((0,-8,364),(6,11,15)),((0,20,366),(7,13,20)),((0,50,352),(7,14,19))): d=smin(d,ell(P,c,r),5)
        return smin(d,chaine(a,[A(q,float) for q in ((28,12,350),(32.5,18,363),(36,26,376),(38,35.5,388),(38,46,398),(36,56.5,406),(33,66,411.5))],[14,12.6,11,9.4,7.8,6.2,4.6],5),4)
    def oreille(s,Q):
        d=None # trois rayons reunis par une fine membrane
        for an,L,w in ((.34,41,12.5),(.92,44,13),(1.50,38,12)):
            x,z=rot2(Q[...,0]-46,Q[...,2]-322,-an); y=Q[...,1]-10-.10*z; e=ell(np.stack([x,y,z-L*.80],-1),(0,0,0),(w,4.2,L)); d=e if d is None else smin(d,e,11)
        return d
    def corps(s,P): a=ab(P); d=ell(P,(0,40,158),(66,106,60)); d=smin(d,ell(P,(0,-52,164),(57,48,60)),34); d=smin(d,ell(P,(0,10,124),(52,88,28)),20); return smin(d,ell(a,(40,88,148),(32,44,46)),20)
    def cuisse(s,Q,k): h=HIP[k]; ar='arr' in k; return smin(ell(Q,(66,h[1]+(3 if ar else 0),136),(25,41 if ar else 31,42)),cap(Q,(68,h[1],130),(71,KNEE[k][1],86),23,20),14)
    def tibia(s,Q,k):
        n,f=KNEE[k],FOOT[k]; d=cap(Q,(71,n[1],86),(64,f[1],24),19,16); d=smin(d,ell(Q,(64,f[1]-9,14),(23,29,15)),10)
        for j in (-1,0,1): d=smin(d,ell(Q,(64+13*j,f[1]-31+3*abs(j),11),(9,11,10)),4); d=smin(d,cap(Q,(64+13*j,f[1]-38+3*abs(j),9),(64+14*j,f[1]-50+3*abs(j),5),5,1.6),1.5)
        return d
    def queue(s,P):
        d=chaine(P,TAIL,[30,28,24,19,14.5,11,8],8)
        for i,(r,h) in enumerate(((7,17),(6.5,16),(6,14),(5,12))): c=TAIL[i+1]; t=TAIL[i+2]-TAIL[i]; t/=np.linalg.norm(t); n=A([0,t[2],-t[1]]); d=smin(d,ell(P,c-n*0+n*[27,23,18,13][i]*-1*-1 if False else c+A([0,-0.,0])+A([0,n[1],n[2]])*[25,21,16,12][i]*(1 if n[1]>0 else -1),(5,r+3,h)),4)
        q=P-(TAIL[6]+A([0,-4,26])); u,w=q[...,0],q[...,2]; th=np.arctan2(u,w); R=30*(1-.16*np.abs(np.sin(1.5*th)))*(1+.22*np.cos(th)); return smin(d,np.maximum(np.hypot(u,w)-R,np.sqrt((q[...,1]+.004*u*u)**2+.5)-(5-.05*np.hypot(u,w)))*.75,5)
    dos=[(y,z) for y,z in ((-6,221),(20,222),(46,221),(72,217),(98,208),(122,195))]
    def grave(s,P,d):
        for i,(y,z) in enumerate(s.dos): d=smin(d,ell(P,(0,y,z-2),(5.5,12,[13,17,19,18,16,14][i])),5)
        m=sstep(1,.8,np.sqrt((P[...,0]/40)**2+0*P[...,1]))*((P[...,2]<132)|(P[...,1]<-78)); t=np.where(P[...,1]<-60,P[...,2]*1.0,-(P[...,1]+60)+100); return d+rainure(((t+7)%15)-7.5,1.1,1.0)*m*(s.corps(P)<6)*(P[...,2]>70)*(P[...,2]<196)
    def couleur(s,V,D):
        Q=V-H; h=sstep(60,235,V[:,2]); c=mix(np.tile(s.T1,(len(V),1)),s.T2,h*(D['tete']>4)*.8); c=mix(c,s.T2,sstep(318,372,Q[:,2])*(D['tete']<4)*.6); j=np.exp(-((np.abs(V[:,0])-61)/11)**2-((Q[:,2]-260)/7.5)**2)*(Q[:,1]<-15); return mix(c,C('ff9d86'),.55*j*(D['tete']<4))
    def zones(s,V,D):
        Q=V-H; mn,mx=np.minimum,np.maximum; x=np.abs(V[:,0]); Z=[]; leg=np.min([D[k] for k in D if k[1]=='_'],axis=0); ZO=lambda f,c,r=.55:Z.append((f,c,r,0.))
        la=np.interp(V[:,2],[96,130,165,195,215,240],[34,38,37,31,27,25]); pl=mx(mn(la-x,-50-V[:,1]),mn(124-V[:,2],36-x)); ZO(np.where(((D['corps']<16)|(D['cou']<16))&(D['tete']>1),mn(pl,leg+7),-50),s.VE,.7)
        ZO(np.where(D['tete']<4,mn((1-np.sqrt((Q[:,0]/47)**2+((Q[:,2]-243)/25)**2))*25,-20-Q[:,1]),-50),s.VE,.7); od=mn(D['od'],D['og']); ZO(np.where(od<3,D['tete']-od-1,-50),s.CO)
        cr=np.min([ell(Q,a,b) for a,b in (((0,-8,364),(6,11,15)),((0,20,366),(7,13,20)),((0,50,352),(7,14,19)))]+[ell(V,(0,y,z-2),(5.5,12,[13,17,19,18,16,14][i])) for i,(y,z) in enumerate(s.dos)],axis=0); base=mn(s.crane(Q),D['corps']); ZO(mn(mn(base-2.2,2.5-cr),10-x),s.CO)
        co=chaine(ab(Q),[A(q,float) for q in ((28,12,350),(32.5,18,363),(36,26,376),(38,35.5,388),(38,46,398),(36,56.5,406),(33,66,411.5))],[14,12.6,11,9.4,7.8,6.2,4.6],5); ZO(mn(1.2-co,s.crane(Q)-3),s.CN,.4)
        tq=(D['queue']<4)&(V[:,1]>112); tr=chaine(V,TAIL,[30,28,24,19,14.5,11,8],8); ZO(np.where(tq,mx(V[:,2]-287,mn(tr-1.8,7-x)),-50),s.CO)
        for k in CLES: S=mir(V,1 if HIP[k][0]>0 else -1); f=FOOT[k]; g=np.min([cap(S,(64+13*j,f[1]-38+3*abs(j),9),(64+14*j,f[1]-50+3*abs(j),5),5,1.6) for j in (-1,0,1)],axis=0); ZO(np.where(s.pres(V,k),mn(1-g,f[1]-38.5-V[:,1]),-50),s.CN,.35)
        return Z
LOOKS={'nova':Nova,'mochi':Mochi,'braise':Braise}
def construit(nom,vox,dos):
    t0=time.time(); L=LOOKS[nom](); F=L.F; lo=A([-150,-176,-3.]); hi=A([150,262,470.]); B=20; n=np.ceil((hi-lo)/vox/B).astype(int)*B+1; G=np.full(n,50.,np.float32); ax=[lo[i]+vox*np.arange(n[i]) for i in range(3)]
    for i in range(0,n[0]-1,B):
        for j in range(0,n[1]-1,B):
            kk=list(range(0,n[2]-1,B)); c=np.stack([np.full(len(kk),lo[0]+vox*(i+B/2)),np.full(len(kk),lo[1]+vox*(j+B/2)),lo[2]+vox*(A(kk)+B/2)],-1); d=F(c)
            for z,k in enumerate(kk):
                if abs(d[z])>vox*B*2.1:
                    if d[z]<0: G[i:i+B+1,j:j+B+1,k:k+B+1]=-50
                    continue
                G[i:i+B+1,j:j+B+1,k:k+B+1]=F(np.stack(np.meshgrid(ax[0][i:i+B+1],ax[1][j:j+B+1],ax[2][k:k+B+1],indexing='ij'),-1))
    V,T,_,_=measure.marching_cubes(G,0,spacing=(vox,)*3); V=V+lo; m=coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(V),)*2); _,lab=connected_components(m,False); bc=np.bincount(lab); keep=lab==bc.argmax(); print(nom,len(V),'points, morceaux',sorted(bc)[::-1][:4],round(time.time()-t0),'s'); idx=np.cumsum(keep)-1; T=idx[T[keep[T[:,0]]]]; V=V[keep]
    def grad(P,e=.6): g=np.stack([F(P+np.eye(3)[i]*e)-F(P-np.eye(3)[i]*e) for i in range(3)],-1); return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-6)
    for _ in range(2): V=V-grad(V)*np.clip(F(V),-1,1)[:,None]*.8
    N=grad(V,.8)
    if np.einsum('ij,ij->i',V[T[:,0]],np.cross(V[T[:,1]],V[T[:,2]])).sum()<0: T=T[:,::-1]
    D=L.champs(V); W=np.zeros((len(V),20)); ss=sstep; dB,dN,dH=D['corps'],D['cou'],D['tete']; q=D['queue']; h=np.clip((V[:,2]-190)/(232-190),0,1); loin=q>6
    tete=ss(9,-7,dH-np.minimum(dN,dB)); tete=np.where((V[:,2]>228)&loin,np.maximum(tete,ss(228,240,V[:,2])),tete)*np.where(loin|(V[:,1]<60),1,0); cou=ss(6,-10,dN-dB)*(V[:,2]>186)*loin
    wt=np.maximum(tete,cou*ss(.45,1,h)); wb=np.minimum((1-tete)*(1-cou*ss(0,.6,h)),1-wt); W[:,2]=wt; W[:,0]=wb; W[:,1]=np.maximum(0,1-wt-wb); fO=[]
    for j,e in ((3,'od'),(4,'og')): w=ss(6,-5,D[e]-dH)*(V[:,2]>255)*(np.sign(V[:,0])==(-1 if j==3 else 1)); W*=(1-w)[:,None]; W[:,j]+=w; fO.append(w-.5)
    Ld=np.linalg.norm(V[:,None]-A(TAIL)[None],axis=-1); s=(np.exp(-Ld/9)*np.arange(7)).sum(1)/np.maximum(np.exp(-Ld/9).sum(1),1e-30)/6; wq=ss(8,-8,q-dB)*(V[:,1]>100); W*=(1-wq)[:,None]; q2=ss(.18,.5,s); q3=ss(.5,.85,s); W[:,5]+=wq*(1-q2); W[:,6]+=wq*(q2-q3).clip(0); W[:,7]+=wq*np.minimum(q2,q3)
    fP,fG=[],np.zeros(len(V))
    for i,k in enumerate(CLES):
        sd=np.sign(HIP[k][0]); pres=(V[:,0]*sd>0)&((V[:,1]<20)==(HIP[k][1]<0)); lg=np.minimum(D['c_'+k],D['t_'+k]); w=ss(10,-10,lg-dB)*pres; w=np.where((V[:,2]<88)&pres&(V[:,0]*sd>38),np.maximum(w,ss(88,78,V[:,2])*(lg<dB)),w); g=ss(KNEE[k][2]+15,KNEE[k][2]-15,V[:,2]); pi=ss(37,21,V[:,2]); W*=(1-w)[:,None]; W[:,8+i]+=w*(1-g); W[:,12+i]+=w*g*(1-pi); W[:,16+i]+=w*g*pi; fP.append(w-.5)
    fT=tete-.5; fC=np.where(cou>.02,np.minimum(cou-.5,(V[:,2]-193)/20),-.5); W/=W.sum(1,keepdims=True)
    ao=np.zeros(len(V)); tot=0
    for hh,wg in ((3,.7),(7,.9),(15,1),(30,1),(55,.7)): ao+=wg*np.clip(1-F(V+N*hh)/hh,0,1.4); tot+=wg
    ao=np.clip(1-1.05*ao/tot,0,1); vo=coo_matrix((np.ones(len(T)*6),(np.r_[T[:,0],T[:,1],T[:,2],T[:,1],T[:,2],T[:,0]],np.r_[T[:,1],T[:,2],T[:,0],T[:,0],T[:,1],T[:,2]])),shape=(len(V),)*2).tocsr(); vo.data[:]=1; dg=np.maximum(np.asarray(vo.sum(1)).ravel(),1)
    for _ in range(14): ao=.35*ao+.65*(vo@ao)/dg
    col=np.clip(L.couleur(V,D),0,1); Z=L.zones(V,D); vu=col.copy(); r=np.full(len(V),L.mat); e=np.zeros(len(V))
    for f,k,ru,lu in Z: g=ss(-1.3,1.3,f); vu=mix(vu,k,g); r=r*(1-g)+ru*g; e=e*(1-g)+lu*g
    fl=np.stack([fO[0],fO[1],fT,wq-.5,*fP,fC,88-V[:,2],V[:,2]-152,-(V-H)[:,1]],1)
    gl=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],-1); os.makedirs(dos,exist_ok=True)
    for k,a in dict(p=gl(V)*.001,n=gl(N),c=np.concatenate([col,ao[:,None]],1),m=np.stack([r,e],1),w=W,f=fl,u=vu,z=np.clip(np.stack([z[0] for z in Z],1),-60,60)).items(): a.astype('f4').tofile(f'{dos}/{k}')
    T.astype('u4').tofile(f'{dos}/t')
    # points poses sur le visage : truffe et bouche
    def surface(x,z):
        y=np.linspace(-140,-40,1001); P=np.stack([np.full(1001,x),y,np.full(1001,z)],-1)+H; d=L.tete(P-H); i=np.argmax(d<0); return [round(float(v),5) for v in (x*.001,(z+5)*.001,(58-y[i])*.001)]
    zn,zb,lb={'nova':(262,250,10),'mochi':(268,256,8.5),'braise':(270,255,11)}[nom]; json.dump(dict(zones=[dict(c=[round(float(x),4) for x in k],r=ru,e=lu) for _,k,ru,lu in Z],nez=surface(0,zn),bouche=[surface(x,zb+(2.2-3.4*abs(math.sin(math.pi*x/lb))**.8 if nom!='braise' else -1.4+4*(x/lb)**2)) for x in np.linspace(-lb,lb,25)]),open(f'{dos}/visage.json','w')); print('fini',round(time.time()-t0),'s, ombre',ao.mean().round(2))
if __name__=='__main__': construit(sys.argv[1],float(sys.argv[2]),sys.argv[3])
