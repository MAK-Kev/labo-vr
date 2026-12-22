#!/bin/sh
# Textures au format natif du casque (ASTC via Basis/KTX2) + modeles _c pour le casque seul
cd /home/claude/av; export LD_LIBRARY_PATH=/tmp/ktx/d/usr/lib PATH=/tmp/ktx/d/usr/bin:$PATH; G=node_modules/.bin/gltf-transform; P=/tmp/kpng; rm -rf $P; mkdir -p $P
python3 - <<'P'
from PIL import Image
import glob,os
b='/home/claude/av/app/public/'
for f in sorted(glob.glob(b+'tex/*.webp')+glob.glob(b+'mondes/*_[ab][AB].webp')+glob.glob(b+'mondes/*_g.webp')):
    n=os.path.basename(f)[:-5]; im=Image.open(f).convert('RGB')
    if n.endswith('_g'): im=im.transpose(Image.FLIP_TOP_BOTTOM)
    im.save(f'/tmp/kpng/{n}.png',compress_level=1)
P
T="toktx --t2 --encode uastc --zcmp 19 --genmipmap"
for f in $P/*.png; do n=$(basename $f .png); case $n in
 *_c) $T --uastc_quality 2 --uastc_rdo_l 1 --assign_oetf srgb app/public/tex/$n.ktx2 $f;;
 *_n) $T --uastc_quality 2 --uastc_rdo_l .6 --assign_oetf linear --normalize app/public/tex/$n.ktx2 $f;;
 *_r) $T --uastc_quality 1 --uastc_rdo_l 1 --assign_oetf linear app/public/tex/$n.ktx2 $f;;
 *) $T --uastc_quality 2 --uastc_rdo_l .5 --assign_oetf srgb app/public/mondes/$n.ktx2 $f;; esac; done
for m in atelier chalet; do $G resize out/$m.glb /tmp/ka.glb --width 1024 --height 1024 >/dev/null; $G png /tmp/ka.glb /tmp/kb.glb --formats '*' >/dev/null; $G uastc /tmp/kb.glb /tmp/kc.glb --level 2 --rdo --rdo-lambda 1 --zstd 19 >/dev/null; $G meshopt /tmp/kc.glb app/public/mondes/${m}_c.glb --level medium --texture-compress false >/dev/null 2>&1 || $G meshopt /tmp/kc.glb app/public/mondes/${m}_c.glb --level medium; done
$G palette out/zeus.glb /tmp/kz1.glb --min 2 >/dev/null; $G join /tmp/kz1.glb /tmp/kz2.glb --keepMeshes true >/dev/null; $G weld /tmp/kz2.glb /tmp/kz3.glb >/dev/null; $G simplify /tmp/kz3.glb /tmp/kz4.glb --ratio 0.42 --error 0.0011 >/dev/null; $G meshopt /tmp/kz4.glb app/public/modeles/zeus_c.glb --level medium >/dev/null
# coques de fourrure : meme forme, bien moins de triangles, car elles sont dessinees jusqu'a 11 fois
$G simplify /tmp/kz3.glb /tmp/kz5.glb --ratio 0.2 --error 0.0018 >/dev/null; $G meshopt /tmp/kz5.glb app/public/modeles/zeus_poil.glb --level medium >/dev/null
echo FINI; ls /tmp/ktxfini >/dev/null 2>&1
