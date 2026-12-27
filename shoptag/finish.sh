#!/bin/bash
# frames of branch shoptag-frames-full -> Hebrew, trial, English, YouTube and viewing copies.   bash finish.sh
set -e; D=$(cd $(dirname $0); pwd); P=/mnt/project-files; FR=/tmp/stfr; O="$P/shop-tag/סרטון סופי"; E=$P/english/shop-tag; mkdir -p "$O" $E /tmp/stout
if [ ! -f $FR/.done ]; then rm -rf $FR; mkdir -p $FR; cd $D/..; git fetch -q --depth 1 origin shoptag-frames-full; git archive FETCH_HEAD | tar -x -C $FR; touch $FR/.done; fi
echo frames $(ls $FR | grep -c '^f'); cd $D
python3 compose.py $FR /tmp/stout/he.mp4 | grep -v '^done'
STRIAL=1 python3 compose.py $FR /tmp/stout/tr.mp4 | grep -v '^done'
CLEAN=1 python3 compose.py $FR $E/clean_sfx.mp4 | grep -v '^done'
CV="import sys;sys.path.insert(0,'$P/covers');import make_cover_center as m"
python3 -c "$CV;m.make('$FR/f0036.jpg','למה השער בחנות','מצפצף עליכם?','$P/shop-tag/שער-אחיד.jpg')"
python3 -c "$CV;m.make('$FR/f0036.jpg','למה השער בחנות','מצפצף עליכם?','/tmp/stout/c_he.jpg')"
python3 -c "$CV;m.make('$FR/f0036.jpg','Why does the gate','beep at you?','/tmp/stout/c_en.jpg')"
python3 -c "$CV;m.prepend_cover('/tmp/stout/c_he.jpg','/tmp/stout/he.mp4','$O/למה השער מצפצף.mp4');m.prepend_cover('/tmp/stout/c_he.jpg','/tmp/stout/tr.mp4','$O/טרייל-הוק-שונה.mp4')"
cd $E && python3 $P/english/make_english.py spec.json | tail -3 && python3 -c "$CV;m.prepend_cover('/tmp/stout/c_en.jpg','Why-the-store-gate-beeps-EN.mp4','/tmp/stout/en.mp4')" && mv /tmp/stout/en.mp4 Why-the-store-gate-beeps-EN.mp4
U=$P/uploads/28.12; mkdir -p $U "$P/shop-tag/לצפייה"
yt() { ffmpeg -v error -y -i "$1" -c:v libx264 -b:v 7500k -pass 1 -passlogfile /tmp/stout/p -an -f mp4 /dev/null && ffmpeg -v error -y -i "$1" -c:v libx264 -b:v 7500k -pass 2 -passlogfile /tmp/stout/p -c:a aac -b:a 192k -movflags +faststart "$2"; }
yt "$O/למה השער מצפצף.mp4" "$U/יוטיוב - למה השער מצפצף.mp4"; yt $E/Why-the-store-gate-beeps-EN.mp4 "$U/YouTube - Why-the-store-gate-beeps-EN.mp4"
ffmpeg -v error -y -i "$O/למה השער מצפצף.mp4" -c:v libx264 -b:v 3400k -c:a aac -b:a 128k "$P/shop-tag/לצפייה/למה השער מצפצף - לצפייה.mp4"
ls -la "$O" $U $E | grep mp4
