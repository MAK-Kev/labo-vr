# Zeus : premier squelette mecanique demontable + coque d'une creature originale.
# Unites de travail : millimetres (x droite, y arriere, z haut). Export en metres.
import bpy, bmesh, math, json, sys, os
import numpy as np
from mathutils import Vector, Matrix, Euler
from skimage import measure

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/av/out/zeus.glb'
MM = 0.001
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
META = {}

# ------------------------------------------------------------------ materiaux
MATS = {}
def mat(name, col, metal=0.0, rough=0.5, emit=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    c = [int(col[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    b.inputs['Base Color'].default_value = (*c, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*c, 1)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m
    return m
mat('pla_blanc', 'dfe3e6', 0, .55); mat('pla_gris', '59616b', 0, .6); mat('pla_orange', 'f0762b', 0, .55)
mat('pla_bleu', '2f7fb8', 0, .55); mat('servo_noir', '1a1b1e', 0, .38); mat('servo_bleu', '1d57a5', 0, .3)
mat('laiton', 'c9a14a', 1, .32); mat('acier', 'b9bec4', 1, .28); mat('alu', 'd4d7da', 1, .4)
mat('carbone', '15171a', .2, .35); mat('pcb_vert', '0f5a35', 0, .4); mat('pcb_bleu', '143f8a', 0, .4)
mat('pcb_noir', '16181b', 0, .4); mat('puce', '101114', 0, .3); mat('broche', 'd8b45a', 1, .3)
mat('plastique_noir', '0e0f11', 0, .5); mat('blanc', 'f2f2ee', 0, .4); mat('accu', '3a9d6a', 0, .35)
mat('cuivre', 'c4774a', 1, .3); mat('membrane', '23262b', 0, .8); mat('fil_rouge', 'c02c28', 0, .5)
mat('fil_noir', '191919', 0, .5); mat('fil_jaune', 'e0a91c', 0, .5); mat('tpu', '7fd0d6', 0, .7)
mat('sclere', 'f4efe8', 0, .15); mat('iris', 'd98a1f', 0, .2); mat('iris_bord', '6b3a0c', 0, .2); mat('pupille', '050505', 0, .08)
mat('paupiere', '40506a', 0, .8); mat('aimant', 'c7ccd2', 1, .15); mat('led', 'c9fbff', 0, .3)
mat('truffe', '22222a', 0, .25); mat('sangle', '2b2f36', 0, .95)

# ------------------------------------------------------------------ primitives
class Part:
    """Accumule de la geometrie dans un seul maillage multi-materiaux."""
    def __init__(self):
        self.objs = []
    def add(self, bm, m, bevel=0, seg=2, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        me = bpy.data.meshes.new('t')
        if bevel:
            ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6]
            bmesh.ops.bevel(bm, geom=ed, offset=bevel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('t', me)
        me.materials.append(MATS[m])
        o.matrix_world = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))
        self.objs.append(o)
        return o
    def box(self, s, m, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.6, seg=2):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=s, verts=bm.verts)
        return self.add(bm, m, bevel, seg, loc, rot)
    def cyl(self, r, h, m, loc=(0, 0, 0), rot=(0, 0, 0), n=32, bevel=.4, r2=None, seg=2):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
        return self.add(bm, m, bevel, seg, loc, rot)
    def sph(self, r, m, loc=(0, 0, 0), scale=(1, 1, 1), n=32, rot=(0, 0, 0)):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=r)
        return self.add(bm, m, 0, 0, loc, rot, scale)
    def ring(self, ro, ri, h, m, loc=(0, 0, 0), rot=(0, 0, 0), n=48, bevel=.4):
        bm = bmesh.new(); vs = []
        for k in range(n):
            a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a)
            vs.append([bm.verts.new(p) for p in ((ro*c, ro*s, -h/2), (ro*c, ro*s, h/2), (ri*c, ri*s, h/2), (ri*c, ri*s, -h/2))])
        for k in range(n):
            a, b = vs[k], vs[(k + 1) % n]
            for i in range(4):
                bm.faces.new((a[i], b[i], b[(i + 1) % 4], a[(i + 1) % 4]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self.add(bm, m, bevel, 2, loc, rot)
    def prism(self, pts, h, m, loc=(0, 0, 0), rot=(0, 0, 0), bevel=.5, holes=()):
        """Plaque extrudee ; holes = [(x,y,r)] perces par booleen."""
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((x, y, -h/2)) for x, y in pts])
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, 0, h), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = self.add(bm, m, 0 if holes else bevel, 2, loc, rot)
        if holes:
            cut = bmesh.new()
            for x, y, rr in holes:
                g = bmesh.ops.create_cone(cut, cap_ends=True, segments=28, radius1=rr, radius2=rr, depth=h * 3)
                bmesh.ops.translate(cut, vec=(x, y, 0), verts=g['verts'])
            cm = bpy.data.meshes.new('c'); cut.to_mesh(cm); cut.free()
            co = bpy.data.objects.new('c', cm); co.matrix_world = o.matrix_world
            scene.collection.objects.link(co); scene.collection.objects.link(o)
            md = o.modifiers.new('b', 'BOOLEAN'); md.object = co; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
            bv = o.modifiers.new('v', 'BEVEL'); bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = .7
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear(); o.data = nm
            scene.collection.objects.unlink(o); bpy.data.objects.remove(co)
        return o
    def tube(self, pts, r, m, n=10):
        """Tube lisse le long d'une courbe de Catmull-Rom."""
        P = [Vector(p) for p in pts]; Q = [P[0]] + P + [P[-1]]; path = []
        for i in range(1, len(Q) - 2):
            for k in range(8):
                t = k / 8; a, b, c, d = Q[i-1], Q[i], Q[i+1], Q[i+2]
                path.append(.5 * ((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
        path.append(P[-1]); bm = bmesh.new(); rings = []; up = Vector((0.13, .21, .97))
        for i, p in enumerate(path):
            t = (path[min(i+1, len(path)-1)] - path[max(i-1, 0)]).normalized()
            u = up - t * up.dot(t); u = u.normalized() if u.length > 1e-4 else t.orthogonal().normalized(); v = t.cross(u); up = u
            rr = r(i / (len(path)-1)) if callable(r) else r
            rings.append([bm.verts.new(p + rr * (math.cos(2*math.pi*k/n) * u + math.sin(2*math.pi*k/n) * v)) for k in range(n)])
        for a, b in zip(rings, rings[1:]):
            for k in range(n): bm.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self.add(bm, m)
    def gear(self, r, teeth, h, m, loc=(0, 0, 0), rot=(0, 0, 0), bore=1.5):
        pts = []; d = r * .13
        for k in range(teeth):
            for f, rr in ((.0, r - d), (.22, r - d), (.36, r + d), (.64, r + d), (.78, r - d)):
                a = 2 * math.pi * (k + f) / teeth; pts.append((rr * math.cos(a), rr * math.sin(a)))
        return self.prism(pts, h, m, loc, rot, .12, holes=[(0, 0, bore)])
    def screw(self, loc, rot=(0, 0, 0), r=2.7, m='acier'):
        self.cyl(r, 2.2, m, loc, rot, 20, .35)
        R = Euler([math.radians(a) for a in rot]).to_matrix()
        self.cyl(r * .5, .5, 'servo_noir', Vector(loc) + R @ Vector((0, 0, 1.0)), rot, 6, 0)
    def text(self, s, size, m, loc, rot=(0, 0, 0)):
        c = bpy.data.curves.new('x', 'FONT'); c.body = s; c.size = size; c.extrude = .08
        c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2
        t = bpy.data.objects.new('x', c); scene.collection.objects.link(t); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(t); me.materials.clear(); me.materials.append(MATS[m])
        for p in me.polygons: p.material_index = 0
        o = bpy.data.objects.new('t', me)
        o.matrix_world = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        self.objs.append(o)
    def merge(self, other, loc=(0, 0, 0), rot=(0, 0, 0)):
        M = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
        for o in other.objs: o.matrix_world = M @ o.matrix_world; self.objs.append(o)
        return self

OFF = Vector((0, 0, 0)); H = Vector((0, -58, 5))
def finish(p, key, pivot=None, **meta):
    """Fusionne la piece, met l'origine en son centre, lisse et enregistre la fiche."""
    for o in p.objs: scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in p.objs: o.select_set(True)
    bpy.context.view_layer.objects.active = p.objs[0]
    if len(p.objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = key; o.data.name = key
    if not meta.get('lisse'): bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    c = Vector(((co.min(0) + co.max(0)) / 2).tolist())
    o.data.transform(Matrix.Scale(MM, 4) @ Matrix.Translation(-c)); o.location = (c + OFF) * MM
    META[key] = dict(meta, dim=[round(x) for x in (co.max(0) - co.min(0)).tolist()], tris=sum(len(q.vertices) - 2 for q in o.data.polygons))
    return o

# ------------------------------------------------------------------ composants
def servo(std=True, fils=True):
    """MG996R (std) ou MG90S : axe de sortie sur +z, origine au centre de l'axe, face superieure du boitier."""
    p = Part()
    if std:
        L, W, H, ax, m, fl, ft = 40.7, 19.7, 36.5, 10, 'servo_noir', 54, 2.6
    else:
        L, W, H, ax, m, fl, ft = 22.8, 12.2, 22.5, 5.6, 'servo_bleu', 32, 2.2
    cx = -(L / 2 - ax)
    p.box((L, W, H - 8), m, (cx, 0, -H/2 - 4), bevel=.9)
    p.box((L, W, 7.6), m, (cx, 0, -4), bevel=.9)
    p.box((L - .8, W - .8, .8), 'puce', (cx, 0, -8), bevel=0)
    fz = -H * .27
    p.prism([(-fl/2, -W/2), (fl/2, -W/2), (fl/2, W/2), (-fl/2, W/2)], ft, m, (cx, 0, fz), bevel=.4,
            holes=[(sx * (fl/2 - (3.2 if std else 2.3)), sy * (5 if std else 0), 2.2 if std else 1.1) for sx in (-1, 1) for sy in ((-1, 1) if std else (0,))])
    p.cyl(W/2 - .6, 1.6, m, (0, 0, .4), n=40)
    p.cyl(5.8/2 if std else 4.6/2, 5, 'laiton', (0, 0, 2.6), n=24, bevel=.3)
    for sx in (-1, 1):
        for sy in (-1, 1): p.cyl(1.3 if std else .9, .6, 'acier', (cx + sx * (L/2 - 2.4), sy * (W/2 - 2.4), .1), n=14, bevel=.15)
    p.text('MG996R' if std else 'MG90S', 6.2 if std else 4.2, 'blanc', (cx, -W/2 - .04, -H * .62), (90, 0, 0))
    for i, f in enumerate(('fil_noir', 'fil_rouge', 'fil_jaune') if fils else ()):
        y = (i - 1) * 1.5
        p.tube([(cx - L/2 + 1, y, -H + 5), (cx - L/2 - 5, y, -H + 4), (cx - L/2 - 9, y * 1.2, -H - 3)], .65, f, 7)
    return p
def horn(std=True):
    p = Part(); r = 12 if std else 9
    p.cyl(r, 2.6, 'alu', (0, 0, 5.6), n=40)
    for k in range(4):
        a = math.pi/4 + k * math.pi/2; p.screw((r*.66*math.cos(a), r*.66*math.sin(a), 7.2), r=1.5 if std else 1)
    p.screw((0, 0, 7.4), r=2.6 if std else 1.8)
    return p
def pcb(w, d, col, holes=True, t=1.5):
    p = Part()
    hs = [(sx * (w/2 - 3), sy * (d/2 - 3), 1.4) for sx in (-1, 1) for sy in (-1, 1)] if holes else ()
    c = 2.2; pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(4):
            a = math.radians(a0 + 30 * k); pts.append((sx*(w/2-c) + c*math.cos(a), sy*(d/2-c) + c*math.sin(a)))
    p.prism(pts, t, col, bevel=.15, holes=hs)
    for x, y, _ in hs: p.ring(2.4, 1.4, t + .12, 'broche', (x, y, 0), n=20, bevel=0)
    return p
def pins(p, n, x0, y0, dx=2.54, dy=0, rows=1, rz=2.54, z=.75):
    for r in range(rows):
        p.box((abs(dx) * n if dx else 2.5, abs(dy) * n if dy else 2.5, 2.5), 'plastique_noir',
              (x0 + dx*(n-1)/2 + (r*rz if dy else 0), y0 + dy*(n-1)/2 + (r*rz if dx else 0), z + 1.25), bevel=.2, seg=1)
        for i in range(n):
            p.box((.6, .6, 8.5), 'broche', (x0 + dx*i + (r*rz if dy else 0), y0 + dy*i + (r*rz if dx else 0), z + 3.6), bevel=0)
def smd(p, seed, w, d, n, z=.75):
    g = np.random.default_rng(seed)
    for _ in range(n):
        x, y = g.uniform(-w/2 + 3, w/2 - 3), g.uniform(-d/2 + 3, d/2 - 3)
        s = g.choice([(1.6, .8, .6), (2, 1.2, .7), (1, .5, .4)]); p.box(s, g.choice(['puce', 'membrane', 'laiton']), (x, y, z + s[2]/2), (0, 0, g.choice([0, 90])), bevel=0)

# ================================================================== SQUELETTE (quadrupede)
def cadre(hx, y0, y1, c=14):
    return [(-hx + c, y0), (hx - c, y0), (hx, y0 + c), (hx, y1 - c), (hx - c, y1), (-hx + c, y1), (-hx, y1 - c), (-hx, y0 + c)]
circ = lambda r, n=72, sx=1, sy=1: [(r*sx*math.cos(2*math.pi*k/n), r*sy*math.sin(2*math.pi*k/n)) for k in range(n)]
COL = [(39, 2), (-39, 2), (39, 58), (-39, 58), (24, 118), (-24, 118), (36, -52), (-36, -52)]
def plaque(z, key, nm, fn, ec, et, trous, y0=-74):
    p = Part(); p.prism(cadre(46, y0, 126), 4, 'pla_gris', (0, 0, z), holes=[(x, y, 1.7) for x, y in COL] + trous)
    finish(p, key, nom=nm, groupe='Structure', fonction=fn, ref='PLA ou PETG imprimé, 4 mm', ec=ec, etape=et)
plaque(128, 'plaque_ventre', 'Plaque du ventre', 'Base du châssis : porte la batterie et les moteurs de hanche', [0, 20, -46], 2, [(0, -20, 9), (0, 84, 12), (24, 84, 6), (-24, 84, 6), (0, 108, 6)])
plaque(178, 'plaque_dos', 'Plaque du dos', 'Ferme le châssis et porte le cerveau et le cou', [0, 20, 52], 5, [(0, -58, 12), (0, -12, 8), (0, 104, 8), (30, 80, 6), (-30, 80, 6)])
p = Part()
for x, y in COL:
    p.cyl(3, 44, 'carbone', (x, y, 153), n=24)
    for z in (133, 173): p.cyl(4.2, 5, 'alu', (x, y, z), n=6, bevel=.3)
    p.screw((x, y, 125.4), (180, 0, 0)); p.screw((x, y, 180.6))
finish(p, 'colonnes', nom='Entretoises', groupe='Structure', fonction='Huit tubes légers qui relient les deux plaques', ref='Tube carbone Ø6 mm, vis M3', ec=[0, 20, 6], etape=4)

p = Part()
p.box((74, 42, 3), 'plastique_noir', (0, 0, 35.6), bevel=.8)
for sy in (-1, 1): p.box((74, 2, 14), 'plastique_noir', (0, sy*20.2, 42), bevel=.5)
for sx in (-1, 1): p.box((2.4, 42, 16), 'plastique_noir', (sx*36, 0, 43), bevel=.5)
for sy in (-1, 1):
    p.cyl(9.1, 62, 'accu', (-.8, sy*9.7, 46.4), (0, 90, 0), n=40, bevel=.8)
    p.cyl(9.15, 2.6, 'blanc', (24*sy, sy*9.7, 46.4), (0, 90, 0), n=40, bevel=0)
    p.cyl(3, 2, 'acier', (sy*31.4, sy*9.7, 46.4), (0, 90, 0), n=20)
    p.text('Li-ion 18650', 5.5, 'blanc', (-2, sy*9.7, 55.56))
p.tube([(34, -14, 46), (36, -22, 52), (33, -24, 60)], 1.1, 'fil_rouge'); p.tube([(34, -8, 46), (38, -22, 50), (36, -25, 60)], 1.1, 'fil_noir')
q = Part().merge(p, (0, 30, 96))
finish(q, 'batterie', nom='Batterie', groupe='Énergie', fonction='Alimente les moteurs et le cerveau, au plus bas pour l’équilibre', ref='2 × 18650 Li-ion en série (7,4 V)', ec=[0, 26, -96], etape=3)

p = pcb(40, 16, 'pcb_vert', False); p.box((9, 6, 1.4), 'puce', (-6, 0, 1.5), bevel=.1); p.box((5, 4, 1.2), 'puce', (5, 2, 1.4), bevel=.1)
for x in (-16, 16): p.box((4, 9, .3), 'acier', (x, 0, .9), bevel=0)
smd(p, 3, 34, 12, 14); q = Part().merge(p, (0, 60, 143), (90, 0, 0))
finish(q, 'bms', nom='Protection batterie (BMS)', groupe='Énergie', fonction='Coupe si la batterie se vide trop ou est en court-circuit', ref='BMS 2S, 10 A', ec=[0, 84, -96], etape=3)

p = pcb(45, 21, 'pcb_bleu'); p.box((12, 12, 5), 'membrane', (8, 0, 3.2), bevel=.8); p.cyl(4, 8, 'alu', (-10, 5, 4.8)); p.cyl(4, 8, 'alu', (-10, -5, 4.8)); p.box((9, 6, 1.5), 'puce', (-1, 6, 1.5), bevel=.1); smd(p, 5, 38, 16, 12)
q = Part().merge(p, (0, 112, 132))
finish(q, 'regulateur', nom='Régulateur 5 V', groupe='Énergie', fonction='Transforme la tension de la batterie en 5 V stable', ref='Convertisseur abaisseur 5 V, 5 A', ec=[0, 110, -60], etape=3)

p = pcb(85, 56, 'pcb_vert')
p.box((17, 17, 2.4), 'alu', (-6, 3, 2), bevel=.3); p.box((14, 10, 1.2), 'puce', (-26, 4, 1.4), bevel=.1); p.box((12, 12, 1.1), 'puce', (14, 6, 1.4), bevel=.1)
for y, h in ((-18, 13.5), (0, 16), (19, 16)): p.box((17.5, 15 if y == -18 else 13.4, h), 'acier', (35.5, y, h/2 + .75), bevel=.5)
for y in (0, 19):
    for z in (4.6, 11.4): p.box((.6, 11.5, 4.2), 'fil_noir' if z < 5 else 'pcb_bleu', (44.2, y, z), bevel=0)
p.box((9, 7.4, 3.2), 'acier', (-31, -25, 2.3), bevel=.7)
for x in (-16.7, -3.2): p.box((6.6, 7.8, 3), 'acier', (x, -25, 2.2), bevel=.4)
pins(p, 20, -39.5 + 3.7, 22.5, rows=2); smd(p, 11, 60, 40, 60); p.text('ZEUS', 5, 'blanc', (12, -12, .8))
for sx in (-1, 1):
    for sy in (-1, 1): p.cyl(2.4, 6, 'alu', (sx*39.5, sy*25, -3.6), n=6, bevel=.2)
q = Part().merge(p, (0, 62, 187), (0, 0, 90))
finish(q, 'raspberry_pi', nom='Raspberry Pi 5', groupe='Cerveau', fonction='Voit avec la caméra, reconnaît un visage et décide du comportement', ref='85 × 56 mm', ec=[0, 34, 112], etape=6)

p = pcb(55, 28, 'pcb_noir'); p.box((18, 25.5, 3), 'acier', (-17, 0, 2.2), bevel=.4); p.box((7.4, 5.6, 2.7), 'acier', (26, 0, 2.1), bevel=.6); p.box((6, 6, 1.2), 'puce', (8, 3, 1.4), bevel=.1); smd(p, 7, 30, 18, 22)
for y in (-12.4, 12.4): p.box((38, 2.5, 2.5), 'plastique_noir', (6, y, 2), bevel=.2)
q = Part().merge(p, (0, 45, 158))
finish(q, 'esp32', nom='ESP32', groupe='Cerveau', fonction='Commande les moteurs en temps réel, même si le Raspberry Pi est occupé', ref='ESP32 DevKit', ec=[-128, 30, 20], etape=5)
p = pcb(62.5, 25.4, 'pcb_bleu'); p.box((10, 4.6, 1.3), 'puce', (-3, 6, 1.4), bevel=.1); p.box((10.4, 8, 9), 'pcb_vert', (-24, 7, 5.2), bevel=.4); p.cyl(4, 9, 'alu', (18, 7, 5))
for i in range(16):
    x = -26 + i * 2.54 + (i // 4) * 3.4
    for j, m in enumerate(('fil_jaune', 'fil_rouge', 'fil_noir')):
        p.box((2.5, 2.5, 2.5), m, (x, -9.6 + j*2.54, 2), bevel=.1, seg=1); p.box((.6, .6, 6), 'broche', (x, -9.6 + j*2.54, 5), bevel=0)
q = Part().merge(p, (0, 16, 158))
finish(q, 'pca9685', nom='Pilote 16 servos', groupe='Cerveau', fonction='Envoie un signal précis à chaque servo', ref='PCA9685, bus I²C', ec=[128, 0, 20], etape=5)

p = Part(); p.ring(20, 15, 4, 'plastique_noir', n=56); p.cyl(16, 1.6, 'membrane', (0, 0, -.6), r2=9, n=48, bevel=0); p.sph(6.2, 'membrane', (0, 0, -.3), (1, 1, .45)); p.cyl(10, 9, 'acier', (0, 0, -7), n=40); p.cyl(14, 3, 'plastique_noir', (0, 0, -3), n=40, r2=16)
q = Part().merge(p, (0, -86, 152), (90, 0, 0)); q.box((44, 10, 3), 'pla_gris', (0, -78, 131), bevel=.6); q.box((34, 3, 20), 'pla_gris', (0, -75, 141), bevel=.6)
finish(q, 'haut_parleur', nom='Haut-parleur', groupe='Sens', fonction='Les petits cris et ronrons de Zeus', ref='Ø40 mm, 3 W', ec=[0, -104, -16], etape=5)
p = Part(); p.ring(18.5, 11.5, 1.6, 'pcb_noir', n=56, bevel=.1)
for k in range(12):
    a = k * math.pi/6; p.box((5, 5, 1.5), 'blanc', (15*math.cos(a), 15*math.sin(a), 1.4), (0, 0, k*30), bevel=.2, seg=1); p.cyl(1.7, .3, 'led', (15*math.cos(a), 15*math.sin(a), 2.2), n=16, bevel=0)
q = Part().merge(p, (0, -70, 121), (118, 0, 0))
finish(q, 'anneau_led', nom='Anneau lumineux', groupe='Sens', fonction="Une lueur douce sous le poitrail, au rythme de l'humeur", ref='12 LED WS2812B', ec=[0, -96, -66], etape=5)

# pattes : hanche (MG996R dans le chassis), genou (MG90S dans la cuisse)
HIP, KNEE, FOOT = {}, {}, {}
for f, yh, dy in (('avant', -32, -1), ('arriere', 88, 1)):
    for s, L in ((-1, 'droite'), (1, 'gauche')):
        k = f + '_' + L; F = {'avant': 'avant', 'arriere': 'arrière'}[f]
        hip = (s*43, yh, 152); kn = (s*62, yh + (5 if dy < 0 else 9), 88); ft = (s*62, yh - (7 if dy < 0 else 5), 20); HIP[k], KNEE[k], FOOT[k] = hip, kn, ft
        fl = 180 if (dy < 0) else 0      # le boitier part vers l'interieur du corps
        q = Part().merge(servo(), hip, (0, s*90, 0) if False else (90, 0, s*90)) if False else Part()
        M = Matrix.Translation(hip) @ Matrix(((0, 0, s, 0), (dy, 0, 0, 0), (0, s*dy, 0, 0), (0, 0, 0, 1)))
        for g in (servo(), horn()):
            for o in g.objs: o.matrix_world = M @ o.matrix_world; q.objs.append(o)
        finish(q, 'servo_hanche_' + k, nom=f'Servo de hanche {F} {L}', groupe='Mouvement', fonction='Avance et recule la patte. Le plus sollicité : couple à vérifier avant l’achat', ref='MG996R, engrenages métal', ec=[s*66, dy*40, -8], etape=4)
        p = Part(); x0 = s*52; a = Vector((x0, hip[1], hip[2])); b = Vector((x0, kn[1], kn[2])); d = (b - a).normalized(); nrm = Vector((0, -d.z, d.y)); pts = []
        for c, r, t0 in ((a, 14, 0), (b, 10, 180)):
            for i in range(13):
                t = math.radians(t0 + 180*i/12); e = -d*math.sin(t) + nrm*math.cos(t) if t0 == 0 else -d*math.sin(t) + nrm*math.cos(t); v = c + r*e; pts.append((v.y, v.z))
        p.prism(pts, 4, 'pla_orange', (x0, 0, 0), (90, 0, 90), holes=[(a.y, a.z, 3), (b.y, b.z, 5.2), ((a.y*.55 + b.y*.45), (a.z*.55 + b.z*.45), 5)])
        p.cyl(9, 3, 'pla_orange', (s*49.2, hip[1], hip[2]), (0, 90, 0), n=36); p.screw((s*54.8, hip[1], hip[2]), (0, s*90, 0), r=3)
        ang = math.atan2(d.y, -d.z); Mk = Matrix.Translation((s*56.5, kn[1], kn[2])) @ Matrix.Rotation(ang, 4, 'X') @ Matrix(((0, 0, -s, 0), (0, -s, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))
        Mk = Matrix.Translation((s*57, 0, 0)) @ Mk if False else Matrix.Translation((s*80, kn[1], kn[2])) @ Matrix.Rotation(ang, 4, 'X') @ Matrix(((0, 0, s, 0), (0, s, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))
        finish(p, 'cuisse_' + k, nom=f'Cuisse {F} {L}', groupe='Structure', fonction='Relie la hanche au genou et porte le servo du genou', ref='PETG imprimé', ec=[s*106, dy*46, -26], etape=2, joint='hanche_' + k)
        q = Part()
        for g in (servo(False, False), horn(False)):
            for o in g.objs: o.matrix_world = Mk @ o.matrix_world; q.objs.append(o)
        finish(q, 'servo_genou_' + k, nom=f'Servo de genou {F} {L}', groupe='Mouvement', fonction='Plie la patte', ref='MG90S, engrenages métal', ec=[s*142, dy*50, -40], etape=2, joint='hanche_' + k)
        p = Part(); X1 = s*87; p.cyl(8, 3.4, 'pla_orange', (X1, kn[1], kn[2]), (0, 90, 0), n=32)
        p.tube([(X1, kn[1], kn[2]), (s*85, kn[1] - 1, kn[2] - 18), (s*72, (kn[1] + ft[1])/2, 52), (ft[0], ft[1], 24)], lambda t: 5 - 1.2*t, 'pla_orange', 16)
        p.sph(10, 'tpu', (ft[0], ft[1] - 3, 13), (1, 1.35, .85), n=28); p.cyl(6, 4, 'aimant', (ft[0], ft[1] - 3, 5.4), n=32)
        finish(p, 'tibia_' + k, nom=f'Tibia {F} {L}', groupe='Structure', fonction='Bas de la patte, avec un coussinet antidérapant et un aimant pour le dock', ref='PETG et TPU, aimant Ø12 × 4 mm', ec=[s*128, dy*58, -92], etape=2, joint='genou_' + k)

OFF = H
# cou
q = Part().merge(servo(), (0, 0, 171), (0, 0, 90)).merge(horn(), (0, 0, 171))
finish(q, 'servo_cou_rotation', nom='Servo du cou (rotation)', groupe='Mouvement', fonction='Tourne la tête à gauche et à droite', ref='MG996R, engrenages métal', ec=[0, -48, 14], etape=7)

p = Part(); p.ring(33, 25, 7, 'acier', (0, 0, 179), n=72); p.ring(24.4, 18, 7, 'acier', (0, 0, 179), n=72)
for k in range(20):
    a = k * math.pi/10; p.sph(2.6, 'acier', (24.7*math.cos(a), 24.7*math.sin(a), 181), n=14)
finish(p, 'roulement', nom='Roulement du cou', groupe='Structure', fonction='Porte le poids de la tête pour soulager le servo', ref='Roulement plat, Ø ext. 66 mm (à choisir)', ec=[0, 0, 62], etape=7)

p = Part(); p.prism(circ(30), 4, 'pla_orange', (0, 0, 185), holes=[(0, 0, 8)] + [(8*math.cos(a), 8*math.sin(a) , 1.2) for a in ()] + [(0, 22, 2), (0, -22, 2)])
for sx in (-1, 1):
    p.prism([(-13, 0), (13, 0), (13, 12), (8, 32), (-8, 32), (-13, 12)], 4, 'pla_orange', (sx*25, 0, 187), (90, 0, 90), holes=[(0, 23, 3.2)])
    p.screw((sx*27.8, 0, 210), (0, sx*90, 0), r=3)
finish(p, 'fourche_cou', nom='Fourche du cou', groupe='Structure', fonction="Tourne avec le premier servo et porte l'axe d'inclinaison", ref='PETG imprimé', ec=[0, 0, 84], etape=8, joint='pan')

q = Part().merge(servo(), (18, 0, 210), (0, 90, 0)).merge(horn(), (17, 0, 210), (0, 90, 0))
finish(q, 'servo_cou_inclinaison', nom='Servo du cou (inclinaison)', groupe='Mouvement', fonction='Penche la tête vers le haut et vers le bas', ref='MG996R, engrenages métal', ec=[0, 70, 92], etape=8, joint='pan')

# ------------------------------------------------------------------ tete
HZ = 282
p = Part(); p.prism(circ(1, 72, 50, 40), 4, 'pla_blanc', (0, 2, 233), holes=[(0, 26, 7), (24, 24, 4), (-24, 24, 4), (30, -8, 5), (-30, -8, 5)])
for sx in (-1, 1): p.prism([(-10, 0), (10, 0), (7, 26), (-7, 26)], 3.6, 'pla_blanc', (sx*20.4, 0, 232), (-90, 0, 90), holes=[(0, 22, 3)])
finish(p, 'plaque_tete', nom='Plaque de tête', groupe='Structure', fonction='Base de la tête, fixée sur le servo d’inclinaison', ref='PLA imprimé', ec=[0, 0, 118], etape=9, joint='tilt')

p = Part()
def arc(pts, r=2.6): p.tube(pts, r, 'pla_blanc', 12)
arc([(0, 40, 235), (0, 60, 262), (0, 63, 292), (0, 44, 326), (0, 10, 341), (0, -26, 334), (0, -48, 318)])
for sx in (-1, 1): arc([(sx*48, 2, 235), (sx*66, 4, 262), (sx*66, 6, 292), (sx*46, 8, 324), (sx*18, 9, 339), (0, 10, 341)])
arc([(66*math.cos(a), 5 + 58*math.sin(a), 276) for a in np.linspace(math.radians(-32), math.radians(212), 11)])
for sx in (-1, 1): p.sph(4.2, 'pla_blanc', (sx*66.5, 5, 276));
p.sph(5, 'pla_blanc', (0, 10, 341)); p.sph(4.2, 'pla_blanc', (0, 63, 276))
finish(p, 'cage_tete', nom='Cage de la tête', groupe='Structure', fonction='Arceaux légers qui donnent la forme et tiennent la coque', ref='PLA imprimé, tubes Ø5 mm', ec=[0, 62, 176], etape=9, joint='tilt')

EYE = (29, -56, 282); ER = 17
def eye(side):
    p = Part(); x = side * EYE[0]
    p.sph(ER, 'sclere', (x, EYE[1], EYE[2]), n=48)
    bm = bmesh.new(); prof = []
    for k in range(13): # iris bombe : calotte
        prof.append(k / 12)
    def cap(r0, r1, z0, m, dome=0):
        bm = bmesh.new(); rr = []
        for i in range(7):
            f = i / 6; r = r0 + (r1 - r0) * f; h = math.sqrt(max(ER*ER - r*r, 0)) + z0 + dome * (1 - (r / 11) ** 2)
            rr.append([bm.verts.new((r*math.cos(2*math.pi*k/48), r*math.sin(2*math.pi*k/48), h)) for k in range(48)])
        for a, b in zip(rr, rr[1:]):
            for k in range(48): bm.faces.new((a[k], b[k], b[(k+1) % 48], a[(k+1) % 48]))
        if r0 > 0.01: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        p.add(bm, m, 0, 0, (x, EYE[1], EYE[2]), (90, 0, 0))
    cap(.02, 8, .55, 'pupille', .5); cap(8, 12.2, .4, 'iris', .3); cap(12.2, 13.6, .25, 'iris_bord', .2)
    p.sph(2.5, 'led', (x + 5, EYE[1] - 15.4, EYE[2] + 6), (1, .35, 1), n=18); p.sph(1.1, 'led', (x - 5, EYE[1] - 16, EYE[2] - 4), (1, .35, 1), n=12)
    p.cyl(3, 9, 'pla_gris', (x, EYE[1] + 18, EYE[2]), (90, 0, 0), n=20); p.sph(4, 'acier', (x, EYE[1] + 23, EYE[2]), n=20)
    return p
for side, key, nm in ((-1, 'oeil_droit', 'Œil droit'), (1, 'oeil_gauche', 'Œil gauche')):
    finish(eye(side), key, nom=nm, groupe='Regard', fonction='Bouge toujours avant la tête : c’est ce qui donne l’impression de vie', ref='Globe Ø34 mm, monté sur rotule', ec=[side*26, -120, 128], etape=10, joint='oeil')

def lids(up):
    p = Part()
    for side in (-1, 1):
        bm = bmesh.new(); R = ER + 1.3; g = []
        for i in range(15):
            th = math.radians((40 if up else 52) + (62 if up else 48) * i / 14)
            g.append([(R, th, math.radians(-90 + 180 * k / 32)) for k in range(33)])
        rows = [[bm.verts.new((R*math.sin(ph)*math.cos(th) if False else R*math.sin(ph), -R*math.cos(ph)*math.cos(th), (1 if up else -1)*R*math.cos(ph)*math.sin(th))) for R, th, ph in r] for r in g]
        for a, b in zip(rows, rows[1:]):
            for k in range(32): bm.faces.new((a[k], a[k+1], b[k+1], b[k]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.01); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if sum((f.normal.dot(f.calc_center_median()) for f in bm.faces)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=1.1)
        p.add(bm, 'paupiere', 0, 0, (side*EYE[0], EYE[1], EYE[2]))
        p.cyl(2.2, 3, 'pla_gris', (side*(EYE[0] + ER + 2.2), EYE[1], EYE[2]), (0, 90, 0), n=16)
    return p
finish(lids(True), 'paupieres_haut', nom='Paupières du haut', groupe='Regard', fonction='Clignent toutes les 3 à 8 secondes, plus lentement quand Zeus est fatigué', ref='Résine ou PLA fin', ec=[0, -84, 160], etape=10, joint='paupiere_h')
finish(lids(False), 'paupieres_bas', nom='Paupières du bas', groupe='Regard', fonction='Remontent légèrement quand Zeus est content', ref='Résine ou PLA fin', ec=[0, -84, 100], etape=10, joint='paupiere_b')

p = Part(); p.box((84, 3.4, 9), 'pla_bleu', (0, -27, 284), bevel=.8)
for sx in (-1, 1): p.cyl(6, 5, 'pla_bleu', (sx*28, -28, 284), (90, 0, 0), n=28); p.prism([(-4, 0), (4, 0), (4, 40), (-4, 40)], 3, 'pla_bleu', (sx*42, -28, 250), (90, 0, 90), bevel=.4)
p.tube([(-28, -22, 292), (0, -20, 294), (28, -22, 292)], 1.1, 'acier'); p.tube([(0, -20, 294), (4, -8, 290), (6, 4, 285)], 1.1, 'acier')
finish(p, 'support_yeux', nom='Support des yeux', groupe='Regard', fonction='Relie les deux yeux pour qu’ils regardent au même endroit', ref='PLA imprimé, tiges acier Ø2 mm', ec=[0, -46, 130], etape=10, joint='tilt')

def mg(loc, rot, key, nm, fn, ec, et, joint):
    q = Part().merge(servo(False), loc, rot).merge(horn(False), loc, rot)
    finish(q, key, nom=nm, groupe='Mouvement', fonction=fn, ref='MG90S, engrenages métal', ec=ec, etape=et, joint=joint)
mg((12, -6, 266), (0, 0, 0), 'servo_yeux_h', 'Servo des yeux (gauche-droite)', 'Déplace le regard sur les côtés', [44, 10, 128], 10, 'tilt')
mg((-14, -4, 262), (0, -90, 0), 'servo_yeux_v', 'Servo des yeux (haut-bas)', 'Lève et baisse le regard', [-52, 10, 126], 10, 'tilt')
mg((0, 14, 300), (90, 0, 0), 'servo_paupieres', 'Servo des paupières', 'Ferme et ouvre les paupières', [0, 30, 160], 10, 'tilt')

p = pcb(25, 24, 'pcb_vert'); p.box((8.6, 8.6, 5), 'plastique_noir', (0, 0, 3.4), bevel=.6); p.cyl(3.4, 2, 'acier', (0, 0, 6.6), n=28); p.cyl(2.3, .5, 'pupille', (0, 0, 7.6), n=24); p.box((16, 5, 2.6), 'plastique_noir', (0, -9, -2), bevel=.3); smd(p, 2, 20, 18, 12)
q = Part().merge(p, (0, -50, 320), (70, 0, 0))
finish(q, 'camera', nom='Caméra', groupe='Sens', fonction='Repère et suit un visage', ref='Raspberry Pi Camera Module 3', ec=[0, -96, 188], etape=10, joint='tilt')

for side, key, nm in ((-1, 'micro_droit', 'Micro droit'), (1, 'micro_gauche', 'Micro gauche')):
    p = Part(); p.cyl(7, 1.4, 'pcb_bleu', n=36, bevel=.1); p.box((4, 3, 1.1), 'acier', (0, 0, 1.2), bevel=.2); p.cyl(.5, .3, 'puce', (0, 0, 1.8), n=10, bevel=0)
    for k in range(6): p.box((.6, .6, 5), 'broche', (-3.8 + 1.5*k, 5.2 if k % 2 else -5.2, -2), bevel=0)
    q = Part().merge(p, (side*62, -8, 300), (0, side*70, 0))
    finish(q, key, nom=nm, groupe='Sens', fonction='Avec l’autre micro, permet de savoir d’où vient un son', ref='INMP441, bus I²S', ec=[side*78, -10, 140], etape=9, joint='tilt')

# oreilles : base et armature
ERT = {}
for side, L in ((-1, 'droite'), (1, 'gauche')):
    b = (side*40, 12, 322)
    q = Part().merge(servo(False), b, (90, 0, 90 if side > 0 else -90) if False else (90, 0, 0)).merge(horn(False), b, (90, 0, 0))
    finish(q, 'servo_oreille_' + L, nom='Servo de l’oreille ' + L, groupe='Mouvement', fonction='Oriente l’oreille selon les bruits et l’humeur', ref='MG90S, engrenages métal', ec=[side*64, 34, 168], etape=9, joint='tilt')
    p = Part(); X = lambda u, v: (side*(44 + u), 4, 330 + v)
    loop = [X(-12, 4), X(-17, 32), X(-4, 64), X(24, 84), X(48, 76), X(54, 46), X(38, 14), X(12, 0)]
    p.tube(loop + [loop[0]], 1.5, 'carbone', 10); p.tube([X(-2, 0), X(12, 34), X(26, 82)], 1.2, 'carbone', 10); p.tube([X(-10, 34), X(12, 38), X(49, 48)], 1, 'carbone', 10)
    p.cyl(5, 8, 'pla_orange', X(0, 0), (90, 0, 0), n=28)
    finish(p, 'armature_oreille_' + L, nom='Armature de l’oreille ' + L, groupe='Structure', fonction='Cadre souple qui garde l’oreille tendue et très légère', ref='Jonc carbone Ø3 mm', ec=[side*92, 0, 214], etape=1.6, joint='oreille_' + L)

OFF = Vector((0, 0, 0)); T0 = Vector((0, 78, 112))
q = Part().merge(servo(False), (0, 128, 158), (-90, 0, 0)).merge(horn(False), (0, 128, 158), (-90, 0, 0))
finish(q, 'servo_queue', nom='Servo de la queue', groupe='Mouvement', fonction='Balance la queue, plus vite quand Zeus est content', ref='MG90S, engrenages métal', ec=[0, 96, 20], etape=4, joint='')
TAIL = [tuple(Vector(q) + T0) for q in ((0, 60, 50), (0, 80, 58), (0, 98, 74), (0, 111, 96), (0, 117, 121), (0, 116, 146), (0, 110, 168))]
p = Part(); p.tube(TAIL, 1.3, 'acier', 10)
for i in range(1, 7):
    a, b = Vector(TAIL[i-1]), Vector(TAIL[min(i+1, 6)]); ang = math.degrees(math.atan2((b-a).z, (b-a).y)); r = 9.5 - i*.9
    p.cyl(r, 6, 'pla_orange', TAIL[i], (-(90 - ang), 0, 0), n=32, bevel=1); p.ring(r + .8, r - 1.4, 2, 'tpu', TAIL[i], (-(90 - ang), 0, 0), n=32)
finish(p, 'vertebres_queue', nom='Vertèbres de la queue', groupe='Structure', fonction='Segments souples qui ondulent avec un seul moteur', ref='PLA et TPU, câble acier Ø1 mm', ec=[0, 130, 60], etape=1.7, joint='queue')
# dock d'epaule, pose a cote
p = Part(); DX = 205
def saddle(th, r0, half, ly):
    bm = bmesh.new(); rows = []
    for i in range(29):
        a = math.radians(-half + 2*half*i/28); rows.append([bm.verts.new((r0*math.sin(a), y, r0*math.cos(a) - r0)) for y in np.linspace(-ly, ly, 13)])
    for a, b in zip(rows, rows[1:]):
        for k in range(12): bm.faces.new((a[k], a[k+1], b[k+1], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.faces[:][0].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th); return bm
p.add(saddle(4, 92, 58, 70), 'pla_gris', .8, 2, (DX, 0, 50)); p.add(saddle(5, 88, 56, 66), 'sangle', .8, 2, (DX, 0, 45.5)); p.box((64, 104, 5), 'pla_gris', (DX, 0, 54), bevel=1.8)
for sx in (-1, 1):
    p.cyl(8, 1.6, 'aimant', (DX + sx*22, -36, 57), n=36); p.cyl(8, 1.6, 'aimant', (DX + sx*22, 36, 57), n=36)
    p.box((3, 30, 16), 'pla_gris', (DX + sx*76, 0, 8), (0, sx*28, 0), bevel=1); p.box((2, 26, 34), 'sangle', (DX + sx*83, 0, -2) if False else (DX + sx*80, 0, 2), (0, sx*20, 0), bevel=.6)
p.box((28, 10, 2.4), 'plastique_noir', (DX, 0, 57.2), bevel=.5)
for k in range(4): p.cyl(1.2, 4, 'broche', (DX - 9 + 6*k, 0, 59.6), n=16, bevel=.3)
finish(p, 'dock_epaule', nom='Dock d’épaule', groupe='Dock', fonction='Zeus s’y couche : les aimants le tiennent et quatre contacts le rechargent par le ventre', ref='PETG, mousse, contacts à ressort', ec=[70, 0, 0], etape=1.2, joint='')
p = Part(); p.box((40, 22, 3), 'plastique_noir', (0, 30, 121), bevel=.8)
for k in range(4): p.cyl(2.2, 1, 'broche', (-9 + 6*k, 30, 119.4), n=20, bevel=.2)
for sx in (-1, 1): p.cyl(7, 4, 'aimant', (sx*14, 6, 121), n=32); p.cyl(7, 4, 'aimant', (sx*14, 54, 121), n=32)
finish(p, 'contacts_ventre', nom='Contacts de recharge', groupe='Dock', fonction='Se collent au dock d’épaule pour recharger la batterie', ref='Aimants néodyme Ø14 mm, plaques laiton', ec=[0, 20, -150], etape=2, joint='')
# cables
p = Part()
for (a, b, c, d) in [((-20, 10, 164), (-24, -12, 172), (-14, -40, 172), (-12, -52, 158)), ((20, 12, 166), (30, -14, 184), (28, -34, 192), (20, -40, 214)), ((-10, 45, 164), (-22, 30, 176), (-26, 10, 184), (-20, -30, 210)), ((24, 16, 164), (44, 24, 166), (43, 50, 160), (36, 66, 154)), ((-24, 16, 164), (-44, 24, 166), (-43, 50, 160), (-36, 66, 154)), ((8, 56, 162), (14, 74, 172), (10, 96, 172), (4, 112, 160)), ((-6, 100, 140), (-16, 84, 150), (-14, 70, 154), (-10, 58, 156))]:
    for j, m in enumerate(('fil_rouge', 'fil_noir', 'fil_jaune')):
        o = Vector((1.5*j - 1.5, .6*j, 0)); p.tube([Vector(q) + o for q in (a, b, c, d)], .7, m, 7)
finish(p, 'cablage', nom='Câblage', groupe='Énergie', fonction='Alimentation et signaux, à garder souple autour du cou', ref='Fils silicone et connecteurs JST', ec=[0, 12, 84], etape=5, joint='')

# ================================================================== COQUE (champs de distance)
def smin(a, b, k):
    h = np.clip(.5 + .5*(b - a)/k, 0, 1); return b*(1-h) + a*h - k*h*(1-h)
def ell(P, c, r):
    q = (P - np.array(c)) / np.array(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.array(r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def capsule(P, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); ba = b - a; t = np.clip(((P - a) @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(P - a - t[..., None]*ba, axis=-1) - (ra + (rb - ra)*t)

def d_body(P):
    ax = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1)
    d = ell(P, (0, 40, 158), (68, 106, 62)); d = smin(d, ell(P, (0, -52, 164), (57, 48, 60)), 34); d = smin(d, ell(P, (0, -58, 196), (47, 42, 34)), 22)
    d = smin(d, ell(ax, (40, 88, 146), (32, 44, 46)), 20); d = smin(d, ell(ax, (38, -34, 146), (28, 34, 42)), 18); return smin(d, ell(P, (0, 10, 126), (52, 88, 28)), 20)
def d_cuisse(P, k):
    s = 1 if HIP[k][0] > 0 else -1; Q = np.stack([P[..., 0]*s, P[..., 1], P[..., 2]], -1); h, n = HIP[k], KNEE[k]; ar = 'arriere' in k
    d = ell(Q, (66, h[1] + (3 if ar else 0), 136), (25, 40 if ar else 30, 42)); return smin(d, capsule(Q, (68, h[1], 130), (71, n[1], n[2] - 2), 24, 21), 14)
def d_tibia(P, k):
    s = 1 if HIP[k][0] > 0 else -1; Q = np.stack([P[..., 0]*s, P[..., 1], P[..., 2]], -1); n, f = KNEE[k], FOOT[k]
    d = capsule(Q, (71, n[1], n[2] - 2), (64, f[1], 24), 19.5, 16); d = smin(d, ell(Q, (63, f[1] - 9, 14), (21, 28, 15)), 10)
    for j in (-1, 0, 1): d = smin(d, ell(Q, (63 + 12*j, f[1] - 31 + 3*abs(j), 11), (8, 10, 9.5)), 4)
    return np.maximum(d, 1.5 - P[..., 2])
def d_head(P):
    d = ell(P, (0, 5, 286), (88, 78, 68)); d = smin(d, ell(P, (0, -30, 262), (60, 54, 38)), 26)
    ax = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1)
    d = smin(d, ell(ax, (56, -12, 256), (34, 38, 28)), 24)          # joues rondes
    d = smin(d, ell(P, (0, -76, 262), (19, 16, 12)), 14)            # museau
    d = smin(d, ell(ax, (15, -8, 350), (13, 12, 13)), 16) if True else d   # houppette
    for sx in (1,):
        d = -smin(-d, -(ell(ax, (EYE[0], EYE[1] - 21, EYE[2] + 1), (21, 14, 20)) * -1 * -1), 7) if False else np.maximum(d, -(np.linalg.norm(ax - np.array([EYE[0], EYE[1] - 12, EYE[2]]), axis=-1) - (ER + 3.4)))
    d = np.maximum(d, 4.2 - np.linalg.norm(np.cross(P - np.array([0., -50., 320.]), np.array([0., -.94, .342])), axis=-1) - 50*(P[..., 1] > -40))
    return d
def d_ear(P, s):
    x = P[..., 0]*s - 44; z = P[..., 2] - 330; y = P[..., 1] - 4
    # grande oreille ronde de fennec-chauve-souris, legerement en coupe
    c, sn = math.cos(-.42), math.sin(-.42); u = c*x + sn*z; v = -sn*x + c*z
    yy = y + .0042 * (u*u) - 2
    e2 = np.sqrt((u / 38)**2 + ((v - 40) / 54)**2)
    d2 = (e2 - 1) * 38
    d = np.sqrt(np.maximum(d2 + 5, 0)**2 + np.maximum(np.abs(yy) - 1.2, 0)**2) - 5
    return np.minimum(d, np.maximum(d2, np.abs(yy) - 6)) * .8
def d_tail(P):
    T = TAIL; R = [10, 15, 21, 26, 28, 24, 14]; d = None
    for i in range(len(T) - 1):
        k = capsule(P, T[i], T[i+1], R[i], R[i+1]); d = k if d is None else smin(d, k, 8)
    return smin(d, ell(P, tuple(T0 + Vector((0, 104, 184))), (9, 10, 20)), 14)

SRGB = lambda h: np.array([((int(h[i:i+2], 16)/255 + .055)/1.055)**2.4 if int(h[i:i+2], 16)/255 > .04045 else int(h[i:i+2], 16)/255/12.92 for i in (0, 2, 4)])
PEL, PEL2, CREME, PECHE, NUIT, DOUBLURE = map(SRGB, ('727b91', '4d5672', 'f4e9d8', 'e8b39c', '2b3049', '9aa0ab'))
sstep = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x - a)/(b - a), 0, 1))
fmat = bpy.data.materials.new('pelage'); fmat.use_nodes = True
_b = next(n for n in fmat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); _b.inputs['Roughness'].default_value = .92
_vc = fmat.node_tree.nodes.new('ShaderNodeVertexColor'); _vc.layer_name = 'Color'; fmat.node_tree.links.new(_vc.outputs['Color'], _b.inputs['Base Color'])

def shell(key, f, box, color, keep=None, thick=3.2, vox=1.9, budget=16000, extra=None, poil=None, **meta):
    lo, hi = np.array(box[0], float), np.array(box[1], float); n = np.ceil((hi - lo)/vox).astype(int) + 1
    ax = [lo[i] + vox*np.arange(n[i]) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    d = f(G); solid = d if thick is None else np.maximum(d, -(d + thick))
    if keep is not None: solid = np.maximum(solid, keep(G))
    V, F, _, _ = measure.marching_cubes(solid, 0, spacing=(vox,)*3); V = V + lo
    me = bpy.data.meshes.new(key); me.from_pydata(V.tolist(), [], F[:, ::-1].tolist()); me.update()
    o = bpy.data.objects.new(key, me); scene.collection.objects.link(o)
    for q in bpy.context.view_layer.objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    vol = np.einsum('ij,ij->i', V[F[:, 0]], np.cross(V[F[:, 2]], V[F[:, 1]])).sum()
    if vol < 0: me.flip_normals()
    sm = o.modifiers.new('s', 'SMOOTH'); sm.factor = .5; sm.iterations = 3
    if len(F) > budget: dc = o.modifiers.new('d', 'DECIMATE'); dc.ratio = budget / len(F)
    bpy.context.view_layer.update(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = nm
    co = np.empty(len(nm.vertices)*3); nm.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.empty(len(nm.vertices)*3); nm.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    e = .8; g = np.stack([f(co + np.eye(3)[i]*e) - f(co - np.eye(3)[i]*e) for i in range(3)], -1); g /= np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-6)
    out = (f(co) > -.95) & ((g*no).sum(-1) > .45)
    if keep is not None: out &= keep(co) < -.25
    col = np.where((f(co) > -1.9)[:, None], color(co), DOUBLURE); a = out.astype(float)*(np.ones(len(co)) if poil is None else np.clip(poil(co), .06, 1))
    ca = nm.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([col, a[:, None]], -1).ravel())
    nm.materials.clear(); nm.materials.append(fmat)
    for q in nm.polygons: q.material_index = 0
    nm.polygons.foreach_set('use_smooth', [True]*len(nm.polygons))
    p = Part(); p.objs = [o]
    scene.collection.objects.unlink(o); bpy.data.meshes.remove(me)
    if extra: extra(p)
    return finish(p, key, groupe='Extérieur', joint=meta.pop('joint', ''), lisse=True, pelage=True, **meta)

def c_body(P):
    m = 1 - sstep(.8, 1.08, np.sqrt((P[:, 0]/46)**2 + ((P[:, 2] - 168)/62)**2)); m = m*sstep(-56, -78, P[:, 1]); m = np.maximum(m, sstep(134, 108, P[:, 2]))
    r = np.exp(-(P[:, 0]/11)**4)*sstep(196, 210, P[:, 2])*sstep(-14, 16, P[:, 1]); c = PEL*(1 - .7*r[:, None]) + NUIT*.7*r[:, None]; return c*(1 - m[:, None]) + CREME*m[:, None]
def c_head(P):
    ax = np.abs(P[:, 0]); m1 = 1 - sstep(.8, 1.05, np.sqrt((P[:, 0]/62)**2 + ((P[:, 2] - 250)/34)**2)); m2 = 1 - sstep(.8, 1.1, np.sqrt(((ax - 27)/23)**2 + ((P[:, 2] - 290)/27)**2))
    m = np.maximum(m1, m2)*(P[:, 1] < -14); c = PEL*(1 - m[:, None]) + CREME*m[:, None]
    s = np.exp(-((ax - 0)/7)**2)*sstep(300, 326, P[:, 2])*(1 - sstep(10, 60, P[:, 1])); c = c*(1 - .75*s[:, None]) + NUIT*.75*s[:, None]
    ring = np.exp(-((np.sqrt(((ax - EYE[0]))**2 + (P[:, 2] - EYE[2])**2) - 20)/3.2)**2)*(P[:, 1] < -40); return c*(1 - .8*ring[:, None]) + NUIT*.8*ring[:, None]
def c_ear(s):
    def f(P):
        x = P[:, 0]*s - 44; z = P[:, 2] - 330; c, sn = math.cos(-.42), math.sin(-.42); u = c*x + sn*z; v = -sn*x + c*z
        e2 = np.sqrt((u/31)**2 + ((v - 38)/45)**2); m = (1 - sstep(.78, 1.0, e2))*(P[:, 1] + .0042*u*u - 6 < 0); r = sstep(66, 96, v)
        c0 = PEL*(1 - r[:, None]) + NUIT*r[:, None]; return c0*(1 - m[:, None]) + PECHE*m[:, None]
    return f
def c_limb(lo, hi):
    return lambda P: (lambda t: PEL*(1 - t[:, None]) + NUIT*t[:, None])(sstep(hi, lo, P[:, 2]))
def c_tail(P):
    t = sstep(150 + T0.z, 176 + T0.z, P[:, 2] + 4*np.sin(P[:, 0]*.35) + 3*np.sin(P[:, 1]*.4)); return PEL*(1 - t[:, None]) + CREME*t[:, None]

def pl_tete(P):
    ax = np.abs(P[:, 0]); oe = np.sqrt((ax - EYE[0])**2 + (P[:, 2] - EYE[2])**2); m = np.sqrt((P[:, 0]/34)**2 + ((P[:, 2] - 262)/22)**2)*1.
    f = np.where(P[:, 1] < -30, np.minimum(sstep(19, 52, oe), sstep(.35, 1.9, m)), 1.); return .10 + .80*f + .25*sstep(338, 356, P[:, 2])
def nose(p):
    p.sph(6.6, 'truffe', (0, -92.5, 268), (1.15, .62, .78), n=32); p.sph(1.1, 'led', (2.2, -96.2, 270.4), (1, .4, .7), n=12)
    p.tube([(-9, -88, 255.5), (-4.5, -91, 253.4), (0, -92, 256.6), (4.5, -91, 253.4), (9, -88, 255.5)], .75, 'truffe', 8)

neck = lambda P: np.where((P[..., 1] < -10) & (P[..., 2] > 184), 40 - np.linalg.norm(P[..., :2] - np.array([0., -58.]), axis=-1), -50.)
cuts = lambda P: -np.minimum.reduce([np.sqrt((P[..., 1] - h[1])**2 + (P[..., 2] - h[2])**2) - 17 + 60*(P[..., 0]*np.sign(h[0]) < 20) for h in HIP.values()] + [np.linalg.norm(P - np.array([0, 140, 160]), axis=-1) - 15])
def d_cou(P):
    a = np.arctan2(P[..., 1] - 2, P[..., 0]); rr = np.linalg.norm(P[..., :2] - np.array([0., 2.]), axis=-1)
    w = 1 + .06*np.sin(9*a + .6*np.sin(3*a)); d = None
    for z, R, h in ((192, 47, 13), (208, 44, 12), (222, 41, 11)):
        k = np.sqrt((rr - R*w)**2 + (1.15*(P[..., 2] - z - 2*np.sin(7*a + z)))**2) - h; d = k if d is None else smin(d, k, 5)
    return d
c_cou = lambda P: (lambda t: CREME*(1 - t[:, None]) + PEL2*t[:, None])(np.maximum(sstep(-20, 22, P[:, 1]), sstep(214, 232, P[:, 2])*.6))
shell('dos', d_body, ((-84, -112, 134), (84, 156, 246)), c_body, lambda P: np.maximum.reduce([152.12 - P[..., 2], neck(P), cuts(P)]), nom='Dos', fonction='S’ouvre pour accéder à l’électronique', ref='Imprimé en TPU souple ou mousse, 3 mm', ec=[0, 40, 236], etape=1)
shell('ventre', d_body, ((-84, -112, 84), (84, 156, 168)), c_body, lambda P: np.maximum.reduce([P[..., 2] - 151.88, neck(P), cuts(P)]), nom='Ventre', fonction='Coque du dessous : tissu à poils courts sur une mousse fine', ref='Imprimé en TPU souple ou mousse, 3 mm', ec=[0, 30, -196], etape=1)
OFF = H
hole = lambda P: np.maximum(-(np.linalg.norm(P[..., :2] - np.array([0, 2]), axis=-1) - 38), -1e3*(P[..., 2] > 240) - (P[..., 2] - 240)*0)
bot = lambda P: np.where(P[..., 2] < 244, 38 - np.linalg.norm(P[..., :2] - np.array([0., 2.]), axis=-1), -50.)
esl = lambda P: 9 - np.min([np.linalg.norm(P - np.array([s*44, 4, 330]), axis=-1) for s in (-1, 1)], axis=0)
shell('tete_avant', d_head, ((-96, -100, 214), (96, 6, 372)), c_head, lambda P: np.maximum.reduce([P[..., 1] + .12, bot(P), esl(P)]), extra=nose, poil=pl_tete, budget=24000, vox=1.6, nom='Visage', fonction='Grand front, yeux bas et joues rondes : des proportions de bébé animal', ref='Imprimé en TPU souple ou mousse, 3 mm', ec=[0, -230, 150], etape=1, joint='tilt')
shell('tete_arriere', d_head, ((-96, -6, 214), (96, 92, 372)), c_head, lambda P: np.maximum.reduce([.12 - P[..., 1], bot(P), esl(P)]), poil=pl_tete, nom='Arrière de la tête', fonction='Zone tactile pour les caresses', ref='Imprimé en TPU souple ou mousse, 3 mm', ec=[0, 210, 160], etape=1, joint='tilt')
for s, L, M in ((-1, 'droite', 'droit'), (1, 'gauche', 'gauche')):
    bx = sorted((s*2, s*122)); shell('oreille_' + L, lambda P, s=s: d_ear(P, s), ((bx[0], -26, 316), (bx[1], 26, 442)), c_ear(s), None, None, 1.5, 13000, poil=lambda P: np.full(len(P), .30), nom='Oreille ' + L, fonction='Très mobile : c’est ce qui exprime le plus l’humeur', ref='Tissu fin sur armature', ec=[s*150, -40, 236], etape=1, joint='oreille_' + L)
shell('collerette', d_cou, ((-72, -70, 170), (72, 74, 244)), c_cou, None, None, 1.9, 14000, nom='Collerette', fonction='Fourrure souple qui cache le cou et laisse la tête tourner', ref='Fausse fourrure longue sur élastique', ec=[0, -60, 330], etape=.8, joint='')
OFF = Vector((0, 0, 0))
shell('queue', d_tail, ((-36, 118, 146), (36, 232, 330)), c_tail, None, None, 1.9, 13000, nom='Queue', fonction='Contrepoids visuel, pointe claire', ref='Fausse fourrure longue', ec=[0, 230, 90], etape=1, joint='queue')
for k, h in HIP.items():
    s = 1 if h[0] > 0 else -1; bx = sorted((s*36, s*98)); F = k.replace('_', ' ').replace('arriere', 'arrière'); dy = -1 if 'avant' in k else 1
    shell('haut_patte_' + k, lambda P, k=k: d_cuisse(P, k), ((bx[0], h[1] - 48, 58), (bx[1], h[1] + 52, 186)), c_limb(0, 1), lambda P, k=k: 41 - P[..., 0]*(1 if HIP[k][0] > 0 else -1), 3, 1.8, 9000, nom=f'Haut de patte {F}', fonction='Manchon de fourrure rembourré', ref='Tissu et mousse', ec=[s*196, dy*66, -16], etape=1, joint='hanche_' + k)
    shell('bas_patte_' + k, lambda P, k=k: d_tibia(P, k), ((bx[0], h[1] - 56, 0), (bx[1] + (0), h[1] + 40, 110)), c_limb(30, 58), None, None, 1.6, 9000, poil=lambda P: .28 + .45*sstep(20, 70, P[:, 2]), nom=f'Bas de patte {F}', fonction='Chaussette souple, coussinets dessous', ref='Tissu et mousse', ec=[s*186, dy*92, -118], etape=1, joint='genou_' + k)

up = lambda v: list(Vector(v) + H)
PIV = dict(pan=up([0, 0, 185]), tilt=up([0, 0, 210]), oeil_droit=up([-EYE[0], EYE[1], EYE[2]]), oeil_gauche=up(EYE), paupiere=up([0, EYE[1], EYE[2]]), oreille_droite=up([-44, 4, 330]), oreille_gauche=up([44, 4, 330]), queue=list(TAIL[0]))
for k in HIP: PIV['hanche_' + k] = list(HIP[k]); PIV['genou_' + k] = list(KNEE[k])
g = lambda v: [round(v[0]*MM, 4), round(v[2]*MM, 4), round(-v[1]*MM, 4)]  # vers le repere glTF (y haut)
for m in META.values(): m['ec'] = g(m['ec']); m['dim'] = [m['dim'][0], m['dim'][2], m['dim'][1]]
json.dump(dict(nom='Zeus', pivots={k: g(v) for k, v in PIV.items()}, pieces=META), open(OUT.replace('.glb', '.json'), 'w'), ensure_ascii=False, indent=1)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_apply=True, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_attributes=False, export_texcoords=False, export_materials='EXPORT')
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb', '.blend'))
print('PIECES', len(META), 'TRIS', sum(m['tris'] for m in META.values()))
