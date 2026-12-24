#!/bin/bash
# quick local round: r.sh "s01 s02@.5" [width] [samples]   -> /tmp/j/*.png, two shots at a time
cd $(dirname $0); mkdir -p /tmp/j; W=${2:-360}; N=${3:-20}
printf '%s\n' $1 | xargs -P 2 -I{} sh -c "timeout 400 python3 film.py /tmp/j $W $N 0/1 {} still 2>&1 | grep -v '^Fra\|Saved\|CUEW' | tail -12"
