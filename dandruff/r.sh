#!/bin/bash
# r.sh OUT.png SHOT T[,T2..] [RES] [SMP]
D=$(dirname $0); case $2 in shirt|head|lift|wash) S=scenes_h.py;; gland|acid|split|layers|clump|flake|rinse|home) S=scenes2.py;; *) S=scenes.py;; esac
SHOT=$2 T=$3 RES=${4:-40} SMP=${5:-14} OUT=$1 timeout ${TMO:-175} python3 $D/$S 2>&1 | grep -vE "^Fra|Saved|Deprec|use_nodes|importing|^$" | tail -12
