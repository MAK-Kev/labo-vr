import { etat } from './base.js';
// Tout le son est synthetise ici : aucune musique ni enregistrement externe.
let ctx, M, reverb, pistes = {}, notes, cour = null;
const bruitBuf = (s, k) => { const b = ctx.createBuffer(2, ctx.sampleRate * s, ctx.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = k ? (l + k * w) / (1 + k) : w; d[i] = k ? l * 3.2 : w; } const n = 2000; for (let i = 0; i < n; i++) { const a = i / n; d[i] = d[i] * a + d[d.length - n + i] * (1 - a); } } return b; };
const boucle = (buf, type, f, q = .7) => { const s = ctx.createBufferSource(), fl = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = buf; s.loop = true; s.loopEnd = buf.duration - .06; fl.type = type; fl.frequency.value = f; fl.Q.value = q; g.gain.value = 0; s.connect(fl).connect(g).connect(M.amb); s.start(); return g; };
export function reveiller() {
  if (ctx) { ctx.resume(); return; }
  ctx = new (window.AudioContext || window.webkitAudioContext)(); M = { out: ctx.createGain(), amb: ctx.createGain(), mus: ctx.createGain(), fx: ctx.createGain() }; const comp = ctx.createDynamicsCompressor(); for (const k of ['amb', 'mus', 'fx']) M[k].connect(M.out); M.out.connect(comp).connect(ctx.destination);
  reverb = ctx.createConvolver(); const ir = ctx.createBuffer(2, ctx.sampleRate * 3.2, ctx.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 2.6); } reverb.buffer = ir; const rg = ctx.createGain(); rg.gain.value = .5; reverb.connect(rg).connect(M.mus);
  const brun = bruitBuf(5, .02), blanc = bruitBuf(4, 0), rose = bruitBuf(6, .12);
  pistes = { pluieG: boucle(brun, 'lowpass', 900), pluieA: boucle(blanc, 'bandpass', 5200, .4), ville: boucle(brun, 'lowpass', 170), souffle: boucle(rose, 'bandpass', 420, .5), feu: boucle(brun, 'bandpass', 260, .6) };
  const h = ctx.createOscillator(), hg = ctx.createGain(); h.type = 'sine'; h.frequency.value = 100; hg.gain.value = 0; h.connect(hg).connect(M.amb); h.start(); pistes.ronfle = hg; regler(cour);
}
const vers = (g, v, s = 1.5) => g.gain.setTargetAtTime(v, ctx.currentTime, s / 3);
export function regler(monde) {
  cour = monde; if (!ctx) return; vers(M.out, etat.son, .2); vers(M.mus, etat.musique, .4); const p = etat.pluie, ch = monde === 'chalet', at = monde === 'atelier', d = ch || at ? 1 : 0;
  vers(pistes.pluieG, .5 * p * d * (ch ? 1.15 : .7)); vers(pistes.pluieA, .028 * p * d); vers(pistes.ville, at ? .5 : 0); vers(pistes.souffle, at ? .035 : ch ? .012 : 0); vers(pistes.feu, ch ? .3 : 0); vers(pistes.ronfle, at ? .010 : 0);
}
const bip = (f, d = .12, v = .12, type = 'sine', dest = M.fx, t = ctx.currentTime, f2 = f) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f2, t + d); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + d); o.connect(g).connect(dest); o.start(t); o.stop(t + d + .02); };
export const fx = {
  survol: () => ctx && bip(1900, .03, .012), clic: () => ctx && bip(760, .07, .07, 'triangle', M.fx, ctx.currentTime, 980), prise: () => ctx && bip(330, .09, .09, 'triangle', M.fx, ctx.currentTime, 520), pose: () => ctx && bip(480, .1, .08, 'triangle', M.fx, ctx.currentTime, 260), clac: () => ctx && (bip(1400, .04, .07, 'square'), bip(180, .09, .1)),
  fin: () => { if (!ctx) return; [523, 659, 784, 1047].forEach((f, i) => bip(f, 1.6, .12, 'sine', M.fx, ctx.currentTime + i * .22)); }, ecoute: () => ctx && (bip(620, .1, .07), bip(930, .14, .07, 'sine', M.fx, ctx.currentTime + .09)),
  cri: l => { if (!ctx) return; const t = ctx.currentTime, r = Math.random(); // une petite voix par look
    if (l === 'nova') { const b = 620 + r * 260; [1, 1.5, 1.26, 1.9].slice(0, 2 + (r * 3 | 0)).forEach((k, i) => bip(b * k, .085, .055, 'square', M.fx, t + i * .085, b * k * (i % 2 ? .82 : 1.22))); return; }
    if (l === 'braise') { const b = 430 + r * 90; for (let i = 0; i < 5; i++) bip(b * (1 + i * .05), .05, .06, 'triangle', M.fx, t + i * .045, b * (1.16 + i * .05)); bip(b * 1.5, .20, .06, 'triangle', M.fx, t + .24, b * 1.05); return; }
    const b = 690 + r * 170; bip(b, .10, .08, 'triangle', M.fx, t, b * 1.55); bip(b * 1.4, .17, .07, 'triangle', M.fx, t + .12, b * 1.08); },
  boop: l => { if (!ctx) return; const t = ctx.currentTime, b = l === 'nova' ? 1200 : l === 'braise' ? 760 : 1020; bip(b, .07, .08, l === 'nova' ? 'square' : 'sine', M.fx, t, b * 1.7); bip(b * 1.5, .10, .06, 'sine', M.fx, t + .08, b * 2.1); },
  pouf: k => { if (!ctx) return; const t = ctx.currentTime; bip(150, .13, .10 + .14 * k, 'sine', M.fx, t, 62); bip(420, .03, .03 + .04 * k, 'triangle', M.fx, t, 180); },
};
let rr; export function ronron(k) { if (!ctx) return; if (!rr) { const o = ctx.createOscillator(), l = ctx.createOscillator(), lg = ctx.createGain(), f = ctx.createBiquadFilter(); rr = ctx.createGain(); o.type = 'sawtooth'; o.frequency.value = 54; f.type = 'lowpass'; f.frequency.value = 260; l.frequency.value = 23; lg.gain.value = .5; const am = ctx.createGain(); am.gain.value = .5; l.connect(lg).connect(am.gain); rr.gain.value = 0; o.connect(f).connect(am).connect(rr).connect(M.fx); o.start(); l.start(); } vers(rr, .22 * k, .5); }
// petite musique d'ambiance generative
const ACC = { chalet: [[53, 57, 60, 64], [50, 53, 57, 60], [55, 58, 62, 65], [48, 52, 55, 59]], atelier: [[45, 52, 57, 59], [41, 48, 55, 57], [48, 55, 59, 62], [43, 50, 57, 59]] }; const hz = m => 440 * 2 ** ((m - 69) / 12); let tM = 0, iM = 0, tC = 0;
export function majSon(dt) {
  if (!ctx || ctx.state !== 'running' || !ACC[cour]) return; const t = ctx.currentTime;
  if (cour === 'chalet' && Math.random() < dt * 5) { const s = ctx.createBufferSource(), n = 1 + Math.random() * 5, b = ctx.createBuffer(1, 600, ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < 600; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (20 * n)); const g = ctx.createGain(); g.gain.value = .03 + .16 * Math.random() ** 3; s.buffer = b; s.playbackRate.value = .6 + Math.random(); s.connect(g).connect(M.amb); s.start(); }
  if (etat.musique < .01) return;
  if (t > tM) { const c = ACC[cour][iM++ % 4], L = 9; tM = t + L; for (const m of c) for (const de of [-4, 4]) { const o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter(); o.type = cour === 'chalet' ? 'triangle' : 'sawtooth'; o.frequency.value = hz(m); o.detune.value = de; f.type = 'lowpass'; f.frequency.setValueAtTime(300, t); f.frequency.linearRampToValueAtTime(cour === 'chalet' ? 900 : 1100, t + L * .5); f.frequency.linearRampToValueAtTime(300, t + L + 2); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(cour === 'chalet' ? .035 : .014, t + 3); g.gain.linearRampToValueAtTime(0, t + L + 2.4); o.connect(f).connect(g); g.connect(M.mus); g.connect(reverb); o.start(t); o.stop(t + L + 2.5); } }
  if (t > tC) { const c = ACC[cour][(iM + 3) % 4]; tC = t + [.75, 1.5, 1.5, 2.25, 3][Math.random() * 5 | 0]; const f = hz(c[Math.random() * 4 | 0] + 12 + (Math.random() < .3 ? 12 : 0)), g = ctx.createGain(), o = ctx.createOscillator(); o.type = 'sine'; o.frequency.value = f; g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.05, t + .02); g.gain.exponentialRampToValueAtTime(.0001, t + 2.6); o.connect(g); g.connect(M.mus); g.connect(reverb); o.start(t); o.stop(t + 2.7); }
}
