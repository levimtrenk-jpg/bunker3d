# stills sheet: every scene with the sentence that is heard over it.  python3 board.py STILLS OUT.jpg
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); FHE = D + '/../popcorn/rubik-he.ttf'; FLA = D + '/../popcorn/rubik-la.ttf'
P = [('s01', '1', 'שילמתם על החולצה, יוצאים מהחנות,'), ('s02', '2', 'והשער מצפצף.'), ('s03', '3', 'כולם מסתכלים.'), ('s04', '4', 'איך הוא החליט שאתם גנבים?'), ('s05', '5', 'הסוד יושב בתוך התג.'), ('s06', '6', 'אין בו סוללה, ואין בו מחשב.'), ('s07', '7', 'רק שני פסי מתכת דקים.'), ('s08', '8', 'ואחד מהם יודע לצלצל, כמו פעמון.'), ('s09', '9', 'השער שולח גל שאי אפשר לראות,'), ('s10', '10', 'והפס מתחיל לרעוד: חמישים ושמונה אלף פעם בשנייה.'), ('s11', '11', 'ואז השער משתתק. ומקשיב.'), ('s12', '12', 'הכול כבר שקט, אבל הפס עוד מצלצל. הנה הוא. (וכאן כרטיס העוקבים)'), ('s13', '13', 'אז למה הוא לא מצפצף על כל מי ששילם?'), ('s14', '14', 'כי בקופה מורידים את התג.'), ('s15', '15', 'ומדבקה נסתרת? משטח בקופה משתיק אותה,'), ('s16', '16', 'והיא הולכת איתכם הביתה בשקט.'), ('s17', '17', 'אבל מספיק שבקופה פספסו אחת.'), ('s18', '18', 'או שתג מחנות אחרת נשאר לכם בתיק.'), ('s19', '19', 'השער לא יודע מי שילם ומי גנב.'), ('s20', '20', 'הוא רק שומע פעמון, שמישהו שכח להשתיק.'), ('s21', '21', 'אז מי צריך להסמיק, אתם או הקופה?')]
W, H, TX, C, G = 540, 960, 170, 7, 16; B = ImageFont.Layout.BASIC; f = ImageFont.truetype(FHE, 34, layout_engine=B); fl = ImageFont.truetype(FLA, 34, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'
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
