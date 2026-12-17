#!/usr/bin/env bash
# checks.sh FILM.mp4 TAG — QR decode at 160, contact sheet, faststart, stills from the encoded file
W=/home/user76/code/pastors76/brag-output/work
F=$1; T=$2; D=$W/checks/$T; mkdir -p $D
for n in 0 1 12 37 75 112 160 212 237 300 337 362 450 505 531 620; do
  ffmpeg -v error -y -i "$F" -vf "select=eq(n\,$n)" -frames:v 1 $D/e$n.png
done
echo "---- QR at frame 160 (encoded)"; ZXingReader $D/e160.png 2>&1 | grep -E "^Text|Error|No barcode" || echo "no decode"
echo "---- faststart"; python3 - "$F" <<'PY'
import sys
b = open(sys.argv[1], 'rb').read(4_000_000)
print('moov before mdat' if 0 <= b.find(b'moov') < (b.find(b'mdat') if b.find(b'mdat') >= 0 else 10**12) else 'moov NOT first')
PY
ffmpeg -v error -y -i "$F" -vf "select='not(mod(n\,33))',scale=216:-1,tile=10x2:padding=4:color=0x202020" -frames:v 1 -vsync vfr $D/contact.png
echo "contact $D/contact.png"
