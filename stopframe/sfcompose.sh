#!/bin/bash
# sfcompose.sh FRAMES_DIR OUT.mp4 [TOPTEXT]  -> overlays + sound + 30fps CFR encode + green-frame check
set -e
FR="$1"; OUT="$2"; TOP="${3:-רק 1% מצליחים}"; NN=${NN:-92}; NF=${NF:-150}; DUR=$(python3 -c "print($NF/30)")
HERE=$(cd "$(dirname "$0")" && pwd); FONT=/home/user/fonts/rubik-all.ttf; SFX=$HERE/../sfxlib
W=$(mktemp -d)
for i in $(seq 0 $((NF-1))); do
  n=$(printf %04d $i); k=plain
  case $i in $((NN-3))) k=E3;; $((NN-2))) k=E2;; $((NN-1))) k=N-1;; $NN) k=N;; $((NN+1))) k=N+1;; $((NN+2))) k=L2;; $((NN+3))) k=L3;; esac
  TOPTEXT="$TOP" python3 "$HERE/sfover.py" "$FR/f$n.png" "$W/o$n.jpg" $k $FONT
done
# sound: hum bed, click at f11, spring+whoosh at f38, plate at f76, small bounce at f84
SPD=${SPD:-1}
ROT=${ROT:-0}
ms(){ python3 -c "d=$NF/30; print(int(((($1/30/$SPD)-$ROT/30)%d)*1000))"; }
ffmpeg -v error -y \
 -f lavfi -t $DUR -i "anoisesrc=color=brown:amplitude=0.05,lowpass=f=300,volume=0.6" \
 -f lavfi -t $DUR -i "sine=f=100:sample_rate=48000,volume=0.02" \
 -i $SFX/click.mp3 -i $SFX/cc0/oga/spring_04.mp3 -i ${WRISE:-$SFX/whoosh.mp3} -i $SFX/whoosh-short.mp3 -i $SFX/cc0/oga/dishes_02.mp3 -i $SFX/cc0/oga/dishes_02.mp3 \
 -filter_complex "[0][1]amix=2:normalize=0,afade=t=out:st=0.55:d=0.15[bed];\
[2]silenceremove=start_periods=1:start_threshold=-40dB,adelay=$(ms 19)|$(ms 19),volume=0.9[c];\
[3]silenceremove=start_periods=1:start_threshold=-40dB,adelay=$(ms 20)|$(ms 20),volume=0.9[s];\
[4]silenceremove=start_periods=1:start_threshold=-40dB,adelay=$(ms 21)|$(ms 21),volume=0.8[w];\
[5]silenceremove=start_periods=1:start_threshold=-40dB,adelay=$(ms 67)|$(ms 67),volume=0.7[w2];\
[6]silenceremove=start_periods=1:start_threshold=-40dB,atrim=0:0.45,afade=t=out:st=0.3:d=0.15,adelay=$(ms 110)|$(ms 110),volume=0.8[p];\
[7]silenceremove=start_periods=1:start_threshold=-40dB,atrim=0:0.2,afade=t=out:st=0.1:d=0.1,adelay=$(ms 118)|$(ms 118),volume=0.35[p2];\
[bed][c][s][w][w2][p][p2]amix=7:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5,aresample=48000" \
 -t $DUR -c:a aac -b:a 192k "$W/a.m4a"
ffmpeg -v error -y -framerate 30 -i "$W/o%04d.jpg" -i "$W/a.m4a" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -r 30 -fps_mode cfr \
 -force_key_frames "expr:eq(n,$((NN-1)))+eq(n,$NN)+eq(n,$((NN+1)))" -movflags +faststart -shortest "$OUT"
# check: frame 46 must be the green one (outline green pixels), 45/47 not
for n in $((NN-2)) $((NN-1)) $NN $((NN+1)) $((NN+2)); do ffmpeg -v error -y -i "$OUT" -vf "select=eq(n\,$n)" -vsync 0 -frames:v 1 "$W/chk$n.png"; done
python3 - "$W" $NN <<'PY'
import sys
from PIL import Image
W=sys.argv[1]; N=int(sys.argv[2])
def green(p):
    im=Image.open(p).convert('RGB').resize((270,480)); return sum(1 for r,g,b in im.getdata() if g>160 and r<90 and b<120)
r={n:green(f'{W}/chk{n}.png') for n in range(N-2,N+3)}; print('green pixels',r)
assert r[N]>40 and all(r[n]<10 for n in r if n!=N), 'GREEN FRAME CHECK FAILED'
print('green frame OK at',N)
PY
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,r_frame_rate -of csv=p=0 "$OUT"
rm -rf "$W"
