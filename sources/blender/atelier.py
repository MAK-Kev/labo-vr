import sys;sys.path.insert(0,'/home/claude/av/blender')
from monde import *
Q=sys.argv[1] if len(sys.argv)>1 else 'essai'
reset();rg=np.random.default_rng(8)
mat('beton','959699',3.0);mat('panneau','7b7f86',2.4);mat('plafond','55585e',3.0);mat('metal_noir','3a3d42',1.2);mat('brosse','c4c5c7',.8);mat('bois','a68c68',1.6,ratio=.5)
mat('caoutchouc','26282c',1);mat('peinture_orange','d9662a',1);mat('peinture_jaune','d8a521',1);mat('plastique_noir','2b2d31',1);mat('plastique_blanc','cfd2d4',1);mat('plastique_cyan','2a93a8',1);mat('cuivre','c08050',1);mat('ceramique','d8d4cb',1);mat('carton','a98a62',1);mat('tissu','6d7078',.35)
for n in ('neon_cyan','neon_magenta','neon_ambre','led_verte','led_blanche','ecran1','ecran2','ecran3','verre','holo'):mat(n,'ffffff')
w=W();X,Y0,Y1,H=3.7,-2.7,3.4,3.15
# --- enveloppe
w.box((2*X,Y1-Y0,.1),'beton',(0,(Y0+Y1)/2,-.05),bevel=0,atlas='a',uv='monde')
w.box((2*X,Y1-Y0,.1),'plafond',(0,(Y0+Y1)/2,H+.05),bevel=0,atlas='a')
for s in(-1,1):w.box((.12,Y1-Y0,H),'panneau',(s*(X+.06),(Y0+Y1)/2,H/2),bevel=0,atlas='a')
w.box((2*X,.12,H),'panneau',(0,Y0-.06,H/2),bevel=0,atlas='a')
WX,Z0,Z1=3.1,.86,2.72
w.box((2*X,.3,Z0),'panneau',(0,Y1+.15,Z0/2),bevel=0,atlas='a');w.box((2*X,.3,H-Z1),'panneau',(0,Y1+.15,(H+Z1)/2),bevel=0,atlas='a')
for s in(-1,1):w.box((X-WX,.3,Z1-Z0),'panneau',(s*(X+WX)/2,Y1+.15,(Z0+Z1)/2),bevel=0,atlas='a')
w.box((2*WX+.1,.42,.05),'metal_noir',(0,Y1+.1,Z0+.0),atlas='a',bevel=.012);w.box((2*WX+.1,.36,.05),'metal_noir',(0,Y1+.12,Z1),atlas='a',bevel=.012)
for x in(-WX,-1.05,1.05,WX):w.box((.075,.2,Z1-Z0),'metal_noir',(x,Y1+.14,(Z0+Z1)/2),atlas='a',bevel=.012)
w.quad(2*WX,Z1-Z0,'verre',(0,Y1+.2,(Z0+Z1)/2))
w.box((2*WX,.02,.018),'neon_cyan',(0,Y1-.03,Z0-.035),atlas='n',bevel=0)
# plinthes, poutres, gaines
for s in(-1,1):w.box((.05,Y1-Y0,.12),'metal_noir',(s*(X-.025),(Y0+Y1)/2,.06),atlas='a',bevel=.01)
w.box((2*X,.05,.12),'metal_noir',(0,Y0+.025,.06),atlas='a',bevel=.01);w.box((2*X,.05,.12),'metal_noir',(0,Y1-.025,.06),atlas='a',bevel=.01)
for y in(-1.7,.1,1.9):
    w.box((2*X,.16,.02),'metal_noir',(0,y,H-.21),atlas='a',bevel=.004);w.box((2*X,.02,.2),'metal_noir',(0,y,H-.1),atlas='a',bevel=.004)
    for s in(-1,1):w.box((.14,.2,.3),'metal_noir',(s*(X-.07),y,H-.28),atlas='a',bevel=.02)
for x,r in((-2.7,.15),(-2.3,.09)):
    w.cyl(r,Y1-Y0,'brosse',(x,(Y0+Y1)/2,H-.42),(90,0,0),n=36,atlas='a',bevel=0)
    for y in np.arange(Y0+.4,Y1,.95):w.cyl(r+.014,.04,'brosse',(x,y,H-.42),(90,0,0),n=36,atlas='a',bevel=.005);w.box((.012,.03,.3),'metal_noir',(x,y,H-.2),atlas='a',bevel=0)
w.box((.36,Y1-Y0,.012),'metal_noir',(2.5,(Y0+Y1)/2,H-.36),atlas='a',bevel=0)
for s in(-1,1):w.box((.012,Y1-Y0,.07),'metal_noir',(2.5+s*.18,(Y0+Y1)/2,H-.33),atlas='a',bevel=0)
for k in range(7):
    x=2.36+.045*k;w.tube([(x+.012*rg.normal(),y,H-.34+.008*rg.normal()) for y in np.linspace(Y0,Y1,9)],.012+.006*rg.random(),['caoutchouc','plastique_noir','peinture_orange','plastique_cyan'][k%4],8,atlas='a',pas=3)
for k in range(5):
    x0=rg.uniform(-1.2,2.2);y=rg.uniform(-2,-.4);w.tube([(x0,y,H-.1),(x0+.25,y+.05,H-.42-.1*k%.3),(x0+.7,y+.1,H-.36),(x0+1.0,y+.14,H-.1)],.011,'caoutchouc',8,atlas='a')
for i,(z,r) in enumerate(((.55,.03),(.66,.022),(.75,.016))):w.cyl(r,Y1-Y0,('cuivre','brosse','cuivre')[i],(X-.07,(Y0+Y1)/2,z),(90,0,0),n=18,atlas='a',bevel=0)
# suspensions au dessus du plan de travail
for x in(-.62,.62):
    w.box((.95,.13,.035),'metal_noir',(x,1.05,2.36),bevel=.008);w.box((.9,.085,.006),'led_blanche',(x,1.05,2.339),atlas='n',bevel=0)
    for d in(-.38,.38):w.cyl(.003,.62,'metal_noir',(x+d,1.05,2.68),n=8,bevel=0)
# --- plan de travail
bx,by,bz=2.5,.86,.75;cy=1.2
w.box((bx,by,.045),'bois',(0,cy,bz-.022),bevel=.006)
w.box((bx,.012,.05),'metal_noir',(0,cy-by/2-.004,bz-.024),bevel=.003);w.box((bx-.1,.006,.008),'neon_cyan',(0,cy-by/2-.012,bz-.045),atlas='n',bevel=0)
for sx in(-1,1):
    for sy in(-1,1):w.box((.06,.06,bz-.045),'metal_noir',(sx*(bx/2-.06),cy+sy*(by/2-.06),(bz-.045)/2),bevel=.006)
    w.box((.05,by-.18,.05),'metal_noir',(sx*(bx/2-.06),cy,.14),bevel=.005)
w.box((bx-.12,.04,.05),'metal_noir',(0,cy+by/2-.06,.14),bevel=.005)
for sx,k in((-1,3),(1,2)):
    w.box((.44,.6,.56),'panneau',(sx*(bx/2-.36),cy+.02,.43),bevel=.008)
    for i in range(k):z=.185+.56/k*(i+.5)-.035;w.box((.41,.02,.56/k-.02),'metal_noir',(sx*(bx/2-.36),cy-.29,z),bevel=.005);w.box((.16,.022,.012),'brosse',(sx*(bx/2-.36),cy-.312,z+.03),bevel=.004)
# projecteur holographique central
w.lathe([(.0,0),(.33,0),(.335,.008),(.325,.024),(.30,.03),(.292,.022),(.24,.022),(.23,.03),(.05,.034),(0,.034)],'metal_noir',72,loc=(0,cy,bz))
w.torus(.268,.0055,'neon_cyan',(0,cy,bz+.026),n=80,atlas='n');w.torus(.12,.003,'neon_cyan',(0,cy,bz+.034),n=60,atlas='n')
for k in range(12):a=k*math.pi/6;w.box((.03,.008,.006),'brosse',(.312*math.cos(a),cy+.312*math.sin(a),bz+.03),(0,0,math.degrees(a)),bevel=.001)
w.box((.62,.36,.004),'caoutchouc',(-.78,cy-.16,bz+.002),bevel=.0015)
# poste a souder, bobines, outils
w.box((.15,.13,.1),'plastique_noir',(-1.06,cy+.24,bz+.05),bevel=.012);w.quad(.07,.03,'ecran3',(-1.075,cy+.174,bz+.067));w.cyl(.012,.016,'plastique_cyan',(-1.01,cy+.17,bz+.06),(90,0,0),n=20)
w.lathe([(.04,0),(.042,.01),(.012,.02),(.016,.1),(.02,.105)],'brosse',24,loc=(-.86,cy+.27,bz));w.tube([(-.86,cy+.27,bz+.06),(-.84,cy+.2,bz+.13),(-.82,cy+.12,bz+.2)],.009,'plastique_cyan',12);w.tube([(-.82,cy+.12,bz+.2),(-.9,cy+.2,bz+.1),(-1.0,cy+.26,bz+.03)],.004,'caoutchouc',8)
for i,m in enumerate(('cuivre','peinture_orange','plastique_cyan')):
    q=(-.62+.085*i,cy+.31,bz+.045);
    for d in(-.03,.03):w.cyl(.044,.004,'plastique_noir',(q[0]+d,q[1],q[2]),(0,90,0),n=32,bevel=.001)
    w.cyl(.034,.056,m,q,(0,90,0),n=32,bevel=0)
w.cyl(.05,.11,'metal_noir',(-.98,cy-.02,bz+.055),n=6,bevel=.004)
for k in range(6):
    a=k*1.05;px,py=-.98+.024*math.cos(a),cy-.02+.024*math.sin(a);w.cyl(.0035,.12,'brosse',(px,py,bz+.09),(5*math.sin(a),5*math.cos(a),0),n=10,bevel=0);w.cyl(.009,.07,['peinture_orange','plastique_cyan','peinture_jaune'][k%3],(px+.003*math.cos(a),py,bz+.175),(5*math.sin(a),5*math.cos(a),0),n=14,bevel=.003)
def carte(x,y,z,r,sx=.085,sy=.056):
    w.T=Matrix.Translation((x,y,z))@Matrix.Rotation(R(r),4,'Z');w.box((sx,sy,.0016),'plastique_cyan',(0,0,.004),bevel=0)
    for _ in range(14):a=rg.uniform(.004,.014);w.box((a,rg.uniform(.004,.012),.003),['plastique_noir','brosse','cuivre'][rg.integers(3)],(rg.uniform(-.4,.4)*sx,rg.uniform(-.4,.4)*sy,.006),bevel=0)
    w.T=Matrix()
carte(-.72,cy-.18,bz+.004,18);carte(-.6,cy-.1,bz+.004,-35,.06,.03);carte(-.9,cy-.24,bz+.004,75,.05,.03)
# tasse, casque audio, cahier, ecran portable
w.lathe([(0,.004),(.034,.004),(.038,0),(.04,.006),(.041,.092),(.038,.094),(.037,.09),(.036,.012),(0,.01)],'ceramique',40,loc=(.98,cy-.2,bz));w.torus(.026,.0055,'ceramique',(1.03,cy-.2,bz+.05),(90,0,0),n=24)
w.box((.21,.297,.014),'plastique_noir',(.72,cy-.2,bz+.007),(0,0,-12),bevel=.003);w.box((.2,.287,.0105),'plastique_blanc',(.723,cy-.2,bz+.0072),(0,0,-12),bevel=0);w.cyl(.0045,.14,'peinture_orange',(.7,cy-.24,bz+.019),(0,90,30),n=12,bevel=.001)
w.tube([(1.02+.085*math.cos(t),cy+.24,bz+.075+.09*math.sin(t)) for t in np.linspace(0,math.pi,9)],.008,'plastique_noir',10)
for s in(-1,1):w.cyl(.038,.026,'plastique_noir',(1.02+s*.078,cy+.24,bz+.05),(0,90,0),n=32,bevel=.006);w.cyl(.034,.014,'tissu',(1.02+s*.062,cy+.24,bz+.05),(0,90,0),n=32,bevel=.005)
# --- mur gauche : outils, etabli lateral, imprimante 3D
w.box((.02,2.3,.95),'metal_noir',(-X+.02,.9,1.62),bevel=.004)
for y in np.arange(-.15,2.0,.09):
    for z in(1.28,1.5,1.72,1.94):w.cyl(.004,.003,'plastique_noir',(-X+.032,y,z),(0,90,0),n=6,bevel=0)
def cle(y,z,L,r):
    w.box((.008,.018,L),'brosse',(-X+.045,y,z),bevel=.003);w.cyl(r,.009,'brosse',(-X+.045,y,z+L/2),(0,90,0),n=24,bevel=.002);w.box((.012,r*.9,r*1.4),'metal_noir',(-X+.046,y,z+L/2+r*.6),bevel=0);w.torus(r*.8,r*.28,'brosse',(-X+.045,y,z-L/2-r*.6),(0,90,0),n=20,k2=8)
for i in range(6):cle(-.1+.1*i,1.82,.24-.022*i,.026-.002*i)
for i,m in enumerate(('peinture_orange','plastique_cyan','peinture_jaune','peinture_orange')):
    y=.62+.1*i;w.cyl(.005,.16,'brosse',(-X+.05,y,1.74),n=10,bevel=0);w.cyl(.015,.11,m,(-X+.05,y,1.87),n=16,bevel=.005)
for i in range(2):
    y=1.16+.17*i;w.tube([(-X+.05,y-.012,1.98),(-X+.05,y,1.9),(-X+.05,y+.03,1.74)],.01,'peinture_orange',10);w.tube([(-X+.05,y+.012,1.98),(-X+.05,y,1.9),(-X+.05,y-.03,1.74)],.01,'peinture_orange',10)
w.cyl(.075,.03,'metal_noir',(-X+.05,1.72,1.82),(0,90,0),n=40);w.torus(.06,.012,'peinture_jaune',(-X+.066,1.72,1.82),(0,90,0),n=36)
for r_ in range(2):
    for i in range(9):
        y=-.1+.235*i;z=1.22+.17*r_;m=['plastique_cyan','peinture_orange','plastique_noir','peinture_jaune'][(i*3+r_)%4];w.T=Matrix.Translation((-X+.11,y,z))
        w.box((.16,.2,.006),m,(0,0,0),bevel=.002);w.box((.006,.2,.12),m,(-.077,0,.06),bevel=.002);w.box((.006,.2,.075),m,(.077,0,.037),(0,12,0),bevel=.002)
        for s in(-1,1):w.box((.155,.006,.09),m,(0,s*.097,.045),bevel=.002)
        for _ in range(5):w.box((.02,.02,.02),['brosse','cuivre','plastique_noir'][rg.integers(3)],(rg.uniform(-.05,.05),rg.uniform(-.07,.07),.012),(rg.uniform(0,90),rg.uniform(0,90),0),bevel=.002)
        w.T=Matrix()
w.box((.7,2.5,.04),'metal_noir',(-X+.36,.9,.88),bevel=.005)
for y in(-.3,2.1):w.box((.66,.05,.86),'metal_noir',(-X+.36,y,.43),bevel=.006)
w.box((.62,2.3,.02),'panneau',(-X+.36,.9,.3),bevel=.004)
for i in range(4):w.box((.4+.04*rg.random(),.42,.3+.12*rg.random()),['carton','panneau','plastique_noir','carton'][i],(-X+.38,.1+.5*i,.49),(0,0,rg.uniform(-5,5)),bevel=.01)
px,py,pz=-X+.37,.18,.9
for a in(-1,1):
    for b in(-1,1):w.box((.03,.03,.5),'metal_noir',(px+a*.21,py+b*.21,pz+.25),bevel=.003)
for z in(.02,.485):
    for a in(-1,1):w.box((.45,.03,.03),'metal_noir',(px,py+a*.21,pz+z),bevel=.003);w.box((.03,.45,.03),'metal_noir',(px+a*.21,py,pz+z),bevel=.003)
w.box((.33,.33,.008),'brosse',(px,py,pz+.12),bevel=.002);w.box((.4,.02,.02),'brosse',(px,py+.05,pz+.31),bevel=.002);w.box((.05,.06,.07),'peinture_orange',(px+.03,py+.03,pz+.3),bevel=.006);w.cyl(.009,.025,'cuivre',(px+.03,py+.03,pz+.253),n=14,r2=.012,bevel=0)
w.lathe([(0,.0),(.055,0),(.075,.03),(.07,.07),(.045,.1)],'plastique_cyan',40,loc=(px+.0,py+.0,pz+.125));w.box((.36,.012,.008),'neon_ambre',(px,py-.19,pz+.465),atlas='n',bevel=0);w.quad(.1,.05,'ecran3',(px+.24,py,pz+.05),(0,0,90))
w.cyl(.1,.07,'peinture_orange',(px,py,pz+.55),(90,0,0),n=40,bevel=.004)
# bras robot sur socle
w.T=Matrix.Translation((-2.35,2.62,0))@Matrix.Rotation(R(-38),4,'Z')
w.cyl(.26,.5,'metal_noir',(0,0,.25),n=48,bevel=.012);w.cyl(.2,.1,'panneau',(0,0,.55),n=48,bevel=.01);w.torus(.205,.006,'neon_magenta',(0,0,.505),n=64,atlas='n')
w.cyl(.15,.2,'peinture_orange',(0,0,.69),n=48,bevel=.02);w.box((.2,.17,.26),'peinture_orange',(0,0,.86),bevel=.035);w.cyl(.105,.26,'metal_noir',(0,0,.96),(90,0,0),n=40,bevel=.012)
w.box((.13,.12,.62),'peinture_orange',(.11,0,1.25),(0,20,0),bevel=.035);w.cyl(.09,.23,'metal_noir',(.215,0,1.53),(90,0,0),n=40,bevel=.012);w.box((.5,.1,.115),'peinture_orange',(.45,0,1.5),(0,9,0),bevel=.03);w.cyl(.062,.17,'metal_noir',(.71,0,1.46),(90,0,0),n=36,bevel=.01)
w.cyl(.045,.17,'peinture_orange',(.75,0,1.36),(0,18,0),n=32,bevel=.01);w.cyl(.036,.05,'brosse',(.785,0,1.26),(0,18,0),n=32,bevel=.004)
for s in(-1,1):w.box((.02,.014,.11),'metal_noir',(.81,s*.028,1.19),(s*8,18,0),bevel=.004)
w.tube([(-.08,.1,.62),(-.16,.13,.95),(-.02,.13,1.3),(.16,.12,1.62),(.4,.1,1.6),(.66,.08,1.5)],.016,'caoutchouc',10)
w.T=Matrix()
# --- mur droit : baie serveur, grand ecran, enseigne
sx0=X-.42;w.box((.72,.66,2.08),'metal_noir',(sx0,2.55,1.04),bevel=.012);w.box((.02,.56,1.94),'plastique_noir',(sx0-.36,2.55,1.05),bevel=.004)
for i in range(18):
    z=.17+i*.103;w.box((.02,.53,.09),['metal_noir','panneau'][i%3==0],(sx0-.375,2.55,z),bevel=.004)
    for k in range(int(rg.integers(3,9))):w.box((.004,.008,.008),['led_verte','neon_cyan','neon_ambre','neon_magenta'][rg.choice(4,p=[.45,.3,.17,.08])],(sx0-.387,2.33+.035*k,z+.02),atlas='n',bevel=0)
    for k in range(6):w.box((.006,.03,.045),'plastique_noir',(sx0-.386,2.6+.036*k,z),bevel=0)
w.box((.06,1.86,1.08),'plastique_noir',(X-.05,.98,1.72),bevel=.012);w.quad(1.8,1.02,'ecran1',(X-.082,.98,1.72),(0,0,-90))
w.box((.5,1.7,.42),'panneau',(X-.28,.98,.36),bevel=.012);w.box((.52,1.74,.03),'bois',(X-.28,.98,.585),bevel=.005,turn=True)
for i in range(3):w.box((.02,.52,.34),'metal_noir',(X-.535,.43+.55*i,.36),bevel=.006);w.box((.022,.18,.012),'brosse',(X-.55,.43+.55*i,.47),bevel=.003)
w.box((.3,.16,.17),'plastique_noir',(X-.25,.36,.69),bevel=.02);w.cyl(.055,.02,'metal_noir',(X-.41,.36,.69),(0,90,0),n=32)
for i in range(7):w.box((.16+.05*rg.random(),.024+.014*rg.random(),.2+.05*rg.random()),['plastique_blanc','peinture_orange','plastique_cyan','plastique_noir'][rg.integers(4)],(X-.24,1.46+.045*i,.71),bevel=.003)
# mur du fond : porte, enseigne neon, caisses
w.box((1.16,.1,2.28),'metal_noir',(-1.5,Y0+.04,1.14),bevel=.015,atlas='a')
for s in(-1,1):w.box((.48,.06,2.1),'panneau',(-1.5+s*.245,Y0+.09,1.07),bevel=.012)
for i in range(6):w.prism([(-.09,-.06),(-.01,-.06),(.09,.06),(.01,.06)],.004,'peinture_jaune',loc=(-1.93+.17*i,Y0+.125,.3),rot=(90,0,0))
w.box((.6,.02,.05),'neon_ambre',(-1.5,Y0+.1,2.36),atlas='n',bevel=.004)
w.box((2.3,.05,.9),'metal_noir',(1.25,Y0+.03,1.86),bevel=.02)
w.text('ZEUS LAB',.42,'neon_magenta',(1.25,Y0+.085,1.93),(90,0,180),tube=.0085);w.tube([(.3,Y0+.085,1.6),(2.2,Y0+.085,1.6)],.007,'neon_cyan',10,brut=True,atlas='n')
for x,z,s,m in((.55,.25,.5,'panneau'),(1.12,.22,.44,'metal_noir'),(.62,.68,.36,'peinture_orange'),(1.75,.3,.6,'panneau')):
    w.box((s,s*.9,s if z<.5 else .34),m,(x,Y0+.36,z),(0,0,rg.uniform(-8,8)),bevel=.018)
    for d in(-1,1):w.box((.02,s*.92,s*.9 if z<.5 else .3),'metal_noir',(x+d*s*.32,Y0+.36,z),bevel=.004)
# coin detente : pouf et plante
w.glb('/home/claude/av/src3d/DiffuseTransmissionPlant.glb',(3.0,3.0,.0),30,1.0,26000)
w.glb('/home/claude/av/src3d/DiffuseTransmissionPlant.glb',(-3.05,-2.2,.0),200,1.0,14000)
# lignes lumineuses
for s in(-1,1):w.box((.018,Y1-Y0-.2,.018),('neon_magenta','neon_cyan')[s>0],(s*(X-.03),(Y0+Y1)/2,H-.02),atlas='n',bevel=0)
w.box((2*X-.3,.018,.018),'neon_magenta',(0,Y0+.03,H-.02),atlas='n',bevel=0)
w.box((.012,2.3,.01),'neon_cyan',(-X+.05,.9,1.19),atlas='n',bevel=0)
# --- lumieres : A travail, B ambiance neon + ville
for x in(-.62,.62):aire('A',(x,1.05,2.33),(x,1.05,0),24,.9,'fff0dc',.09)
aire('A',(-X+.36,.9,2.7),(-X+.36,.9,0),10,2.2,'ffe9cf',.2);aire('A',(0,-1.2,H-.3),(0,-1.2,0),16,1.8,'e6efff',.3);aire('A',(X-.5,1,2.9),(X-.5,1,0),7,1.8,'e6efff',.2)
aire('B',(0,Y1+.5,2.0),(0,.4,.7),95,6.0,'5a6cff',1.7);aire('B',(-1.8,Y1+.4,1.7),(-.5,0,.4),42,1.6,'ff3fae',1.2);aire('B',(1.9,Y1+.4,1.9),(.6,0,.3),38,1.6,'19d8ff',1.2)
aire('B',(-X+.08,.35,H-.06),(-X+1.2,.35,0),30,.06,'ff2f9e',5.8);aire('B',(X-.08,.35,H-.06),(X-1.2,.35,0),30,.06,'1fd2ff',5.8);aire('B',(0,Y0+.09,H-.06),(0,Y0+1.2,0),26,6.8,'ff2f9e',.05)
aire('B',(1.25,Y0+.14,1.93),(1.25,1,1.2),22,2.0,'ff3aa6',.36);aire('B',(-1.5,Y0+.16,2.34),(-1.5,1,0),5,.6,'ffa53a',.05);aire('B',(0,cy-by/2-.03,bz-.05),(0,-.6,0),5,2.4,'20d6ff',.03);point('B',(0,cy,bz+.14),.9,'35dcff',.12)
aire('B',(X-.14,.98,1.72),(0,.98,1.2),17,1.8,'3fb4ff',1.0);aire('B',(px,py-.18,pz+.45),(px,py,pz+.1),2.4,.34,'ffa53a',.02);aire('B',(sx0-.42,2.55,1.05),(0,2.2,.8),3,.5,'35ffb0',1.8);point('B',(-2.35,2.62,.515),2.6,'ff2f9e',.21);aire('B',(-X+.1,.9,1.18),(-X+.3,.9,.9),4,.03,'20d6ff',2.3)
res=fusion(w)
sz=dict(essai=(512,512,512,512),final=(2048,1536,1536,1536))[Q]
cuire(res,'atelier',{('a','A'):sz[0],('b','A'):sz[1],('a','B'):sz[2],('b','B'):sz[3]},dict(essai=24,final=24)[Q],'/home/claude/av/app/public/mondes',dict(A=2.2,B=2.2))
exporter(res,'/home/claude/av/out/atelier.glb')
