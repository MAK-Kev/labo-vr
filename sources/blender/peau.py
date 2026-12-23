# Peau lisse de Zeus : un seul maillage continu (corps, tete, oreilles, pattes, queue) qui se plie avec les articulations.
# Reprend les volumes de zeus.py ; sortie : out/peau.npz (mm -> m, repere glTF)
import numpy as np, math, re, sys, time
from skimage import measure
R='/home/claude/av/'; src=open(R+'blender/zeus.py').read()
class Vector(tuple):
    def __new__(c,v): return tuple.__new__(c,v)
    def __add__(a,b): return Vector([x+y for x,y in zip(a,b)])
    x=property(lambda s:s[0]); y=property(lambda s:s[1]); z=property(lambda s:s[2])
H=np.array([0,-58,5.]); T0=Vector((0,78,112)); EYE=(29,-56,282); ER=17
HIP,KNEE,FOOT={},{},{}
for f,yh,dy in (('avant',-32,-1),('arriere',88,1)):
    for s,L in ((-1,'droite'),(1,'gauche')): k=f+'_'+L; HIP[k]=(s*43,yh,152); KNEE[k]=(s*62,yh+(5 if dy<0 else 9),88); FOOT[k]=(s*62,yh-(7 if dy<0 else 5),20)
TAIL=[tuple(Vector(q)+T0) for q in ((0,60,50),(0,80,58),(0,98,74),(0,111,96),(0,117,121),(0,116,146),(0,110,168))]
a=src.index('def smin(a, b, k):'); b=src.index("fmat = bpy.data.materials"); exec(src[a:b])
a=src.index('def c_body(P):'); b=src.index('def pl_tete(P):'); exec(src[a:b])
CLES=['avant_droite','avant_gauche','arriere_droite','arriere_gauche']
def d_cou(P): # cou lisse, un peu plus large en bas
    t=np.clip((P[...,2]-160)/72,0,1); cy=-38-20*t; r=36+3*t-3*np.sin(t*math.pi); d=np.hypot(P[...,0],P[...,1]-cy)-r
    return np.maximum(d,np.abs(P[...,2]-196)-40)
def champs(P):
    Q=P-H; D={'corps':d_body(P),'cou':d_cou(P),'tete':d_head(Q),'od':d_ear(Q,-1),'og':d_ear(Q,1),'queue':d_tail(P)}
    for k in CLES: D['c_'+k]=d_cuisse(P,k); D['t_'+k]=d_tibia(P,k)
    return D
def union(D):
    d=smin(D['corps'],D['cou'],26); h=D['tete']
    # l'orbite reste nette : la tete se marie au cou, pas l'inverse
    d=smin(d,h,9); d=np.maximum(d,-D['orb']) if 'orb' in D else d
    for e in ('od','og'): d=smin(d,D[e],7)
    d=smin(d,D['queue'],12)
    for k in CLES: d=smin(d,smin(D['c_'+k],D['t_'+k],9),13)
    return d
def F(P):
    D=champs(P); d=union(D); return np.maximum(d,1.5-P[...,2])
def genre(vox,fich):
    t0=time.time(); lo=np.array([-126,-162,-3.]); hi=np.array([126,236,452.]); B=20; n=np.ceil((hi-lo)/vox/B).astype(int)*B+1; G=np.full(n,50.,np.float32); ax=[lo[i]+vox*np.arange(n[i]) for i in range(3)]
    for i in range(0,n[0]-1,B):
        for j in range(0,n[1]-1,B):
            c=np.stack(np.meshgrid([lo[0]+vox*(i+B/2)],[lo[1]+vox*(j+B/2)],[lo[2]+vox*(k+B/2) for k in range(0,n[2]-1,B)],indexing='ij'),-1); d=F(c)[0,0]
            for z,k in enumerate(range(0,n[2]-1,B)):
                if abs(d[z])>vox*B*1.9: 
                    if d[z]<0: G[i:i+B+1,j:j+B+1,k:k+B+1]=-50
                    continue
                g=np.stack(np.meshgrid(ax[0][i:i+B+1],ax[1][j:j+B+1],ax[2][k:k+B+1],indexing='ij'),-1); G[i:i+B+1,j:j+B+1,k:k+B+1]=F(g)
    V,T,_,_=measure.marching_cubes(G,0,spacing=(vox,)*3); V=V+lo; print('maillage',len(V),len(T),round(time.time()-t0),'s')
    # retire les volumes interieurs et les miettes : on garde le plus gros morceau
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    m=coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(V),)*2); _,lab=connected_components(m,False); big=np.bincount(lab).argmax(); print('morceaux',np.bincount(lab)[np.bincount(lab)>50]); keep=lab==big; idx=np.cumsum(keep)-1; T=idx[T[keep[T[:,0]]]]; V=V[keep]
    def grad(P,e=.6): 
        g=np.stack([F(P+np.eye(3)[i]*e)-F(P-np.eye(3)[i]*e) for i in range(3)],-1); return g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-6)
    for _ in range(2): V=V-grad(V)*np.clip(F(V),-1,1)[:,None]*.9
    N=grad(V,.9); vol=np.einsum('ij,ij->i',V[T[:,0]],np.cross(V[T[:,1]],V[T[:,2]])).sum()
    if vol<0: T=T[:,::-1]
    D=champs(V)
    # poids des articulations
    W=np.zeros((len(V),20)); ss=sstep; dB,dN,dH=D['corps'],D['cou'],D['tete']; h=np.clip((V[:,2]-190)/(232-190),0,1)
    tete=ss(9,-7,dH-np.minimum(dN,dB)); tete=np.where(V[:,2]>228,np.maximum(tete,ss(228,240,V[:,2])*(D['queue']>6)),tete); cou=ss(6,-10,dN-dB)*(V[:,2]>186)*(D['queue']>6)
    wt=np.maximum(tete,cou*ss(.45,1,h)); wb=(1-tete)*(1-cou*ss(0,.6,h)); wb=np.minimum(wb,1-wt); W[:,2]=wt; W[:,0]=wb; W[:,1]=np.maximum(0,1-wt-wb)
    for j,e in ((3,'od'),(4,'og')): w=ss(6,-5,D[e]-dH)*(V[:,2]>300); W*=(1-w)[:,None]; W[:,j]+=w
    seg=np.array(TAIL); L=np.linalg.norm(V[:,None]-seg[None],axis=-1); s=(np.exp(-L/9)*np.arange(7)).sum(1)/np.exp(-L/9).sum(1)/6; w=ss(8,-8,D['queue']-dB)*(V[:,1]>100); W*=(1-w)[:,None]; q2=ss(.18,.5,s); q3=ss(.5,.85,s); W[:,5]+=w*(1-q2); W[:,6]+=w*(q2-q3).clip(0); W[:,7]+=w*np.minimum(q2,q3)
    for i,k in enumerate(CLES):
        sd=np.sign(HIP[k][0]); pres=(V[:,0]*sd>0)&((V[:,1]<20)==(HIP[k][1]<0)); w=ss(10,-10,np.minimum(D['c_'+k],D['t_'+k])-dB)*pres; g=ss(KNEE[k][2]+15,KNEE[k][2]-15,V[:,2]); g=np.where(V[:,2]<KNEE[k][2]-15,1,g); w=np.where((V[:,2]<88)&pres&(V[:,0]*sd>40),np.maximum(w,ss(88,78,V[:,2])*(np.minimum(D['c_'+k],D['t_'+k])<dB)),w); pi=ss(37,21,V[:,2]); W*=(1-w)[:,None]; W[:,8+i]+=w*(1-g); W[:,12+i]+=w*g*(1-pi); W[:,16+i]+=w*g*pi
    o=np.argsort(-W,1)[:,:4]; pw=np.take_along_axis(W,o,1); pw/=pw.sum(1,keepdims=True)
    # couleurs, memes dessins que la coque
    Q=V-H; C=c_body(V); 
    def mele(C,c,w): return C*(1-w[:,None])+c*w[:,None]
    C=mele(C,CREME*np.ones((len(V),1)),cou*ss(-34,-62,V[:,1])*ss(236,214,V[:,2])*(1-tete)) if True else C
    C=mele(C,c_head(Q),ss(3,-3,dH-np.minimum(dN,dB)))
    for j,(e,sg) in enumerate((('od',-1),('og',1))): C=mele(C,c_ear(sg)(Q),ss(2.5,-2.5,D[e]-dH)*(V[:,2]>300))
    C=mele(C,c_tail(V),ss(3,-3,D['queue']-dB)*(V[:,1]>100))
    for k in CLES:
        sd=np.sign(HIP[k][0]); m=ss(4,-4,np.minimum(D['c_'+k],D['t_'+k])-dB)*(V[:,0]*sd>0)*((V[:,1]<20)==(HIP[k][1]<0)); C=mele(C,c_limb(30,58)(V),m)
    # ombres douces dans les creux
    ao=np.zeros(len(V)); tot=0
    for hh,wg in ((3,.7),(7,.9),(15,1),(30,1),(55,.7)):
        d=F(V+N*hh); ao+=wg*np.clip(1-d/hh,0,1.4); tot+=wg
    ao=np.clip(1-1.05*ao/tot,0,1)
    noms=['dos','ventre','tete_avant','tete_arriere','oreille_droite','oreille_gauche','queue']+['haut_patte_'+k for k in CLES]+['bas_patte_'+k for k in CLES]
    ID=np.where(V[:,2]>152,0,1); th=W[:,2]>.5; ID=np.where(th,np.where(Q[:,1]<0,2,3),ID); ID=np.where(W[:,3]>.5,4,ID); ID=np.where(W[:,4]>.5,5,ID); ID=np.where(W[:,5:8].sum(1)>.5,6,ID)
    for i in range(4): b=W[:,12+i]+W[:,16+i]; ID=np.where(W[:,8+i]+b>.5,np.where(b>W[:,8+i],11+i,7+i),ID)
    gl=lambda A:np.stack([A[:,0],A[:,2],-A[:,1]],-1)
    np.savez(fich,p=gl(V)*.001,n=gl(N),c=np.concatenate([C,ao[:,None]],1),ij=o,pj=pw,id=ID,t=T,noms=noms); print('fini',round(time.time()-t0),'s, ombre moy',ao.mean().round(2))
genre(float(sys.argv[1]),sys.argv[2])
