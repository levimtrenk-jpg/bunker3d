# one page with every scene and its narration line.  python3 board.py OUT.jpg DIR [DIR2 ...]   (later folders win)
import sys, os, glob, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(z * .82)); N = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
L = [('s01', '0:00', 'מכתב נעלם ב-1967,', ('',)), ('s02', '0:03', 'והוכיח משהו מטורף על כולנו.', ('',)), ('s03', '0:06', 'חוקר אמריקאי בשם סטנלי מילגרם', ('',)), ('s04', '0:08', 'נתן מכתבים לאנשים רגילים', ('',)), ('s05', '0:10', 'באמצע אמריקה.', ('',)), ('s06', '0:12', 'כל מכתב היה צריך להגיע לאיש אחד,', ('',)), ('s07', '0:14', 'שגר בעיר רחוקה.', ('',)), ('s08', '0:16', 'אסור לשלוח אליו ישר.', ('',)), ('s09', '0:18', 'מותר רק להעביר לחבר,', ('',)), ('s10', '0:20', 'שאולי קרוב אליו יותר.', ('',)), ('s11', '0:22', 'והחבר מעביר לחבר שלו,', ('',)), ('s12', '0:24', 'ועוד חבר, ועוד חבר.', ('',)), ('s13', '0:26', 'רוב המכתבים נעלמו בדרך.', ('',)), ('s14', '0:28', 'השאר הגיעו בערך בשישה צעדים.', ('',)), ('s15', '0:31', 'איך? אתם מכירים בערך מאה אנשים, וכל אחד מהם מכיר עוד מאה.', ('',)), ('s16', '0:36', 'זה כבר עשרת אלפים.', ('',)), ('s23', '0:38', 'אז דרך החבר הזה שמכיר את כולם,', ('',)), ('s22', '0:41', 'תוך בערך שישה חברים', ('',)), ('s18', '0:43', 'תגיעו כמעט לכל אדם בעולם.', ('',))]
IW, IH, TW, P, C = 324, 576, 330, 22, 4; cards = [(k, tm, tx, sh, j) for k, tm, tx, shs in L for j, sh in enumerate(shs)]; ok = [c for c in cards]
def find(k, sh):
    for d in reversed(sys.argv[2:]):
        for p in sorted(glob.glob(f'{d}/{k}[_.]*png')): return p
rows = -(-len(ok) // C); W = C * (IW + TW + P) + P; H = rows * (IH + P) + P + 130; im = Image.new('RGB', (W, H), (20, 18, 17)); d = ImageDraw.Draw(im); d.text((W - P - 6, 66), 'שש לחיצות ידיים: התסריט החדש, 45 שניות', font=F(58), fill=(255, 217, 61), anchor='rm')
def wrap(t, f, w):
    o = ['']
    for q in t.split():
        if d.textlength((o[-1] + ' ' + q).strip(), font=f) <= w: o[-1] = (o[-1] + ' ' + q).strip()
        else: o.append(q)
    return o
for i, (k, tm, tx, sh, j) in enumerate(ok):
    r, c = divmod(i, C); x1 = W - P - c * (IW + TW + P); y = 130 + P + r * (IH + P); d.rounded_rectangle((x1 - IW - TW, y, x1, y + IH), 18, fill=(38, 34, 32)); p = find(k, sh)
    if p: q = Image.open(p).convert('RGB').resize((IW, IH), Image.LANCZOS); m = Image.new('L', (IW, IH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, IW - 1, IH - 1), 18, fill=255); im.paste(q, (x1 - IW, y), m)
    else: print('missing', k, sh)
    tx_ = x1 - IW - 22; d.text((tx_, y + 44), str(i + 1), font=N(46), fill=(255, 217, 61), anchor='rm'); d.text((x1 - IW - TW + 20, y + 44), tm, font=N(26), fill=(170, 160, 150), anchor='lm'); f = F(37)
    for n, l in enumerate(wrap(re.sub(r'[.,!:]', lambda m: m.group(), tx) if j == 0 else 'המשך הסצנה', f, TW - 44)): d.text((tx_, y + 120 + n * 52), l, font=f, fill=(245, 240, 232) if j == 0 else (150, 142, 134), anchor='rm')
im.save(sys.argv[1], quality=90); print(im.size)
