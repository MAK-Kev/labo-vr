import * as THREE from 'three';
import { etat, garder, emettre } from './base.js';
import { fx } from './son.js';
// « Ma vraie pièce » : poser le modèle sur un vrai meuble, garder sa place d'une visite à l'autre
const V = () => new THREE.Vector3(), delai = (p, ms) => Promise.race([p, new Promise((_, ko) => setTimeout(() => ko(new Error('trop long')), ms))]);
export const P = { s: null, vise: false, sources: [], touche: null, ancre: null, pose: null, dispo: false, attend: null };
let r = null, rig = null, rappel = null;
const g = new THREE.Group(); g.visible = false; { const m = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .95, toneMapped: false, depthTest: false, side: THREE.DoubleSide }); const a = new THREE.Mesh(new THREE.RingGeometry(.125, .135, 64).rotateX(-Math.PI / 2), m), b = new THREE.Mesh(new THREE.CircleGeometry(.006, 24).rotateX(-Math.PI / 2), m); a.renderOrder = b.renderOrder = 40; a.raycast = b.raycast = () => {}; g.add(a, b); g.mat = m; }
export function preparer(renderer, monture, scene, quandPose) { r = renderer; rig = monture; rappel = quandPose; scene.add(g); }
const poser = (m, tour) => { P.pose = { p: V().setFromMatrixPosition(m), tour }; rappel(P.pose); };
export async function debut(s) { // seulement dans une session « vraie pièce »
  P.s = s; P.dispo = !!s.requestHitTestSource && (!s.enabledFeatures || s.enabledFeatures.includes('hit-test')); P.pose = null; P.ancre = null; const id = etat.ancre?.id;
  if (id && s.restorePersistentAnchor) try { const a = await delai(s.restorePersistentAnchor(id), 8000); if (P.s === s && etat.ancre?.id === id && !P.pose) P.ancre = { a, tour: etat.ancre.tour || 0 }; } catch (e) { if (e.message !== 'trop long') { etat.ancre = null; garder(); } }
}
export function fin() { arreter(); P.s = null; P.attend = null; P.pose = null; P.ancre = null; P.dispo = false; }
export function arreter() { P.vise = false; g.visible = false; for (const x of P.sources) try { x.h.cancel(); } catch {} P.sources = []; P.touche = null; }
export async function viser(entrees) { if (!P.dispo) return false; arreter(); P.vise = true; const s = P.s; for (const p of entrees) if (p.src?.targetRaySpace) try { const h = await s.requestHitTestSource({ space: p.src.targetRaySpace }); if (P.vise && P.s === s) P.sources.push({ h, p }); else h.cancel(); } catch {} return P.sources.length > 0; }
export function oublier() { const id = etat.ancre?.id; etat.ancre = null; garder(); if (id && P.s?.deletePersistentAnchor) P.s.deletePersistentAnchor(id).catch(() => {}); try { P.ancre?.a.delete?.(); } catch {} P.ancre = null; }
export function valider(p, tete) { // un pincement ou une gâchette pose le modèle sur la surface visée
  if (!P.vise) return false; const t = P.touches?.get(p); if (!t) return true; if (!t.plat) { emettre('noteXR', 'Vise une surface à plat : bureau, table ou sol.'); return true; }
  const pos = V().setFromMatrixPosition(t.m), tour = Math.atan2(tete.x - pos.x, tete.z - pos.z), brut = tour - new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromRotationMatrix(rig.matrixWorld), 'YXZ').y; oublier(); poser(t.m, tour); arreter(); fx.pose();
  const l = new THREE.Matrix4().copy(rig.matrixWorld).invert().multiply(new THREE.Matrix4().makeTranslation(pos)); P.attend = { p: V().setFromMatrixPosition(l), tour: brut }; return true; // l'ancre ne peut se creer que pendant une image
}
async function ancrer(frame, { p, tour }) { const s = P.s; try { const a = await frame.createAnchor?.(new XRRigidTransform({ x: p.x, y: p.y, z: p.z }), r.xr.getReferenceSpace()); if (!a || P.s !== s) return; P.ancre = { a, tour }; if (a.requestPersistentHandle) { etat.ancre = { id: await a.requestPersistentHandle(), tour }; garder(); emettre('noteXR', 'Posé. Il sera au même endroit à ta prochaine visite.'); } } catch (e) { console.warn('ancre : ' + e.message); } }
export function maj(frame, reel, tete) {
  if (!P.s || !frame) return; const ref = r.xr.getReferenceSpace(); g.visible = false; if (P.attend) { const d = P.attend; P.attend = null; ancrer(frame, d); }
  if (P.vise) { P.touches = new Map(); for (const x of P.sources) { let h; try { h = frame.getHitTestResults(x.h)[0]; } catch { continue; } const o = h?.getPose(ref); if (!o) continue; const m = new THREE.Matrix4().fromArray(o.transform.matrix).premultiply(rig.matrixWorld), n = V().setFromMatrixColumn(m, 1).normalize(), t = { m, r: h, plat: n.y > .8 }; P.touches.set(x.p, t); if (reel) { g.visible = true; g.position.setFromMatrixPosition(m); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); g.mat.color.set(t.plat ? '#3dffa5' : '#ff6b5a'); } } }
  if (P.ancre && reel && !P.vise) { let o; try { o = frame.getPose(P.ancre.a.anchorSpace, ref); } catch {} if (o) { const m = new THREE.Matrix4().fromArray(o.transform.matrix).premultiply(rig.matrixWorld), p = V().setFromMatrixPosition(m); if (P.pose ? P.pose.p.distanceTo(p) > .015 : p.distanceTo(tete) < 4) poser(m, P.ancre.tour + new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromRotationMatrix(rig.matrixWorld), 'YXZ').y); } }
}
