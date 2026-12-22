import * as THREE from 'three';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
export const SEUL = /OculusBrowser|Quest/i.test(navigator.userAgent); // casque autonome
export const Q = SEUL
  ? { env: 256, fourrure: 11, lod: '_c', aniso: 4, vue: 'g', ktx: true }
  : { env: 512, fourrure: 15, lod: '', aniso: 12, vue: 'g', ktx: false };
// e : pixels par rapport au conseil de Meta (1,23 = tous les pixels de l'ecran du Quest 3), f : allegement des bords, p : couches de fourrure
export const PALIERS = SEUL ? [{ e: 1.5, f: 0, p: 11 }, { e: 1.35, f: .2, p: 8 }, { e: 1.23, f: .33, p: 7 }, { e: 1.1, f: .5, p: 6 }, { e: 1, f: .66, p: 5 }, { e: .9, f: .85, p: 4 }] : [{ e: 1.35, f: 0, p: 15 }, { e: 1.2, f: 0, p: 11 }, { e: 1, f: 0, p: 7 }, { e: .85, f: 0, p: 5 }];
if (new URLSearchParams(location.search).has('leger')) Object.assign(Q, { env: 256, fourrure: 11, lod: '_c', ktx: true });
export const poils = { value: 1 };
export const etat = Object.assign({ monde: 'atelier', son: .6, musique: .25, pluie: .7, lampes: 1, ambiance: 1, hauteur: 0, vivant: true, minuterie: 25, jarvis: true, qualite: SEUL ? 'auto' : 'max', couches: true, hz: 72, occlusion: false, ancre: null },
  (() => { try { return JSON.parse(localStorage.getItem('av-etat') || '{}'); } catch { return {}; } })());
let tS; export const garder = () => { clearTimeout(tS); tS = setTimeout(() => { try { localStorage.setItem('av-etat', JSON.stringify(etat)); } catch {} }, 300); };
export const bus = new EventTarget();
export const emettre = (n, d) => bus.dispatchEvent(new CustomEvent(n, { detail: d }));
export const ecouter = (n, f) => bus.addEventListener(n, e => f(e.detail));
export const lisse = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const amorti = (a, b, l, dt) => a + (b - a) * (1 - Math.exp(-l * dt));
export const TL = new THREE.TextureLoader(), KL = new KTX2Loader().setTranscoderPath('basis/');
export function tex(url, { srgb = false, rep = true, flip = false } = {}) {
  const k = Q.ktx && /^(tex|mondes)\//.test(url); return new Promise((ok, ko) => (k ? KL : TL).load(k ? url.replace(/webp$/, 'ktx2') : url, t => {
    if (!k) t.flipY = flip; t.anisotropy = Q.aniso; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping;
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
export function halo(taille = 128) {
  const c = document.createElement('canvas'); c.width = c.height = taille; const g = c.getContext('2d'), r = g.createRadialGradient(taille/2, taille/2, 0, taille/2, taille/2, taille/2);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.12, 'rgba(255,255,255,.55)'); r.addColorStop(.4, 'rgba(255,255,255,.12)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, taille, taille); return new THREE.CanvasTexture(c);
}
