import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Q, etat, tex, TEXTURES, BRUIT, halo, ombreDouce, amorti, KL } from './base.js';
const PI = Math.PI;
export const chargeur = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setKTX2Loader(KL);
// nom -> [texture, teinte, rugosite, metal, relief]
const MAT = {
  beton: ['beton', '#ffffff', 1, 0, 1], plafond: ['beton', '#8d9098', 1.6, 0, 1], panneau: ['panneau', '#ffffff', 1, .6, 1], metal_noir: ['brosse', '#3b3e45', 1.25, .8, .6], brosse: ['brosse', '#e8eaee', 1, 1, 1],
  bois: ['bois', [1.22, 1.45, 1.86], .95, 0, 1], bois_mur: ['bois', [1.34, 1.72, 2.35], 1, 0, 1], bois_plafond: ['bois', [1.18, 1.46, 1.95], 1, 0, 1], bois_sombre: ['bois', [.52, .52, .62], .9, 0, 1],
  pierre: ['pierre', [1.12, 1.02, 1.03], 1, 0, 1], brique: ['pierre', '#7a5b4a', 1, 0, 1], cendre: ['pierre', '#3a3633', 1, 0, .6], ecorce: ['pierre', '#a4835f', 1, 0, 1.4],
  laine_creme: ['laine', '#f1e6d2', 1, 0, 1], laine_rouille: ['laine', '#c2623c', 1, 0, 1], laine_verte: ['laine', '#6d8060', 1, 0, 1], tissu_lin: ['tissu', '#cdbda0', 1, 0, 1], tissu: ['tissu', '#7a7f8a', 1, 0, 1], tapis: ['tapis', '#ffffff', 1, 0, 1],
  caoutchouc: [0, '#1b1d21', .82, 0], peinture_orange: [0, '#e0591c', .38, 0], peinture_jaune: [0, '#e2a717', .4, 0], plastique_noir: [0, '#17181b', .45, 0], plastique_blanc: [0, '#d5d8da', .42, 0], plastique_cyan: [0, '#1286a0', .4, 0],
  cuivre: [0, '#d98a55', .3, 1], laiton: [0, '#d9ab58', .3, 1], ceramique: [0, '#e9e2d3', .22, 0], ceramique_bleue: [0, '#3b5a72', .2, 0], carton: [0, '#b08f5e', .9, 0], papier: [0, '#efe4cb', .92, 0], cire: [0, '#f4e6c6', .5, 0],
  livre1: [0, '#8a2f28', .7, 0], livre2: [0, '#2c4b58', .7, 0], livre3: [0, '#c0923d', .7, 0], livre4: [0, '#4a5b3a', .7, 0], livre5: [0, '#dccfb4', .75, 0],
};
const LUM = { neon_cyan: ['#27e6ff', 2.2, .024], neon_magenta: ['#ff3aa8', 2.4, .026], neon_ambre: ['#ffab3d', 2.2, .022], led_verte: ['#3dffa5', 2.2, .008], led_blanche: ['#fff1da', 3.2, .02], ampoule: ['#ffcf8a', 3.4, 0], braise: ['#ff5a1e', 2.2, .006], flamme_bougie: ['#ffd08a', 3.4, 0], abatjour: ['#ffc27d', .95, 0], holo: ['#27e6ff', 1, 0] };
export const MONDES = {
  atelier: { nom: 'Atelier cyberpunk', tex: ['beton', 'bois', 'brosse', 'panneau', 'tissu'], boite: [[-3.7, 0, -3.4], [3.7, 3.15, 2.7]], gain: [2.6, 2.0], fenetre: [0, 1.79, -3.6, 6.2, 1.86], vue: 'ville', vueExpo: 1.05, dir: [0, .6, -.8], fond: '#120b24', expo: 1.25, table: [0, .785, -1.2], accent: '#27e6ff', accent2: '#ff3aa8', lampe: '#ffe9cf',
    places: { 'Plan de travail': [0, -.46, 0], 'Fenêtre': [-1.3, -2.3, 0], 'Grand écran': [1.7, -.9, -90], 'Bras robot': [-1.5, -1.6, 35] } },
  chalet: { nom: 'Chalet de nuit', tex: ['bois', 'brosse', 'laine', 'pierre', 'tapis', 'tissu'], boite: [[-3.4, 0, -3.3], [3.4, 3.6, 2.8]], gain: [2.9, 2.3], fenetre: [1.55, 1.41, -3.4, 2.8, 1.58], vue: 'vallee', vueExpo: .95, dir: [-.4, .5, -.7], fond: '#0a1220', expo: 1.3, table: [0, .7155, -1.15], accent: '#ffb765', accent2: '#ff8a5c', lampe: '#ffc98f',
    places: { 'Bureau': [0, -.42, 0], 'Coin du feu': [-1.5, -1.75, 0], 'Canapé': [-2.1, .75, -78], 'Fenêtre': [1.55, -2.15, 0] } },
};
const T = {};
const charge1 = async (n, o) => T[n] ??= tex(`tex/${n}.webp`, o);
const U = { t: { value: 0 }, uA: { value: 1 }, uB: { value: 1 }, pluie: { value: .7 } };
export const uniforms = U;
function patch(m, lm, w) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { lmB: { value: lm.B }, uA: U.uA, uB: U.uB, uDir: { value: new THREE.Vector3(...w.dir).normalize() }, bMin: { value: new THREE.Vector3(...w.boite[0]) }, bMax: { value: new THREE.Vector3(...w.boite[1]) }, bPos: { value: w.centre }, envC: w.cube });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
    const debut = THREE.ShaderChunk.lights_fragment_begin.replace(/NUM_(DIR|SPOT|POINT|RECT_AREA|HEMI)_LIGHTS/g, '0').replace('getAmbientLightIrradiance( ambientLightColor )', 'vec3(0.)');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;uniform sampler2D lmB;uniform samplerCube envC;uniform float uA,uB;uniform vec3 uDir,bMin,bMax,bPos;')
      .replace('#include <envmap_physical_pars_fragment>', THREE.ShaderChunk.envmap_physical_pars_fragment.replace(/reflectVec = inverseTransformDirection\( reflectVec, viewMatrix \);/, `reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
        { vec3 a=(bMax-vWP)/reflectVec,b=(bMin-vWP)/reflectVec,c=max(a,b);float d=max(min(min(c.x,c.y),c.z),0.);reflectVec=normalize(vWP+reflectVec*d-bPos); }`))
      .replace('#include <lights_fragment_begin>', debut)
      .replace('#include <lights_fragment_maps>', `
        vec3 lA=texture2D(lightMap,vLightMapUv).rgb*uA*${(lm.kA * PI).toFixed(3)},lB=texture2D(lmB,vLightMapUv).rgb*uB*${(lm.kB * PI).toFixed(3)};
        #ifdef FIXE // petits objets decoupes en miettes dans la carte de lumiere : lumiere douce calculee
          { float nl=.58+.42*dot(normal,(viewMatrix*vec4(uDir,0.)).xyz);lA=FIXE*uA*nl;lB=FIXE_B*uB*(.6+.4*normal.y); }
        #endif
        float rel=1.; 
        #ifdef USE_NORMALMAP_TANGENTSPACE
          rel=clamp(1.+1.15*dot(normal-nonPerturbedNormal,(viewMatrix*vec4(uDir,0.)).xyz),.35,1.7);
        #endif
        vec3 lm=(lA+lB)*rel; irradiance+=lm;
        #if defined( USE_ENVMAP ) && REFLETS > 0
          float oc=clamp(dot(lm,vec3(.33))*1.6+.06,0.,1.);
          #if REFLETS == 2
            radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*oc;
          #else // une seule lecture d'image au lieu du filtrage complet
            float rg=material.roughness;vec3 rv=inverseTransformDirection(normalize(mix(reflect(-geometryViewDir,geometryNormal),geometryNormal,rg*rg)),viewMatrix);
            { vec3 a=(bMax-vWP)/rv,b=(bMin-vWP)/rv,c=max(a,b);float d=max(min(min(c.x,c.y),c.z),0.);rv=vWP+rv*d-bPos; }
            radiance+=textureLod(envC,rv,clamp(${(7.4 + Math.log2(Q.env / 256)).toFixed(2)}+2.*log2(rg),0.,${(6.5 + Math.log2(Q.env / 256)).toFixed(2)})).rgb*oc;
          #endif
        #endif`).replace('#include <opaque_fragment>', '#include <opaque_fragment>\nif(any(isnan(gl_FragColor.rgb)))gl_FragColor.rgb=vec3(0.);gl_FragColor.rgb=min(gl_FragColor.rgb,vec3(40.));');
  };
  m.customProgramCacheKey = () => 'lm' + lm.kA + lm.kB;
}
const shVerre = (w, vue) => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, uniforms: { t: U.t, k: U.pluie, vue: { value: vue }, env: { value: null }, dim: { value: new THREE.Vector2(w.fenetre[3], w.fenetre[4]) }, expo: { value: w.vueExpo } },
  defines: etat.g.vitre < 2 ? { LEGER: 1 } : {}, vertexShader: 'varying vec2 u;varying vec3 p;void main(){u=vec2(uv.x,1.-uv.y);vec4 q=modelMatrix*vec4(position,1.);p=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',
  fragmentShader: `varying vec2 u;varying vec3 p;uniform float t,k,expo;uniform sampler2D vue;uniform samplerCube env;uniform vec2 dim;${BRUIT}
  // gouttes : renvoie normale xy, masque
  vec3 coule(vec2 q,float s,float v){q*=s;vec2 g=vec2(q.x,q.y*.28);float c=floor(g.x);float o=h11(c*7.3);g.y+=t*v*(.55+.9*h11(c*3.1))*.13+o*11.;vec2 id=floor(g);vec2 f=fract(g)-.5;vec2 r=h22(id+c);
    if(r.x>k*.62)return vec3(0.);float y=fract(t*v*.07*(.4+r.y)+r.x);float yy=.42-.84*y;float wob=.18*sin(g.y*7.+r.y*6.)*.6;vec2 d=(f-vec2((r.y-.5)*.5+wob*.4,yy))*vec2(1.,3.6);float rr=.10+.10*r.y;float l=length(d);float m=smoothstep(rr,rr*.72,l);
    vec3 a=vec3(d/rr,1.)*m;float tr=smoothstep(.045,.0,abs(d.x))*step(yy,f.y)*smoothstep(.5,.0,f.y-yy);vec2 dq=vec2(d.x,(fract(f.y*16.+r.x)-.5)*.22);float pt=smoothstep(.045,.02,length(dq))*tr*2.;a+=vec3(dq*14.,1.)*clamp(pt,0.,1.)*(1.-m);return a;}
  vec3 fixe(vec2 q,float s){q*=s;vec2 id=floor(q),f=fract(q)-.5;vec2 r=h22(id);float n=h12(id+3.7);float vie=fract(t*.03*(.5+n)+n);float rr=(.06+.26*r.x*r.x)*smoothstep(0.,.15,vie)*smoothstep(1.,.75,vie);vec2 d=f-(r-.5)*.5;d*=1.+.35*vec2(vn(q*2.)-.5);float m=smoothstep(rr,rr*.7,length(d))*step(n,k*.85+.05);return vec3(d/max(rr,.02),1.)*m;}
  void main(){vec2 q=u*dim;
    #ifdef LEGER
    vec3 a=coule(q,9.,1.),b=fixe(q,30.);
    #else
    vec3 a=coule(q,8.,1.)+coule(q+3.7,13.,.7)*.9;vec3 b=fixe(q,26.)+fixe(q+1.3,48.)*.8;
    #endif
    a+=b*(1.-clamp(a.z,0.,1.));float m=clamp(a.z,0.,1.);
    vec3 d=normalize(p-cameraPosition);vec3 dd=normalize(d+vec3(-a.x,-a.y*1.15,0.)*.62*m);float lon=atan(dd.x,-dd.z),lat=asin(clamp(dd.y,-1.,1.));vec2 w=vec2(lon/3.14159+.5,lat/1.5708+.5);
    vec3 c=texture2D(vue,clamp(w,.002,.998)).rgb*expo;c+=pow(clamp(dot(normalize(vec3(a.xy,1.2)),normalize(vec3(-.4,.7,.9))),0.,1.),24.)*.35*m;c*=1.-.35*smoothstep(.55,1.,length(a.xy))*m;
    float fr=pow(1.-abs(d.z),4.);vec3 rf=textureCube(env,vec3(-d.x,d.y,-d.z)*vec3(-1.,1.,-1.)).rgb*(.035+.35*fr);
    float bu=.05+.10*smoothstep(.35,0.,u.y)*fbm(q*3.);vec3 br=vec3(.42,.5,.66)*.16;gl_FragColor=vec4(mix(br,c,m)+rf,max(m,bu)+fr*.25);
    #include <colorspace_fragment>
  }` });
const shFeu = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { t: U.t, g: { value: 0 } },
  vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec2 u;uniform float t,g;${BRUIT} void main(){vec2 p=u;float T=t+g;p.x+=(fbm(vec2(p.x*3.+g,p.y*2.6-T*1.7))-.47)*.55*p.y;float w=(.40-.05*sin(T*2.+g))*(1.-pow(p.y,1.25));float n=fbm(vec2(p.x*6.+g*3.,p.y*3.4-T*2.9));float f=smoothstep(0.,.55,(w-abs(p.x-.5))*3.2+(n-.52)*1.15-p.y*.38);f*=smoothstep(0.,.10,p.y)*smoothstep(1.,.6,p.y);
   vec3 c=mix(vec3(.9,.10,.01),vec3(1.,.42,.06),smoothstep(.1,.5,f));c=mix(c,vec3(1.,.86,.48),smoothstep(.45,.95,f));gl_FragColor=vec4(c*f*1.9,1.);
   #include <colorspace_fragment>
  }` });
function composantes(geo) { // centres des petits objets lumineux
  const p = geo.attributes.position, ix = geo.index, n = p.count, par = new Int32Array(n).map((_, i) => i), f = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
  const key = new Map(); for (let i = 0; i < n; i++) { const k = `${p.getX(i).toFixed(4)},${p.getY(i).toFixed(4)},${p.getZ(i).toFixed(4)}`; if (key.has(k)) par[f(i)] = f(key.get(k)); else key.set(k, i); }
  for (let i = 0; i < ix.count; i += 3) { const a = f(ix.getX(i)); par[f(ix.getX(i + 1))] = a; par[f(ix.getX(i + 2))] = a; }
  const m = new Map(); for (let i = 0; i < n; i++) { const r = f(i); let b = m.get(r); if (!b) m.set(r, b = new THREE.Box3()); b.expandByPoint(new THREE.Vector3().fromBufferAttribute(p, i)); }
  return [...m.values()].map(b => b.getCenter(new THREE.Vector3()));
}
const cache = {};
export async function chargerMonde(nom, renderer, suivi) {
  if (cache[nom]) return cache[nom];
  const w = MONDES[nom]; w.centre = new THREE.Vector3(0, 1.35, -.6); w.cube = { value: null };
  const g = new THREE.Group(); g.name = nom;
  const noms = w.tex; // seulement les matieres presentes dans ce decor
  const lum = ['aA', 'aB', 'bA', 'bB'].map(k => tex(`mondes/${nom}_${k}.webp`, { srgb: true, rep: false }));
  const [ech, gltf, vue, , ...lms] = await Promise.all([fetch(`mondes/${nom}.json`).then(r => r.json()), chargeur.loadAsync(`mondes/${nom}${Q.lod}.glb`, e => suivi?.(e.loaded, e.total)), tex(`mondes/${w.vue}_${Q.vue}.webp`, { srgb: true, rep: false, flip: true }), Promise.all(noms.flatMap(n => [charge1(n + '_c', { srgb: true }), charge1(n + '_n'), n === 'tapis' ? 0 : charge1(n + '_r')])), ...lum]);
  const LM = { a: { A: lms[0], B: lms[1], kA: ech.aA * w.gain[0], kB: ech.aB * w.gain[1] }, b: { A: lms[2], B: lms[3], kA: ech.bA * w.gain[0], kB: ech.bB * w.gain[1] } }; for (const l of lms) { l.channel = 1; l.anisotropy = 4; TEXTURES.delete(l); }
  const mats = [], halos = [], ecrans = {}; let verre;
  const objs = []; gltf.scene.updateMatrixWorld(true); gltf.scene.traverse(o => o.isMesh && objs.push(o));
  for (const o of objs) {
    let at = 'n'; for (let p = o; p; p = p.parent) if (/^atlas_/.test(p.name)) at = p.name[6]; const n = o.material.name;
    if (at === 'n') {
      if (n === 'verre') { verre = o; o.material = shVerre(w, vue); o.renderOrder = 5; continue; }
      if (/^ecran/.test(n)) { (ecrans[n] ??= []).push(o); o.material = new THREE.MeshBasicMaterial({ color: n === 'ecran3' ? '#5fd8ff' : '#fff' }); continue; }
      const [c, f, h] = LUM[n] || ['#ffffff', 1, 0]; o.material = new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(f) }); o.material.name = n;
      if (h) { const pa = o.geometry.attributes.position, fa = new Float32Array(pa.count * 3); for (let i = 0; i < pa.count; i++) { fa[i * 3] = pa.getX(i); fa[i * 3 + 1] = pa.getY(i); fa[i * 3 + 2] = pa.getZ(i); } const gg = mergeVertices(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(fa, 3)).setIndex([...o.geometry.index.array]).applyMatrix4(o.matrixWorld), 4e-4); gg.computeVertexNormals(); const s = new THREE.Mesh(gg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(c) }, h: { value: h }, k: U.uB }, vertexShader: 'uniform float h;varying float f;void main(){vec3 p=position+normal*h;vec4 q=modelViewMatrix*vec4(p,1.);vec3 n=normalize(normalMatrix*normal);f=max(dot(n,normalize(-q.xyz)),0.);gl_Position=projectionMatrix*q;}', fragmentShader: 'uniform vec3 c;uniform float k;varying float f;void main(){float a=(f>0.&&f<=1.01)?pow(f,2.4):0.;gl_FragColor=vec4(c*a*.20*k,1.);\n#include <colorspace_fragment>\n}' })); s.renderOrder = 4; g.add(s); }
      if (n === 'ampoule' || n === 'flamme_bougie') { const pa = o.geometry.attributes.position, fa = new Float32Array(pa.count * 3); for (let i = 0; i < pa.count; i++) { fa[i * 3] = pa.getX(i); fa[i * 3 + 1] = pa.getY(i); fa[i * 3 + 2] = pa.getZ(i); } const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(fa, 3)).setIndex([...o.geometry.index.array]).applyMatrix4(o.matrixWorld); for (const p of composantes(geo)) halos.push([p, new THREE.Color(c), n === 'ampoule' ? .16 : .2]); }
      continue;
    }
    const d = MAT[n], lm = LM[at]; let m;
    if (d) {
      const [t, col, r, me, rel] = d; m = new THREE.MeshStandardMaterial({ color: Array.isArray(col) ? new THREE.Color(...col) : col, roughness: r, metalness: me });
      if (t) { m.map = await charge1(t + '_c'); m.normalMap = await charge1(t + '_n'); m.normalScale.setScalar(rel); if (t !== 'tapis') { m.roughnessMap = await charge1(t + '_r'); if (t === 'panneau' || t === 'brosse') m.metalnessMap = m.roughnessMap; } }
      if (n === 'plafond' ) m.normalScale.setScalar(.6);
    } else { m = o.material.clone(); m = new THREE.MeshStandardMaterial({ color: m.color, map: m.map, normalMap: m.normalMap, roughnessMap: m.roughnessMap, metalnessMap: m.metalnessMap, roughness: m.roughness ?? .7, metalness: m.metalness ?? 0, alphaTest: m.alphaTest || (m.transparent ? .4 : 0), side: m.side }); for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) { m[k].channel = 0; m[k].anisotropy = etat.g.biais; TEXTURES.add(m[k]); } }
    m.name = n; m.lightMap = lm.A; m.userData.relief = m.normalMap; if (!etat.g.relief) m.normalMap = null; m.defines.REFLETS = etat.g.reflets; const F = /^tea_/.test(n) ? ['vec3(1.75,1.28,.80)', 'vec3(.30,.13,.05)'] : nom === 'chalet' && /^(Brown|Frame|Frame_Fabric|Fringe|Paisley|Striped)$/.test(n) ? ['vec3(.62,.38,.20)', 'vec3(.42,.16,.05)'] : null; if (F) { m.defines.FIXE = F[0]; m.defines.FIXE_B = F[1]; } patch(m, lm, w); o.material = m; mats.push(m); o.matrixAutoUpdate = false;
  }
  g.add(gltf.scene);
  // panorama
  const ciel = new THREE.Mesh(new THREE.SphereGeometry(60, 64, 32, PI, PI, PI / 4, PI / 2), new THREE.MeshBasicMaterial({ map: vue, toneMapped: false, color: new THREE.Color().setScalar(w.vueExpo), side: THREE.DoubleSide })); ciel.renderOrder = 1; ciel.position.y = 1.4; g.add(ciel);
  { // uv explicites : -90..90 deg en longitude, -45..45 en latitude, centre vers -z
    const p = ciel.geometry.attributes.position, uv = ciel.geometry.attributes.uv; for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i).normalize(); uv.setXY(i, Math.atan2(v.x, -v.z) / PI + .5, Math.asin(v.y) / (PI / 2) + .5); } }
  // pluie dehors
  const [fx, fy, fz, fw, fh] = w.fenetre;
  const pluie = new THREE.Mesh(new THREE.PlaneGeometry(fw * 1.7, fh * 1.8), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: U.t, k: U.pluie }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 u;uniform float t,k;${BRUIT} float c(vec2 q,float s,float v){q.x+=q.y*.035;q.x*=s;float i=floor(q.x);float r=h11(i+s);float y=fract(q.y*(.7+r*.5)+t*v*(.8+.5*r)+r*9.);float w=smoothstep(.5,.0,abs(fract(q.x)-.5)*6.);return w*smoothstep(0.,.02,y)*smoothstep(.16,.02,y)*step(r,k*.8);} void main(){float a=c(u,150.,2.1)*.24+c(u+.3,260.,1.7)*.14;gl_FragColor=vec4(vec3(.72,.82,1.),a*k);}` })); pluie.position.set(fx, fy, fz - 1.1); pluie.renderOrder = 3; g.add(pluie); w.pluie = pluie;
  // points lumineux doux
  if (halos.length) { const geo = new THREE.BufferGeometry().setFromPoints(halos.map(h => h[0])); geo.setAttribute('color', new THREE.Float32BufferAttribute(halos.flatMap(h => h[1].toArray()), 3)); const pt = new THREE.Points(geo, new THREE.PointsMaterial({ map: halo(), size: .26, vertexColors: true, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, opacity: .55 })); pt.renderOrder = 4; g.add(pt); w.halos = pt; }
  const maj = [];
  if (nom === 'chalet') {
    const feu = new THREE.Group(); feu.position.set(-1.5, .24, -3.13); for (let i = 0; i < 4; i++) { const m = shFeu(); m.uniforms.g.value = i * 7.7; const q = new THREE.Mesh(new THREE.PlaneGeometry(.62 - .06 * i, .62 - .05 * i), m); q.position.set((i - 1.5) * .05, .29 - .02 * i, .02 * i); q.rotation.y = [0, .5, -.5, .15][i]; q.renderOrder = 4; feu.add(q); } g.add(feu);
    const N = 26, eg = new THREE.BufferGeometry(), ep = new Float32Array(N * 3); eg.setAttribute('position', new THREE.BufferAttribute(ep, 3)); const es = [...Array(N)].map((_, i) => i * .61); const et = new THREE.Points(eg, new THREE.PointsMaterial({ color: new THREE.Color(3, 1.1, .3), size: .009, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, map: halo(32) })); et.frustumCulled = false; g.add(et);
    maj.push((dt, t) => { for (let i = 0; i < N; i++) { const k = (t * .33 * (1 + (i % 5) * .15) + es[i]) % 1; ep[i * 3] = -1.5 + Math.sin(i * 12.9) * .2 + Math.sin(t * 3 + i) * .03 * k; ep[i * 3 + 1] = .3 + k * .8; ep[i * 3 + 2] = -3.08 + Math.cos(i * 7.7) * .06 + k * .05; } eg.attributes.position.needsUpdate = true; });
    const vap = new THREE.Mesh(new THREE.PlaneGeometry(.1, .2).translate(0, .1, 0), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: U.t }, vertexShader: 'varying vec2 u;void main(){u=uv;vec3 c=(modelMatrix*vec4(0,0,0,1)).xyz;vec3 d=normalize(vec3(cameraPosition.x-c.x,0.,cameraPosition.z-c.z));vec3 r=vec3(d.z,0.,-d.x);gl_Position=projectionMatrix*viewMatrix*vec4(c+r*position.x+vec3(0,position.y,0),1.);}', fragmentShader: `varying vec2 u;uniform float t;${BRUIT} void main(){vec2 p=u;p.x+=(fbm(vec2(p.y*3.-t*.5,1.))-.5)*.7*p.y;float n=fbm(vec2(p.x*7.,p.y*4.-t*.55));float a=smoothstep(.34,.0,abs(p.x-.5))*smoothstep(.38,.8,n)*smoothstep(0.,.2,p.y)*smoothstep(1.,.35,p.y);gl_FragColor=vec4(vec3(1.,.93,.85),a*.30);}` })); vap.position.set(.62, .81, -1.05); vap.renderOrder = 6; g.add(vap);
    { const the = new THREE.Mesh(new THREE.CircleGeometry(.0385, 40).rotateX(-PI / 2), new THREE.MeshStandardMaterial({ color: '#6b2f0c', roughness: .08 })); the.position.set(.62, .7995, -1.05); const om = new THREE.Mesh(new THREE.PlaneGeometry(.25, .25).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ map: ombreDouce(), color: '#000', transparent: true, opacity: .62, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); om.material.blending = THREE.NormalBlending; om.position.set(.628, .7516, -1.044); om.renderOrder = 2; g.add(the, om); }
    maj.push((dt, t) => { U.uB.value = etat.ambiance * (1 + .10 * Math.sin(t * 9.1) * Math.sin(t * 3.7) + .09 * Math.sin(t * 17.3 + 2) + .06 * Math.sin(t * 5.1)); });
  } else {
    maj.push((dt, t) => { U.uB.value = etat.ambiance; });
    const N = 90, gp = new Float32Array(N * 3), gc = new Float32Array(N * 3), gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(gp, 3)); gg.setAttribute('color', new THREE.BufferAttribute(gc, 3)); const R = i => { const x = Math.sin(i * 91.7) * 43758.5; return x - Math.floor(x); };
    for (let i = 0; i < N; i++) new THREE.Color(['#ff5d5d', '#dff6ff', '#ffb45a'][i % 3]).multiplyScalar(1.4).toArray(gc, i * 3);
    const tr = new THREE.Points(gg, new THREE.PointsMaterial({ size: .55, map: halo(64), vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); tr.frustumCulled = false; g.add(tr);
    maj.push((dt, t) => { for (let i = 0; i < N; i++) { const l = i % 6, s = l % 2 ? 1 : -1, x = (((R(i) * 90 + s * t * (2 + l * .5)) % 90) + 90) % 90 - 45; gp[i * 3] = x; gp[i * 3 + 1] = -13 + l * 3.6 + R(i + 9) * .5 + x * (.03 * (l - 2)); gp[i * 3 + 2] = -38 - l * 2; } gg.attributes.position.needsUpdate = true; });
  }
  w.groupe = g; w.mats = mats; w.ecrans = ecrans; w.maj = maj; w.verre = verre; reglerMonde(w);
  return cache[nom] = w;
}
export function reflets(w, renderer, scene) { // reflets de la piece, calcules une fois
  const rt = new THREE.WebGLCubeRenderTarget(Q.env, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), cam = new THREE.CubeCamera(.05, 100, rt); cam.position.copy(w.centre);
  const s = new THREE.Scene(); s.background = new THREE.Color(w.fond); const parent = w.groupe.parent, vu = w.groupe.visible, tm = renderer.toneMapping, xr = renderer.xr.enabled; w.groupe.visible = true; s.add(w.groupe); renderer.toneMapping = THREE.NoToneMapping; renderer.xr.enabled = false; if (w.verre) w.verre.visible = false;
  cam.update(renderer, s); const pm = new THREE.PMREMGenerator(renderer), e = pm.fromCubemap(rt.texture).texture; if (w.verre) { w.verre.visible = etat.g.vitre > 0; w.verre.material.uniforms.env.value = rt.texture; }
  renderer.toneMapping = tm; renderer.xr.enabled = xr; (parent || scene).add(w.groupe); w.groupe.visible = vu; w.env = e; w.cube.value = rt.texture; for (const m of w.mats) { m.envMap = e; m.envMapIntensity = 1; m.needsUpdate = true; } pm.dispose(); return e;
}
export function majMonde(w, dt, t) { U.t.value = t; U.uA.value = amorti(U.uA.value, etat.lampes, 4, dt); U.pluie.value = amorti(U.pluie.value, etat.pluie, 3, dt); for (const f of w.maj) f(dt, t); if (w.halos) w.halos.material.opacity = .55 * Math.min(1, etat.lampes); }

export function reglerMonde(w) { // applique les reglages graphiques ; rend vrai si des matieres sont a recalculer
  const g = etat.g; let neuf = false; for (const m of w.mats) { const n = g.relief ? m.userData.relief : null; if (m.defines.REFLETS === g.reflets && m.normalMap === n) continue; m.defines.REFLETS = g.reflets; m.normalMap = n; m.needsUpdate = neuf = true; }
  if (w.verre) { w.verre.visible = g.vitre > 0; const d = w.verre.material.defines, l = g.vitre < 2; if (!!d.LEGER !== l) { if (l) d.LEGER = 1; else delete d.LEGER; w.verre.material.needsUpdate = neuf = true; } } if (w.pluie) w.pluie.visible = g.vitre > 0; return neuf;
}
export function reglerBiais(renderer) { // netteté des matieres vues de biais, sans renvoyer les images au casque
  const gl = renderer.getContext(), x = gl.getExtension('EXT_texture_filter_anisotropic'), n = Math.min(etat.g.biais, renderer.capabilities.getMaxAnisotropy()); for (const t of TEXTURES) { t.anisotropy = n; const w = renderer.properties.get(t).__webglTexture; if (!x || !w) continue; renderer.state.activeTexture(gl.TEXTURE0); renderer.state.bindTexture(gl.TEXTURE_2D, w); gl.texParameterf(gl.TEXTURE_2D, x.TEXTURE_MAX_ANISOTROPY_EXT, n); } renderer.state.unbindTexture();
}
