#!/bin/bash
# one-step 10 s sample: fetch the render branch, compose narration+captions, frame sheet, checks.
# usage: tools/sample.sh <topic dir> <compose.py> <branch> <outdir> [secs=10]
set -e; T=$1; CP=$2; BR=$3; OD=$4; SEC=${5:-10}; R=$(cd "$(dirname "$0")/.." && pwd)
W=$(mktemp -d); git -C $W init -q; git -C $W fetch -q --depth 1 https://github.com/levimtrenk-jpg/bunker3d $BR; git -C $W checkout -q FETCH_HEAD
echo "held frames: $(cat $W/held.txt 2>/dev/null | wc -w)"; mkdir -p "$OD"
(cd $R/$T && python3 $CP $W/clean.mp4 "$OD/דוגמה-10-שניות.mp4" $SEC 2>&1 | tail -2)
V="$OD/דוגמה-10-שניות.mp4"; ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of csv=p=0 "$V"
ffmpeg -v error -y -i "$V" -vf "fps=1.2,scale=360:-1,tile=6x2" -frames:v 1 "$OD/דוגמה-10-שניות-פריימים.jpg"
ffmpeg -hide_banner -i "$V" -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input Integrated|Input True Peak" || true
