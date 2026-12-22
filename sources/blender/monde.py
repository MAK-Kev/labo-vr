import bpy, bmesh, math, os, json, sys, time
import numpy as np
from mathutils import Vector, Matrix, Euler
R=math.radians
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
M={}   # nom -> (couleur moyenne, tuile en m, axe)
def mat(name,col,tile=1.0,rough=.6,metal=0.0,ratio=1.0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    c=[int(col[i:i+2],16)/255 for i in(0,2,4)];c=[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=max(rough,.35);b.inputs['Metallic'].default_value=0
    M[name]=dict(m=m,tile=tile,ratio=ratio);return m
class W:
    """Constructeur de decor. atlas : 'a' (murs, sols), 'b' (objets), 'n' (lumineux ou transparent, sans eclairage precalcule)."""
    def __init__(s):s.g={'a':[],'b':[],'n':[]};s.T=Matrix()
    def add(s,bm,m,atlas='b',loc=(0,0,0),rot=(0,0,0),bevel=0,seg=2,smooth=35,turn=False,scale=(1,1,1),uv=None):
        if bevel:
            ed=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.6]
            bmesh.ops.bevel(bm,geom=ed,offset=bevel,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
        X=s.T@Matrix.Translation(loc)@Euler([R(a) for a in rot]).to_matrix().to_4x4()@Matrix.Diagonal((*scale,1))
        d=M[m];L=bm.loops.layers.uv.get('uv0') or bm.loops.layers.uv.new('uv0');t=d['tile'];off=(hash(tuple(round(x,3) for x in X.translation))%97)/97
        if uv!='garder':
            for f in bm.faces:   # projection cubique dans le repere local, a l'echelle reelle
                n=f.normal;a=max(range(3),key=lambda i:abs(n[i]))
                for l in f.loops:
                    p=l.vert.co;u,v=((p.y,p.z),(p.x,p.z),(p.x,p.y))[a]
                    if turn:u,v=v,u
                    l[L].uv=(u*scale[0]/t+off*(uv!='monde'),v/(t*d['ratio'])+off*3.7*(uv!='monde'))
        bm.transform(X)
        if X.determinant()<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
        me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();me.materials.append(d['m']);o=bpy.data.objects.new('t',me);o['sm']=smooth
        s.g[atlas].append(o);return o
    def box(s,size,m,loc=(0,0,0),rot=(0,0,0),bevel=.004,**k):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=size,verts=bm.verts);bm.normal_update();return s.add(bm,m,loc=loc,rot=rot,bevel=bevel,**k)
    def cyl(s,r,h,m,loc=(0,0,0),rot=(0,0,0),n=32,bevel=.003,r2=None,**k):
        bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h);bm.normal_update();return s.add(bm,m,loc=loc,rot=rot,bevel=bevel,**k)
    def sph(s,r,m,loc=(0,0,0),scale=(1,1,1),n=24,rot=(0,0,0),**k):
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2,radius=r);bm.normal_update();return s.add(bm,m,loc=loc,rot=rot,scale=scale,**k)
    def torus(s,R0,r,m,loc=(0,0,0),rot=(0,0,0),n=48,k2=12,arc=360,**k):
        P=[(R0*math.cos(R(arc)*i/n),R0*math.sin(R(arc)*i/n),0) for i in range(n+1)];return s.tube(P,r,m,k2,loc=loc,rot=rot,brut=True,ferme=arc==360,**k)
    def tube(s,pts,r,m,n=10,brut=False,ferme=False,pas=6,**k):
        P=[Vector(p) for p in pts]
        if not brut:
            Q=[P[0]]+P+[P[-1]];path=[]
            for i in range(1,len(Q)-2):
                for j in range(pas):
                    t=j/pas;a,b,c,d=Q[i-1:i+3];path.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
            path.append(P[-1])
        else:path=P
        if ferme:path=path[:-1]
        N=len(path);bm=bmesh.new();rings=[];up=Vector((.13,.21,.97))
        for i,p in enumerate(path):
            t=((path[(i+1)%N]-path[i-1]) if ferme else (path[min(i+1,N-1)]-path[max(i-1,0)])).normalized();u=up-t*up.dot(t);u=u.normalized() if u.length>1e-4 else t.orthogonal().normalized();v=t.cross(u);up=u
            rr=r(i/max(N-1,1)) if callable(r) else r;rings.append([bm.verts.new(p+rr*(math.cos(2*math.pi*j/n)*u+math.sin(2*math.pi*j/n)*v)) for j in range(n)])
        for a,b in list(zip(rings,rings[1:]))+([(rings[-1],rings[0])] if ferme else []):
            for j in range(n):bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
        if not ferme:bm.faces.new(rings[0][::-1]);bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update();return s.add(bm,m,**k)
    def prism(s,pts,h,m,**k):
        bm=bmesh.new();f=bm.faces.new([bm.verts.new((x,y,-h/2)) for x,y in pts]);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,0,h),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update();return s.add(bm,m,**k)
    def lathe(s,prof,m,n=40,**k):
        bm=bmesh.new();rr=[[bm.verts.new((max(r,1e-4)*math.cos(2*math.pi*j/n),max(r,1e-4)*math.sin(2*math.pi*j/n),z)) for j in range(n)] for r,z in prof]
        for a,b in zip(rr,rr[1:]):
            for j in range(n):bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update();return s.add(bm,m,**k)
    def quad(s,w,h,m,loc=(0,0,0),rot=(0,0,0),atlas='n',**k):
        """Panneau face a -y, uv 0..1"""
        bm=bmesh.new();L=bm.loops.layers.uv.new('uv0');f=bm.faces.new([bm.verts.new(p) for p in ((-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2))])
        for l,u in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[L].uv=u
        bm.normal_update();return s.add(bm,m,atlas=atlas,loc=loc,rot=rot,uv='garder',**k)
    def grid(s,f,nu,nv,m,ep=0,**k):
        """Surface f(u,v)->(x,y,z), epaissie si ep"""
        bm=bmesh.new();L=bm.loops.layers.uv.new('uv0');V=[[bm.verts.new(f(i/nu,j/nv)) for j in range(nv+1)] for i in range(nu+1)]
        for i in range(nu):
            for j in range(nv):
                q=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
                for l,(a,b) in zip(q.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))):l[L].uv=(a/nu,b/nv)
        bm.normal_update()
        if ep:bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=ep);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bm.normal_update();return s.add(bm,m,**k)
    def text(s,txt,size,m,loc,rot=(0,0,0),tube=0,ext=.002,atlas='n'):
        c=bpy.data.curves.new('x','FONT');c.body=txt;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=4
        if tube:c.fill_mode='NONE';c.bevel_depth=tube;c.bevel_resolution=2
        else:c.extrude=ext;c.resolution_u=3
        t=bpy.data.objects.new('x',c);bpy.context.scene.collection.objects.link(t);bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.normal_update();return s.add(bm,m,atlas=atlas,loc=loc,rot=rot)
    def glb(s,path,loc,rotz=0,scale=1,tris=None,prefix='',drop=()):
        """Importe un modele libre avec ses textures d'origine."""
        before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path);new=[o for o in bpy.data.objects if o not in before];bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get();X=s.T@Matrix.Translation(loc)@Matrix.Rotation(R(rotz),4,'Z')@Matrix.Scale(scale,4);out=[]
        for o in new:
            if o.type!='MESH' or any(k in o.name for k in drop):continue
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(X@o.matrix_world)
            for i,u in enumerate(me.uv_layers):
                if i==0:u.name='uv0'
            while len(me.uv_layers)>1:me.uv_layers.remove(me.uv_layers[-1])
            q=bpy.data.objects.new('t',me);q['sm']=0;out.append(q)
        for o in new:bpy.data.objects.remove(o)
        n=sum(len(p.vertices)-2 for q in out for p in q.data.polygons);print('  glb',os.path.basename(path),n)
        if tris and n>tris:
            for q in out:
                bpy.context.scene.collection.objects.link(q);d=q.modifiers.new('d','DECIMATE');d.ratio=tris/n;bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));q.modifiers.clear();q.data=me;bpy.context.scene.collection.objects.unlink(q)
        s.g['b']+=out;return out
LIGHTS={'A':[],'B':[]}
def aire(jeu,loc,cible,e,size,col='ffffff',size_y=None,spread=180):
    d=bpy.data.lights.new('l','AREA');d.energy=e;d.size=size;d.spread=R(spread)
    if size_y:d.shape='RECTANGLE';d.size_y=size_y
    d.color=[(int(col[i:i+2],16)/255)**2.2 for i in(0,2,4)];o=bpy.data.objects.new('l',d);o.location=loc;o.rotation_euler=(Vector(cible)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o);LIGHTS[jeu].append(o)
def point(jeu,loc,e,col='ffffff',r=.05):
    d=bpy.data.lights.new('l','POINT');d.energy=e;d.shadow_soft_size=r;d.color=[(int(col[i:i+2],16)/255)**2.2 for i in(0,2,4)];o=bpy.data.objects.new('l',d);o.location=loc;bpy.context.scene.collection.objects.link(o);LIGHTS[jeu].append(o)
def fusion(w):
    res={};sc=bpy.context.scene
    for k,L in w.g.items():
        if not L:continue
        for o in L:sc.collection.objects.link(o)
        bpy.context.view_layer.update()
        for o in bpy.context.view_layer.objects:o.select_set(False)
        for ang in {o['sm'] for o in L}:
            if not ang:continue
            for o in bpy.context.view_layer.objects:o.select_set(False)
            for o in L:
                if o['sm']==ang:o.select_set(True);bpy.context.view_layer.objects.active=o
            bpy.ops.object.shade_smooth_by_angle(angle=R(ang))
        for o in L:o.select_set(True)
        bpy.context.view_layer.objects.active=L[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name='atlas_'+k;res[k]=o
        print(k,'triangles',sum(len(p.vertices)-2 for p in o.data.polygons),'materiaux',len(o.data.materials))
        if k=='n':continue
        o.data.uv_layers.new(name='uv1');o.data.uv_layers.active=o.data.uv_layers['uv1'];o.data.uv_layers['uv0'].active_render=True
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');t=time.time()
        bpy.ops.uv.smart_project(angle_limit=R(66),island_margin=.0016,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');print('  depliage',round(time.time()-t,1),'s')
    return res
def cuire(res,nom,tailles,samples,out,expo):
    import cv2
    sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=samples if isinstance(samples,int) else 32;c.use_denoising=True;c.max_bounces=5;c.diffuse_bounces=4;c.glossy_bounces=1;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=6
    c.use_adaptive_sampling=False;sc.render.threads_mode='AUTO'
    try:c.denoiser='OPENIMAGEDENOISE'
    except Exception as e:print(e)
    if not sc.world:sc.world=bpy.data.worlds.new('w')
    sc.world.use_nodes=True
    for n in sc.world.node_tree.nodes:
        if n.type=='BACKGROUND':n.inputs[1].default_value=0
    if 'n' in res:res['n'].hide_render=True
    b=sc.render.bake;b.use_pass_direct=True;b.use_pass_indirect=True;b.use_pass_color=False;b.margin=10;b.margin_type='EXTEND'
    ech={}
    for jeu in LIGHTS:
        for j,L in LIGHTS.items():
            for l in L:l.hide_render=j!=jeu
        for at,o in res.items():
            if at=='n':continue
            sz=tailles[(at,jeu)];img=bpy.data.images.new(f'lm_{at}{jeu}',sz,sz,float_buffer=True,alpha=False);img.colorspace_settings.name='Linear Rec.709'
            for mt in {m for m in o.data.materials}:
                nt=mt.node_tree;nd=nt.nodes.get('LM') or nt.nodes.new('ShaderNodeTexImage');nd.name='LM';nd.image=img;uvn=nt.nodes.get('LMuv') or nt.nodes.new('ShaderNodeUVMap');uvn.name='LMuv';uvn.uv_map='uv1';nt.links.new(uvn.outputs[0],nd.inputs[0])
                for x in nt.nodes:x.select=False
                nd.select=True;nt.nodes.active=nd
            for x in bpy.context.view_layer.objects:x.select_set(False)
            o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.uv_layers.active=o.data.uv_layers['uv1'];t=time.time()
            bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=10,use_clear=True)
            px=np.empty(sz*sz*4,np.float32);img.pixels.foreach_get(px);px=px.reshape(sz,sz,4)[::-1,:,:3].copy();e=float(max(np.percentile(px[px.max(-1)>0].max(-1),99.4),.05));ech[at+jeu]=round(e,4)
            v=np.clip(px/e,0,1);v=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055);v=v+np.random.default_rng(1).uniform(-.5,.5,v.shape[:2])[...,None]/255
            cv2.imwrite(f'{out}/{nom}_{at}{jeu}.webp',cv2.cvtColor((np.clip(v,0,1)*255+.5).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,90])
            nz=px[px.max(-1)>0];json.dump(ech,open(f'{out}/{nom}.json','w'));print('  cuisson',at,jeu,sz,round(time.time()-t),'s  moyenne',nz.mean().round(3),'p99',np.percentile(nz,99).round(2),flush=True)
def exporter(res,path):
    for o in bpy.context.view_layer.objects:o.select_set(False)
    for o in res.values():
        o.select_set(True)
        if 'uv1' in o.data.uv_layers:o.data.uv_layers.active=o.data.uv_layers['uv0']
        for mt in o.data.materials:
            for n in ('LM','LMuv'):
                x=mt.node_tree.nodes.get(n)
                if x:mt.node_tree.nodes.remove(x)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_apply=False,export_yup=True,export_animations=False,export_lights=False,export_cameras=False)
    print('EXPORT',os.path.getsize(path)/1e6,'Mo')
