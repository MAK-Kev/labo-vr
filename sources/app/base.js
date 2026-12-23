import * as THREE from 'three';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
export const SEUL = /OculusBrowser|Quest/i.test(navigator.userAgent); // casque autonome
export const Q = SEUL ? { env: 256, lod: '_c', vue: 'g', ktx: true } : { env: 512, lod: '', vue: 'g', ktx: false };
if (new URLSearchParams(location.search).has('leger')) Object.assign(Q, { env: 256, lod: '_c', ktx: true });
// ---------------------------------------------------------------- reglages graphiques
// ech : pixels par rapport au conseil de Meta (1,23 = tous les pixels de l'ecran du Quest 3), bords : allegement des bords de l'image
export const PRESETS = SEUL ? {
  fluide: { nom: 'Fluide', ech: 1, bords: .6, aa: 4, reflets: 0, relief: true, vitre: 1, biais: 2, filtre: false },
  equilibre: { nom: 'Équilibré', ech: 1.25, bords: .3, aa: 4, reflets: 1, relief: true, vitre: 1, biais: 4, filtre: false },
  beau: { nom: 'Beau', ech: 1.45, bords: .1, aa: 4, reflets: 1, relief: true, vitre: 2, biais: 8, filtre: false },
  ultra: { nom: 'Ultra', ech: 1.7, bords: 0, aa: 4, reflets: 2, relief: true, vitre: 2, biais: 16, filtre: true },
} : {
  fluide: { nom: 'Fluide', ech: .85, bords: 0, aa: 4, reflets: 1, relief: true, vitre: 1, biais: 4, filtre: false },
  equilibre: { nom: 'Équilibré', ech: 1, bords: 0, aa: 4, reflets: 2, relief: true, vitre: 2, biais: 8, filtre: false },
  beau: { nom: 'Beau', ech: 1.2, bords: 0, aa: 4, reflets: 2, relief: true, vitre: 2, biais: 16, filtre: false },
  ultra: { nom: 'Ultra', ech: 1.4, bords: 0, aa: 4, reflets: 2, relief: true, vitre: 2, biais: 16, filtre: false },
};
const pc = v => Math.round(v * 100) + ' %';
// une seule liste pour le menu du casque et celui de la page ; seul : seulement dans le navigateur du casque
export const REGLAGES = [
  { k: 'ech', nom: 'Résolution', page: 0, min: .7, max: SEUL ? 1.9 : 1.6, pas: .05, fmt: pc, aide: 'Le nombre de pixels calculés. 125 % suffit à remplir l’écran du casque, au-dessus les contours sont encore plus fins.' },
  { k: 'bords', nom: 'Alléger les bords', page: 0, min: 0, max: 1, pas: .1, fmt: v => v ? pc(v) : 'non', seul: true, aide: 'Moins de détail au bord du regard. Au centre, rien ne change.' },
  { k: 'hz', nom: 'Images par seconde', page: 0, choix: [[72, '72'], [80, '80'], [90, '90'], [120, '120']], seul: true, libre: true, aide: 'Plus haut : mouvements plus doux, mais moins de temps pour dessiner chaque image.' },
  { k: 'auto', nom: 'Alléger si ça saccade', page: 0, choix: [[false, 'Non'], [true, 'Oui']], seul: true, libre: true, aide: 'Baisse la résolution quand le casque ne suit plus, puis la remonte. Tes autres réglages ne bougent pas.' },
  { k: 'aa', nom: 'Contours lissés', page: 1, choix: [[0, 'Non'], [2, 'x2'], [4, 'x4']], seul: true, aide: 'Enlève les escaliers sur les bords des objets.' },
  { k: 'reflets', nom: 'Reflets', page: 1, choix: [[0, 'Sans'], [1, 'Simples'], [2, 'Complets']], aide: 'Le reflet de la pièce sur le métal, le bois et le béton.' },
  { k: 'vitre', nom: 'Vitre et pluie', page: 1, choix: [[0, 'Sans'], [1, 'Simple'], [2, 'Complète']], aide: 'Les gouttes qui coulent. C’est l’effet le plus lourd quand tu es près de la fenêtre.' },
  { k: 'relief', nom: 'Relief des matières', page: 1, choix: [[false, 'Non'], [true, 'Oui']], aide: 'Le grain du bois, du béton et de la laine.' },
  { k: 'biais', nom: 'Netteté de biais', page: 1, choix: [[1, '1'], [4, '4'], [8, '8'], [16, '16']], aide: 'Garde le sol et la table nets au loin.' },
  { k: 'textes', nom: 'Textes ultra nets', page: 1, choix: [[false, 'Non'], [true, 'Oui']], seul: true, libre: true, aide: 'Le casque affiche lui-même les panneaux et les fenêtres. Si un panneau devient noir ou décalé, mets « Non ».' },
  { k: 'filtre', nom: 'Filtre de netteté', page: 1, choix: [[false, 'Non'], [true, 'Oui']], seul: true, aide: 'Le casque affine toute l’image. Joli, mais il prend un peu de temps à chaque image.' },
  { k: 'compteur', nom: 'Afficher le compteur', page: 1, choix: [[false, 'Non'], [true, 'Oui']], libre: true, aide: 'Montre les images par seconde au-dessus du menu.' },
].filter(r => SEUL || !r.seul);
export const DEPART = SEUL ? 'beau' : 'beau';
export const etat = Object.assign({ monde: 'atelier', son: .6, musique: .25, pluie: .7, lampes: 1, ambiance: 1, hauteur: 0, vivant: true, minuterie: 25, jarvis: true, pose: 'jeu', look: 'mochi', occlusion: false, ancre: null, g: null },
  (() => { try { return JSON.parse(localStorage.getItem('av-etat') || '{}'); } catch { return {}; } })());
for (const k of ['qualite', 'couches', 'hz']) delete etat[k]; // reglages des versions precedentes
const base0 = { mode: DEPART, hz: 72, auto: true, textes: true, compteur: false }, valide = p => { const { nom, ...o } = PRESETS[p]; return o; };
etat.g = Object.assign({}, base0, valide(DEPART), etat.g); if (etat.g.mode !== 'perso' && !PRESETS[etat.g.mode]) etat.g.mode = DEPART; if (etat.g.mode !== 'perso') Object.assign(etat.g, valide(etat.g.mode));
for (const r of REGLAGES) { const v = etat.g[r.k]; if (r.choix ? !r.choix.some(c => c[0] === v) && r.k !== 'biais' : !(v >= r.min && v <= r.max)) etat.g[r.k] = base0[r.k] ?? PRESETS[DEPART][r.k]; }
export function regleG(k, v) { etat.g[k] = v; if (!REGLAGES.find(r => r.k === k)?.libre) { etat.g.mode = 'perso'; for (const p in PRESETS) if (Object.entries(valide(p)).every(([a, b]) => etat.g[a] === b)) etat.g.mode = p; } }
export function presetG(p) { etat.g.mode = p; Object.assign(etat.g, valide(p)); }
export function resetG() { etat.g = { ...base0, ...valide(DEPART) }; }
let tS; export const garder = () => { clearTimeout(tS); tS = setTimeout(() => { try { localStorage.setItem('av-etat', JSON.stringify(etat)); } catch {} }, 300); };
export const bus = new EventTarget();
export const emettre = (n, d) => bus.dispatchEvent(new CustomEvent(n, { detail: d }));
export const ecouter = (n, f) => bus.addEventListener(n, e => f(e.detail));
export const lisse = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const amorti = (a, b, l, dt) => a + (b - a) * (1 - Math.exp(-l * dt));
export const TL = new THREE.TextureLoader(), KL = new KTX2Loader().setTranscoderPath('basis/');
export const TEXTURES = new Set(); // pour changer la netteté de biais en direct
export function tex(url, { srgb = false, rep = true, flip = false } = {}) {
  const k = Q.ktx && /^(tex|mondes)\//.test(url); return new Promise((ok, ko) => (k ? KL : TL).load(k ? url.replace(/webp$/, 'ktx2') : url, t => {
    if (!k) t.flipY = flip; t.anisotropy = etat.g.biais; TEXTURES.add(t); if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace; ok(t);
  }, undefined, ko));
}
export const BRUIT = `
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+17.1;a*=.5;}return s;}
`;
export function ombreDouce(taille = 128) { // ombre de contact : pleine sous l'objet, fondue autour
  const c = document.createElement('canvas'); c.width = c.height = taille; const g = c.getContext('2d'), r = g.createRadialGradient(taille/2, taille/2, 0, taille/2, taille/2, taille/2);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.5, 'rgba(255,255,255,1)'); r.addColorStop(.64, 'rgba(255,255,255,.55)'); r.addColorStop(.8, 'rgba(255,255,255,.17)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, taille, taille); return new THREE.CanvasTexture(c);
}
export function halo(taille = 128) {
  const c = document.createElement('canvas'); c.width = c.height = taille; const g = c.getContext('2d'), r = g.createRadialGradient(taille/2, taille/2, 0, taille/2, taille/2, taille/2);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.12, 'rgba(255,255,255,.55)'); r.addColorStop(.4, 'rgba(255,255,255,.12)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, taille, taille); return new THREE.CanvasTexture(c);
}
