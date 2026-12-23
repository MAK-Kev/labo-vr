import * as THREE from 'three';
import { XRControllerModelFactory } from 'three/addons/webxr/XRControllerModelFactory.js';
import { XRHandMeshModel } from 'three/addons/webxr/XRHandMeshModel.js';
import { fx } from './son.js';
import { emettre } from './base.js';
const V = () => new THREE.Vector3(), M = () => new THREE.Matrix4();
// Pointeurs communs : manettes, mains nues et souris
export class Entrees {
  constructor(renderer, camera, rig, cibles) {
    Object.assign(this, { renderer, camera, rig, cibles }); this.P = []; this.rc = new THREE.Raycaster(); this.rc.firstHitOnly = true; this.rc.layers.enable(5); this.mains = []; this.deux = null; this.geste = null; const f = new XRControllerModelFactory(); f.setPath('profils');
    for (let i = 0; i < 2; i++) {
      const c = renderer.xr.getController(i), g = renderer.xr.getControllerGrip(i), h = renderer.xr.getHand(i); rig.add(c, g, h); const p = { i, c, g, h, src: null, main: false, prise: null, ui: null, doigt: null, pres: false };
      const lg = new THREE.BufferGeometry().setFromPoints([V(), new THREE.Vector3(0, 0, -1)]); lg.setAttribute('color', new THREE.Float32BufferAttribute([1, 1, 1, .1, .1, .1], 3)); p.trait = new THREE.Line(lg, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: .7, blending: THREE.AdditiveBlending, depthWrite: false })); p.trait.renderOrder = 31; c.add(p.trait);
      p.bille = new THREE.Mesh(new THREE.SphereGeometry(.0045, 16, 10), new THREE.MeshBasicMaterial({ color: '#fff', toneMapped: false, depthTest: false, transparent: true })); p.bille.renderOrder = 50; p.bille.visible = false; rig.parent.add(p.bille);
      c.addEventListener('connected', e => { p.src = e.data; p.main = !!e.data.hand; if (p.main && !p.mh) { const mat = new THREE.MeshStandardMaterial({ color: '#cfe3ee', roughness: .55, transparent: true, opacity: .55 }); p.mh = new XRHandMeshModel(h, h, 'profils/generic-hand/', e.data.handedness, null, o => o.traverse(m => { if (m.isMesh) { m.material = mat; m.frustumCulled = false; m.renderOrder = 30; m.raycast = () => {}; } })); } }); c.addEventListener('disconnected', () => { this.fin(p); p.src = null; p.bille.visible = false; });
      c.addEventListener('selectstart', () => this.debut(p, 'gachette')); c.addEventListener('selectend', () => this.fin(p, 'gachette')); c.addEventListener('squeezestart', () => this.debut(p, 'poignee')); c.addEventListener('squeezeend', () => this.fin(p, 'poignee'));
      const mod = f.createControllerModel(g); g.add(mod); this.P.push(p);
    }
    this.souris(renderer.domElement);
  }
  souris(el) { const p = this.S = { souris: true, c: new THREE.Object3D(), prise: null, bille: new THREE.Object3D(), trait: new THREE.Object3D() }; this.rig.parent.add(p.c); const pos = new THREE.Vector2(9, 9); let tourne = null; const cam = this.camera; this.regard = { y: 0, x: -.12 };
    const vise = e => { pos.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); this.rc.setFromCamera(pos, cam); p.c.position.copy(this.rc.ray.origin); p.c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, -1), this.rc.ray.direction); p.c.updateMatrixWorld(); p.actif = true; };
    el.addEventListener('pointerdown', e => { if (this.renderer.xr.isPresenting) return; el.setPointerCapture(e.pointerId); vise(e); this.viser(p); if (p.touche && e.button === 0) this.debut(p, e.shiftKey ? 'poignee' : 'gachette'); else tourne = [e.clientX, e.clientY]; });
    el.addEventListener('pointermove', e => { if (this.renderer.xr.isPresenting) return; vise(e); if (tourne) { this.regard.y += (e.clientX - tourne[0]) * .0035; this.regard.x = Math.max(-1.2, Math.min(1, this.regard.x + (e.clientY - tourne[1]) * .003)); tourne = [e.clientX, e.clientY]; } }); const up = () => { tourne = null; this.fin(p); }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('wheel', e => { if (p.prise) p.prise.off.elements[14] += e.deltaY * .0006; else emettre('molette', e.deltaY); }, { passive: true });
  }
  viser(p) { const o = V().setFromMatrixPosition(p.c.matrixWorld), d = new THREE.Vector3(0, 0, -1).transformDirection(p.c.matrixWorld); this.rc.set(o, d); this.rc.far = 12; let best = null; const L = this.cibles(); for (const m of L) { if (!m.visible) continue; const h = this.rc.intersectObject(m, false)[0]; if (h && (!best || h.distance < best.distance - (m.userData.panneau ? .02 : 0))) best = h; } p.touche = best; return best; }
  pt(p) { const j = p.main && p.h.joints?.['index-finger-tip']; return j ? j.getWorldPosition(V()) : V().setFromMatrixPosition(p.c.matrixWorld); }
  tenterGeste(p) { // pincer des deux mains puis les ecarter : le modele s'ouvre ; les rapprocher : il se referme
    const q = this.P?.find(o => o !== p && o.pince); const m = this.actif?.(); if (p.souris || !q || !m || m.enBloc || q.ui || p.touche?.object.userData.panneau || p.touche?.object.userData.bouton) return false; const d = this.pt(p).distanceTo(this.pt(q)); if (!(d < .34 || (m.cible > .25 && performance.now() - q.pince < 900))) return false;
    if (q.prise) { const { piece, avant } = q.prise; if (piece) { piece.libre = avant; if (this.selAvant !== undefined) m.choisir(this.selAvant); } q.prise = null; this.deux = null; } this.geste = { a: p, b: q, d, e: m.cible, m, max: 0 }; if (m.cParts) { m.cParts = 0; } fx.prise(); this.vibre(p, .6, 30); this.vibre(q, .6, 30); return true; }
  debut(p, b) {
    if (this.poseur?.(p, b)) return;
    if (b === 'gachette' && !p.souris) { p.pince = performance.now(); if (!p.prise) this.viser(p); if (this.tenterGeste(p)) return; }
    if (p.prise || this.geste) return; const h = p.touche || this.viser(p); if (!h) { if (b === 'poignee') { const a = this.actif?.(); if (a) this.saisir(p, a, b); } return; } const u = h.object.userData;
    if (u.bouton) { u.bouton(); this.vibre(p, .4, 20); return; }
    if (u.panneau) { const r = u.panneau.presser(h.uv); if (r === 'poignee') { this.saisir(p, u.panneau, b); } else if (r) { p.ui = u.panneau; if (r === 'clic') fx.clic(); this.vibre(p, .3, 15); } return; }
    if (u.piece) { const a = u.asm; if (b === 'poignee' || a.enBloc) this.saisir(p, a, b); else { this.selAvant = a.sel; a.choisir(u.piece); this.saisir(p, a, b, u.piece); } return; }
    if (u.saisissable) this.saisir(p, u.saisissable, b);
  }
  saisir(p, obj, b, piece) { obj.updateMatrixWorld(true); p.c.updateMatrixWorld(true); const src = piece ? piece.g : obj; if (piece) piece.retour = null; p.prise = { obj, piece, b, avant: piece?.libre?.clone() || null, off: M().copy(p.c.matrixWorld).invert().multiply(src.matrixWorld), dep: src.matrixWorld.clone() }; fx.prise(); this.vibre(p, .5, 25); const q = this.P.find(o => o !== p && o.prise && o.prise.obj === obj && !o.prise.piece); if (!piece && q) this.deux = { a: p, b: q, obj, d: this.dist(p, q), m0: this.repere(p, q).invert().multiply(obj.matrixWorld) }; }
  dist(a, b) { return Math.max(.03, V().setFromMatrixPosition(a.c.matrixWorld).distanceTo(V().setFromMatrixPosition(b.c.matrixWorld))); }
  repere(a, b) { const p = V().setFromMatrixPosition(a.c.matrixWorld), q = V().setFromMatrixPosition(b.c.matrixWorld), d = q.clone().sub(p); return M().compose(p.clone().add(q).multiplyScalar(.5), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan2(d.x, d.z)), new THREE.Vector3(1, 1, 1).multiplyScalar(d.length())); }
  fin(p, b) { if (b !== 'poignee') p.pince = 0; if (this.geste && b !== 'poignee' && (this.geste.a === p || this.geste.b === p)) { const { m } = this.geste; this.geste = null; if (m.cible < .08) m.rassembler(); else fx.pose(); emettre('geste'); return; } if (p.ui) { p.ui.lacher(); p.ui = null; } if (!p.prise || (b && p.prise.b !== b)) return; const { obj, piece } = p.prise; p.prise = null; if (this.deux && (this.deux.a === p || this.deux.b === p)) { const r = this.deux.a === p ? this.deux.b : this.deux.a; this.deux = null; if (r.prise) { r.prise.off = M().copy(r.c.matrixWorld).invert().multiply(obj.matrixWorld); } }
    if (piece) { const a = piece.libre && V().setFromMatrixPosition(piece.libre), M0 = M().copy(obj.J[piece.joint] || obj.J['']), e = obj.avancee(piece), b0 = V().setFromMatrixPosition(M0).add(piece.ec.clone().multiplyScalar(e)); if (a && a.distanceTo(b0) < .022) { piece.retour = { de: piece.libre.clone(), t: 0 }; piece.libre = null; fx.clac(); this.vibre(p, .8, 40); } else fx.pose(); } else { fx.pose(); obj.userData.pose?.(); } }
  vibre(p, f, ms) { const g = p.src?.gamepad; g?.hapticActuators?.[0]?.pulse?.(f, ms); }
  maj(dt) {
    const xr = this.renderer.xr.isPresenting; this.mains.length = 0; const vus = new Set(); if (this.geste) { const { a, b, d, e, m } = this.geste, k = this.pt(a).distanceTo(this.pt(b)) - d; m.cible = Math.min(1, Math.max(0, e + Math.sign(k) * Math.max(0, Math.abs(k) - .025) / .42)); }
    for (const p of xr ? this.P : [this.S]) {
      if (xr && !p.src) { p.trait.visible = false; continue; } if (!xr && !p.actif) continue; p.c.updateMatrixWorld(true); if (xr) { const j = p.main ? p.h.joints?.['index-finger-tip'] : null; this.mains.push(j ? j.getWorldPosition(V()) : p.g.getWorldPosition(V())); this.poke(p, j); }
      if (this.geste && (this.geste.a === p || this.geste.b === p)) { p.trait.visible = p.bille.visible = false; p.pp = null; continue; }
      if (p.prise) { const { obj, piece, off } = p.prise, m = M().copy(p.c.matrixWorld).multiply(off); if (piece) { piece.libre = M().copy(obj.matrixWorld).invert().multiply(m); } else if (!this.deux || this.deux.obj !== obj) this.poser(obj, m); p.bille.visible = false; p.trait.visible = false; if (xr && p.src.gamepad && !p.main) { const y = p.src.gamepad.axes[3] || 0; if (Math.abs(y) > .15) off.elements[14] = Math.min(-.02, off.elements[14] + y * dt * 1.2); } continue; }
      if (p.ui) { const h = this.viser(p); if (h?.object.userData.panneau === p.ui) p.ui.glisser(h.uv); continue; }
      const h = this.viser(p), u = h?.object.userData; if (u?.panneau) { vus.add(u.panneau); if (u.panneau.survoler(h.uv)) { fx.survol(); this.vibre(p, .15, 8); } } if (u?.piece) { p.pp = u; } else p.pp = null;
      if (xr) { p.trait.visible = true; p.trait.scale.z = h ? h.distance : .35; p.trait.material.opacity = h ? .75 : .25; p.bille.visible = !!h; if (h) { p.bille.position.copy(h.point); p.bille.scale.setScalar(.6 + h.distance * .7); } } else this.renderer.domElement.style.cursor = h ? 'pointer' : 'grab';
    }
    if (this.deux) { const { a, b, obj, m0 } = this.deux; const m = this.repere(a, b).multiply(m0); this.poser(obj, m, true); }
    const s = (xr ? this.P : [this.S]).map(p => p.pp).find(Boolean); for (const m of this.modeles?.() || []) m.survoler(s?.asm === m ? s.piece : null); for (const o of this.panneaux?.() || []) if (!vus.has(o)) o.survoler(null);
  }
  poser(obj, m, ech) { const par = obj.parent, l = M().copy(par.matrixWorld).invert().multiply(m), s = V(); const s0 = obj.scale.x; l.decompose(obj.position, obj.quaternion, s); if (ech && obj.redimensionnable !== false) { const k = Math.min(obj.echMax || 12, Math.max(.15, s.x)); obj.scale.setScalar(k); } else obj.scale.setScalar(s0); if (obj.droit) { const e = new THREE.Euler().setFromQuaternion(obj.quaternion, 'YXZ'); e.z = 0; if (obj.droit === 2) e.x = 0; obj.quaternion.setFromEuler(e); } }
  poke(p, j) { // appuyer directement avec le doigt
    if (!j) return; const tip = j.getWorldPosition(V()); { const o = this.boule; if (o?.visible) { const d = tip.distanceTo(o.getWorldPosition(V())); if (d < .062 && !p.surB) { p.surB = true; o.userData.bouton(); } else if (d > .10) p.surB = false; } } for (const o of this.panneaux?.() || []) { if (!o.visible) continue; const l = o.worldToLocal(tip.clone()), s = o.getWorldScale(V()).x; if (Math.abs(l.x) > o.w / 2000 || Math.abs(l.y) > o.h / 2000) { if (p.doigt === o) { o.lacher(); p.doigt = null; } continue; } const z = l.z * s, uv = { x: l.x / (o.w / 1000) + .5, y: l.y / (o.h / 1000) + .5 }; if (p.doigt === o) { if (z > .022) { o.lacher(); p.doigt = null; } else o.glisser(uv); return; } if (z < .006 && z > -.05 && (p.zp ?? 1) > .006) { p.doigt = o; const r = o.presser(uv); if (r === 'clic') fx.clic(); p.zp = z; return; } if (z < .12) { p.zp = z; o.survoler(uv); return; } } p.zp = 1; }
}
