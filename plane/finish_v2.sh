# collect both halves (line A + line B), check none is missing, make the three versions and light copies to send
set -e; F=/tmp/pv2; rm -rf $F; mkdir -p $F; cd /home/claude/bunker3d
git fetch -q origin plane-v2full && git archive FETCH_HEAD | tar -x -C $F
cd /home/claude/film2; for g in $(seq 0 19); do git fetch -q origin rf-plv2-$g && git archive FETCH_HEAD | tar -x -C $F || echo "no part $g"; done
cd /home/claude/bunker3d; python3 -c "
import glob; h={int(f[-8:-4]) for f in glob.glob('$F/f*.jpg')}; m=[i for i in range(1379) if i not in h]; print('missing',len(m),m[:20]); assert not m"
git pull -q --rebase origin main; python3 common/voice_en.py plane 1.10
for v in ig tt yt en; do if [ $v = en ]; then EN=1 python3 -I plane/compose.py $F /tmp/plane2_en.mp4 yt; else python3 -I plane/compose.py $F /tmp/plane2_$v.mp4 $v; fi; ffmpeg -y -v error -i /tmp/plane2_$v.mp4 -c:v libx264 -crf 24 -maxrate 4300k -bufsize 8M -c:a copy -movflags +faststart /mnt/user-data/outputs/plane_$v.mp4; done
ls -l /mnt/user-data/outputs/plane_??.mp4
