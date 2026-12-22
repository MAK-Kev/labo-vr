import * as THREE from 'three';
import { computeBoundsTree, disposeBoundsTree, acceleratedRaycast } from 'three-mesh-bvh';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { MTLLoader } from 'three/addons/loaders/MTLLoader.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { chargeur } from './monde.js';
import { Q, poils, BRUIT, lisse, amorti, etat, emettre, KL } from './base.js';
import { fx, ronron } from './son.js';
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree; THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree; THREE.Mesh.prototype.raycast = acceleratedRaycast;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), M4 = () => new THREE.Matrix4();
function flottants(geo) { // retire la compression pour pouvoir deformer librement
  const g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(geo.attributes)) { if (!['position', 'normal', 'uv', 'color'].includes(k)) continue; const n = a.itemSize, o = new Float32Array(a.count * n), G = ['getX', 'getY', 'getZ', 'getW']; for (let i = 0; i < a.count; i++) for (let j = 0; j < n; j++) o[i * n + j] = a[G[j]](i); g.setAttribute(k, new THREE.BufferAttribute(o, n)); }
  if (geo.index) g.setIndex(Array.prototype.slice.call(geo.index.array)); return g;
}
function fourrure(p, geo, long) {
  const c = geo.attributes.color, ix = geo.index.array, garde = []; for (let i = 0; i < ix.length; i += 3) if (c.getW(ix[i]) > .02 && c.getW(ix[i + 1]) > .02 && c.getW(ix[i + 2]) > .02) garde.push(ix[i], ix[i + 1], ix[i + 2]); if (!garde.length) return null;
  const g = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'color']) g.setAttribute(k, geo.attributes[k]); g.setIndex(garde); const N = Q.fourrure;
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95, alphaToCoverage: true }); m.onBeforeCompile = s => { s.uniforms.lg = { value: long }; s.uniforms.nP = poils; m.userData.s = s;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float lg,nP;varying float vH;varying vec3 vP,vN;').replace('#include <begin_vertex>', `#include <begin_vertex>\nvH=(float(gl_InstanceID)+1.)/nP;vP=position*1000.;vN=normal;transformed+=(normal*vH+vec3(0.,-.45,0.)*vH*vH)*lg*color.a;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying float vH;varying vec3 vP,vN;${BRUIT}`).replace('#include <color_fragment>', `
      { vec3 q=vP*.92;q.y+=vH*1.1;vec3 id=floor(q),f=fract(q)-.5;vec3 r=h33(id);vec3 d=f-(r-.5)*.55;d-=vN*dot(d,vN);float R=.60*(1.-vH*.86);float al=1.-smoothstep(R*.72,R*1.08,length(d));al*=1.-smoothstep(-.05,.05,vH-(.42+.62*r.y));if(al<.12)discard;diffuseColor.rgb*=vColor.rgb*mix(.70,1.10,vH)*(.94+.12*r.z);diffuseColor.a=al; }`); }; m.customProgramCacheKey = () => 'poil' + N;
  const f = new THREE.InstancedMesh(g, m, N); for (let i = 0; i < N; i++) f.setMatrixAt(i, new THREE.Matrix4()); f.raycast = () => {}; f.frustumCulled = false; return f;
}
function morceaux(geo, max = 48) { // separe un maillage unique en blocs non relies
  const p = geo.attributes.position, n = p.count; if (n > 900000) return [geo]; const g = geo.index ? geo.toNonIndexed() : geo, P = g.attributes.position, N = P.count, id = new Map(), v = new Int32Array(N); g.computeBoundingBox(); const d = g.boundingBox.getSize(V()).length() / 20000 || 1e-5; let k = 0;
  for (let i = 0; i < N; i++) { const h = `${Math.round(P.getX(i) / d)},${Math.round(P.getY(i) / d)},${Math.round(P.getZ(i) / d)}`; let j = id.get(h); if (j === undefined) id.set(h, j = k++); v[i] = j; }
  const par = new Int32Array(k).map((_, i) => i), f = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }; for (let i = 0; i < N; i += 3) { const a = f(v[i]); par[f(v[i + 1])] = a; par[f(v[i + 2])] = a; }
  const gr = new Map(); for (let i = 0; i < N; i += 3) { const r = f(v[i]); (gr.get(r) || gr.set(r, []).get(r)).push(i); } if (gr.size < 2) return [geo]; const L = [...gr.values()].sort((a, b) => b.length - a.length), tete = L.slice(0, max), reste = L.slice(max).flat(); if (reste.length) tete.push(reste);
  return tete.map(t => { const o = new THREE.BufferGeometry(); for (const [nm, a] of Object.entries(g.attributes)) { const s = a.itemSize, arr = new Float32Array(t.length * 3 * s); let q = 0; for (const i of t) for (let j = 0; j < 3; j++) for (let c = 0; c < s; c++) arr[q++] = a.array[(i + j) * s + c]; o.setAttribute(nm, new THREE.BufferAttribute(arr, s)); } return o; });
}
export class Assemblage extends THREE.Group {
  constructor(nom) { super(); this.nom = nom; this.titre = nom; this.pieces = []; this.eclate = 0; this.cible = 0; this.peau = 0; this.coupe = 0; this.sel = null; this.sur = null; this.plan = new THREE.Plane(V(-1, 0, 0), 0); this.J = {}; this.taille = 1; this.J[''] = M4(); this.temps = 0; this.parts = 0; this.cParts = 0; this.G = new Map(); }
  ajouter(n, geo, mat, meta = {}) {
    if (!geo.attributes.normal) geo.computeVertexNormals(); geo.computeBoundingBox(); geo.computeBoundsTree(); const g = new THREE.Group(); g.matrixAutoUpdate = false; const m = mat.clone(); m.clippingPlanes = []; const mesh = new THREE.Mesh(geo, m); g.add(mesh);
    const p = { n, g, mesh, m, meta, ec: V(...(meta.ec || [0, 0, 0])), etape: meta.etape ?? 1, joint: meta.joint || '', c: geo.boundingBox.getCenter(V()), libre: null, retour: null, em: m.emissive?.clone() }; mesh.userData.piece = p; mesh.userData.asm = this; this.pieces.push(p); this.add(g); return p;
  }
  finir() { const L = [...this.pieces].sort((a, b) => a.etape - b.etape), e = [...new Set(L.map(p => p.etape))]; for (const p of this.pieces) p.rang = e.length > 1 ? e.indexOf(p.etape) / (e.length - 1) : 0; this.setPeau(0); this.grouper(); return this; }
  partieDe(p) { return p.meta.partie || p.meta.nom; }
  grouper() { // une etiquette et une place par partie (tete, corps, pattes...)
    this.G.clear(); for (const p of this.pieces) { const n = this.partieDe(p); let g = this.G.get(n); if (!g) this.G.set(n, g = { n, b: new THREE.Box3(), off: V() }); g.b.union(p.mesh.geometry.boundingBox); p.gr = g; }
    const L = [...this.G.values()]; if (!this.places) { const c = Math.ceil(Math.sqrt(L.length * 1.7)), t = L.map(g => g.b.getSize(V())), lx = Math.max(...t.map(s => s.x)) * 1.2 + .02, ly = Math.max(...t.map(s => s.y)) * 1.2 + .04, k = Math.min(1, 1.5 / (lx * c)); L.forEach((g, i) => { const m = g.b.getCenter(V()), r = Math.floor(i / c), nl = Math.min(c, L.length - r * c); g.off.set(((i % c) - (nl - 1) / 2) * lx * Math.max(k, .5) - m.x, r * ly - g.b.min.y, .05 - m.z); }); } else for (const g of L) g.off.set(...(this.places[g.n] || [0, 0, 0]));
    if (L.length <= 24) for (const g of L) { const c = document.createElement('canvas'); c.width = 512; c.height = 96; const x = c.getContext('2d'); x.font = '500 46px "Space Grotesk",sans-serif'; const w = Math.min(500, x.measureText(g.n).width + 52); x.fillStyle = 'rgba(10,13,22,.86)'; x.beginPath(); x.roundRect(256 - w / 2, 8, w, 80, 28); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(g.n, 256, 50, 470); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, transparent: true, opacity: 0, depthWrite: false, toneMapped: false })); s.scale.set(.16, .03, 1); s.raycast = () => {}; s.renderOrder = 15; s.visible = false; const m = g.b.getCenter(V()); s.position.set(m.x + g.off.x, g.b.max.y + g.off.y + .035, m.z + g.off.z); g.s = s; this.add(s); }
  }
  liberer() { for (const p of this.pieces) if (p.libre) { p.retour = { de: p.libre.clone(), t: 0 }; p.libre = null; } }
  rassembler() { this.cible = 0; this.cParts = 0; this.liberer(); fx.clac(); }
  ecarter(v = .85) { this.cParts = 0; this.cible = v; this.liberer(); fx.prise(); }
  parPartie() { this.cParts = 1; this.cible = this.places ? .32 : 0; this.liberer(); fx.prise(); }
  avancee(p) { const t = this.eclate * 1.6 - p.rang * .6; return lisse(0, 1, t); }
  setPeau(k) { this.peau = k; for (const p of this.pieces) { if (p.meta.groupe !== 'Extérieur') continue; p.g.visible = k < 2; p.m.transparent = k === 1; p.m.opacity = k === 1 ? .16 : 1; p.m.depthWrite = k !== 1; p.m.needsUpdate = true; p.mesh.renderOrder = k === 1 ? 8 : 0; if (p.poil) p.poil.visible = k === 0; } }
  setCoupe(v) { this.coupe = v; const on = v > .005; for (const p of this.pieces) for (const m of [p.m, p.poil?.material]) if (m) { const a = m.clippingPlanes?.length > 0; m.clippingPlanes = on ? [this.plan] : []; if (on) m.side = THREE.DoubleSide; if (a !== on) m.needsUpdate = true; } }
  remonter() { this.rassembler(); }
  survoler(p) { if (p === this.sur) return; for (const [q, k] of [[this.sur, 0], [p, 1]]) if (q?.m.emissive) { q.m.emissive.copy(k ? new THREE.Color('#1c7fa8') : q === this.sel ? new THREE.Color('#0d4a63') : q.em); q.m.emissiveIntensity = k ? .55 : 1; } this.sur = p; }
  choisir(p) { const a = this.sel; this.sel = p; if (a?.m.emissive && a !== this.sur) a.m.emissive.copy(a.em); emettre('piece', p); }
  animer(dt, t, tete, mains) {}
  densite(n) { for (const p of this.pieces) if (p.poil) p.poil.count = n; }
  maj(dt, t, tete, mains) {
    this.eclate = amorti(this.eclate, this.cible, 5, dt); if (Math.abs(this.eclate - this.cible) < 5e-4) this.eclate = this.cible; this.parts = amorti(this.parts, this.cParts, 4.5, dt); if (Math.abs(this.parts - this.cParts) < 5e-4) this.parts = this.cParts; for (const g of this.G.values()) if (g.s) { g.s.visible = this.parts > .02; g.s.material.opacity = this.parts; } this.animer(dt, t, tete, mains);
    for (const p of this.pieces) { if (p.libre) { p.g.matrix.copy(p.libre); continue; } const e = this.avancee(p), M = p.g.matrix; M.copy(this.J[p.joint] || this.J['']); const k0 = e * (1 - .62 * this.parts), o = p.gr.off, q = this.parts; M.elements[12] += p.ec.x * k0 + o.x * q; M.elements[13] += p.ec.y * k0 + o.y * q; M.elements[14] += p.ec.z * k0 + o.z * q;
      if (p.retour) { p.retour.t += dt * 1.7; const k = lisse(0, 1, p.retour.t), a = [V(), new THREE.Quaternion(), V()], b = [V(), new THREE.Quaternion(), V()]; p.retour.de.decompose(...a); M.decompose(...b); a[0].lerp(b[0], k); a[1].slerp(b[1], k); M.compose(a[0], a[1], b[2]); if (p.retour.t >= 1) p.retour = null; } p.g.matrixWorldNeedsUpdate = true; }
    if (this.coupe > .005) { this.updateMatrixWorld(true); const b = this.boite, x = b.max.x - (b.max.x - b.min.x) * this.coupe; this.plan.set(V(-1, 0, 0), x).applyMatrix4(this.matrixWorld); }
  }
}
export class Zeus extends Assemblage {
  places = { 'Tête': [0, .27, .02], 'Cou': [0, .15, .02], 'Corps': [0, 0, 0], 'Patte avant droite': [-.17, -.005, .10], 'Patte avant gauche': [.17, -.005, .10], 'Patte arrière droite': [-.25, -.005, -.06], 'Patte arrière gauche': [.25, -.005, -.06], 'Queue': [.30, .16, -.08], 'Dock d’épaule': [.22, 0, .06] };
  partieDe(p) { const m = /(avant|arriere)_(droite|gauche)$/.exec(p.n); if (m) return `Patte ${m[1] === 'avant' ? 'avant' : 'arrière'} ${m[2]}`; if (/queue/.test(p.n)) return 'Queue'; if (p.n === 'dock_epaule') return 'Dock d’épaule'; if (p.joint === 'pan' || /^(servo_cou_rotation|roulement|collerette)$/.test(p.n)) return 'Cou'; if (/^(tilt|oeil|paupiere|oreille)/.test(p.joint)) return 'Tête'; return 'Corps'; }
  static async creer() {
    const [g, d, gp] = await Promise.all([chargeur.loadAsync(`modeles/zeus${Q.lod}.glb`), fetch('modeles/zeus.json').then(r => r.json()), Q.lod ? chargeur.loadAsync('modeles/zeus_poil.glb') : null]); const coques = {}; if (gp) { gp.scene.updateMatrixWorld(true); gp.scene.traverse(o => { if (!o.isMesh) return; let n = o.name, q = o; while (q && !d.pieces[n]) { q = q.parent; n = q?.name; } if (d.pieces[n]?.pelage && o.geometry.attributes.color) coques[n] = flottants(o.geometry).applyMatrix4(o.matrixWorld); }); } const z = new Zeus('Zeus'); z.titre = 'Zeus, prototype à quatre pattes'; z.pv = Object.fromEntries(Object.entries(d.pivots).map(([k, v]) => [k, V(...v)])); g.scene.updateMatrixWorld(true);
    const L = []; g.scene.traverse(o => o.isMesh && L.push(o));
    for (const o of L) { let n = o.name; let q = o; while (q && !d.pieces[n]) { q = q.parent; n = q?.name; } const meta = d.pieces[n]; if (!meta) { console.warn('piece inconnue', o.name); continue; } if (/^oeil_/.test(n)) meta.joint = n; const geo = flottants(o.geometry).applyMatrix4(o.matrixWorld); const poil = meta.pelage; const m = o.material; if (poil && geo.attributes.color) { m.vertexColors = true; } else if (geo.attributes.color) { geo.deleteAttribute('color'); m.vertexColors = false; }
      const p = z.ajouter(n, geo, m, meta); if (poil && geo.attributes.color) { p.poil = fourrure(p, coques[n] || geo, n === 'collerette' || n === 'queue' ? .0145 : .0105); if (p.poil) p.g.add(p.poil); } if (n === 'anneau_led') z.led = p; }
    z.reel = 1; z.boite = new THREE.Box3(V(-.13, 0, -.24), V(.13, .46, .15)); z.e = { pan: 0, tilt: 0, ex: 0, ey: 0, pau: 0, or: 0, orv: 0, qu: 0, clin: 2, sac: 1, sx: 0, sy: 0, pas: 0, marche: 0, joie: 0, cri: 6 }; return z.finir();
  }
  animer(dt, t, tete, mains) {
    const e = this.e, k = (1 - lisse(0, .15, this.eclate)) * (1 - lisse(0, .3, this.parts)), viv = etat.vivant ? k : 0, J = this.J, pv = this.pv; const inv = M4().copy(this.matrixWorld).invert(); let ty = 0, tx = 0;
    if (tete) { const p = tete.clone().applyMatrix4(inv).sub(pv.tilt); ty = Math.atan2(p.x, p.z); tx = -Math.atan2(p.y - .07, Math.hypot(p.x, p.z)); if (Math.abs(ty) > 1.7) { ty = .35 * Math.sin(t * .31); tx = 0; } }
    let car = 0; const crane = pv.tilt.clone().add(V(0, .1, 0)); for (const m of mains) { const d = m.clone().applyMatrix4(inv).distanceTo(crane); car = Math.max(car, 1 - lisse(.10, .17, d)); } e.joie = amorti(e.joie, car * viv, 3, dt); ronron(e.joie > .25 ? e.joie : 0);
    e.cri -= dt; if (e.cri < 0) { e.cri = 14 + Math.random() * 26; if (viv > .9 && Math.abs(ty) < 1.2 && etat.vivant) fx.cri(); }
    e.sac -= dt; if (e.sac < 0) { e.sac = .5 + Math.random() * 2.4; e.sx = (Math.random() - .5) * .16; e.sy = (Math.random() - .5) * .10; }
    const P = Math.max(-1.1, Math.min(1.1, ty)), Tt = Math.max(-.42, Math.min(.38, tx)); e.pan = amorti(e.pan, P * .86 * viv, 3.4, dt); e.tilt = amorti(e.tilt, (Tt * .8 + .16 * e.joie) * viv, 3.2, dt); // les yeux d'abord, la tete ensuite
    e.ex = amorti(e.ex, Math.max(-.5, Math.min(.5, (P - e.pan) + e.sx)) * viv, 22, dt); e.ey = amorti(e.ey, Math.max(-.32, Math.min(.32, (Tt - e.tilt) + e.sy)) * viv, 22, dt);
    e.clin -= dt; if (e.clin < -.22) e.clin = 3 + Math.random() * 5; const cl = e.clin < 0 ? Math.sin(Math.min(1, -e.clin / .22) * Math.PI) : 0; const f = Math.max(cl, e.joie * .92) * viv; e.pau = f;
    if (Math.random() < dt * .6) e.orv = Math.random() < .5 ? 0 : (Math.random() - .5) * .5; e.or = amorti(e.or, e.orv * viv, 9, dt); e.marche = amorti(e.marche, (this.marcher ? 1 : 0) * viv, 3, dt); e.pas += dt * 6.2; const w = e.marche, resp = Math.sin(t * 1.9) * .0016 * viv;
    const rot = (n, piv, rx = 0, ry = 0, rz = 0, par) => { const R = M4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')); const m = M4().makeTranslation(piv).multiply(R).multiply(M4().makeTranslation(piv.clone().negate())); J[n] = par ? M4().multiplyMatrices(par, m) : m; };
    const C = M4().makeRotationFromEuler(new THREE.Euler(.018 * Math.sin(e.pas * 2) * w, .03 * Math.sin(e.pas) * w, .035 * Math.sin(e.pas) * w)); C.elements[13] = resp + .004 * Math.abs(Math.sin(e.pas)) * w; J[''] = C;
    rot('pan', pv.pan, 0, e.pan, 0, C); rot('tilt', pv.tilt, e.tilt, 0, .10 * e.joie * Math.sin(t * .9) + .02 * Math.sin(t * .7) * viv, J.pan); for (const o of ['oeil_droit', 'oeil_gauche']) rot(o, pv[o], e.ey, e.ex, 0, J.tilt);
    rot('paupiere_h', pv.paupiere, (.10 + 1.02 * f) * viv, 0, 0, J.tilt); rot('paupiere_b', pv.paupiere, -.62 * f, 0, 0, J.tilt); rot('oreille_droite', pv.oreille_droite, -.55 * e.joie + e.or, .25 * e.or, .45 * e.joie + .04 * Math.sin(t * 1.3) * viv, J.tilt); rot('oreille_gauche', pv.oreille_gauche, -.55 * e.joie - e.or * .6, 0, -.45 * e.joie - .04 * Math.sin(t * 1.1) * viv, J.tilt);
    rot('queue', pv.queue, 0, (Math.sin(t * (2 + 9 * Math.min(1, e.joie + w * .3))) * (.18 + .3 * e.joie + .12 * w)) * viv, 0, C);
    for (const [n, ph] of [['avant_droite', 0], ['arriere_gauche', .25], ['avant_gauche', Math.PI], ['arriere_droite', Math.PI + .25]]) { const a = e.pas + ph; rot('hanche_' + n, pv['hanche_' + n], -.34 * Math.sin(a) * w, 0, 0, C); rot('genou_' + n, pv['genou_' + n], (.10 + .55 * Math.max(0, Math.cos(a))) * w, 0, 0, J['hanche_' + n]); }
    if (this.led?.m.emissive && this.led !== this.sur && this.led !== this.sel) { this.led.m.emissive.set(e.joie > .3 ? '#ff9a4a' : '#27e6ff'); this.led.m.emissiveIntensity = (.10 + .10 * Math.sin(t * 1.9)) * viv; }
  }
}
const ext = n => n.toLowerCase().split('.').pop();
export async function importer(nom, fichiers, base = '') { // fichiers : [{nom, url}]
  const man = new THREE.LoadingManager(), par = new Map(fichiers.map(f => [decodeURIComponent(f.nom).toLowerCase().split(/[\\/]/).pop(), f.url])); man.setURLModifier(u => par.get(decodeURIComponent(u).toLowerCase().split(/[\\/]/).pop().split('?')[0]) || u);
  const pr = ['glb', 'gltf', 'fbx', 'obj', 'stl'].map(e => fichiers.find(f => ext(f.nom) === e)).find(Boolean); if (!pr) throw new Error('Formats acceptés : .glb, .gltf, .obj, .fbx, .stl'); let sc; const e = ext(pr.nom);
  if (e === 'glb' || e === 'gltf') sc = (await new GLTFLoader(man).setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(KL).loadAsync(pr.url)).scene; else if (e === 'fbx') sc = await new FBXLoader(man).loadAsync(pr.url);
  else if (e === 'obj') { const l = new OBJLoader(man), m = fichiers.find(f => ext(f.nom) === 'mtl'); if (m) { const ml = await new MTLLoader(man).loadAsync(m.url); ml.preload(); l.setMaterials(ml); } sc = await l.loadAsync(pr.url); }
  else { const g = await new STLLoader(man).loadAsync(pr.url); g.computeVertexNormals(); g.rotateX(-Math.PI / 2); sc = new THREE.Group(); sc.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: '#b8c2cc', roughness: .5, metalness: .1 }))); }
  sc.updateMatrixWorld(true); const L = []; sc.traverse(o => { if (o.isMesh) L.push(o); }); if (!L.length) throw new Error('Aucun volume 3D dans ce fichier'); const a = new Assemblage(nom); let i = 0; const vus = {}; const lignee = o => { const c = []; for (let q = o; q && q !== sc; q = q.parent) c.unshift(q); return c; }, ch = L.map(lignee), prof = Math.max(...ch.map(c => c.length)); let niv = -1; for (let d = 0; d < prof && niv < 0; d++) { const n = new Set(ch.map(c => c[Math.min(d, c.length - 1)])).size; if (n > 1 && n <= 16 && n < L.length) niv = d; } const partie = o => { if (niv < 0) return null; const c = lignee(o), q = c[Math.min(niv, c.length - 1)]; return (q.name || 'Groupe').replace(/_/g, ' '); };
  const std = m => { if (m.isMeshStandardMaterial) return m; const s = new THREE.MeshStandardMaterial({ color: m.color || '#cccccc', map: m.map || null, normalMap: m.normalMap || null, roughness: .6, metalness: 0, transparent: m.transparent, opacity: m.opacity ?? 1, alphaTest: m.alphaTest || 0, vertexColors: m.vertexColors, side: m.side }); return s; };
  for (const o of L) { let geo = flottants(o.isSkinnedMesh ? (o.skeleton.update(), o.geometry) : o.geometry).applyMatrix4(o.matrixWorld); if (o.matrixWorld.determinant() < 0 && geo.index) { const x = geo.index.array; for (let k = 0; k < x.length; k += 3) [x[k], x[k + 1]] = [x[k + 1], x[k]]; }
    const ms = Array.isArray(o.material) ? o.material : [o.material]; const bloc = []; if (ms.length > 1 && geo.index === null && o.geometry.groups.length) { for (const gr of o.geometry.groups) { const s = new THREE.BufferGeometry(); for (const [k, at] of Object.entries(geo.attributes)) s.setAttribute(k, new THREE.BufferAttribute(at.array.slice(gr.start * at.itemSize, (gr.start + gr.count) * at.itemSize), at.itemSize)); bloc.push([s, ms[gr.materialIndex] || ms[0]]); } } else bloc.push([geo, ms[0]]);
    for (const [g, m] of bloc) for (const q of (L.length < 4 ? morceaux(g) : [g])) { let nn = (o.name || o.parent?.name || 'Pièce').replace(/_/g, ' ').trim() || 'Pièce'; vus[nn] = (vus[nn] || 0) + 1; if (vus[nn] > 1) nn += ' ' + vus[nn]; a.ajouter('p' + i++, q, std(m), { nom: nn, groupe: 'Modèle', partie: partie(o) }); if (i > 1500) break; } }
  const b = new THREE.Box3(); for (const p of a.pieces) b.union(p.mesh.geometry.boundingBox); const s = b.getSize(V()), c = V((b.min.x + b.max.x) / 2, b.min.y, (b.min.z + b.max.z) / 2), k = .46 / (Math.max(s.x, s.y, s.z) || 1); a.reel = 1 / k;
  for (const p of a.pieces) { p.mesh.geometry.disposeBoundsTree(); p.mesh.geometry.translate(-c.x, -c.y, -c.z).scale(k, k, k); p.mesh.geometry.computeBoundingBox(); p.mesh.geometry.computeBoundsTree(); p.mesh.geometry.boundingBox.getCenter(p.c); const D = p.mesh.geometry.boundingBox.getSize(V()); p.meta.dim = null; p.vol = D.x * D.y * D.z; }
  a.boite = new THREE.Box3(V(-s.x * k / 2, 0, -s.z * k / 2), V(s.x * k / 2, s.y * k, s.z * k / 2)); const mid = V(0, s.y * k / 2, 0); for (const p of a.pieces) { const d = p.c.clone().sub(mid); if (d.length() < .004) d.set(0, .004, 0); p.ec = d.multiplyScalar(1.25); p.ec.y += p.c.y * .15; p.etape = 1; } a.nb = a.pieces.length; return a.finir();
}
// bibliotheque locale (stockee dans le navigateur, jamais envoyee)
const base = () => new Promise((ok, ko) => { const r = indexedDB.open('atelier-vr', 1); r.onupgradeneeded = () => r.result.createObjectStore('modeles', { keyPath: 'nom' }); r.onsuccess = () => ok(r.result); r.onerror = () => ko(r.error); });
const req = async (mode, f) => { const d = await base(); return new Promise((ok, ko) => { const t = d.transaction('modeles', mode), r = f(t.objectStore('modeles')); t.oncomplete = () => ok(r.result); t.onerror = () => ko(t.error); }); };
export const biblio = { liste: () => req('readonly', s => s.getAll()).catch(() => []), mettre: m => req('readwrite', s => s.put(m)), oter: n => req('readwrite', s => s.delete(n)) };
