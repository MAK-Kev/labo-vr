import * as THREE from 'three';
import { etat } from './base.js';
// Panneaux et fenetres du PC affiches directement par le compositeur du casque :
// l'image n'est echantillonnee qu'une fois, le texte reste net.
// Pour lire, la couche est posee devant la scene : le casque la tient lui-meme immobile, meme si l'atelier perd une image.
// Des qu'une main, un rayon ou un objet passe devant, elle glisse derriere la scene, percee a cet endroit.
const trou = (forme, w, h, r) => new THREE.ShaderMaterial({
  transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
  uniforms: { d: { value: new THREE.Vector3(w, h, r) } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: forme === 'quad' ? 'varying vec2 u;uniform vec3 d;void main(){vec2 q=abs(u-.5)*d.xy-d.xy*.5+d.z;float s=length(max(q,0.))+min(max(q.x,q.y),0.)-d.z;float a=clamp(.5-s/max(fwidth(s),1e-6),0.,1.);if(a<.01)discard;gl_FragColor=vec4(0.,0.,0.,a);}' : 'void main(){gl_FragColor=vec4(0.,0.,0.,1.);}',
});
const m1 = new THREE.Matrix4(), m2 = new THREE.Matrix4(), vP = new THREE.Vector3(), vS = new THREE.Vector3(), vT = new THREE.Vector3(), vO = new THREE.Vector3(), qR = new THREE.Quaternion();
const RIEN = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, transparent: true }), CALME = 700, coin = new THREE.Vector3(), tl = new THREE.Vector3();
const ECART = .15, ATTENTE = 500; // deux panneaux n'echangent leur ordre que s'ils different nettement, et au plus deux fois par seconde
export class Couches {
  constructor(renderer, rig) { this.r = renderer; this.rig = rig; this.L = []; this.s = null; this.file = []; this.base = null; this.refaire = false; this.dernier = 0; this.panne = ''; this.obstacles = null; this.bascules = 0; }
  // e : { objet, mesh, forme:'quad'|'cylindre', dims(), source(), version(), etat(bool), video }
  ajouter(e) { this.L.push(Object.assign(e, { mat: e.mesh.material, trou: null, devant: false, gene: 0, c: null, vu: -1, pret: false, cle: new Float32Array(10) })); }
  oter(objet) { this.L = this.L.filter(e => { if (e.objet !== objet) return true; this.lacher(e); return false; }); }
  get possible() { const b = this.r.xr.getBaseLayer?.(); return !!(b && 'fixedFoveation' in b && b.textureWidth && this.s && typeof this.r.xr.getBinding()?.createQuadLayer === 'function' && (!this.s.enabledFeatures || this.s.enabledFeatures.includes('layers'))); }
  debut(s) { this.s = s; this.panne = ''; this.file = []; this.base = null; this.refaire = true; this.ok = this.possible; }
  fin() { for (const e of this.L) this.lacher(e); this.s = null; this.file = []; }
  lacher(e) { if (e.mesh.material !== e.mat) e.mesh.material = e.mat; e.trou?.dispose(); e.trou = null; e.devant = false; e.gene = performance.now(); e.etat?.(false); const c = e.c; if (c) { this.file = this.file.filter(x => x !== e); this.refaire = true; setTimeout(() => { try { c.destroy(); } catch {} }, 300); } e.c = null; e.pret = false; e.vu = -1; }
  vider() { if (!this.L.some(e => e.c)) return; for (const e of this.L) this.lacher(e); this.ranger(); }
  couper(m) { this.panne = m; console.warn('couches nettes coupees : ' + m); this.vider(); }
  pose(e) { const d = e.dims(); m1.copy(this.rig.matrixWorld).invert().multiply(e.objet.matrixWorld); if (d.R) m1.multiply(m2.makeTranslation(0, 0, d.R)); m1.decompose(vP, qR, vS); return d; }
  creer(e) {
    const src = e.source(), l = src?.videoWidth || src?.width, h = src?.videoHeight || src?.height; if (!l || !h) return; const d = this.pose(e), k = vS.x, b = this.r.xr.getBinding(); const i = { space: this.r.xr.getReferenceSpace(), viewPixelWidth: l, viewPixelHeight: h, layout: 'mono', transform: new XRRigidTransform(vP, qR), mipLevels: Math.floor(Math.log2(Math.max(l, h))) + 1 };
    e.c = d.R ? b.createCylinderLayer({ ...i, radius: d.R * k, centralAngle: d.w / d.R, aspectRatio: d.w / d.h }) : b.createQuadLayer({ ...i, width: d.w * k / 2, height: d.h * k / 2 }); try { e.c.quality = 'text-optimized'; } catch {} e.l = l; e.h = h; e.vu = -1; e.pret = false; e.cle.fill(9e9);
    const x = this.dist(e); let n = this.file.findIndex(o => o.dist < x); if (n < 0) n = this.file.length; this.file.splice(n, 0, e); this.refaire = true;
  }
  dist(e) { return e.dist = vO.setFromMatrixPosition(e.objet.matrixWorld).distanceTo(vT); }
  placer(e) { // ne touche au casque que si le panneau a vraiment bouge
    const d = this.pose(e), k = vS.x, c = e.cle, n = [vP.x, vP.y, vP.z, qR.x, qR.y, qR.z, qR.w, k, d.w, d.h]; let bouge = false; for (let i = 0; i < 10; i++) if (Math.abs(c[i] - n[i]) > 2e-4) bouge = true; if (!bouge) return; c.set(n);
    e.c.transform = new XRRigidTransform(vP, qR); if (d.R) { e.c.radius = d.R * k; e.c.centralAngle = d.w / d.R; e.c.aspectRatio = d.w / d.h; } else { e.c.width = d.w * k / 2; e.c.height = d.h * k / 2; } }
  ranger() { const s = this.s, b = this.r.xr.getBaseLayer?.(); this.refaire = false; this.base = b; if (!s || !b) return; s.updateRenderState({ layers: [...this.file.filter(e => !e.devant).map(e => e.c), b, ...this.file.filter(e => e.devant).map(e => e.c)] }); }
  // quelque chose passe-t-il entre le visage et ce panneau ? points : [position, rayon], projetes depuis l'oeil sur le plan du panneau
  masque(e, O) {
    const d = e.dims(), k = e.objet.matrixWorld.getMaxScaleOnAxis(); tl.copy(vT); e.objet.worldToLocal(tl); const hz = tl.z * k; if (hz < .02) return true;
    let x0 = 9e9, x1 = -9e9, y0 = 9e9, y1 = -9e9, boite = false; const W = d.w * k / 2, H = d.h * k / 2;
    for (const [p, r, groupe] of O) { coin.copy(p); e.objet.worldToLocal(coin); const z = coin.z * k; if (z >= hz - .01) continue; if (z < -.03) { if (!groupe) continue; } const t = Math.min(12, hz / (hz - Math.max(0, z))), x = (tl.x + (coin.x - tl.x) * t) * k, y = (tl.y + (coin.y - tl.y) * t) * k, m = r * t; if (groupe) { if (z > 0) boite = true; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } else if (Math.abs(x) < W + m && Math.abs(y) < H + m) return true; }
    return boite && x0 < W && x1 > -W && y0 < H && y1 > -H;
  }
  choisir(t) { const O = this.obstacles?.() || { points: [], vises: new Set() }; for (const e of this.file) { if (e.forme !== 'quad' || !e.pret) continue; if (O.vises.has(e.objet) || this.masque(e, O.points)) e.gene = t; const v = t - e.gene > CALME; if (v !== e.devant) { e.devant = v; this.refaire = true; this.bascules++; } } }
  matiere(e, actives) { // le trou reste perce tant que le casque n'a pas vraiment fait passer la couche devant
    const i = actives.indexOf(e.c), j = actives.indexOf(this.base), passe = i > j && j >= 0; e.stable = e.devant && passe ? (e.stable || 0) + 1 : 0; const m = e.stable > 3 ? RIEN : e.trou; if (e.mesh.material !== m) e.mesh.material = m; }
  dessiner(e, frame) { // recopie le canevas ou l'image video dans la texture du casque
    const gl = this.r.getContext(), S = this.r.state, u = this.r.xr.getBinding().getSubImage(e.c, frame), v = u.viewport, src = e.source(); if (!e.pret) while (gl.getError()) {}
    S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, u.colorTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, v?.x || 0, v?.y || 0, e.l, e.h, gl.RGBA, gl.UNSIGNED_BYTE, src); if (e.c.mipLevels > 1) gl.generateMipmap(gl.TEXTURE_2D); S.unbindTexture();
    if (!e.pret) { const er = gl.getError(); if (er) throw new Error('image refusee ' + er); }
  }
  maj(frame) {
    if (!this.s || !frame) return; if (!etat.g.textes || this.panne || !this.ok) { this.vider(); return; }
    try {
      vT.setFromMatrixPosition(this.r.xr.getCamera().matrixWorld); let cree = false;
      for (const e of this.L) { const vis = e.objet.visible && e.objet.parent?.visible !== false; if (!vis && !e.c) continue; const src = e.source(); if (e.c && (!vis || (src?.videoWidth || src?.width) !== e.l || (src?.videoHeight || src?.height) !== e.h)) this.lacher(e); if (vis && !e.c && !cree && this.file.length < 9) { e.objet.updateMatrixWorld(true); this.creer(e); cree = true; } }
      for (const e of this.file) { e.objet.updateMatrixWorld(true); this.placer(e); this.dist(e); }
      const t = performance.now(), F = this.file; if (t - this.dernier > ATTENTE) for (let i = 0; i < F.length - 1; i++) if (F[i + 1].dist > F[i].dist + ECART) { [F[i], F[i + 1]] = [F[i + 1], F[i]]; this.refaire = true; }
      this.choisir(t); if (this.refaire || this.base !== this.r.xr.getBaseLayer()) { this.dernier = t; this.ranger(); }
      const actives = this.s.renderState.layers || []; let envois = 0; // une seule image de panneau envoyee par image du casque : pas d'a-coup
      for (const e of F) if (actives.includes(e.c)) { const v = e.version(); if (!e.pret) { if (envois) continue; e.etat?.(true); } if (v !== e.vu || e.c.needsRedraw) { if (envois && !e.video && !e.c.needsRedraw) continue; this.dessiner(e, frame); envois++; e.vu = v; } if (!e.pret) { e.pret = true; const d = e.dims(); e.mat = e.mesh.material; e.trou = trou(e.forme, d.w, d.h, d.r || 0); e.mesh.material = e.trou; e.gene = t; } else this.matiere(e, actives); }
    } catch (x) { this.couper(x.message || String(x)); }
  }
}
