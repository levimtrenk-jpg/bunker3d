# frames of both lines -> the four versions.  line A: marble-v1 (0-779), line B: rf-mrb-* (780-), fixes: marble-fix
F=/tmp/mrb; rm -rf $F; mkdir -p $F; O=/mnt/user-data/outputs; cd /home/claude/bunker3d
git fetch -q origin marble-v1 && git archive FETCH_HEAD | tar -x -C $F
cd /home/claude/film2; for g in $(seq 0 19); do git fetch -q origin rf-mrb-$g && git archive FETCH_HEAD | tar -x -C $F || echo "no part $g"; done
cd /home/claude/bunker3d; git fetch -q origin marble-fix 2>/dev/null && git archive FETCH_HEAD | tar -x -C $F
python3 -c "
import glob; h={int(f[-8:-4]) for f in glob.glob('$F/f*.jpg')}; m=[i for i in range(1579) if i not in h]; print('missing',len(m),m[:40]); assert not m" || exit 1
[ "$1" = check ] && exit 0
for v in ig tt yt; do python3 -I marble/compose.py $F /tmp/mr_$v.mp4 $v | tail -1 & done; EN=1 python3 -I marble/compose.py $F /tmp/mr_en.mp4 yt | tail -1 & wait
for v in ig tt yt en; do test -s /tmp/mr_$v.mp4 && ffmpeg -y -v error -i /tmp/mr_$v.mp4 -c:v libx264 -crf 22 -maxrate 6000k -bufsize 10M -c:a copy -movflags +faststart $O/marbles_$v.mp4; done; ls -l $O/marbles_*
