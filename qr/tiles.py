# motion check: python3 tiles.py DIR OUT COLS FROM TO
import sys, glob, re
from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + '/f*.png')); a, b = int(sys.argv[4]), int(sys.argv[5]); F = [f for f in F if a <= int(re.findall(r'f(\d+)', f)[-1]) <= b]; C = int(sys.argv[3]); W, H = 150, 267; S = Image.new('RGB', (C * W, -(-len(F) // C) * H))
for i, f in enumerate(F): S.paste(Image.open(f).convert('RGB').resize((W, H)), (i % C * W, i // C * H)); ImageDraw.Draw(S).text((i % C * W + 3, i // C * H + 2), re.findall(r'f(\d+)', f)[-1], fill='yellow')
S.save(sys.argv[2], quality=90)
