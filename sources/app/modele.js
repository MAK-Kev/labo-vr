import * as THREE from 'three';
import { computeBoundsTree, disposeBoundsTree, acceleratedRaycast } from 'three-mesh-bvh';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
import { MTLLoader } from 'three/addons/loaders/MTLLoader.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { chargeur } from './monde.js';
import { Q, lisse, amorti, etat, emettre, KL } from './base.js';
import { fx, ronron } from './son.js';
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree; THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree; THREE.Mesh.prototype.raycast = acceleratedRaycast;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), M4 = () => new THREE.Matrix4(), mA = M4(), mB = M4(), HAUT = V(0, 1, 0), GAUCHE = V(-1, 0, 0);
function flottants(geo) { // retire la compression pour pouvoir deformer librement
  const g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(geo.attributes)) { if (!['position', 'normal', 'uv', 'color'].includes(k)) continue; const n = a.itemSize, o = new Float32Array(a.count * n), G = ['getX', 'getY', 'getZ', 'getW']; for (let i = 0; i < a.count; i++) for (let j = 0; j < n; j++) o[i * n + j] = a[G[j]](i); g.setAttribute(k, new THREE.BufferAttribute(o, n)); }
  if (geo.index) g.setIndex(Array.prototype.slice.call(geo.index.array)); return g;
}
function morceaux(geo, max = 48) { // separe un maillage unique en blocs non relies
  const p = geo.attributes.position, n = p.count; if (n > 900000) return [geo]; const g = geo.index ? geo.toNonIndexed() : geo, P = g.attributes.position, N = P.count, id = new Map(), v = new Int32Array(N); g.computeBoundingBox(); const d = g.boundingBox.getSize(V()).length() / 20000 || 1e-5; let k = 0;
  for (let i = 0; i < N; i++) { const h = `${Math.round(P.getX(i) / d)},${Math.round(P.getY(i) / d)},${Math.round(P.getZ(i) / d)}`; let j = id.get(h); if (j === undefined) id.set(h, j = k++); v[i] = j; }
  const par = new Int32Array(k).map((_, i) => i), f = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }; for (let i = 0; i < N; i += 3) { const a = f(v[i]); par[f(v[i + 1])] = a; par[f(v[i + 2])] = a; }
  const gr = new Map(); for (let i = 0; i < N; i += 3) { const r = f(v[i]); (gr.get(r) || gr.set(r, []).get(r)).push(i); } if (gr.size < 2) return [geo]; const L = [...gr.values()].sort((a, b) => b.length - a.length), tete = L.slice(0, max), reste = L.slice(max).flat(); if (reste.length) tete.push(reste);
  return tete.map(t => { const o = new THREE.BufferGeometry(); for (const [nm, a] of Object.entries(g.attributes)) { const s = a.itemSize, arr = new Float32Array(t.length * 3 * s); let q = 0; for (const i of t) for (let j = 0; j < 3; j++) for (let c = 0; c < s; c++) arr[q++] = a.array[(i + j) * s + c]; o.setAttribute(nm, new THREE.BufferAttribute(arr, s)); } return o; });
}
export class Assemblage extends THREE.Group {
  constructor(nom) { super(); this.nom = nom; this.titre = nom; this.pieces = []; this.eclate = 0; this.cible = 0; this.peau = 0; this.coupe = 0; this.sel = null; this.sur = null; this.plan = new THREE.Plane(V(-1, 0, 0), 0); this.J = {}; this.taille = 1; this.J[''] = M4(); this.J.sol = M4(); this.temps = 0; this.parts = 0; this.cParts = 0; this.G = new Map(); }
  ajouter(n, geo, mat, meta = {}) {
    if (!geo.attributes.normal) geo.computeVertexNormals(); geo.computeBoundingBox(); geo.computeBoundsTree(); const g = new THREE.Group(); g.matrixAutoUpdate = false; const m = mat.clone(); m.clippingPlanes = []; const mesh = new THREE.Mesh(geo, m); g.add(mesh);
    const p = { n, g, mesh, m, meta, ec: V(...(meta.ec || [0, 0, 0])), etape: meta.etape ?? 1, joint: meta.joint || '', c: geo.boundingBox.getCenter(V()), libre: null, retour: null, em: m.emissive?.clone(), cote: m.side }; mesh.userData.piece = p; mesh.userData.asm = this; this.pieces.push(p); this.add(g); return p;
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
  setPeau(k) { this.peau = k; for (const p of this.pieces) { if (p.meta.groupe !== 'Extérieur') continue; p.g.visible = k < 2; p.m.transparent = k === 1; p.m.opacity = k === 1 ? .16 : 1; p.m.depthWrite = k !== 1; p.m.needsUpdate = true; p.mesh.renderOrder = k === 1 ? 8 : 0; } }
  setCoupe(v) { if (v < .05) v = 0; this.coupe = v; for (const p of this.pieces) { const m = p.m, on = v > 0, a = m.clippingPlanes?.length > 0; if (a === on) continue; m.clippingPlanes = on ? [p.plan ??= new THREE.Plane()] : []; m.side = on ? THREE.DoubleSide : p.cote; m.needsUpdate = true; } }
  remonter() { this.rassembler(); }
  survoler(p) { if (p === this.sur) return; for (const [q, k] of [[this.sur, 0], [p, 1]]) if (q?.m.emissive) { q.m.emissive.copy(k ? new THREE.Color('#1c7fa8') : q === this.sel ? new THREE.Color('#0d4a63') : q.em); q.m.emissiveIntensity = k ? .55 : 1; } this.sur = p; }
  choisir(p) { const a = this.sel; this.sel = p; if (a?.m.emissive && a !== this.sur) a.m.emissive.copy(a.em); emettre('piece', p); }
  animer(dt, t, tete, mains) {}
  maj(dt, t, tete, mains) {
    this.eclate = amorti(this.eclate, this.cible, 5, dt); if (Math.abs(this.eclate - this.cible) < 5e-4) this.eclate = this.cible; this.parts = amorti(this.parts, this.cParts, 4.5, dt); if (Math.abs(this.parts - this.cParts) < 5e-4) this.parts = this.cParts; for (const g of this.G.values()) if (g.s) { g.s.visible = this.parts > .02; g.s.material.opacity = this.parts; } this.animer(dt, t, tete, mains);
    for (const p of this.pieces) { if (p.libre) { p.g.matrix.copy(p.libre); continue; } const e = this.avancee(p), M = p.g.matrix; M.copy(this.J[p.joint] || this.J['']); const k0 = e * (1 - .62 * this.parts), o = p.gr.off, q = this.parts; M.elements[12] += p.ec.x * k0 + o.x * q; M.elements[13] += p.ec.y * k0 + o.y * q; M.elements[14] += p.ec.z * k0 + o.z * q;
      if (p.retour) { p.retour.t += dt * 1.7; const k = lisse(0, 1, p.retour.t), a = [V(), new THREE.Quaternion(), V()], b = [V(), new THREE.Quaternion(), V()]; p.retour.de.decompose(...a); M.decompose(...b); a[0].lerp(b[0], k); a[1].slerp(b[1], k); M.compose(a[0], a[1], b[2]); if (p.retour.t >= 1) p.retour = null; } p.g.matrixWorldNeedsUpdate = true; }
    if (this.coupe > 0) { this.updateMatrixWorld(true); const b = this.boite, x = this.xCoupe = b.max.x - (b.max.x - b.min.x) * this.coupe; for (const p of this.pieces) { if (!p.plan) continue; if (p.libre || p.retour) { p.plan.set(HAUT, 1e4); continue; } mA.copy(this.J[p.joint] || this.J['']).invert().premultiply(p.g.matrix).premultiply(this.matrixWorld); p.plan.set(GAUCHE, x).applyMatrix4(mA); } }
  }
}
// ---------------------------------------------------------------- Zeus
const CLES = ['avant_droite', 'avant_gauche', 'arriere_droite', 'arriere_gauche'], OS = ['', 'pan', 'tilt', 'oreille_droite', 'oreille_gauche', 'queue', 'queue2', 'queue3', ...CLES.map(k => 'hanche_' + k), ...CLES.map(k => 'genou_' + k), ...CLES.map(k => 'pied_' + k)];
const COQUES = ['dos', 'ventre', 'tete_avant', 'tete_arriere', 'oreille_droite', 'oreille_gauche', 'queue', ...CLES.map(k => 'haut_patte_' + k), ...CLES.map(k => 'bas_patte_' + k), 'collerette'], VUS = /^dock_epaule/, CACHE = 5; // calque vise par les mains mais pas dessine
// Looks : meme squelette, exterieur different. yeux : iris bord et centre, blanc, taille de pupille ; paup : paupieres
export const LOOKS = { // oeil : ecart, hauteur, largeur, taille (metres) ; fond : lueur coloree en bas de l'oeil
  mochi: { nom: 'Mochi', dit: 'boule toute douce', lum: '#000000', duvet: 1, visage: 2, oeil: [.0385, .2845, .0148, .0190], fond: '#a5562a', truffe: ['#5a3126', .0056], bouche: '#6b3a2c' },
  braise: { nom: 'Braise', dit: 'petit dragon', lum: '#000000', duvet: .4, visage: 2, oeil: [.0385, .2885, .0146, .0194], fond: '#ff8a4d', truffe: null, bouche: '#0d3f45' },
  nova: { nom: 'Nova', dit: 'petit robot', lum: '#3fe0ff', duvet: 0, visage: 1, oeil: [.0285, .2875, .0118, .0152], fond: '#5fe9ff', truffe: null, bouche: null },
};
// Poses : penche (+ = poitrail vers le bas), hauteur, avance ; pieds : avance de chaque patte ; bras : pattes avant en l'air.
// Tout passe par les 8 moteurs de pattes prevus (hanche et genou), les pieds restent au sol.
export const POSES = {
  affut: { nom: 'À l’affût', p: .10, y: -.026, z: .010, r: 0, t: -.08, o: -.10, q: -.10, f: [.050, .016, .014, -.036], b: 0, bh: 0, bg: 0 },
  jeu: { nom: 'Jouer', p: .40, y: -.016, z: -.002, r: 0, t: -.12, o: .06, q: -.42, f: [.062, .046, -.008, -.018], b: 0, bh: 0, bg: 0 },
  debout: { nom: 'Debout', p: 0, y: 0, z: 0, r: 0, t: 0, o: 0, q: 0, f: [0, 0, 0, 0], b: 0, bh: 0, bg: 0 },
  assis: { nom: 'Assis', p: -.60, y: -.046, z: -.004, r: 0, t: -.03, o: 0, q: .55, f: [-.010, .004, .040, .036], b: 0, bh: 0, bg: 0 },
  dresse: { nom: 'Dressé', p: -1.08, y: .022, z: -.036, r: 0, t: -.05, o: -.06, q: .50, f: [0, 0, .004, .028], b: 1, bh: -.30, bg: -.75 },
};
const NUM = ['p', 'y', 'z', 'r', 't', 'o', 'q', 'b', 'bh', 'bg'];
async function chargerLook(nom) { // peau continue, decoupee en 16 coques ; l'epaisseur est ajoutee ici
  const b = await fetch(`modeles/look_${nom}${Q.lod}.bin`).then(r => { if (!r.ok) throw new Error('look introuvable'); return r.arrayBuffer(); }), h = new DataView(b).getUint32(0, true), e = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, h))); let o = 4 + h; const lit = (T, n) => { const a = new T(b, o, n); o += a.byteLength; return a; }, n = e.n;
  const P = lit(Uint16Array, n * 4), C = lit(Uint16Array, n * 4), N = lit(Int8Array, n * 4), M = lit(Uint8Array, n * 4), J = lit(Uint8Array, n * 4), W = lit(Uint8Array, n * 4), I = lit(e.i32 ? Uint32Array : Uint16Array, e.t);
  const bords = new Map(); for (let i = 0; i < e.t; i += 3) for (let k = 0; k < 3; k++) { const a = I[i + k], c = I[i + (k + 1) % 3], r = c * 1e6 + a; if (bords.has(r)) bords.delete(r); else bords.set(a * 1e6 + c, [a, c]); }
  const nt = n * 2 + bords.size * 4, pos = new Float32Array(nt * 3), nor = new Int8Array(nt * 4), col = new Uint16Array(nt * 4), mt = new Uint8Array(nt * 4), ij = new Uint8Array(nt * 4), pj = new Uint8Array(nt * 4), id = new Float32Array(nt), ix = new Uint32Array(e.t * 2 + bords.size * 6), D = [.16, .165, .18];
  for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) pos[i * 3 + k] = e.lo[k] + P[i * 4 + k] / 65535 * (e.hi[k] - e.lo[k]); id[i] = P[i * 4 + 3]; } nor.set(N); col.set(C); mt.set(M); ij.set(J); pj.set(W);
  const copie = (d, i, dedans, no, c) => { for (let k = 0; k < 3; k++) { pos[d * 3 + k] = pos[i * 3 + k] - (dedans ? N[i * 4 + k] / 127 * .0022 : 0); nor[d * 4 + k] = no ? no[k] * 127 : -N[i * 4 + k]; col[d * 4 + k] = D[k] * c * 65535; } col[d * 4 + 3] = 48000; mt[d * 4] = 205; for (let k = 0; k < 4; k++) { ij[d * 4 + k] = J[i * 4 + k]; pj[d * 4 + k] = W[i * 4 + k]; } id[d] = id[i]; };
  for (let i = 0; i < n; i++) copie(n + i, i, true, null, 1); ix.set(I); let q = e.t; for (let i = 0; i < e.t; i += 3) { ix[q++] = I[i] + n; ix[q++] = I[i + 2] + n; ix[q++] = I[i + 1] + n; }
  let d = n * 2; const u = V(), w = V(); for (const [a, c] of bords.values()) { u.fromArray(pos, c * 3).sub(w.fromArray(pos, a * 3)); w.set(N[a * 4], N[a * 4 + 1], N[a * 4 + 2]); u.cross(w).normalize(); const no = [u.x, u.y, u.z]; copie(d, a, false, no, 1.5); copie(d + 1, c, false, no, 1.5); copie(d + 2, c, true, no, 1.5); copie(d + 3, a, true, no, 1.5); for (const k of [0, 3, 2, 0, 2, 1]) ix[q++] = d + k; d += 4; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true)); g.setAttribute('color', new THREE.BufferAttribute(col, 4, true)); g.setAttribute('mt', new THREE.BufferAttribute(mt, 4, true)); g.setAttribute('ij', new THREE.BufferAttribute(ij, 4)); g.setAttribute('pj', new THREE.BufferAttribute(pj, 4, true)); g.setAttribute('id', new THREE.BufferAttribute(id, 1)); g.setIndex(new THREE.BufferAttribute(ix, 1));
  // une forme par coque, pour viser et saisir
  const f = COQUES.map(() => []); for (let i = 0; i < e.t; i += 3) f[id[I[i]]].push(I[i], I[i + 1], I[i + 2]); const formes = f.map(L => { const m = new Map(), v = [], t = []; for (const i of L) { let j = m.get(i); if (j === undefined) { j = m.size; m.set(i, j); v.push(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]); } t.push(j); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(t); return g; });
  return { nom, g, formes, dehors: e.t, tout: ix.length, nez: e.nez, bouche: e.bouche };
}
function matiereLook() { // une seule matiere pour les trois looks : brillance et lumiere viennent des sommets, le visage de Nova est dessine sur son ecran
  const u = { os: { value: OS.map(() => M4()) }, pm: { value: COQUES.map(() => M4()) }, li: { value: new Float32Array(16) }, cx: { value: 9 }, hv: { value: -1 }, sl: { value: -1 }, lum: { value: new THREE.Color() }, ecr: { value: new THREE.Color() }, duv: { value: 1 }, reg: { value: new THREE.Vector4() }, vis: { value: 0 }, oe: { value: new THREE.Vector4() } };
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0 }); m.u = u; m.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 os[20],pm[16];uniform float li[16];attribute vec4 ij,pj,mt;attribute float id;varying float vI,vX;varying vec2 vM;varying vec3 vR;').replace('#include <beginnormal_vertex>', 'mat4 sk=os[int(ij.x)]*pj.x+os[int(ij.y)]*pj.y+os[int(ij.z)]*pj.z+os[int(ij.w)]*pj.w;int ip=int(id+.5);mat4 pq=pm[ip];vec3 objectNormal=mat3(pq)*(mat3(sk)*normal);vI=id;vM=mt.xy;vR=position;').replace('#include <begin_vertex>', 'vec4 pk=sk*vec4(position,1.);vX=li[ip]>.5?-9.:pk.x;vec3 transformed=(pq*pk).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform float hv,sl,cx,duv,vis;uniform vec3 lum,ecr;uniform vec4 reg,oe;varying float vI,vX;varying vec2 vM;varying vec3 vR;
      // yeux dessines sur la peau : grand ovale brillant. reg : regard x, y, clignement, joie
      float ovale(vec2 q,vec2 r){float k=length(q/r);return (k-1.)*k/max(length(q/(r*r)),1e-4);}
      float arc(vec2 q,float r,float e,float sens){q.y=q.y*sens+r*.45;return max(abs(length(q)-r)-e,-q.y+r*.12);} // ^ quand il est content
      vec3 oeil(vec2 p,float s){ // x : encre, y : reflets, z : lueur du bas
        vec2 q=p-vec2(s*oe.x,oe.y)-vec2(reg.x,-reg.y)*.0042;vec2 r=oe.zw;float f=reg.z,w=max(fwidth(vR.x),fwidth(vR.y))+1e-5;float o=ovale(q+vec2(0.,f*r.y*.25),vec2(r.x*(1.+.12*f),max(r.y*(1.-f),.0013)));float h=arc(q,r.x*1.02,.0017,1.);float j=smoothstep(.35,.55,reg.w);float d=mix(o,h,j);float a=smoothstep(w*.7,-w*.7,d);
        float ouv=(1.-j)*smoothstep(.45,.1,f);vec2 g=q+vec2(reg.x,-reg.y)*.0014;float r1=length(g-r*vec2(-.27,.40))-r.x*.35,r2=length(g-r*vec2(.33,-.30))-r.x*.15;float rf=max(smoothstep(w,-w,r1),.8*smoothstep(w,-w,r2))*ouv;float bas=smoothstep(.15,-.95,q.y/r.y)*smoothstep(1.,.72,length(q/r))*ouv;return vec3(a,rf*a,bas*a);}`)
      .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif(vX>cx)discard;').replace('#include <color_fragment>', `#include <color_fragment>
        vec3 oi=vec3(0.);float ecranN=0.;if(vis>.5&&vR.z>.085){vec2 p=vR.xy;oi=oeil(p,p.x<0.?-1.:1.);
          if(vis>1.5)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.012,.009,.012)+ecr*oi.z*.34,oi.x);else{float v=pow(pow(abs(p.x)/.063,3.2)+pow(abs(p.y-.2885)/.034,3.2),1./3.2);ecranN=1.-smoothstep(.92,.99,v);}}`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(vM.x,.09,vis>1.5?oi.x:0.);')
      .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance+=lum*vM.y*1.6;
        if(vis>1.5)totalEmissiveRadiance+=vec3(1.,.99,.97)*oi.y*.85;else if(ecranN>0.){float sou=arc((vR.xy-vec2(0.,.2765))*vec2(1.,-1.),.0062,.0010,1.),w=fwidth(vR.x)+1e-5;float allume=max(oi.x*(1.-.92*oi.y),smoothstep(w,-w,sou)*.8);float ha=min(ovale(vec2(abs(vR.x)-oe.x,vR.y-oe.y),oe.zw),abs(sou)+.004);totalEmissiveRadiance+=ecr*(allume*1.35+.13*exp(-max(ha,0.)*210.))*ecranN;}`)
      .replace('#include <aomap_fragment>', `
      { float ao=vColor.a;reflectedLight.indirectDiffuse*=ao*mix(vec3(1.),vec3(1.10,.98,.92),1.-ao);reflectedLight.indirectSpecular*=ao*ao;reflectedLight.directDiffuse*=mix(.45,1.,ao);reflectedLight.directSpecular*=ao; }`).replace('#include <opaque_fragment>', `
      { float nv=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.);outgoingLight+=duv*(diffuseColor.rgb*.6+.03)*pow(nv,3.2)*(reflectedLight.indirectDiffuse+reflectedLight.directDiffuse)*3.*vColor.a;
        if(abs(vI-hv)<.5)outgoingLight+=vec3(.012,.10,.17);else if(abs(vI-sl)<.5)outgoingLight+=vec3(.005,.045,.08); }
      #include <opaque_fragment>`); }; m.customProgramCacheKey = () => 'look'; return m;
}
function oeilNeuf() { // oeil du squelette : grosse bille sombre et brillante, deux reflets
  const u = { b: { value: new THREE.Color() } }, m = new THREE.MeshStandardMaterial({ roughness: .1, metalness: 0 }); m.u = u; m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=normalize(position);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;uniform vec3 b;').replace('#include <color_fragment>', `
      vec3 o=normalize(vO);float r=o.z>0.?length(o.xy):2.,w=fwidth(r)+.01;float av=smoothstep(.93+w,.93-w,r);float h1=length(o.xy-vec2(-.25,.34)),h2=length(o.xy-vec2(.28,-.27));float rf=(smoothstep(.27,.25,h1)+.7*smoothstep(.12,.10,h2))*step(0.,o.z);float bas=smoothstep(.1,-.8,o.y)*smoothstep(.9,.6,r);diffuseColor.rgb=mix(vec3(.86,.87,.88),vec3(.012,.010,.013)+b*bas*.35,av);`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=vec3(1.,.99,.97)*rf*.85;'); }; m.customProgramCacheKey = () => 'oeil2'; return m;
}
export class Zeus extends Assemblage {
  places = { 'Tête': [0, .27, .02], 'Cou': [0, .15, .02], 'Corps': [0, 0, 0], 'Patte avant droite': [-.17, -.005, .10], 'Patte avant gauche': [.17, -.005, .10], 'Patte arrière droite': [-.25, -.005, -.06], 'Patte arrière gauche': [.25, -.005, -.06], 'Queue': [.30, .16, -.08], 'Dock d’épaule': [.22, 0, .06] };
  partieDe(p) { const m = /(avant|arriere)_(droite|gauche)$/.exec(p.n); if (m) return `Patte ${m[1] === 'avant' ? 'avant' : 'arrière'} ${m[2]}`; if (/queue/.test(p.n)) return 'Queue'; if (p.n === 'dock_epaule') return 'Dock d’épaule'; if (p.joint === 'pan' || /^(servo_cou_rotation|roulement|collerette)$/.test(p.n)) return 'Cou'; if (/^(tilt|oeil|paupiere|oreille)/.test(p.joint)) return 'Tête'; return 'Corps'; }
  static async creer() {
    const nom = LOOKS[etat.look] ? etat.look : 'mochi', [g, d, l] = await Promise.all([chargeur.loadAsync(`modeles/zeus${Q.lod}.glb`), fetch('modeles/zeus.json').then(r => r.json()), chargerLook(nom)]); const z = new Zeus('Zeus'); z.titre = 'Zeus, prototype à quatre pattes'; z.pv = Object.fromEntries(Object.entries(d.pivots).map(([k, v]) => [k, V(...v)])); g.scene.updateMatrixWorld(true);
    const L = []; g.scene.traverse(o => o.isMesh && L.push(o)); const oe = z.matOeil = oeilNeuf(), globe = new THREE.SphereGeometry(.0181, 40, 28);
    for (const o of L) { let n = o.name; let q = o; while (q && !d.pieces[n]) { q = q.parent; n = q?.name; } const meta = d.pieces[n]; if (!meta) { console.warn('piece inconnue', o.name); continue; } if (COQUES.includes(n)) continue; if (/^oeil_/.test(n)) meta.joint = n; if (n === 'dock_epaule') meta.joint = 'sol'; const geo = flottants(o.geometry).applyMatrix4(o.matrixWorld), m = o.material; if (geo.attributes.color) { geo.deleteAttribute('color'); m.vertexColors = false; }
      const p = z.ajouter(n, geo, m, meta); p.cache = !VUS.test(n); if (n === 'anneau_led') z.led = p; if (/^oeil_/.test(n)) { p.mesh.layers.set(CACHE); p.fixe = true; p.globe = new THREE.Mesh(globe, oe); p.globe.position.copy(z.pv[n]); p.globe.raycast = () => {}; p.g.add(p.globe); } if (/^paupieres/.test(n)) { p.m.map = null; (z.paup ??= []).push(p); } }
    const vide = new THREE.MeshBasicMaterial(); z.coques = COQUES.map((n, i) => { const p = z.ajouter(n, l.formes[i], vide, d.pieces[n]); p.coque = i; p.mesh.layers.set(CACHE); return p; });
    z.lisse = new THREE.Mesh(l.g, matiereLook()); z.lisse.raycast = () => {}; z.lisse.frustumCulled = false; z.u = z.lisse.material.u; z.nez = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ roughness: .3 })); z.nez.raycast = () => {}; z.nez.matrixAutoUpdate = false; z.add(z.lisse, z.nez);
    for (const k of CLES) { const av = k.startsWith('avant'), h = z.pv['hanche_' + k], n = z.pv['genou_' + k], f = V(n.x, .026, av ? .039 : -.083); z.pv['pied_' + k] = f; z.pat ??= {}; const a = [n.y - h.y, n.z - h.z], b = [f.y - n.y, f.z - n.z]; z.pat[k] = { h, n, f, la: Math.hypot(...a), lb: Math.hypot(...b), fa: Math.atan2(a[1], a[0]), fb: Math.atan2(b[1], b[0]), s: av ? 1 : -1, incl: 0 }; }
    z.pv.queue2 = V(0, .186, -.176); z.pv.queue3 = V(0, .233, -.195); z.reel = 1; z.boite = new THREE.Box3(V(-.13, 0, -.24), V(.13, .46, .15)); z.e = { pan: 0, tilt: 0, ex: 0, ey: 0, pau: 0, or: 0, orv: 0, qu: 0, clin: 2, sac: 1, sx: 0, sy: 0, pas: 0, marche: 0, joie: 0, cri: 6, pu: .5 }; z.pose = POSES[etat.pose] ? etat.pose : 'jeu'; z.c = structuredClone({ ...POSES[z.pose], nom: 0 }); z.habit(l); return z.finir();
  }
  habit(l) { // met un look : peau, yeux, paupieres, truffe et bouche
    const D = LOOKS[l.nom], u = this.u; this.look = l.nom; this.l = l; if (this.lisse.geometry !== l.g) { this.lisse.geometry.dispose(); this.lisse.geometry = l.g; for (const p of this.coques) { p.mesh.geometry.disposeBoundsTree?.(); p.mesh.geometry.dispose(); const g = l.formes[p.coque]; g.computeBoundingBox(); g.computeBoundsTree(); p.mesh.geometry = g; g.boundingBox.getCenter(p.c); } }
    u.lum.value.set(D.lum); u.ecr.value.set(D.fond); u.vis.value = D.visage; u.oe.value.set(...D.oeil); u.duv.value = D.duvet; this.matOeil.u.b.value.set(D.fond); for (const p of this.paup) { p.m.color.set('#3a4350'); p.em.set(0); } this.nez.geometry.dispose();
    const N = []; if (D.truffe) N.push(new THREE.SphereGeometry(D.truffe[1], 28, 18).scale(1.2, .8, .7).translate(...l.nez)); if (D.bouche) N.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(l.bouche.map(p => V(...p))), 32, .00105, 8)); this.nez.geometry = N.length ? mergeGeometries(N) : new THREE.BufferGeometry(); this.nez.material.color.set(D.bouche || '#000'); this.plein = null; this.habiller();
  }
  async setLook(n) { if (!LOOKS[n] || n === this.look || this.vient) return; this.vient = n; try { const l = await chargerLook(n); etat.look = n; this.habit(l); this.grouper2?.(); } finally { this.vient = null; } }
  get ferme() { return this.peau === 0 && this.eclate < .002 && this.parts < .002 && !(this.coupe > 0) && !this.pieces.some(p => p.libre || p.retour); }
  setPeau(k) { super.setPeau(k); const m = this.lisse.material; m.transparent = k === 1; m.opacity = k === 1 ? .2 : 1; m.depthWrite = k !== 1; m.needsUpdate = true; this.lisse.renderOrder = k === 1 ? 8 : 0; this.plein = null; }
  habiller() { // l'exterieur est toujours le meme maillage : rien n'apparait ni ne disparait quand on touche Zeus
    const f = this.ferme, k = this.peau, etatp = f + '/' + k; if (etatp === this.plein) return; this.plein = etatp; this.lisse.visible = k < 2; this.nez.visible = k < 2 && !!this.nez.geometry.attributes.position; this.l.g.setDrawRange(0, f || k === 1 ? this.l.dehors : this.l.tout); for (const p of this.pieces) if (p.cache) { if (!p.fixe) p.mesh.layers.set(f ? CACHE : 0); if (p.globe) p.globe.visible = !f; } }
  survoler(p) { super.survoler(p); this.u.hv.value = p?.coque ?? -1; }
  choisir(p) { super.choisir(p); this.u.sl.value = p?.coque ?? -1; }
  setPose(n) { if (!POSES[n]) return; this.pose = n; etat.pose = n; this.marcher = false; }
  patte(k, Ci, avance, leve) { // cheville posee a sa hauteur : renvoie les angles de hanche et de genou. Le pied, en mousse souple, reste a plat
    const q = this.pat[k], t = V(q.f.x, q.f.y + leve, q.f.z + avance).applyMatrix4(Ci); let dy = t.y - q.h.y, dz = t.z - q.h.z, d = Math.hypot(dy, dz); const m = q.la + q.lb - .0006; if (d > m) { dy *= m / d; dz *= m / d; d = m; } d = Math.max(d, .034);
    const y = Math.acos(Math.min(1, Math.max(-1, (q.la ** 2 + d * d - q.lb ** 2) / (2 * q.la * d)))), A = Math.atan2(dz, dy) + q.s * y, B = Math.atan2(dz - q.la * Math.sin(A), dy - q.la * Math.cos(A)), n = x => Math.atan2(Math.sin(x), Math.cos(x)), h = n(A - q.fa); return [h, n(B - q.fb - h)]; }
  animer(dt, t, tete, mains) {
    const e = this.e, k = (1 - lisse(0, .15, this.eclate)) * (1 - lisse(0, .3, this.parts)), viv = etat.vivant ? k : 0, J = this.J, pv = this.pv; const inv = M4().copy(this.matrixWorld).invert(); let ty = 0, tx = 0;
    if (tete) { const p = tete.clone().applyMatrix4(inv).sub(pv.tilt); ty = Math.atan2(p.x, p.z); tx = -Math.atan2(p.y - .07, Math.hypot(p.x, p.z)); if (Math.abs(ty) > 1.7) { ty = .35 * Math.sin(t * .31); tx = 0; } }
    let car = 0; if (mains.length) { const crane = V(0, .1, 0).add(pv.tilt).applyMatrix4(J.tilt || M4()); for (const m of mains) { const d = m.clone().applyMatrix4(inv).distanceTo(crane); car = Math.max(car, 1 - lisse(.10, .17, d)); } } e.joie = amorti(e.joie, car * viv, 3, dt); ronron(e.joie > .25 ? e.joie : 0);
    e.cri -= dt; if (e.cri < 0) { e.cri = 14 + Math.random() * 26; if (viv > .9 && Math.abs(ty) < 1.2 && etat.vivant) fx.cri(); }
    e.sac -= dt; if (e.sac < 0) { e.sac = .5 + Math.random() * 2.4; e.sx = (Math.random() - .5) * .16; e.sy = (Math.random() - .5) * .10; }
    // pose : on glisse doucement de l'une a l'autre ; robot ouvert ou en marche, il se tient droit
    e.marche = amorti(e.marche, (this.marcher ? 1 : 0) * viv, 3, dt); e.pas += dt * 6.2; const w = e.marche, A = POSES[this.marcher ? 'debout' : this.pose], D = POSES.debout, c = this.c; for (const n of NUM) c[n] = amorti(c[n], D[n] + (A[n] - D[n]) * k, 5, dt); for (let i = 0; i < 4; i++) c.f[i] = amorti(c.f[i], A.f[i] * k, 5, dt);
    const vie = (1 - w) * viv, jeu = this.pose === 'jeu' ? 1 : .35, tilt0 = c.p + (.012 * Math.sin(t * 1.9) + .010 * Math.sin(t * .83)) * vie * (1 - .6 * c.b);
    const P = Math.max(-1.1, Math.min(1.1, ty)), Tt = Math.max(-.5, Math.min(.42, tx)); e.pan = amorti(e.pan, P * .82 * viv, 3.4, dt); e.tilt = amorti(e.tilt, Math.max(-.85, Math.min(1.05, (Tt * .75 + .14 * e.joie) * viv + c.t - c.p)), 4, dt); // les yeux d'abord, la tete ensuite
    e.ex = amorti(e.ex, Math.max(-.5, Math.min(.5, (P - e.pan) + e.sx)) * viv, 22, dt); e.ey = amorti(e.ey, Math.max(-.32, Math.min(.32, (Tt - e.tilt - c.p) + e.sy)) * viv, 22, dt);
    e.clin -= dt; if (e.clin < -.22) e.clin = 3 + Math.random() * 5; const cl = e.clin < 0 ? Math.sin(Math.min(1, -e.clin / .22) * Math.PI) : 0; const f = Math.max(cl, e.joie * .92) * viv; e.pau = f;
    if (Math.random() < dt * .6) e.orv = Math.random() < .5 ? 0 : (Math.random() - .5) * .5; e.or = amorti(e.or, e.orv * viv, 9, dt);
    const rot = (n, piv, rx = 0, ry = 0, rz = 0, par) => { const R = M4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')); const m = M4().makeTranslation(piv).multiply(R).multiply(M4().makeTranslation(-piv.x, -piv.y, -piv.z)); J[n] = par ? M4().multiplyMatrices(par, m) : m; };
    rot('', V(0, .152, -.028), tilt0 + .018 * Math.sin(e.pas * 2) * w, (.03 * Math.sin(e.pas) * w) + .030 * jeu * Math.sin(t * 5.2) * Math.max(0, Math.sin(t * .47)) * vie, c.r + .035 * Math.sin(e.pas) * w + .012 * Math.sin(t * .61) * vie); J.sol = SOL; const C = J['']; C.elements[13] += c.y + (.0018 * Math.sin(t * 1.9)) * vie + .003 * Math.abs(Math.sin(e.pas)) * w; C.elements[14] += c.z; const Ci = M4().copy(C).invert();
    rot('pan', pv.pan, 0, e.pan, 0, C); rot('tilt', pv.tilt, e.tilt, 0, .10 * e.joie * Math.sin(t * .9) + (.03 * Math.sin(t * .7) + .05 * Math.sin(t * .23)) * viv, J.pan); for (const o of ['oeil_droit', 'oeil_gauche']) rot(o, pv[o], e.ey, e.ex, 0, J.tilt);
    rot('paupiere_h', pv.paupiere, -.28 + 1.36 * f * viv, 0, 0, J.tilt); rot('paupiere_b', pv.paupiere, -.62 * f, 0, 0, J.tilt); rot('oreille_droite', pv.oreille_droite, -.55 * e.joie + e.or + c.o, .25 * e.or, .45 * e.joie + .04 * Math.sin(t * 1.3) * viv, J.tilt); rot('oreille_gauche', pv.oreille_gauche, -.55 * e.joie - e.or * .6 + c.o, 0, -.45 * e.joie - .04 * Math.sin(t * 1.1) * viv, J.tilt);
    const vq = 2 + 9 * Math.min(1, e.joie + w * .3 + (this.pose === 'jeu' ? .45 * vie : 0)), aq = (.16 + .3 * e.joie + .12 * w) * viv; e.fq = (e.fq || 0) + dt * vq; rot('queue', pv.queue, c.q, Math.sin(e.fq) * aq, 0, C); rot('queue2', pv.queue2, -.35 * c.q, Math.sin(e.fq - .7) * aq * .9, 0, J.queue); rot('queue3', pv.queue3, -.2 * c.q, Math.sin(e.fq - 1.4) * aq * .8, 0, J.queue2);
    CLES.forEach((n, i) => { const ph = [0, Math.PI, Math.PI + .25, .25][i], a = e.pas + ph; let [h, g] = this.patte(n, Ci, c.f[i] - .030 * Math.sin(a) * w, .020 * Math.max(0, Math.cos(a)) * w); if (i < 2 && c.b > .001) { const bat = .10 * Math.sin(t * 2.3 + i * 1.7) * vie; h += (c.bh + bat - h) * c.b; g += (c.bg + bat - g) * c.b; } rot('hanche_' + n, pv['hanche_' + n], h, 0, 0, C); rot('genou_' + n, pv['genou_' + n], g, 0, 0, J['hanche_' + n]); rot('pied_' + n, pv['pied_' + n], i < 2 ? -(tilt0 + h + g) * (1 - c.b) + .35 * c.b : -(tilt0 + h + g), 0, 0, J['genou_' + n]); });
    if (this.led?.m.emissive && this.led !== this.sur && this.led !== this.sel) { this.led.m.emissive.set(e.joie > .3 ? '#ff9a4a' : '#27e6ff'); this.led.m.emissiveIntensity = (.10 + .10 * Math.sin(t * 1.9)) * viv; }
    this.u.reg.value.set(e.ex * 1.3, e.ey * 1.3, cl * viv, e.joie * viv);
  }
  maj(dt, t, tete, mains) { super.maj(dt, t, tete, mains); this.habiller(); if (!this.lisse.visible) return; const J = this.J, u = this.u; OS.forEach((n, i) => u.os.value[i].copy(J[n])); u.cx.value = this.coupe > 0 ? this.xCoupe : 9;
    for (const p of this.coques) { u.pm.value[p.coque].copy(mB.copy(J[p.joint] || J['']).invert().premultiply(p.g.matrix)); u.li.value[p.coque] = p.libre || p.retour ? 1 : 0; } this.nez.matrix.copy(this.coques[2].g.matrix); this.nez.matrixWorldNeedsUpdate = true; }
}
const SOL = new THREE.Matrix4();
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
