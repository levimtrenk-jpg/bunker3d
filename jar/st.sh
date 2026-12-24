#!/bin/bash
# all stills, two at a time: st.sh OUT WIDTH SAMPLES "list"
cd $(dirname $0); printf '%s\n' $4 | xargs -P 2 -I{} sh -c "timeout 600 python3 film.py $1 $2 $3 0/1 {} still 2>&1 | grep 'Err\|rror\|[0-9]s$'"
