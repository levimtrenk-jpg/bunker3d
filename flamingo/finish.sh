#!/bin/bash
# after the render: frames from the branches -> HE, HE trial, EN, EN trial with cover frame, YouTube (<43 MB) and viewing (<30 MB) copies.   bash finish.sh TAG [TAG2 ...]   (later tags overwrite earlier frames)
set -e; cd "$(dirname "$0")"; FR=/tmp/flfr; mkdir -p $FR; OUT=/mnt/project-files/flamingo; EN_=/mnt/project-files/english/flamingo; mkdir -p "$OUT/סרטון סופי" "$OUT/לצפייה" $EN_/view /mnt/project-files/uploads/29.12
for tag in "$@"; do for g in $(seq 0 19); do b=fl-frames-$tag-$g; git fetch -q --depth 1 origin $b 2>/dev/null && git archive FETCH_HEAD | tar -x -C $FR || echo "no $b"; done; done
ls $FR | wc -l
python3 compose.py $FR /tmp/fl_he.mp4; TRIAL=1 TL=3.2 python3 compose.py $FR /tmp/fl_he_tr.mp4; EN=1 python3 compose.py $FR /tmp/fl_en.mp4; EN=1 TRIAL=1 TL=3.4 python3 compose.py $FR /tmp/fl_en_tr.mp4
C=/mnt/project-files/covers; CF=$FR/$(ls $FR | sort | sed -n 20p)
python3 $C/make_cover_center.py $CF "פלמינגו על אוכמניות" "יהפוך לכחול?" "$OUT/שער-אחיד.jpg"; python3 $C/make_cover_center.py $CF "FLAMINGO ON BLUEBERRIES" "TURNS BLUE?" "$EN_/cover-EN.jpg"
python3 $C/make_cover_center.py $FR/$(ls $FR | sort | sed -n 700p) "רק אוכמניות" "מה יקרה לו?" "$OUT/שער-אחיד-טרייל.jpg"; python3 $C/make_cover_center.py $FR/$(ls $FR | sort | sed -n 700p) "ONLY BLUEBERRIES" "WHAT HAPPENS?" "$EN_/cover-trial-EN.jpg"
pc() { python3 -c "import sys; sys.path.insert(0,'$C'); from make_cover_center import prepend_cover; prepend_cover(*sys.argv[1:])" "$@"; }
pc "$OUT/שער-אחיד.jpg" /tmp/fl_he.mp4 "$OUT/סרטון סופי/הפלמינגו הכחול.mp4"; pc "$OUT/שער-אחיד-טרייל.jpg" /tmp/fl_he_tr.mp4 "$OUT/סרטון סופי/טרייל-הוק-שונה.mp4"
pc "$EN_/cover-EN.jpg" /tmp/fl_en.mp4 "$EN_/Blue-Flamingo-EN.mp4"; pc "$EN_/cover-trial-EN.jpg" /tmp/fl_en_tr.mp4 "$EN_/Blue-Flamingo-trial-EN.mp4"
yt() { ffmpeg -v error -y -i "$1" -c:v libx264 -b:v 7.5M -pass 1 -passlogfile /tmp/flp -preset slow -an -f mp4 /dev/null && ffmpeg -v error -y -i "$1" -c:v libx264 -b:v 7.5M -pass 2 -passlogfile /tmp/flp -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$2"; }
yt "$OUT/סרטון סופי/הפלמינגו הכחול.mp4" "/mnt/project-files/uploads/29.12/יוטיוב - הפלמינגו הכחול.mp4"; yt "$EN_/Blue-Flamingo-EN.mp4" "/mnt/project-files/uploads/29.12/YouTube - Blue-Flamingo-EN.mp4"
vw() { ffmpeg -v error -y -i "$1" -c:v libx264 -b:v 4.5M -maxrate 5M -bufsize 10M -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$2"; }
vw "$OUT/סרטון סופי/הפלמינגו הכחול.mp4" "$OUT/לצפייה/הפלמינגו הכחול - לצפייה.mp4"; vw "$OUT/סרטון סופי/טרייל-הוק-שונה.mp4" "$OUT/לצפייה/טרייל - לצפייה.mp4"; vw "$EN_/Blue-Flamingo-EN.mp4" "$EN_/view/Blue-Flamingo-EN-view.mp4"; vw "$EN_/Blue-Flamingo-trial-EN.mp4" "$EN_/view/Blue-Flamingo-trial-EN-view.mp4"
ls -la "$OUT/סרטון סופי" "$OUT/לצפייה" $EN_ $EN_/view /mnt/project-files/uploads/29.12 | grep -i "flamingo\|פלמינגו\|טרייל\|mp4"
