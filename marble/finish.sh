# frames of both lines -> the four versions.  line A: marble-v1 (0-779), line B: rf-mrb-* (780-), fixes: marble-fix
F=/tmp/mrb; rm -rf $F; mkdir -p $F; O=/mnt/user-data/outputs; cd /home/claude/bunker3d
git fetch -q origin marble-v1 && git archive FETCH_HEAD | tar -x -C $F
cd /home/claude/film2; for g in $(seq 0 19); do git fetch -q origin rf-mrb-$g && git archive FETCH_HEAD | tar -x -C $F || echo "no part $g"; done
cd /home/claude/bunker3d; git fetch -q origin marble-fix 2>/dev/null && git archive FETCH_HEAD | tar -x -C $F
cp -n $F/f1577.jpg $F/f1578.jpg          # the very last frame was cut by rounding: held for 1/30 s
git fetch -q origin marble-fixb 2>/dev/null && git archive FETCH_HEAD | tar -x -C $F          # 446-457: the furnace walls were missing
python3 -c "
import glob; h={int(f[-8:-4]) for f in glob.glob('$F/f*.jpg')}; m=[i for i in range(1579) if i not in h]; print('missing',len(m),m[:40]); assert not m" || exit 1
[ "$1" = check ] && exit 0
nohup bash -c "python3 -I marble/compose.py $F /tmp/mr_tt.mp4 tt; python3 ascent/endcard.py /tmp/mr_tt.mp4 smart comment /tmp/mr_ig.mp4 1; EN=1 python3 -I marble/compose.py $F /tmp/mr_en.mp4 yt; python3 -I marble/compose.py $F /tmp/mr_yt.mp4 yt; echo ALLDONE" > /tmp/mrlog 2>&1 &
exit 0
