cd /home/claude/bunker3d/tpaste; python3 sound.py /tmp/s1.wav; EN=1 python3 sound.py /tmp/s2.wav; O=/mnt/user-data/outputs; A="-c:v copy -c:a aac -b:a 192k -movflags +faststart"
ffmpeg -y -v error -i /tmp/tp2_yt.mp4 -i /tmp/s1.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest /tmp/tp3_yt.mp4
ffmpeg -y -v error -i /tmp/tp2_tt.mp4 -i /tmp/s1.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest /tmp/tp3_tt.mp4
cd ..; python3 ascent/endcard.py /tmp/tp3_tt.mp4 smart comment /tmp/tp3_ig.mp4 1 >/dev/null
ffmpeg -y -v error -i /tmp/tp2_en.mp4 -i /tmp/s2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest /tmp/tp3_en.mp4
X="-c:v libx264 -crf 22 -maxrate 6000k -bufsize 10M -movflags +faststart"
for v in ig tt yt en; do ffmpeg -y -v error -i /tmp/tp3_$v.mp4 $X -c:a copy $O/toothpaste_v3_$v.mp4; sync $O/toothpaste_v3_$v.mp4; echo $v $(ffprobe -v error -show_entries format=duration -of csv=p=0 $O/toothpaste_v3_$v.mp4) $(ffmpeg -i $O/toothpaste_v3_$v.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E " I:|Peak:" | tr '\n' ' '); done; sha256sum $O/toothpaste_v3_{ig,tt,en}.mp4
