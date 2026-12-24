# stills sheet: every scene with the sentence that is heard over it.  python3 board.py STILLS OUT.jpg
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); FHE = D + '/../popcorn/rubik-he.ttf'; FLA = D + '/../popcorn/rubik-la.ttf'
P = [('s01', '1', 'קליק,'), ('s01_.36', '1', 'והעט נפתח.'), ('s01_.80', '1', 'קליק, והעט נסגר.'), ('s03', '2', 'זאת בדיוק אותה לחיצה, אז איך הוא יודע?'), ('s04', '3', 'בואו ניכנס פנימה.'), ('s05', '4', 'בתוך העט מחכה קפיץ, שכל הזמן מנסה להחזיר את הדיו פנימה.'), ('s06_.27', '5', 'ומעליו יושב...'), ('s06_.78', '5', 'גלגל קטן, עם ארבע כנפיים.'), ('s07', '6', 'כשלוחצים, הכפתור דוחף את הגלגל למטה,'), ('s08', '7', 'עד שהכנפיים יוצאות מהמסילות.'),
     ('s09', '8', 'שם מחכות להן שיניים אלכסוניות, כמו מגלשה.'), ('s10', '9', 'הגלגל מחליק, מסתובב קצת, וננעל.'), ('s11', '10', 'קליק. העט פתוח. (וכאן כרטיס העוקבים)'), ('s12', '11', 'אבל איך אותה לחיצה גם סוגרת אותו?'), ('s13', '12', 'לוחצים שוב, והגלגל מסתובב עוד קצת.'), ('s14', '13', 'רק שהפעם, הכנפיים עומדות בדיוק מול המסילות.'), ('s15', '14', 'הקפיץ מעיף הכול למעלה, והעט נסגר.'), ('s16', '15', 'אז העט לא זוכר כלום. הוא פשוט מסתובב, שמינית סיבוב בכל לחיצה.'), ('s17', '16', 'וההוא בכיתה, שלא מפסיק ללחוץ על העט?'), ('s18', '17', 'הוא בסך הכול מסובב גלגל. שמונה לחיצות, סיבוב שלם.')]
W, H, TX, C, G = 540, 960, 170, 5, 16; B = ImageFont.Layout.BASIC; f = ImageFont.truetype(FHE, 34, layout_engine=B); fl = ImageFont.truetype(FLA, 34, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'
def line(d, words, xr, y, fill):
    x = xr
    for w in words:
        for c in w: q = f if he(c) else fl; m = {'(': ')', ')': '('}.get(c, c); x -= q.getlength(m); d.text((x, y), m, font=q, fill=fill)
        x -= 10
    return x
wd = lambda ws: sum(sum((f if he(c) else fl).getlength(c) for c in w) + 10 for w in ws)
R = -(-len(P) // C); S = Image.new('RGB', (C * (W + G) + G, R * (H + TX + G) + G), (18, 20, 22)); d = ImageDraw.Draw(S)
for i, (n, k, s) in enumerate(P):
    x, y = S.width - G - (i % C + 1) * (W + G) + G, G + i // C * (H + TX + G); p = f'{sys.argv[1]}/{n}.png'          # right to left, like the text
    if os.path.exists(p): S.paste(Image.open(p).convert('RGB').resize((W, H), 3), (x, y))
    d.rounded_rectangle((x + W - 76, y + 12, x + W - 12, y + 66), 14, fill=(14, 14, 16), outline=(255, 217, 61), width=3); t = fl.getlength(k); d.text((x + W - 44 - t / 2, y + 18), k, font=fl, fill=(255, 217, 61)); L, cur = [], []
    for w in s.split():
        if cur and wd(cur + [w]) > W - 24: L.append(cur); cur = []
        cur.append(w)
    for j, l in enumerate(L + [cur]): line(d, l, x + W - 12, y + H + 12 + j * 48, (240, 240, 236))
S.save(sys.argv[2], quality=90); print(S.size)
