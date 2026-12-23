#!/bin/sh
# Fabrique la peau lisse de Zeus : maillage fin, allege la ou c'est plat, puis range en binaire compact
cd /home/claude/av; python3 blender/peau.py ${1:-1.4} /tmp/peau.npz && python3 - <<'P'
import numpy as np
d=np.load('/tmp/peau.npz'); 
for k,t in (('p','f4'),('n','f4'),('c','f4'),('ij','u1'),('pj','f4'),('id','u1'),('t','u4')): d[k].astype(t).tofile('/tmp/peau_'+k)
P
cat > /tmp/peau.mjs <<'J'
import fs from 'node:fs'; import { createRequire } from 'node:module'; const { MeshoptSimplifier: S, MeshoptEncoder: Enc } = createRequire('/home/claude/av/x.js')('meshoptimizer'); await S.ready; await Enc.ready;
const L = (k, T) => { const b = fs.readFileSync('/tmp/peau_' + k); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
const p = L('p', Float32Array), n = L('n', Float32Array), c = L('c', Float32Array), ij = L('ij', Uint8Array), pj = L('pj', Float32Array), id = L('id', Uint8Array), t = L('t', Uint32Array), N = p.length / 3;
const at = new Float32Array(N * 7); for (let i = 0; i < N; i++) { at.set(n.subarray(i * 3, i * 3 + 3), i * 7); for (let k = 0; k < 4; k++) at[i * 7 + 3 + k] = Math.sqrt(Math.max(0, c[i * 4 + k])); }
for (const [nom, cible] of [['', 92000], ['_c', 42000]]) {
  const [ix, err] = S.simplifyWithAttributes(t, p, 3, at, 7, [.35, .35, .35, 1, 1, 1, .5], null, cible * 3, .02, []); const [re, nb] = Enc.reorderMesh(ix, true, true), I = new Uint32Array(ix.length), un = new Uint32Array(nb); for (let i = 0; i < ix.length; i++) I[i] = ix[i]; for (let i = 0; i < re.length; i++) if (re[i] !== 0xffffffff) un[re[i]] = i;
  const P = new Uint16Array(nb * 4), No = new Int8Array(nb * 4), C = new Uint16Array(nb * 4), J = new Uint8Array(nb * 4), W = new Uint8Array(nb * 4); let lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < N * 3; i++) { lo[i % 3] = Math.min(lo[i % 3], p[i]); hi[i % 3] = Math.max(hi[i % 3], p[i]); }
  for (let i = 0; i < nb; i++) { const s = un[i]; for (let k = 0; k < 3; k++) { P[i * 4 + k] = Math.round((p[s * 3 + k] - lo[k]) / (hi[k] - lo[k]) * 65535); No[i * 4 + k] = Math.round(n[s * 3 + k] * 127); } P[i * 4 + 3] = id[s]; for (let k = 0; k < 4; k++) { C[i * 4 + k] = Math.round(Math.min(1, Math.max(0, c[s * 4 + k])) * 65535); J[i * 4 + k] = ij[s * 4 + k]; } let r = 255; for (let k = 3; k > 0; k--) { W[i * 4 + k] = Math.round(pj[s * 4 + k] * 255); r -= W[i * 4 + k]; } W[i * 4] = r; }
  const tete = Buffer.from(JSON.stringify({ n: nb, t: I.length, lo, hi })), h = Buffer.alloc(4 + Math.ceil(tete.length / 4) * 4, 32); h.writeUInt32LE(h.length - 4, 0); tete.copy(h, 4); const B = [P, C, No, J, W, I].map(a => Buffer.from(a.buffer)); fs.writeFileSync(`/home/claude/av/app/public/modeles/zeus_peau${nom}.bin`, Buffer.concat([h, ...B])); console.log(nom || 'pc', nb, 'points', I.length / 3, 'triangles, erreur', err.toFixed(5));
}
J
node /tmp/peau.mjs; ls -la app/public/modeles
