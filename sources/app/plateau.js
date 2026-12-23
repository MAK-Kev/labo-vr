import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { fx } from './son.js';
import { tex } from './base.js';
// Plateau tournant sous le modele : on le fait tourner a la main, a la manette ou a la souris, et il garde son elan
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), col = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3), k = new THREE.Color(c); for (let i = 0; i < n; i++) k.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); const p = g.attributes.position, u = new Float32Array(n * 2); for (let i = 0; i < n; i++) { u[i * 2] = p.getX(i) * 1.9 + p.getY(i) * 3; u[i * 2 + 1] = p.getZ(i) * 1.9; } g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); return g.index ? g.toNonIndexed() : g; };
const tour = (P, n = 96) => new THREE.LatheGeometry(P.map(p => new THREE.Vector2(...p)).reverse(), n), poser = (g, r, a, y) => g.rotateY(-a).translate(Math.cos(a) * r, y, Math.sin(a) * r);
const STYLES = { // haut : epaisseur ajoutee sous le modele
  atelier: { haut: .0022, rayon: .345, y: .036, metal: .35, rug: .58, corps: '#1b1e24', creux: '#0d0f13', lum: '#27e6ff', force: 1.5 },
  chalet: { haut: .014, rayon: .30, y: .036, metal: 0, rug: .7, bois: true, corps: '#b98a63', creux: '#3a2413', lum: '#ffcf94', force: .35 },
  reel: { haut: .014, rayon: .30, y: .036, metal: .2, rug: .3, corps: '#2a2f38', creux: '#12151a', lum: '#7fe9ff', force: 1.1 },
};
export class Plateau extends THREE.Group {
  constructor() { super(); this.a = 0; this.v = 0; this.seul = false; this.tenu = null; this.tourne = new THREE.Group(); this.add(this.tourne); this.quand = null; this.cran = 0; this.sur = 0;
    this.mc = new THREE.MeshStandardMaterial({ vertexColors: true }); this.ml = new THREE.MeshBasicMaterial({ toneMapped: false }); this.corps = new THREE.Mesh(new THREE.BufferGeometry(), this.mc); this.traits = new THREE.Mesh(new THREE.BufferGeometry(), this.ml); this.corps.raycast = this.traits.raycast = () => {}; this.tourne.add(this.corps, this.traits);
    this.cible = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 48), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); this.cible.userData.plateau = this; this.cible.renderOrder = -1; this.cible.layers.set(5); this.add(this.cible); }
  style(n) { const s = this.s = STYLES[n] || STYLES.reel, C = [], T = [], y = s.haut, R = s.rayon; this.haut = s.haut; this.R = R;
    if (n === 'atelier') { C.push(col(tour([[0, 0], [.226, 0], [.232, -.0025], [.232, -.006]]), s.creux)); C.push(col(tour([[.297, -.008], [.299, .0015], [.303, .004], [.338, .004], [.344, -.001], [.344, -.026]]), s.corps)); for (let i = 0; i < 72; i++) { const a = i * Math.PI / 36; C.push(col(poser(new THREE.BoxGeometry(.004, .024, .0042), .3445, a, -.0145), s.creux)); } for (let i = 0; i < 60; i++) { const a = i * Math.PI / 30, g = i % 15 === 0, m = i % 5 === 0; T.push(poser(new THREE.BoxGeometry(g ? .026 : m ? .017 : .009, .0008, g ? .0034 : .0015), g ? .3185 : m ? .323 : .327, a, .0043)); } for (let i = 0; i < 4; i++) T.push(poser(new THREE.BoxGeometry(.03, .0006, .0018), .205, i * Math.PI / 2, .0004)); }
    else { C.push(col(tour([[0, 0], [R - .046, 0], [R - .044, -.0022], [R - .040, -.0022], [R - .038, 0], [R - .006, 0], [R - .001, -.004], [R, -.009], [R - .004, -.0135], [0, -.0135]]), s.corps)); for (let i = 0; i < 64; i++) C.push(col(poser(new THREE.BoxGeometry(.003, .007, .004), R - .0002, i * Math.PI / 32, -.0078), s.creux)); for (let i = 0; i < 48; i++) { const g = i % 12 === 0, m = i % 4 === 0; T.push(poser(new THREE.BoxGeometry(g ? .024 : m ? .015 : .008, .0007, g ? .0032 : .0014), g ? R - .021 : R - .017, i * Math.PI / 24, .0004)); } }
    this.corps.geometry.dispose(); this.traits.geometry.dispose(); this.corps.geometry = mergeGeometries(C); for (const g of T) g.deleteAttribute('uv'); this.traits.geometry = mergeGeometries(T); this.mc.map = null; if (s.bois) tex('tex/bois_c.webp', { srgb: true }).then(t => { if (this.s === s) { this.mc.map = t; this.mc.needsUpdate = true; } }).catch(() => {}); this.mc.needsUpdate = true; this.mc.metalness = s.metal; this.mc.roughness = s.rug; this.ml.color.set(s.lum).multiplyScalar(s.force); this.lum0 = this.ml.color.clone(); this.cible.scale.set(R + .004, .034, R + .004); this.cible.position.y = -.013; }
  placer(socle) { this.position.set(socle.x, socle.y + this.s.y + this.haut, socle.z); }
  local(p) { return this.worldToLocal(p.clone()); }
  pres(p, marge = .03) { const l = this.local(p), r = Math.hypot(l.x, l.z); return this.visible && r > this.R * .62 && r < this.R + marge && l.y > -.045 && l.y < marge; } // pres du bord
  touche(p) { const l = this.local(p), r = Math.hypot(l.x, l.z); return this.visible && r > this.R * .72 && r < this.R + .012 && l.y > -.03 && l.y < .008; }
  angle(p) { const l = this.local(p); return Math.atan2(-l.z, l.x); }
  angleRayon(o, d) { const y = this.position.y, k = Math.abs(d.y) < .02 ? -1 : (y - o.y) / d.y; if (k < 0 || k > 8) return null; const p = o.clone().addScaledVector(d, k), l = this.local(p); return Math.hypot(l.x, l.z) < .03 ? null : Math.atan2(-l.z, l.x); }
  prendre(q, a) { this.tenu = q; this.a0 = a; this.v = 0; fx.prise(); }
  suivre(q, a, dt) { if (this.tenu !== q || a === null) return; let d = a - (this.a0 ?? a); d = Math.atan2(Math.sin(d), Math.cos(d)); this.a0 = a; d = Math.max(-.5, Math.min(.5, d)); this.bouger(d); this.v += (d / Math.max(dt, .004) - this.v) * Math.min(1, dt * 14); }
  lacher(q) { if (this.tenu !== q) return; this.tenu = null; if (Math.abs(this.v) < .15) this.v = 0; this.v = Math.max(-9, Math.min(9, this.v)); }
  bouger(d) { if (!d) return; this.a += d; this.quand?.(d); const c = Math.round(this.a / (Math.PI / 30)); if (c !== this.cran) { this.cran = c; this.clic?.(); } }
  maj(dt) { if (!this.tenu) { if (this.seul && Math.abs(this.v) < .35) this.v += (.35 - this.v) * Math.min(1, dt * 1.5); else this.v *= Math.exp(-dt * 1.1); if (Math.abs(this.v) < .01 && !this.seul) this.v = 0; this.bouger(this.v * dt); } this.tourne.rotation.y = this.a; const k = this.tenu ? 1 : this.sur ? .6 : 0; this.lu = (this.lu || 0) + (k - (this.lu || 0)) * Math.min(1, dt * 10); this.ml.color.copy(this.lum0).multiplyScalar(1 + this.lu * 1.1); }
}
