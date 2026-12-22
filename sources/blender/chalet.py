import sys;sys.path.insert(0,'/home/claude/av/blender')
from monde import *
Q=sys.argv[1] if len(sys.argv)>1 else 'essai'
reset();rg=np.random.default_rng(5)
mat('bois','a29580',1.9,ratio=.5);mat('bois_mur','a4937b',2.2,ratio=.5);mat('bois_sombre','635244',1.7,ratio=.5);mat('bois_plafond','978671',2.2,ratio=.5)
mat('pierre','96948c',1.7);mat('brique','7a5a4a',1.2);mat('laine_creme','ded3bf',.42);mat('laine_rouille','a5563a',.42);mat('laine_verte','5d6b52',.42);mat('tissu_lin','cbbfa9',.30);mat('tapis','a88a7c',1)
mat('metal_noir','35363a',1.2);mat('laiton','b98f4c',1);mat('ceramique','ddd6c8',1);mat('ceramique_bleue','4a6479',1);mat('papier','e6dcc6',1);mat('cire','efe2c4',1);mat('ecorce','6d5a48',.7);mat('cendre','4a4643',1);mat('livre1','7b2f2a',1);mat('livre2','2f4a55',1);mat('livre3','b98b3e',1);mat('livre4','4b5a3c',1);mat('livre5','d9cdb4',1)
for n in('ampoule','braise','flamme_bougie','verre','abatjour'):mat(n,'ffffff')
w=W();X,Y0,Y1,E_,F_=3.4,-2.8,3.3,2.4,3.95
sl=math.atan2(F_-E_,X)
w.box((2*X,Y1-Y0,.1),'bois',(0,(Y0+Y1)/2,-.05),bevel=0,atlas='a',uv='monde',turn=True)
for s in(-1,1):
    w.box((.12,Y1-Y0,E_),'bois_mur',(s*(X+.06),(Y0+Y1)/2,E_/2),bevel=0,atlas='a')
    L=math.hypot(X,F_-E_);w.box((L+.05,Y1-Y0,.08),'bois_plafond',(s*X/2,(Y0+Y1)/2,(E_+F_)/2+.05),(0,s*math.degrees(sl),0),bevel=0,atlas='a',turn=True)
def mur(pts,y,ep=.12):  # polygone dans le plan xz
    return w.prism([(x,z) for x,z in pts],ep,'bois_mur',loc=(0,y,0),rot=(90,0,0),atlas='a')
mur([(-X,0),(X,0),(X,E_),(0,F_),(-X,E_)],Y0-.06)
WL,WR,WB,WT=.15,2.95,.62,2.2;ym=Y1+.06
mur([(-X,0),(WL,0),(WL,2.4+ (F_-E_)*0+.0),(WL,F_-(F_-E_)*WL/X),(0,F_),(-X,E_)],ym);mur([(WR,0),(X,0),(X,E_),(WR,F_-(F_-E_)*WR/X)],ym);mur([(WL,0),(WR,0),(WR,WB),(WL,WB)],ym);mur([(WL,WT),(WR,WT),(WR,F_-(F_-E_)*WR/X),(WL,F_-(F_-E_)*WL/X)],ym)
# fenetre
for z in(WB,WT):w.box((WR-WL+.2,.2,.09),'bois_sombre',((WL+WR)/2,Y1+.02,z),atlas='a',bevel=.012)
for x in(WL,WR):w.box((.09,.2,WT-WB),'bois_sombre',(x,Y1+.02,(WB+WT)/2),atlas='a',bevel=.012,turn=True)
for x in(WL+(WR-WL)/3,WL+2*(WR-WL)/3):w.box((.055,.09,WT-WB),'bois_sombre',(x,Y1+.05,(WB+WT)/2),atlas='a',bevel=.01,turn=True)
w.box((WR-WL,.07,.045),'bois_sombre',((WL+WR)/2,Y1+.05,1.72),atlas='a',bevel=.01)
w.quad(WR-WL,WT-WB,'verre',((WL+WR)/2,Y1+.1,(WB+WT)/2))
# poutres
w.box((.2,Y1-Y0,.24),'bois_sombre',(0,(Y0+Y1)/2,F_-.13),atlas='a',bevel=.02,turn=False)
for y in(-1.9,-.2,1.5):
    w.box((2*X,.17,.2),'bois_sombre',(0,y,E_+.08),atlas='a',bevel=.02);w.box((.14,.15,F_-E_-.3),'bois_sombre',(0,y,(E_+F_)/2+.05),atlas='a',bevel=.015,turn=True)
    for s in(-1,1):w.box((L,.13,.15),'bois_sombre',(s*X/2,y,(E_+F_)/2-.06),(0,s*math.degrees(sl),0),atlas='a',bevel=.015)
for x in(-X+.02,X-.02):w.box((.04,Y1-Y0,.12),'bois_sombre',(x,(Y0+Y1)/2,.06),atlas='a',bevel=.01)
for x in(-X+.08,X-.08):
    for y in(Y0+.08,Y1-.08):w.box((.16,.16,E_),'bois_sombre',(x,y,E_/2),atlas='a',bevel=.02,turn=True)
# --- cheminee en pierres
fx,fw,fh=-1.5,.92,.78
def pierre_mur(x0,x1,z0,z1,y,ep,trou=None):
    z=z0
    while z<z1-.02:
        h=min(rg.uniform(.13,.22),z1-z);h=z1-z if z1-z-h<.07 else h;x=x0
        while x<x1-.02:
            l=rg.uniform(.18,.4);l=x1-x if x1-x-l<.12 else l
            segs=[(x,x+l)]
            if trou and z<trou[2] :
                a,b,_=trou;segs=[q for q in((x,min(x+l,a)),(max(x,b),x+l)) if q[1]-q[0]>.03]
            for a_,b_ in segs:w.box((b_-a_-.012,ep+rg.uniform(-.015,.03),h-.012),'pierre',((a_+b_)/2,y,z+h/2),(rg.uniform(-1,1),0,rg.uniform(-1.2,1.2)),bevel=.022,seg=3,atlas='b')
            x+=l
        z+=h
y=Y1-.24
w.box((1.62,.40,1.24),'cendre',(fx,Y1-.16,.64),atlas='a',bevel=0) if False else None
for s in(-1,1):w.box((.33,.40,1.2),'cendre',(fx+s*(fw/2+.18),Y1-.2,.6),bevel=0)
w.box((1.6,.40,.36),'cendre',(fx,Y1-.2,.2+fh+.18),bevel=0);w.box((fw+.1,.03,fh+.1),'brique',(fx,Y1-.02,.2+fh/2),bevel=0);w.box((1.2,.36,F_-1.3),'cendre',(fx,Y1-.18,1.3+(F_-1.3)/2-.25),bevel=0)
pierre_mur(fx-.84,fx+.84,.16,1.22,Y1-.40,.09,(fx-fw/2,fx+fw/2,.16+fh))
pierre_mur(fx-.64,fx+.64,1.34,3.5,Y1-.37,.09)
for s in(-1,1):
    w.T=Matrix.Translation((fx+s*.84,Y1-.21,0))@Matrix.Rotation(R(90),4,'Z');pierre_mur(-.21,.21,.16,1.22,0,.09)
    w.T=Matrix.Translation((fx+s*.62,Y1-.18,0))@Matrix.Rotation(R(90),4,'Z');pierre_mur(-.2,.18,1.34,3.4,0,.09);w.T=Matrix()
for s in(-1,1):w.box((.02,.36,fh),'brique',(fx+s*(fw/2+.005),Y1-.2,.16+fh/2),bevel=0)
w.box((fw,.36,.02),'cendre',(fx,Y1-.2,.17),bevel=0)
x=fx-.95
while x<fx+.94:
    l=min(rg.uniform(.3,.5),fx+.95-x);w.box((l-.012,.92,.13),'pierre',(x+l/2,Y1-.5,.085),bevel=.02,seg=3);x+=l
w.box((2.0,.36,.12),'bois_sombre',(fx,Y1-.42,1.285),bevel=.02,seg=3)
def buche(p,q,r,m='ecorce'):
    P,Z=Vector(p),Vector(q);w.tube([P,P.lerp(Z,.35)+Vector((0,0,.008)),P.lerp(Z,.7)-Vector((0,0,.006)),Z],lambda t:r*(1+.05*math.sin(9*t+p[0]*20)),m,14)
    d=(Z-P).normalized()
    for e,s in((P,-1),(Z,1)):
        o=(d*s).to_track_quat('Z','Y').to_euler();w.cyl(r*.86,.004,'laine_creme' if m=='x' else 'bois',e+d*s*.001,[math.degrees(a) for a in o],n=16,bevel=0)
buche((fx-.27,Y1-.24,.25),(fx+.27,Y1-.17,.25),.05);buche((fx-.24,Y1-.1,.245),(fx+.26,Y1-.13,.25),.045);buche((fx-.2,Y1-.12,.335),(fx+.22,Y1-.24,.34),.042)
for s in(-1,1):w.box((.02,.3,.02),'metal_noir',(fx+s*.2,Y1-.18,.2),bevel=.003);w.tube([(fx+s*.2,Y1-.33,.18),(fx+s*.2,Y1-.345,.28),(fx+s*.2,Y1-.33,.36)],.009,'metal_noir',10);w.sph(.018,'laiton',(fx+s*.2,Y1-.33,.37),n=16)
for _ in range(46):
    a,b=rg.normal(0,.13),rg.normal(0,.05);w.sph(rg.uniform(.012,.028),'braise',(fx+a,Y1-.17+b,.195),(1,1,.7),n=8,rot=(rg.uniform(0,90),0,0),atlas='n',smooth=80)
for k in range(9):
    i=k%3+0;row=0 if k<4 else(1 if k<7 else 2);c=[k,k-4,k-7][row];X0=fx+1.12+.13*c+.065*row;buche((X0,Y1-.62,.075+.115*row),(X0,Y1-.24,.075+.115*row),.058)
w.cyl(.075,.02,'metal_noir',(fx-1.13,Y1-.4,.01),n=32);w.cyl(.008,.74,'metal_noir',(fx-1.13,Y1-.4,.38),n=12,bevel=0)
for k,a in enumerate((0,120,240)):
    ox,oy=.045*math.cos(R(a)),.045*math.sin(R(a));w.cyl(.005,.56,'metal_noir',(fx-1.13+ox,Y1-.4+oy,.4),n=10,bevel=0);w.sph(.013,'laiton',(fx-1.13+ox,Y1-.4+oy,.69),n=14)
# manteau : bougies, cadre, livres, vase
def bougie(x,y,z,r,h):
    w.lathe([(0,0),(r*1.5,0),(r*1.6,.006),(r*1.5,.01),(0,.01)],'laiton',28,loc=(x,y,z));w.lathe([(r,.008),(r,h),(r*.86,h+.003),(r*.5,h-.004),(0,h-.004)],'cire',28,loc=(x,y,z));w.cyl(.0012,.014,'metal_noir',(x,y,z+h+.002),n=6,bevel=0);w.lathe([(0,0),(.0042,.006),(.0048,.012),(.0024,.024),(0,.034)],'flamme_bougie',14,loc=(x,y,z+h+.004),atlas='n')
mz=1.345;bougie(fx-.78,Y1-.44,mz,.027,.13);bougie(fx-.68,Y1-.38,mz,.023,.08);bougie(fx+.8,Y1-.42,mz,.027,.1)
w.box((.62,.03,.46),'bois_sombre',(fx+.02,Y1-.44,mz+.24),(-7,0,0),bevel=.008);w.box((.53,.008,.37),'papier',(fx+.02,Y1-.458,mz+.24),(-7,0,0),bevel=0)
for k,(h,m) in enumerate(((.10,'livre2'),(.075,'laine_verte'),(.05,'livre4'))):
    P=[(-.25,-.17)]+[(-.25+.05*i,-.17+h*2*(.45+.35*math.sin(i*.9+k*2.1)+.2*math.sin(i*2.3+k))) for i in range(11)]+[(.25,-.17)]
    w.prism(P,.002,m,loc=(fx+.02,Y1-.466+.0-.002*k,mz+.24),rot=(83,0,0))
w.sph(.024,'cire',(fx+.13,Y1-.477,mz+.345),(1,.1,1),n=24)
w.lathe([(0,0),(.04,0),(.062,.05),(.058,.1),(.026,.15),(.03,.175),(.024,.172),(.02,.15),(0,.14)],'ceramique_bleue',36,loc=(fx+.52,Y1-.4,mz))
for k in range(7):
    a=k*.9;p=[(fx+.52,Y1-.4,mz+.16),(fx+.52+.04*math.cos(a),Y1-.4+.03*math.sin(a),mz+.3),(fx+.52+.11*math.cos(a),Y1-.4+.07*math.sin(a),mz+.4+.03*(k%3))];w.tube(p,.0016,'livre3',6);
    for j in range(6):t=.45+.1*j;q=Vector(p[1]).lerp(Vector(p[2]),(t-.4)*1.6);w.sph(.007,'livre3',q+Vector((rg.normal(0,.006),rg.normal(0,.006),0)),(1,1,1.6),n=8)
def livres(x0,y0,z0,n,dx,dy,axe):
    p=0
    for _ in range(n):
        e=rg.uniform(.018,.042);h=rg.uniform(.17,.25);d=rg.uniform(.13,.17);m='livre%d'%rg.integers(1,6);c=p+e/2;pos=(x0+dx*c,y0+dy*c,z0+h/2);s=(d,e-.002,h) if axe=='y' else(e-.002,d,h)
        w.box(s,m,pos,bevel=.003);p+=e
    return p
# --- bibliotheque mur droit
bxx=X-.17;by0,by1=-1.9,.35
for yy in(by0,(by0+by1)/2,by1):w.box((.32,.035,2.0),'bois_sombre',(bxx,yy,1.0),bevel=.005,turn=True)
for k in range(6):w.box((.32,by1-by0,.03),'bois_sombre',(bxx,(by0+by1)/2,.08+.382*k),bevel=.005)
w.box((.015,by1-by0,1.95),'bois_sombre',(X-.012,(by0+by1)/2,1.0),bevel=0)
for k in range(5):
    for c in range(2):
        y0=by0+.03+c*(by1-by0)/2;z=.097+.382*k
        if (k,c) in((2,1),):bougie(bxx,y0+.2,z,.03,.09);w.lathe([(0,0),(.05,0),(.07,.06),(.05,.12),(.03,.13),(0,.12)],'ceramique',32,loc=(bxx,y0+.48,z));continue
        if (k,c)==(3,0):w.lathe([(0,0),(.075,0),(.09,.07),(.085,.1),(.08,.1),(.07,.02),(0,.02)],'ceramique_bleue',36,loc=(bxx,y0+.8,z));livres(bxx,y0,z,19,0,1,'y');continue
        n=int(rg.integers(22,33));n=min(n,31);p=livres(bxx+.02,y0,z,n if k else 12,0,1,'y')
        if not k:
            for q in range(5):w.box((.17,.24,.03),'livre%d'%(q%5+1),(bxx,y0+.75,z+.016+.031*q),(0,0,rg.uniform(-9,9)),bevel=.003)
# --- bureau
cy=1.15;tz=.75
w.box((1.75,.8,.045),'bois',(0,cy,tz-.022),bevel=.014,seg=4)
for sx in(-1,1):
    for sy in(-1,1):w.cyl(.034,tz-.05,'bois_sombre',(sx*.78,cy+sy*.31,(tz-.05)/2),(sy*3,-sx*3,0),n=24,r2=.026,bevel=.004)
    w.box((.03,.6,.07),'bois_sombre',(sx*.765,cy,tz-.085),bevel=.005)
for sy in(-1,1):w.box((1.5,.03,.07),'bois_sombre',(0,cy+sy*.3,tz-.085),bevel=.005)
w.glb('/home/claude/av/src3d/DiffuseTransmissionTeacup.glb',(.62,cy-.1,tz),40,1.0)
w.box((.17,.24,.028),'livre2',(-.66,cy+.12,tz+.014),(0,0,14),bevel=.003);w.box((.16,.22,.024),'livre3',(-.665,cy+.118,tz+.04),(0,0,5),bevel=.003)
for s in(-1,1):w.grid(lambda u,v,s=s:(s*u*.145,-.105+.21*v,.004+.013*math.sin(math.pi*min(u*1.35,1))*(1-u*.6)),10,3,'papier',ep=.002,loc=(-.6,cy-.2,tz),rot=(0,0,8),uv='garder')
w.cyl(.0042,.15,'bois_sombre',(-.42,cy-.17,tz+.006),(0,90,62),n=10,bevel=.001);bougie(-.36,cy+.27,tz,.024,.07)
# lampe de bureau
lx,ly=.5,cy+.24;w.cyl(.075,.018,'laiton',(lx,ly,tz+.009),n=40);w.cyl(.007,.34,'laiton',(lx,ly,tz+.18),n=14,bevel=0);w.lathe([(.085,.0),(.125,-.15),(.122,-.15),(.082,.0)],'abatjour',48,loc=(lx,ly,tz+.45),atlas='n');w.sph(.022,'ampoule',(lx,ly,tz+.35),n=16,atlas='n')
# --- banc sous la fenetre, coussins, rideaux
w.box((WR-WL,.46,.05),'bois',((WL+WR)/2,Y1-.24,.43),bevel=.01);w.box((WR-WL,.04,.4),'bois_sombre',((WL+WR)/2,Y1-.45,.2),bevel=.008)
for i in range(3):w.box((.8,.012,.3),'bois_sombre',(WL+.48+.93*i,Y1-.473,.2),bevel=.006)
def coussin(loc,rot,s,m,ep=.09):
    f=lambda c:math.copysign(abs(c)**.55,c)
    def g(u,v):
        a=2*math.pi*u;b=math.pi*(v-.5);r=math.cos(b);k=max(abs(math.cos(a)),abs(math.sin(a)));q=abs(r)**.62;x,y=f(math.cos(a))*q,f(math.sin(a))*q;return(x*s/2*(1-.05*(1-abs(y))),y*s/2*(1-.05*(1-abs(x))),ep*math.sin(b)*(1-.55*max(abs(x),abs(y))**3))
    w.grid(g,36,14,m,loc=loc,rot=rot,smooth=80,uv='x')
def matelas(x0,x1,y,z,d,h,m):
    f=lambda u,v:None
    w.box((x1-x0,d,h),m,((x0+x1)/2,y,z+h/2),bevel=.035,seg=5,smooth=80)
matelas(WL+.04,WR-.04,Y1-.24,.455,.42,.085,'laine_creme');coussin((WR-.24,Y1-.2,.76),(76,0,-32),.46,'laine_rouille');coussin((WR-.62,Y1-.2,.75),(72,8,-8),.42,'tissu_lin');coussin((WL+.3,Y1-.18,.75),(74,0,24),.44,'laine_verte')
for k in range(4):w.box((.42-.012*k,.3,.034),'laine_rouille' if k%2 else 'laine_creme',(WL+1.2,Y1-.25,.558+.034*k),(0,0,2*k-3),bevel=.016,seg=4,smooth=80)
w.cyl(.014,WR-WL+.7,'laiton',((WL+WR)/2,Y1-.12,2.36),(0,90,0),n=16)
for s,xa,xb in((-1,WL-.24,WL+.2),(1,WR-.12,WR+.32)):
    w.grid(lambda u,v,xa=xa,xb=xb:(xa+(xb-xa)*u+.02*math.sin(9*v+u*5)*(1-v),Y1-.12+.036*math.sin(u*2*math.pi*6.5+.7*math.sin(3*v))*(1-.25*v),.06+2.29*v),110,14,'tissu_lin',ep=.0025,smooth=80,uv='x')
    for i in range(7):w.torus(.02,.0028,'laiton',(xa+(xb-xa)*(i+.5)/7,Y1-.12,2.36),(0,90,0),n=20,k2=6)
# --- canape, tapis, pouf, plante, applique
w.glb('/home/claude/av/src3d/SheenWoodLeatherSofa.glb',(-2.75,-.75,0),90,1.0)
coussin((-2.93,-1.35,.62),(68,0,70),.44,'laine_verte');coussin((-2.9,-.98,.6),(64,0,98),.4,'tissu_lin')
w.box((3.0,2.1,.014),'tapis',(-.35,-.55,.007),bevel=.004,uv='garder') if False else w.grid(lambda u,v:(-1.55+3.1*u,-1.05+2.1*v,.012+.0015*math.sin(11*u+4*v)),24,16,'tapis',ep=.01,loc=(-.3,-.55,0),uv='garder',smooth=80)
for i in range(74):
    for s in(-1,1):w.tube([(-.3+s*1.55,-1.58+2.06*i/73,.01),(-.3+s*1.6,-1.58+2.06*i/73+rg.normal(0,.004),.004)],.0032,'laine_creme',5,pas=1)
coussin((1.55,-1.5,.2),(0,0,20),.62,'laine_rouille',.21);w.torus(.23,.012,'tissu_lin',(1.55,-1.5,.2),n=40)
w.sph(.02,'laiton',(1.55,-1.5,.408),(1,1,.4),n=16)
w.glb('/home/claude/av/src3d/DiffuseTransmissionPlant.glb',(2.95,1.6,0),140,1.0,24000)
# etagere / porte / patere mur du fond
w.box((1.0,.05,2.05),'bois_sombre',(1.9,Y0+.03,1.02),bevel=.01,turn=True,atlas='a')
for i in range(5):w.box((.17,.03,1.9),'bois',(1.52+.19*i,Y0+.06,1.02),bevel=.006,turn=True)
w.sph(.026,'laiton',(1.5,Y0+.12,1.02),n=20);w.box((.06,.012,.2),'laiton',(1.5,Y0+.08,1.02),bevel=.004)
w.box((1.3,.035,.14),'bois_sombre',(-.4,Y0+.03,1.68),bevel=.01)
for i in range(5):x=-.92+.26*i;w.tube([(x,Y0+.05,1.7),(x,Y0+.12,1.68),(x,Y0+.13,1.73)],.008,'laiton',10)
w.grid(lambda u,v:(-.92+.10*math.sin(2*math.pi*u)*(1.25-.8*v),Y0+.13+.055*math.cos(2*math.pi*u)*(1.2-.8*v)+.01*math.sin(14*u),1.0+.72*v),60,12,'laine_rouille',ep=.012,smooth=80,uv='x');w.grid(lambda u,v:(-.4+.07*math.sin(2*math.pi*u)*(1.2-.7*v),Y0+.12+.04*math.cos(2*math.pi*u),.95+.76*v),40,10,'laine_creme',ep=.010,smooth=80,uv='x')
w.lathe([(0,0),(.17,0),(.17,.012),(.155,.016),(0,.016)],'papier',56,loc=(-2.2,Y0+.05,1.75),rot=(90,0,0));w.torus(.168,.014,'laiton',(-2.2,Y0+.06,1.75),(90,0,0),n=56)
for k in range(12):a=k*math.pi/6;w.box((.006,.004,.022),'metal_noir',(-2.2+.14*math.sin(a),Y0+.069,1.75+.14*math.cos(a)),(0,math.degrees(a),0),bevel=0)
w.box((.006,.004,.09),'metal_noir',(-2.18,Y0+.071,1.78),(0,35,0),bevel=0);w.box((.005,.004,.12),'metal_noir',(-2.245,Y0+.073,1.77),(0,-65,0),bevel=0)
# guirlande
def guir(pts,n):
    P=[Vector(p) for p in pts];path=[]
    for a,b in zip(P,P[1:]):
        for i in range(n):t=i/n;q=a.lerp(b,t);q.z-=.17*4*t*(1-t);path.append(q)
    path.append(P[-1]);w.tube(path,.0022,'metal_noir',6,brut=True)
    for i,q in enumerate(path[1:-1]):
        w.cyl(.0055,.014,'metal_noir',(q.x,q.y,q.z-.008),n=10,bevel=0);w.sph(.0125,'ampoule',(q.x,q.y,q.z-.026),(1,1,1.25),n=12,atlas='n');GU.append(q)
GU=[]
guir([(-X+.1,-1.9,E_-.02),(-1.7,-1.05,E_+.02),(0,-1.9,E_-.02),(1.7,-1.05,E_+.02),(X-.1,-1.9,E_-.02)],9);guir([(-X+.1,1.42,E_-.03),(-1.7,1.42,E_-.03),(0,1.42,E_-.03),(1.7,1.42,E_-.03),(X-.1,1.42,E_-.03)],8)
# lanterne pres du canape
w.cyl(.21,.03,'bois_sombre',(-2.95,.55,.5),n=48,bevel=.006);w.cyl(.024,.49,'bois_sombre',(-2.95,.55,.25),n=20,bevel=0);w.cyl(.14,.02,'bois_sombre',(-2.95,.55,.01),n=40,bevel=.004)
w.lathe([(0,0),(.05,0),(.085,.07),(.07,.15),(.03,.2),(0,.2)],'ceramique',40,loc=(-2.95,.55,.515));w.cyl(.006,.12,'laiton',(-2.95,.55,.77),n=10,bevel=0);w.lathe([(.1,.0),(.17,-.2),(.167,-.2),(.097,0)],'abatjour',56,loc=(-2.95,.55,1.0),atlas='n');w.sph(.03,'ampoule',(-2.95,.55,.85),n=16,atlas='n')
# --- lumieres : A lampes + lune, B feu
for q in GU:point('A',(q.x,q.y,q.z-.03),.34,'ffcb94',.03)
point('A',(lx,ly,tz+.34),5.5,'ffd6a6',.05);aire('A',(lx,ly,tz+.3),(lx,ly,0),5,.2,'ffd6a6');point('A',(-2.95,.55,.85),7,'ffcf9c',.07);aire('A',(-2.95,.55,.79),(-2.95,.55,0),4,.3,'ffcf9c')
aire('A',((WL+WR)/2,Y1+.35,1.6),(.6,0,.2),26,WR-WL,'6f93d8',1.5)
for x,yy,z in((fx-.78,Y1-.44,mz+.15),(fx+.8,Y1-.42,mz+.12),(bxx,by0+.03+(by1-by0)/2+.2,.097+.764+.11),(-.36,cy+.27,tz+.09)):point('A',(x,yy,z),.55,'ffb878',.012)
point('B',(fx-.08,Y1-.2,.40),30,'ff9450',.11);point('B',(fx+.1,Y1-.24,.56),22,'ffa05a',.1);aire('B',(fx,Y1-.4,.5),(fx+.5,0,.3),46,.7,'ff9a58',.5)
res=fusion(w)
sz=dict(essai=(512,512,512,512),final=(2048,1536,1536,1536))[Q]
cuire(res,'chalet',{('a','A'):sz[0],('b','A'):sz[1],('a','B'):sz[2],('b','B'):sz[3]},dict(essai=24,final=24)[Q],'/home/claude/av/app/public/mondes',dict(A=1.6,B=2.6))
exporter(res,'/home/claude/av/out/chalet.glb')
