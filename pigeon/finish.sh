#!/bin/bash
# one run does it all: collect frames, count, assemble 4 versions, measure, contact sheet, viewing copies.   bash finish.sh [NPROF]
# exit 3 = frames are missing (list in /tmp/fin/missing.txt), nothing assembled
N=${1:-66}; F=/tmp/fin; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(dirname "$HERE"); URL=$(git -C "$REPO" remote get-url origin); mkdir -p $F/he $F/enx $F/en; cd "$HERE"
python3 -c "import cv2" 2>/dev/null || python3 -m pip install -q opencv-python-headless
get(){ # branch prefix, target
  git ls-remote "$URL" "refs/heads/$1-*" | awk '{print $2}' | sed 's#refs/heads/##' | xargs -P 6 -I{} sh -c "d=$F/b_{}; [ -d \$d/.git ] || git clone -q --depth 1 -b {} $URL \$d; cp -u \$d/*.jpg $2/"; }
get pigeon-full $F/he; get pigeon-en $F/enx
python3 - <<'P'
import glob, os
from PIL import Image
F = '/tmp/fin'; have = {os.path.basename(p)[1:-4] for p in glob.glob(F + '/he/f*.jpg')}; need = [f'{i:04d}' for i in range(1815)] + [str(i) for i in range(89910, 90000)]; miss = [x for x in need if x not in have]
bad = []
for p in glob.glob(F + '/he/f*.jpg') + glob.glob(F + '/enx/f*.jpg'):
    try:
        im = Image.open(p); im.draft('RGB', (135, 240)); a = im.convert('L').resize((9, 16)); assert Image.open(p).size == (1080, 1920) and max(a.getdata()) > 4
    except Exception: bad.append(p)
en = len(glob.glob(F + '/enx/f*.jpg')); open(F + '/missing.txt', 'w').write('\n'.join(miss + bad)); print('he', len(have), 'missing', len(miss), miss[:5], 'bad', len(bad), 'en', en); raise SystemExit(3 if miss or bad else 0)
P
[ $? = 0 ] || exit 3
cp -ln $F/he/*.jpg $F/en/ 2>/dev/null; cp -f --remove-destination $F/enx/*.jpg $F/en/ 2>/dev/null
export NPROF=$N OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 compose.py $F/he $F/HE.mp4 60.52 > $F/HE.log 2>&1 &
TRIAL=1 python3 compose.py $F/he $F/HE_trial.mp4 60.52 > $F/HE_trial.log 2>&1 &
NPROF= EN=1 python3 compose.py $F/en $F/EN.mp4 60.52 > $F/EN.log 2>&1 &
NPROF= EN=1 TRIAL=1 python3 compose.py $F/en $F/EN_trial.mp4 60.52 > $F/EN_trial.log 2>&1 &
wait
for v in HE HE_trial EN EN_trial; do
  echo "== $v $(ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate,nb_frames -show_entries format=duration,size -of csv=p=0 $F/$v.mp4 | tr '\n' ' ')"
  ffmpeg -hide_banner -nostats -i $F/$v.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tail -2 | tr '\n' ' '; echo
  ffmpeg -v error -y -i $F/$v.mp4 -c:v libx264 -preset slow -b:v 3500k -maxrate 6M -bufsize 9M -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $F/${v}_view.mp4
  ffmpeg -v error -y -i $F/$v.mp4 -vf "fps=1/2,scale=216:-1,tile=11x3" -frames:v 1 $F/${v}_sheet.jpg
done; ls -la $F/*.mp4 | awk '{print $5, $9}'
