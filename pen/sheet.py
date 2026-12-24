# quick contact sheet of a folder of stills: python3 sheet.py DIR OUT COLS HEIGHT
import sys, glob, os
from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + '/*.png')); C, H = int(sys.argv[3]), int(sys.argv[4]); W = H * 9 // 16; S = Image.new('RGB', (C * W, -(-len(F) // C) * H))
for i, f in enumerate(F): S.paste(Image.open(f).convert('RGB').resize((W, H), 3), (i % C * W, i // C * H)); ImageDraw.Draw(S).text((i % C * W + 6, i // C * H + 4), os.path.basename(f)[:-4], fill='white')
S.save(sys.argv[2], quality=92)
