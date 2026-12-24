#!/bin/bash
# stills in parallel processes: r.sh OUT W SMP "shots" [n]
cd /home/claude/bunker3d/qr; N=${5:-2}; mkdir -p $1; for k in $(seq 0 $((N-1))); do python3 film.py $1 $2 $3 $k/$N "$4" still > $1/log$k.txt 2>&1 & done; wait; grep -h "s$\|Error\|error\|line " $1/log*.txt | grep -v WARN | tail -20
