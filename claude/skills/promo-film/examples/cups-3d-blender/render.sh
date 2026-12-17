#!/usr/bin/env bash
# render.sh WRAPS OUTDIR SAMPLES [frames-per-shot: "s1" "s2" "s3" "s4"]
set -e
W=/home/user76/code/pastors76/brag-output/work
WR=$1; OUT=$2; SM=$3; shift 3
specs=("$@")
for s in 1 2 3 4; do
  fr=${specs[$((s-1))]}
  [ -z "$fr" ] && continue
  [ "$fr" = "-" ] && continue
  ~/.local/bin/blender -b --factory-startup -P $W/film.py -- --shot $s --wraps $WR --frames "$fr" --out "$OUT" --samples $SM 2>&1 | grep -E "^FRAME|^DONE|Error|Traceback" || true
done
