import { emettre } from './base.js';
// Les yeux de JARVIS : caméra avant du casque, seulement si la personne l'a allumée
export const vision = { flux: null, video: null, txt: '', nom: '' };
export async function allumer() {
  if (!navigator.mediaDevices?.getUserMedia) { vision.txt = 'Ce navigateur ne donne accès à aucune caméra.'; return false; }
  try {
    let f = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: 'environment' }, width: { ideal: 1280 }, height: { ideal: 960 } } });
    // le casque propose parfois l'avatar comme caméra : on préfère celles qui regardent devant
    const L = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput'), c = L.find(d => /passthrough|headset|back|environment|camera2? ?1|arri/i.test(d.label)), act = f.getVideoTracks()[0]; if (c && c.deviceId !== act.getSettings().deviceId && !/back|environment|passthrough|headset|arri/i.test(act.label)) try { const g = await navigator.mediaDevices.getUserMedia({ video: { deviceId: { exact: c.deviceId }, width: { ideal: 1280 }, height: { ideal: 960 } } }); f.getTracks().forEach(t => t.stop()); f = g; } catch {}
    eteindre(); const v = document.createElement('video'); v.muted = v.playsInline = v.autoplay = true; v.srcObject = f; await v.play(); vision.flux = f; vision.video = v; const t = f.getVideoTracks()[0]; vision.nom = t.label || 'caméra'; t.addEventListener('ended', eteindre); vision.txt = `Caméra allumée : ${vision.nom}, ${v.videoWidth} × ${v.videoHeight}. ${L.length} caméra${L.length > 1 ? 's' : ''} vue${L.length > 1 ? 's' : ''} par le navigateur.`; emettre('vision'); return true;
  } catch (e) { vision.txt = e.name === 'NotAllowedError' ? 'Accès refusé. Autorise la caméra pour ce site dans les réglages du navigateur du casque, puis réessaie.' : e.name === 'NotFoundError' ? 'Le navigateur ne voit aucune caméra.' : 'La caméra ne s’ouvre pas : ' + e.message; emettre('vision'); return false; }
}
export function eteindre() { vision.flux?.getTracks().forEach(t => t.stop()); vision.flux = vision.video = null; vision.txt = ''; emettre('vision'); }
export function photo(max = 1100) { const v = vision.video; if (!v?.videoWidth) return null; const k = Math.min(1, max / Math.max(v.videoWidth, v.videoHeight)), c = document.createElement('canvas'); c.width = v.videoWidth * k; c.height = v.videoHeight * k; c.getContext('2d').drawImage(v, 0, 0, c.width, c.height); return c.toDataURL('image/jpeg', .85); }
