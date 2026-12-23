#!/bin/bash
# r.sh out SHOT T [RES] [SMP]
SHOT=$2 T=$3 RES=${4:-40} SMP=${5:-16} OUT=$1 timeout 170 python3 $(dirname $0)/scenes.py 2>&1 | grep -v "^Fra\|Saved\|Deprec\|worlds.new" | tail -8
