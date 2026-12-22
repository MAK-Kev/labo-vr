#!/bin/sh
# Compresse les modeles et assemble l'appli dans site/
cd /home/claude/av; G=node_modules/.bin/gltf-transform; mkdir -p app/public/modeles app/public/mondes app/public/profils app/public/polices
if [ "$1" = tout ]; then
$G palette out/zeus.glb /tmp/z1.glb --min 2 >/dev/null; $G join /tmp/z1.glb /tmp/z2.glb --keepMeshes true >/dev/null; $G meshopt /tmp/z2.glb app/public/modeles/zeus.glb --level medium >/dev/null; cp out/zeus.json app/public/modeles/
for m in atelier chalet; do $G resize out/$m.glb /tmp/a.glb --width 1024 --height 1024 >/dev/null; $G webp /tmp/a.glb /tmp/b.glb --quality 86 >/dev/null; $G meshopt /tmp/b.glb app/public/mondes/$m.glb --level medium >/dev/null; done
# versions pour le casque seul : textures au format natif
./ktx.sh
P=node_modules/@webxr-input-profiles/assets/dist/profiles; for q in generic-hand meta-quest-touch-plus meta-quest-touch-plus-v2 oculus-touch-v3 oculus-touch-v2 oculus-touch generic-trigger generic-trigger-squeeze-thumbstick; do cp -r $P/$q app/public/profils/; done
python3 - <<'P'
import json,os
b='/home/claude/av/';d=json.load(open(b+'node_modules/@webxr-input-profiles/assets/dist/profiles/profilesList.json'));json.dump({k:v for k,v in d.items() if os.path.isdir(b+'app/public/profils/'+k)},open(b+'app/public/profils/profilesList.json','w'))
P
cp node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-{400,500,600}-normal.woff2 app/public/polices/ 2>/dev/null || for w in 400 500 600; do cp node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-$w-normal.woff2 app/public/polices/; done
fi
python3 patch_three.py; mkdir -p app/public/basis; cp node_modules/three/examples/jsm/libs/basis/basis_transcoder.* app/public/basis/; rm -f app/public/*/*_m.glb app/public/mondes/*_m.webp
rm -rf site; cp -r app/public site; cp app/index.html site/; node_modules/.bin/esbuild app/src/main.js --bundle --format=esm --minify --target=es2022 --outfile=site/app.js --log-level=warning
du -sh site; ls -la site/modeles site/mondes | awk '{print $5,$9}'
