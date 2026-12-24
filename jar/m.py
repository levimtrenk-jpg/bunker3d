# side by side: m.py OUT a.png b.png ...
import sys; from PIL import Image
a = [Image.open(f).convert('RGB') for f in sys.argv[2:]]; h = min(x.height for x in a); a = [x.resize((x.width * h // x.height, h)) for x in a]; w = Image.new('RGB', (sum(x.width for x in a), h)); p = 0
for x in a: w.paste(x, (p, 0)); p += x.width
w.save(sys.argv[1])
