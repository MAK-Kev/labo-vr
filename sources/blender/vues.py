# Vues derriere les fenetres : panoramas 180 x 90 degres
import sys;sys.path.insert(0,'/home/claude/av/blender')
from monde import *
which,W_,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);reset();sc=bpy.context.scene;rg=np.random.default_rng(21)
def nodes(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();return m,nt
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():setattr(n,a,b)
    return n
def math_(nt,op,a,b=None,c=None):
    n=N(nt,'ShaderNodeMath',operation=op)
    for i,x in enumerate((a,b,c)):
        if x is None:continue
        if hasattr(x,'is_output'):nt.links.new(x,n.inputs[i])
        else:n.inputs[i].default_value=x
    return n.outputs[0]
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)/255>.04045 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))+(1,)
def brume(nt,shader,D,bas,haut,z0,z1,force=1.0):
    """Melange le materiau avec la brume selon la distance et la hauteur."""
    cam=N(nt,'ShaderNodeCameraData').outputs['View Distance'];f=math_(nt,'SUBTRACT',1.0,math_(nt,'EXPONENT',math_(nt,'DIVIDE',cam,-D)))
    pz=N(nt,'ShaderNodeSeparateXYZ');nt.links.new(N(nt,'ShaderNodeNewGeometry').outputs['Position'],pz.inputs[0]);r=N(nt,'ShaderNodeMapRange');nt.links.new(pz.outputs[2],r.inputs[0]);r.inputs[1].default_value=z0;r.inputs[2].default_value=z1
    mx=N(nt,'ShaderNodeMix',data_type='RGBA');nt.links.new(r.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=lin(bas);mx.inputs[7].default_value=lin(haut)
    e=N(nt,'ShaderNodeEmission');nt.links.new(mx.outputs[2],e.inputs[0]);e.inputs[1].default_value=force;lp=N(nt,'ShaderNodeLightPath');f=math_(nt,'MULTIPLY',f,lp.outputs['Is Camera Ray']);ms=N(nt,'ShaderNodeMixShader');nt.links.new(f,ms.inputs[0]);nt.links.new(shader,ms.inputs[1]);nt.links.new(e.outputs[0],ms.inputs[2]);o=N(nt,'ShaderNodeOutputMaterial');nt.links.new(ms.outputs[0],o.inputs[0])
def obj(name,V,F,mats,mi=None,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);[me.materials.append(m) for m in mats]
    if mi is not None:me.polygons.foreach_set('material_index',mi)
    if uv is not None:u=me.uv_layers.new(name='uv');u.data.foreach_set('uv',np.asarray(uv,float).ravel())
    me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;wt=sc.world.node_tree;wt.nodes.clear()
def ciel(stops,nuage,force,seuil=.5):
    tc=N(wt,'ShaderNodeTexCoord');s=N(wt,'ShaderNodeSeparateXYZ');wt.links.new(tc.outputs['Generated'],s.inputs[0]);cr=N(wt,'ShaderNodeValToRGB');wt.links.new(math_(wt,'ADD',math_(wt,'MULTIPLY',s.outputs[2],.8),.3),cr.inputs[0]);e=cr.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for q,(p,c) in zip(e,stops):q.position=p;q.color=lin(c)
    nz=N(wt,'ShaderNodeTexNoise');mp=N(wt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.2,2.2,7);wt.links.new(tc.outputs['Generated'],mp.inputs[0]);wt.links.new(mp.outputs[0],nz.inputs[0]);nz.inputs['Scale'].default_value=1.7;nz.inputs['Detail'].default_value=8;nz.inputs['Roughness'].default_value=.58
    r=N(wt,'ShaderNodeMapRange');wt.links.new(nz.outputs[0],r.inputs[0]);r.inputs[1].default_value=seuil-.1;r.inputs[2].default_value=seuil+.22;mx=N(wt,'ShaderNodeMix',data_type='RGBA');wt.links.new(math_(wt,'MULTIPLY',r.outputs[0],.75),mx.inputs[0]);wt.links.new(cr.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=lin(nuage);b=N(wt,'ShaderNodeBackground');wt.links.new(mx.outputs[2],b.inputs[0]);b.inputs[1].default_value=force;o=N(wt,'ShaderNodeOutputWorld');wt.links.new(b.outputs[0],o.inputs[0])
if which=='ville':
    G=-150.;bas,haut='6a2a7c','1a2452'
    ciel([(0,'5a2470'),(.30,'4a2a78'),(.42,'232a5c'),(.62,'0d1430'),(1,'070a1a')],'2e2a5e',1.0,.52)
    def facade(i,chaud,froid,dens):
        m,nt=nodes(f'fac{i}');uv=N(nt,'ShaderNodeUVMap').outputs[0];s=N(nt,'ShaderNodeSeparateXYZ');nt.links.new(uv,s.inputs[0]);cw,ch=rg.uniform(1.1,2.1),rg.uniform(2.6,3.4)
        x=math_(nt,'DIVIDE',s.outputs[0],cw);y=math_(nt,'DIVIDE',s.outputs[1],ch);fx,fy=math_(nt,'FRACT',x),math_(nt,'FRACT',y)
        a=math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',fx,.16),math_(nt,'LESS_THAN',fx,.84));b=math_(nt,'MULTIPLY',math_(nt,'GREATER_THAN',fy,.28),math_(nt,'LESS_THAN',fy,.82));win=math_(nt,'MULTIPLY',a,b)
        cb=N(nt,'ShaderNodeCombineXYZ');nt.links.new(math_(nt,'FLOOR',x),cb.inputs[0]);nt.links.new(math_(nt,'FLOOR',y),cb.inputs[1]);wn=N(nt,'ShaderNodeTexWhiteNoise',noise_dimensions='2D');nt.links.new(cb.outputs[0],wn.inputs[0])
        cf=N(nt,'ShaderNodeCombineXYZ');nt.links.new(math_(nt,'FLOOR',math_(nt,'DIVIDE',x,7)),cf.inputs[0]);nt.links.new(math_(nt,'FLOOR',y),cf.inputs[1]);wf=N(nt,'ShaderNodeTexWhiteNoise',noise_dimensions='2D');nt.links.new(cf.outputs[0],wf.inputs[0])
        on=math_(nt,'GREATER_THAN',math_(nt,'ADD',math_(nt,'MULTIPLY',wn.outputs[0],.6),math_(nt,'MULTIPLY',wf.outputs[0],.4)),1-dens);lum=math_(nt,'MULTIPLY',math_(nt,'MULTIPLY',win,on),math_(nt,'ADD',math_(nt,'POWER',wn.outputs[0],3),.12))
        mx=N(nt,'ShaderNodeMix',data_type='RGBA');nt.links.new(math_(nt,'GREATER_THAN',wf.outputs[0],.62),mx.inputs[0]);mx.inputs[6].default_value=lin(chaud);mx.inputs[7].default_value=lin(froid)
        p=N(nt,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=lin('171a26');p.inputs['Roughness'].default_value=.35;nt.links.new(mx.outputs[2],p.inputs['Emission Color']);nt.links.new(math_(nt,'MULTIPLY',lum,5.5),p.inputs['Emission Strength']);brume(nt,p.outputs[0],430,bas,haut,G,120,.62);return m
    FAC=[facade(i,*q) for i,q in enumerate((('ffc98a','8fd8ff',.46),('ffb36b','ffe9c9',.42),('9fdcff','c7a5ff',.44),('ffd7a0','ff8ad0',.40),('7fe6ff','ffcf9a',.42),('ffe2b8','a8c4ff',.36)))]
    toit,nt=nodes('toit');p=N(nt,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=lin('14161f');p.inputs['Roughness'].default_value=.13;brume(nt,p.outputs[0],430,bas,haut,G,120,.62)
    def neon(h,f):
        m,nt=nodes('neon'+h);e=N(nt,'ShaderNodeEmission');e.inputs[0].default_value=lin(h);e.inputs[1].default_value=f;brume(nt,e.outputs[0],720,bas,haut,G,120,.62);return m
    NE=[neon(h,f) for h,f in(('19e3ff',7),('ff2f9e',8),('8a5bff',7),('ffb13a',6),('ff4d4d',6),('e8fbff',5))]
    V,F,MI,UV=[],[],[],[]
    def boite(cx,cy,sx,sy,z0,z1,m,rot=0,top=6):
        n=len(V);c,s=math.cos(rot),math.sin(rot);C=[(cx+a*sx/2*c-b*sy/2*s,cy+a*sx/2*s+b*sy/2*c) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for z in(z0,z1):V.extend((x,y,z) for x,y in C)
        o=rg.uniform(0,900);u=0
        for i in range(4):
            j=(i+1)%4;l=(sx,sy)[i%2];F.append((n+i,n+j,n+4+j,n+4+i));MI.append(m);UV.extend(((o+u,z0),(o+u+l,z0),(o+u+l,z1),(o+u,z1)));u+=l
        F.append((n+4,n+5,n+6,n+7));MI.append(top);UV.extend(((0,0),(sx,0),(sx,sy),(0,sy)))
    pris=[]
    for t in range(5200):
        r=120+(rg.random()**1.6)*1150;a=rg.uniform(-95,95);x,y=r*math.sin(R(a)),r*math.cos(R(a));sx,sy=rg.uniform(14,40)*(1+r/1500),rg.uniform(14,40)*(1+r/1500);d=max(sx,sy)*.62
        if any(abs(x-q[0])<d+q[2] and abs(y-q[1])<d+q[2] for q in pris):continue
        if r<200 and abs(a)<25 and rg.random()<.5:continue
        pris.append((x,y,d));top=G+rg.uniform(40,120)+(rg.random()**2.6)*250*min(1,.35+r/420)
        if r<230:top=min(top,rg.uniform(-85,45))
        m=int(rg.integers(6));rot=R(rg.choice([0,0,12,-18,30]));boite(x,y,sx,sy,G,top,m,rot);z=top
        for k in range(int(rg.integers(0,3))):sx*=.72;sy*=.72;h=rg.uniform(8,34);boite(x,y,sx,sy,z,z+h,m,rot);z+=h
        if rg.random()<.4:boite(x,y,.9,.9,z,z+rg.uniform(10,38),6,rot);
        fxd=Vector((-x,-y,0)).normalized()
        if rg.random()<.78:   # enseignes verticales et bandeaux
            c=7+int(rg.integers(6));h=rg.uniform(10,46);px,py=x+fxd.x*(d*.86)+rg.uniform(-5,5),y+fxd.y*(d*.86);zz=rg.uniform(G+30,max(top-h,G+31));ang=math.atan2(fxd.y,fxd.x)+math.pi/2
            if rg.random()<.55:boite(px,py,1.1,.5,zz,zz+h,c,ang,c)
            else:
                w_=rg.uniform(4,9);nn=int(h//3.2)
                for q in range(nn):
                    for g_ in range(3):
                        if rg.random()<.62:boite(px+math.cos(ang)*(g_-1)*w_/3.4,py+math.sin(ang)*(g_-1)*w_/3.4,w_/4.2,.4,zz+q*3.2,zz+q*3.2+rg.uniform(.7,2.4),c,ang,c)
        if rg.random()<.35:boite(x,y,sx*1.41+.5,sy*1.41+.5,top-1.6,top-.9,7+int(rg.integers(6)),rot,6)
    for lane in range(8):   # circulation aerienne
        z=rg.uniform(-95,25);a0=rg.uniform(-40,40);y0=rg.uniform(130,520)
        for k in range(64):t=rg.uniform(-500,500);boite(t*math.cos(R(a0)),y0+t*math.sin(R(a0)),rg.uniform(2,6),.5,z,z+.5,(12,11)[k%2],R(a0),12)
    obj('ville',V,F,FAC+[toit]+NE,MI,UV);obj('sol',[(-2500,-200,G),(2500,-200,G),(2500,2600,G),(-2500,2600,G)],[(0,1,2,3)],[toit])
    for k in range(26):
        a=rg.uniform(-70,70);r=rg.uniform(90,520);x,y=r*math.sin(R(a)),r*math.cos(R(a));d=bpy.data.lights.new('l','POINT');d.energy=rg.uniform(6e4,2.4e5);d.shadow_soft_size=6;d.color=lin(['ff2f9e','19e3ff','ff8a3a','7a5bff'][k%4])[:3];o=bpy.data.objects.new('l',d);o.location=(x,y,G+rg.uniform(20,90));sc.collection.objects.link(o)
    expo=.35
else:
    bas,haut='27405f','0e1a30'
    ciel([(0,'1d3350'),(.30,'2b4a6c'),(.40,'1b3254'),(.6,'0c1830'),(1,'050b18')],'34506e',1.0,.5)
    def h(x,y):
        n=lambda f,a,s:a*np.sin(x*f+s+1.7*np.sin(y*f*.7+s*2))*np.cos(y*f*.9+s*1.3+1.3*np.sin(x*f*.6));r=np.sqrt(x*x+y*y);z=n(.004,60,.4)+n(.009,30,1.9)+n(.021,12,3.1)+n(.05,4,.7)+n(.11,1.6,5)
        vall=np.exp(-((x-40-.10*y)/260)**2);z=z*(1-.92*vall)-62*vall+np.clip((r-420)/700,0,1.6)**1.3*330*(1-.72*np.exp(-((x-60)/230)**2));near=np.exp(-(r/42)**2);return z*(1-near)-8*near-np.clip(1-r/160,0,1)*2
    g=300;ax=np.linspace(-1800,1800,g*2);ay=np.concatenate([np.linspace(-40,260,150),np.linspace(262,2200,220)]);XX,YY=np.meshgrid(ax,ay,indexing='ij');ZZ=h(XX,YY);V=np.stack([XX,YY,ZZ],-1).reshape(-1,3);a,b=XX.shape;i=np.arange(a*b).reshape(a,b);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    def mt(n,c,rough,D=620):
        m,nt=nodes(n);p=N(nt,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=lin(c);p.inputs['Roughness'].default_value=rough;brume(nt,p.outputs[0],D,'35577a','1c3252',-70,260,.9);return m
    sol=mt('sol','39463c',.95);o=obj('relief',V.tolist(),F.tolist(),[sol]);o.data.polygons.foreach_set('use_smooth',[True]*len(F))
    eau,nt=nodes('eau');p=N(nt,'ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=lin('0a1826');p.inputs['Roughness'].default_value=.06;nz=N(nt,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.35;gc=N(nt,'ShaderNodeNewGeometry');nt.links.new(gc.outputs['Position'],nz.inputs[0]);bp=N(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=.05;nt.links.new(nz.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],p.inputs['Normal']);brume(nt,p.outputs[0],900,'35577a','1c3252',-70,260,.9)
    obj('lac',[(-900,60,-55),(900,60,-55),(900,1500,-55),(-900,1500,-55)],[(0,1,2,3)],[eau])
    pin=mt('pin','2c4636',.9);tr=mt('tronc','3a2c22',.9);SA=[]
    for s in range(6):   # sapins a etages irreguliers
        q=np.random.default_rng(s);v,f,mi=[],[],[]
        def cone(z0,z1,r0,r1,n,m,jag=0):
            k=len(v)
            for zz,rr in((z0,r0),(z1,r1)):
                for j in range(n):a=2*math.pi*j/n+q.uniform(-.1,.1);e=1+jag*(q.uniform(-.35,.25) if j%2 else q.uniform(-.05,.3));v.append((rr*e*math.cos(a),rr*e*math.sin(a),zz-(jag*.05*(rr if zz==z0 else 0))+q.uniform(-.02,.02)*jag))
            for j in range(n):f.append((k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j));mi.append(m)
        cone(0,.22,.022,.018,6,1);T=19
        for t in range(T):z=.10+.86*t/T;rr=.20*(1-t/T)**.85+.012;cone(z,z+.15*(1-.35*t/T),rr,rr*.16,30,0,1.5)
        SA.append(obj(f'sapin{s}',v,f,[pin,tr],mi));SA[-1].location=(0,-500,0)
    k=0
    for t in range(60000):
        r=46+(rg.random()**1.7)*640;a=rg.uniform(-95,95);x,y=r*math.sin(R(a)),r*math.cos(R(a));z=float(h(np.array(x),np.array(y)))
        if z<-52 or (r<120 and abs(a-16)<30) or (r<75 and abs(a)<55 and rg.random()<.5):continue
        if math.sin(x*.03+1)*math.cos(y*.027)<-.35+.5*rg.random()-.55:continue
        o=bpy.data.objects.new('s',SA[rg.integers(6)].data);H_=rg.uniform(9,19);o.scale=(H_,H_,H_*rg.uniform(.9,1.2));o.location=(x,y,z-.4);o.rotation_euler=(rg.normal(0,.03),rg.normal(0,.03),rg.uniform(0,6));sc.collection.objects.link(o);k+=1
        if k>6500:break
    print('sapins',k);lum,nt=nodes('lum');e=N(nt,'ShaderNodeEmission');e.inputs[0].default_value=lin('ffb45a');e.inputs[1].default_value=26;O=N(nt,'ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],O.inputs[0]);v,f=[],[]
    for _ in range(46):
        x,y=rg.normal(170,42),rg.normal(520,34);z=max(float(h(np.array(x),np.array(y))),-54)+rg.uniform(2,6);n=len(v);s=rg.uniform(.5,1.1);v+=[(x-s,y,z-s),(x+s,y,z-s),(x+s,y,z+s),(x-s,y,z+s)];f.append((n,n+1,n+2,n+3))
    obj('village',v,f,[lum]);d=bpy.data.lights.new('lune','SUN');d.energy=1.15;d.angle=R(2);d.color=(.62,.78,1);o=bpy.data.objects.new('lune',d);o.rotation_euler=(R(58),0,R(158));sc.collection.objects.link(o)
    expo=.55
c=bpy.data.cameras.new('c');c.type='PANO';c.panorama_type='EQUIRECTANGULAR';c.latitude_min=R(-45);c.latitude_max=R(45);c.longitude_min=R(-90);c.longitude_max=R(90);c.clip_end=1e5;co=bpy.data.objects.new('c',c);co.rotation_euler=(R(90),0,0);sc.collection.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';y=sc.cycles;y.samples=SP;y.use_denoising=True;y.max_bounces=3;y.sample_clamp_indirect=4;y.sample_clamp_direct=20;sc.render.resolution_x=W_;sc.render.resolution_y=W_//2;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast' if which=='ville' else 'None';sc.view_settings.exposure=expo;sc.render.filepath=f'/home/claude/av/out/vue_{which}.png';t=time.time();bpy.ops.render.render(write_still=True);print('rendu',round(time.time()-t),'s')
