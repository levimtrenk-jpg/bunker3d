#!/bin/bash
# everything after the render in one go:  finish.sh WORK   (frames branches -> calm -> 4 videos -> checks -> contact sheet -> viewing copies)
set -e; W=$1; cd "$(dirname "$0")"; mkdir -p $W/fr $W/calm $W/out
for t in ${TAGS:-full}; do [ -e $W/$t.ok ] || { git fetch -q --depth 1 origin pen-frames-$t; git -C .. archive FETCH_HEAD > $W/$t.tar; mkdir -p $W/$t; tar -xf $W/$t.tar -C $W/$t; touch $W/$t.ok; }; done
for f in $W/full/f*.jpg; do b=$(basename $f .jpg); n=$((10#${b#f})); [ $n -ge 700 ] && [ $n -le 811 ] || cp $f $W/fr/; done          # the old writing hand (700-811) is left out as a whole
python3 - $W <<'P'
import sys,glob,os,cv2; W=sys.argv[1]
K='/mnt/project-files/click-pen/.work'
for d in (K+'/s11lo',K+'/s11hi',K+'/s10x',W+'/hand',W+'/hand2'):
    for f in sorted(glob.glob(d+'/f*.*')):
        j=int(os.path.basename(f)[1:5])
        if not (680<=j<=811): continue
        a=cv2.imread(f)
        if a is None: print('BAD',f); continue
        if a.shape[1]!=1080: a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(f'{W}/fr/f{j:04d}.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,98])
if not os.path.exists(W+'/fr/f0700.jpg'): cv2.imwrite(W+'/fr/f0700.jpg',cv2.imread(W+'/full/f0700.jpg'))
want=[j for j in range(1469) if not (540<=j<622 or 812<=j<926)]+list(range(90000,90135)); miss=[j for j in want if not os.path.exists(f'{W}/fr/f{j:04d}.jpg')]; print('MISSING',len(miss),miss[:60])
bad=[j for j in want if j not in miss and os.path.getsize(f'{W}/fr/f{j:04d}.jpg')<60000]; print('SMALL',bad[:40]); sys.exit(1 if miss else 0)
P
python3 calm.py $W/fr $W/calm
N=${N:-66}; NPROF=$N python3 compose.py $W/calm $W/out/he.mp4; TRIAL=1 NPROF=$N python3 compose.py $W/calm $W/out/he-trial.mp4; EN=1 python3 compose.py $W/calm $W/out/en.mp4; EN=1 TRIAL=1 python3 compose.py $W/calm $W/out/en-trial.mp4
for v in he he-trial en en-trial; do f=$W/out/$v.mp4
  python3 voicecheck.py $v $f || { echo "WRONG NARRATION in $v: do not send"; exit 1; }
  echo "$v $(ffprobe -v error -select_streams v -count_packets -show_entries stream=width,height,r_frame_rate,nb_read_packets -of csv=p=0 $f) dur $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 $f) $(ffmpeg -hide_banner -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):' | tr -s ' ' | tr '\n' ' ')"
  ffmpeg -y -v error -i $f -c:v libx264 -preset slow -b:v 3400k -maxrate 5M -bufsize 8M -vf scale=1080:-2 -c:a aac -b:a 128k -movflags +faststart $W/out/$v-view.mp4
  ffmpeg -y -v error -i $f -vf "fps=1,scale=180:-1,tile=13x4" -frames:v 1 $W/out/$v-sheet.jpg; done; ls -la $W/out
