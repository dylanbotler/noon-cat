#!/bin/bash
# try.sh WIDTH SAMPLES OUTDIR MONTH...
w=$1; s=$2; o=$3; shift 3; mkdir -p $o
for m in "$@"; do ~/tools/blender/blender -b --python make/room.py -- $m $o/$m.png $w $s 2>&1 | grep -E 'Error|line|REACH|Saved|Time:' ; done
