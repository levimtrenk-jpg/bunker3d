# collect both halves of the action cut and make the four versions
F=/tmp/tp2; rm -rf $F; mkdir -p $F; cd /home/claude/bunker3d
git fetch -q origin tpaste2-v2 && git archive FETCH_HEAD | tar -x -C $F
git fetch -q origin tpaste2-v2fix && git archive FETCH_HEAD | tar -x -C $F
cd /home/claude/film2; for g in $(seq 0 19); do git fetch -q origin rf-tpv2-$g && git archive FETCH_HEAD | tar -x -C $F || echo "no part $g"; done
cd /home/claude/bunker3d; python3 -c "
import glob; h={int(f[-8:-4]) for f in glob.glob('$F/f*.jpg')}; m=[i for i in range(1376) if i not in h]; print('missing',len(m),m[:20]); assert not m" || exit 1
O=/mnt/user-data/outputs; X="-c:v libx264 -crf 22 -maxrate 6000k -bufsize 10M -movflags +faststart"
python3 tpaste/compose.py $F /tmp/tp2_yt.mp4 | grep done
ffmpeg -y -v error -i /tmp/tp2_yt.mp4 -t 43.45 -c:v libx264 -crf 15 -c:a aac -b:a 192k /tmp/tp2_tt.mp4
python3 ascent/endcard.py /tmp/tp2_tt.mp4 smart comment /tmp/tp2_ig.mp4 1
for v in ig tt yt; do ffmpeg -y -v error -i /tmp/tp2_$v.mp4 $X -c:a copy $O/toothpaste_v2_$v.mp4; done
EN=1 python3 tpaste/compose.py $F /tmp/tp2_en.mp4 | grep done; ffmpeg -y -v error -i /tmp/tp2_en.mp4 $X -c:a copy $O/toothpaste_v2_en.mp4; ls -l $O/toothpaste_v2_*
