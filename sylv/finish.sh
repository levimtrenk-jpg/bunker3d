# Hebrew + English masters of the Sylvester film.  frames: line A sylv-full (0-699), line B rf-syl-* (700-), English labels sylv-en
F=/tmp/syv; rm -rf $F ${F}en; mkdir -p $F ${F}en; cd /home/claude/bunker3d; git pull -q --rebase origin main
git fetch -q origin sylv-full && git archive FETCH_HEAD | tar -x -C $F
git fetch -q origin sylv-full2 2>/dev/null && git archive FETCH_HEAD | tar -x -C $F
cd /home/claude/film2; for g in $(seq 0 19); do git fetch -q origin rf-syl-$g 2>/dev/null && git archive FETCH_HEAD | tar -x -C $F; done
cd /home/claude/bunker3d; python3 -c "
import glob; h={int(f[-8:-4]) for f in glob.glob('$F/f*.jpg')}; m=[i for i in range(1401) if i not in h]; print('missing',len(m),m[:20]); assert not m" || exit 1
for v in ig tt yt; do python3 -I sylv/compose.py $F /tmp/sylv_$v.mp4 $v; done
git fetch -q origin sylv-en && cp $F/*.jpg ${F}en/ && git archive FETCH_HEAD | tar -x -C ${F}en && python3 common/voice_en.py sylv 1.10 && EN=1 python3 -I sylv/compose.py ${F}en /tmp/sylv_en.mp4 yt
for v in ig tt yt en; do ffmpeg -y -v error -i /tmp/sylv_$v.mp4 -c:v libx264 -crf 23 -maxrate 5000k -bufsize 9M -c:a copy -movflags +faststart /mnt/user-data/outputs/sylvester_$v.mp4; done; ls -l /mnt/user-data/outputs/sylvester_*
