#!/bin/sh
# Fabrique les trois looks : version PC et version casque
cd /home/claude/av; for l in ${1:-nova mochi braise}; do python3 blender/looks.py $l 1.25 /tmp/look_$l && node looks.mjs $l /tmp/look_$l :100000 _c:52000; done; rm -f app/public/modeles/zeus_peau*
