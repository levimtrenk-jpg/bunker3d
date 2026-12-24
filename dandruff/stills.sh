#!/bin/bash
# all stills, two at a time -> $1/NN_shot.png   (env RES SMP ONLY="gland acid")
O=$1; mkdir -p $O; cd $(dirname $0); export TMO=400
L="01:head:0.1 02:hook:1.5 03:shirt:1.22 04:fabric:0.9 05:lift:3.3 06:eat:2.05 07:gland:2.4 08:acid:1.8 09:split:3.0 10:layers:2.6 11:clump:2.5 12:flake:1.8 13:wash:1.0 14:rinse:1.2 15:home:1.5"
for x in $L; do IFS=: read n s t <<< $x; [ -n "$ONLY" ] && [[ " $ONLY " != *" $s "* ]] && continue; echo "$O/${n}_$s.png $s $t ${RES:-60} ${SMP:-24}"; done | xargs -P 2 -L 1 ./r.sh
