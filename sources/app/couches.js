import * as THREE from 'three';
import { etat } from './base.js';
// Panneaux et fenetres du PC affiches directement par le compositeur du casque :
// l'image n'est echantillonnee qu'une fois, le texte reste net. La scene est percee a l'emplacement du panneau,
// et la couche se place derriere : les mains et les objets passent donc bien devant.
const trou = (forme, w, h, r) => new THREE.ShaderMaterial({
  transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
  uniforms: { d: { value: new THREE.Vector3(w, h, r) } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: forme === 'quad' ? 'varying vec2 u;uniform vec3 d;void main(){vec2 q=abs(u-.5)*d.xy-d.xy*.5+d.z;float s=length(max(q,0.))+min(max(q.x,q.y),0.)-d.z;float a=clamp(.5-s/max(fwidth(s),1e-6),0.,1.);if(a<.01)discard;gl_FragColor=vec4(0.,0.,0.,a);}' : 'void main(){gl_FragColor=vec4(0.,0.,0.,1.);}',
});
export class Couches {
  constructor(renderer, rig) { this.r = renderer; this.rig = rig; this.L = []; this.s = null; this.ordre = ''; this.panne = ''; }
  // e : { objet, mesh, forme:'quad'|'cylindre', dims(), source(), version(), etat(bool) }
  ajouter(e) { this.L.push(Object.assign(e, { mat: e.mesh.material, c: null, vu: -1, pret: false })); }
  oter(objet) { this.L = this.L.filter(e => { if (e.objet !== objet) return true; this.lacher(e); return false; }); this.ordre = '?'; }
  get possible() { const b = this.r.xr.getBaseLayer?.(); return !!(b && 'fixedFoveation' in b && b.textureWidth && this.s && typeof this.r.xr.getBinding()?.createQuadLayer === 'function' && (!this.s.enabledFeatures || this.s.enabledFeatures.includes('layers'))); }
  debut(s) { this.s = s; this.panne = ''; this.ordre = ''; }
  fin() { for (const e of this.L) this.lacher(e); this.s = null; this.ordre = ''; }
  lacher(e) { if (e.mesh.material !== e.mat) { e.mesh.material.dispose(); e.mesh.material = e.mat; } e.etat?.(false); try { e.c?.destroy(); } catch {} e.c = null; e.pret = false; e.vu = -1; }
  couper(m) { this.panne = m; console.warn('couches nettes coupees : ' + m); for (const e of this.L) this.lacher(e); this.ranger([]); }
  pose(e) { const m = new THREE.Matrix4().copy(this.rig.matrixWorld).invert().multiply(e.objet.matrixWorld), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); const d = e.dims(); if (d.R) m.multiply(new THREE.Matrix4().makeTranslation(0, 0, d.R)); m.decompose(p, q, s); return { p, q, k: s.x, d }; }
  creer(e) {
    const src = e.source(), l = src?.videoWidth || src?.width, h = src?.videoHeight || src?.height; if (!l || !h) return; const { p, q, k, d } = this.pose(e), b = this.r.xr.getBinding(); const i = { space: this.r.xr.getReferenceSpace(), viewPixelWidth: l, viewPixelHeight: h, layout: 'mono', transform: new XRRigidTransform(p, q), mipLevels: Math.floor(Math.log2(Math.max(l, h))) + 1 };
    e.c = d.R ? b.createCylinderLayer({ ...i, radius: d.R * k, centralAngle: d.w / d.R, aspectRatio: d.w / d.h }) : b.createQuadLayer({ ...i, width: d.w * k / 2, height: d.h * k / 2 }); try { e.c.quality = 'text-optimized'; } catch {} e.l = l; e.h = h; e.vu = -1; e.pret = false; e.cle = '';
  }
  placer(e) { const { p, q, k, d } = this.pose(e), c = [p.x, p.y, p.z, q.x, q.y, q.z, q.w, k, d.w, d.h].map(v => v.toFixed(5)).join(); if (c === e.cle) return; e.cle = c; e.c.transform = new XRRigidTransform(p, q); if (d.R) { e.c.radius = d.R * k; e.c.centralAngle = d.w / d.R; e.c.aspectRatio = d.w / d.h; } else { e.c.width = d.w * k / 2; e.c.height = d.h * k / 2; } }
  ranger(L) { const s = this.s, b = this.r.xr.getBaseLayer?.(); if (!s || !b) return; s.updateRenderState({ layers: [...L.map(e => e.c), b] }); }
  dessiner(e, frame) { // recopie le canevas ou l'image video dans la texture du casque
    const gl = this.r.getContext(), S = this.r.state, u = this.r.xr.getBinding().getSubImage(e.c, frame), v = u.viewport, src = e.source(); if (!e.pret) while (gl.getError()) {}
    S.activeTexture(gl.TEXTURE0); S.bindTexture(gl.TEXTURE_2D, u.colorTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, v?.x || 0, v?.y || 0, e.l, e.h, gl.RGBA, gl.UNSIGNED_BYTE, src); if (e.c.mipLevels > 1) gl.generateMipmap(gl.TEXTURE_2D); S.unbindTexture();
    if (!e.pret) { const er = gl.getError(); if (er) throw new Error('image refusee ' + er); }
  }
  maj(frame) {
    if (!this.s || !frame) return; if (!etat.couches || this.panne || !this.possible) { if (this.L.some(e => e.c)) { for (const e of this.L) this.lacher(e); this.ranger([]); this.ordre = ''; } return; }
    try {
      const tete = new THREE.Vector3().setFromMatrixPosition(this.r.xr.getCamera().matrixWorld), actives = this.s.renderState.layers || [];
      for (const e of this.L) { const vis = e.objet.visible && e.objet.parent?.visible !== false; const src = e.source(); if (e.c && (!vis || (src?.videoWidth || src?.width) !== e.l || (src?.videoHeight || src?.height) !== e.h)) { this.lacher(e); this.ordre = '?'; } if (vis && !e.c && this.L.filter(x => x.c).length < 9) this.creer(e); }
      const L = this.L.filter(e => e.c); for (const e of L) { e.objet.updateMatrixWorld(true); this.placer(e); e.dist = new THREE.Vector3().setFromMatrixPosition(e.objet.matrixWorld).distanceTo(tete); }
      L.sort((a, b) => b.dist - a.dist); const o = L.map(e => (e.id ??= Math.random())).join(); if (o !== this.ordre || !actives.includes(this.r.xr.getBaseLayer()) ) { this.ordre = o; this.ranger(L); }
      for (const e of L) if (actives.includes(e.c)) { if (!e.pret) e.etat?.(true); const v = e.version(); if (v !== e.vu || e.c.needsRedraw) { this.dessiner(e, frame); e.vu = v; } if (!e.pret) { e.pret = true; const d = e.dims(); e.mat = e.mesh.material; e.mesh.material = trou(e.forme, d.w, d.h, d.r || 0); } }
    } catch (x) { this.couper(x.message || String(x)); }
  }
}
