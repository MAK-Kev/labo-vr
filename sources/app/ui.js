import * as THREE from 'three';
export const theme = { a: '#27e6ff', b: '#ff3aa8', fond: 'rgba(10,13,22,.90)', ligne: 'rgba(255,255,255,.10)', txt: '#eef3fa', gris: '#9aa7ba', carte: 'rgba(255,255,255,.07)' };
const F = '"Space Grotesk",system-ui,sans-serif';
export class Panneau extends THREE.Group { // 1 unite de dessin = 1 mm
  constructor({ w, h, nom, dessin, ppm = 2300, titre }) {
    super(); this.w = w; this.h = h; this.nom = nom; this.dessin = dessin; this.titre = titre; this.zones = []; this.sale = true; this.sur = null; this.pris = null; this.defil = {}; this.v = 0; this.opaque = false;
    this.c = document.createElement('canvas'); this.e = ppm / 1000; this.c.width = w * this.e; this.c.height = h * this.e; this.g = this.c.getContext('2d');
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 8; this.t.generateMipmaps = true; this.t.minFilter = THREE.LinearMipmapLinearFilter;
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(w / 1000, h / 1000), new THREE.MeshBasicMaterial({ map: this.t, transparent: true, toneMapped: false, side: THREE.DoubleSide })); this.mesh.renderOrder = 20; this.mesh.userData.panneau = this; this.add(this.mesh);
  }
  redessiner() { this.sale = true; }
  maj() { if (!this.sale || !this.visible) return; this.sale = false; this.v++; const g = this.g; g.setTransform(this.e, 0, 0, this.e, 0, 0); g.clearRect(0, 0, this.w, this.h); this.zones = []; this.rect(0, 0, this.w, this.h, this.opaque ? theme.fond.replace(/[\d.]+\)$/, '1)') : theme.fond, 16); g.strokeStyle = theme.ligne; g.lineWidth = 1; g.beginPath(); g.roundRect(.5, .5, this.w - 1, this.h - 1, 16); g.stroke();
    if (this.titre) { this.rect(this.w / 2 - 36, 6, 72, 4, this.sur === 'poignee' ? theme.a : 'rgba(255,255,255,.28)', 2); this.zones.push({ id: 'poignee', x: 0, y: 0, w: this.w, h: 18, poignee: true }); }
    this.dessin(this); this.t.needsUpdate = true; }
  rect(x, y, w, h, c, r = 8) { const g = this.g; g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }
  texte(s, x, y, { t = 12, c = theme.txt, p = 500, a = 'left', max } = {}) { const g = this.g; g.font = `${p} ${t}px ${F}`; g.fillStyle = c; g.textAlign = a; g.textBaseline = 'middle'; s = String(s); if (max) { while (s.length > 2 && g.measureText(s).width > max) s = s.slice(0, -2) + '…'; } g.fillText(s, x, y); return g.measureText(s).width; }
  lignes(s, max, t, p = 400) { const g = this.g; g.font = `${p} ${t}px ${F}`; const out = []; for (const par of String(s).split('\n')) { let l = ''; for (const m of par.split(' ')) { const n = l ? l + ' ' + m : m; if (g.measureText(n).width > max && l) { out.push(l); l = m; } else l = n; } out.push(l); } return out; }
  para(s, x, y, max, { t = 11, c = theme.txt, p = 400, il = 1.42, n = 99 } = {}) { const L = this.lignes(s, max, t, p).slice(0, n); L.forEach((l, i) => this.texte(l, x, y + i * t * il, { t, c, p })); return y + L.length * t * il; }
  bouton(id, x, y, w, h, s, act, { on = false, plein = false, t = 11.5, off = false } = {}) { const su = this.sur === id && !off; this.rect(x, y, w, h, plein || on ? (on && !plein ? theme.a + '2e' : theme.a) : su ? 'rgba(255,255,255,.17)' : theme.carte, 9); if (on && !plein) { this.g.strokeStyle = theme.a; this.g.lineWidth = 1.2; this.g.beginPath(); this.g.roundRect(x + .6, y + .6, w - 1.2, h - 1.2, 9); this.g.stroke(); } if (su && plein) this.rect(x, y, w, h, 'rgba(255,255,255,.22)', 9); this.texte(s, x + w / 2, y + h / 2 + .5, { t, a: 'center', p: 500, c: off ? '#5d6878' : plein ? '#0a0d16' : theme.txt, max: w - 10 }); if (!off) this.zones.push({ id, x, y, w, h, act }); }
  curseur(id, x, y, w, s, v, cb, fmt = v => Math.round(v * 100) + ' %') { this.texte(s, x, y + 7, { t: 11, c: theme.gris }); this.texte(fmt(v), x + w, y + 7, { t: 11, a: 'right' }); const Y = y + 25; this.rect(x, Y - 3, w, 6, 'rgba(255,255,255,.13)', 3); this.rect(x, Y - 3, Math.max(6, w * v), 6, theme.a, 3); this.g.fillStyle = '#fff'; this.g.beginPath(); this.g.arc(x + w * v, Y, this.sur === id || this.pris?.id === id ? 9 : 7.5, 0, 7); this.g.fill(); this.zones.push({ id, x: x - 8, y: Y - 14, w: w + 16, h: 28, glisse: u => cb(Math.min(1, Math.max(0, (u - x) / w))) }); }
  trouve(uv) { const x = uv.x * this.w, y = (1 - uv.y) * this.h; for (let i = this.zones.length - 1; i >= 0; i--) { const z = this.zones[i]; if (x >= z.x && x <= z.x + z.w && y >= z.y && y <= z.y + z.h) return [z, x, y]; } return [null, x, y]; }
  survoler(uv) { const z = uv ? this.trouve(uv)[0] : null, id = z?.id ?? null; if (id !== this.sur) { this.sur = id; this.sale = true; return !!id; } return false; }
  presser(uv) { const [z, x] = this.trouve(uv); if (!z) return null; if (z.poignee) return 'poignee'; if (z.glisse) { this.pris = z; z.glisse(x); this.sale = true; return 'glisse'; } z.act?.(); this.sale = true; return 'clic'; }
  glisser(uv) { if (this.pris && uv) { this.pris.glisse(uv.x * this.w); this.sale = true; } }
  lacher() { this.pris = null; this.sale = true; }
}
