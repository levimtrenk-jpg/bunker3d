# stills sheet: every scene with the sentence that is heard over it.  python3 board.py STILLS OUT.jpg
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); FHE = D + '/../popcorn/rubik-he.ttf'; FLA = D + '/../popcorn/rubik-la.ttf'
P = [('s01_.30', '1', 'הכד הזה מזיע.'), ('s01_.95', '1', 'וזה יציל לכם את האוכל.'), ('s02_.72', '2', 'אתם במדבר. ארבעים מעלות, ואין חשמל.'), ('s03_.97', '3', 'החצילים שלכם? בעוד שלושה ימים הם רקובים.'), ('s04_.7', '4', 'אבל המים שבכד נשארים קרירים. למה?'), ('s05_.85', '5', 'כי הם עוברים דרך החרס, וכשהם מתייבשים, הם לוקחים איתם חום.'), ('s06_.6', '6', 'בדיוק ככה אתם קופאים כשיוצאים מהבריכה.'), ('s07_.75', '7', 'אז מכניסים כד לתוך כד, וביניהם חול רטוב.'), ('s08_.45', '8', 'והחצילים? מחזיקים יותר משבועיים.'), ('s09_.35', '9', 'אבל חלב עדיין יתקלקל.'), ('s09_.7', '9', 'בפנים לא מספיק קר.'), ('s10_.95', '10', 'אז במקום מים, לוקחים נוזל שרותח גם כשבחוץ קפוא.'), ('s11_.8', '11', 'הוא חוטף המון חום, והכול סביבו מתכסה כפור.'), ('s12_.45', '12', 'אבל תוך רגע הוא הופך לגז, ובורח.'), ('s13_.6', '13', 'אז סוגרים אותו בצינור.'), ('s14_.93', '14', 'ואיך מחזירים גז להיות נוזל? מועכים אותו, חזק.'), ('s15_.1', '15', 'הוא מתחמם,'), ('s15_.5', '15', 'זורק את החום החוצה,'), ('s15_.92', '15', 'וחוזר להיות נוזל. ושוב מהתחלה.'), ('s16_.95', '16', 'מוסיפים קירות עבים, מדפים, ודלת.'), ('s17_.9', '17', 'רגע. זה מקרר.'), ('s18_.2', '18', 'והזמזום שלו בלילה?'), ('s18_.75', '18', 'זו המשאבה, מועכת את הגז.'), ('s19_.25', '19', 'אז מה יש לכם במטבח? כד מזיע, שאף פעם לא נגמרים לו המים.')]
W, H, TX, C, G = 540, 960, 170, 8, 16; B = ImageFont.Layout.BASIC; f = ImageFont.truetype(FHE, 34, layout_engine=B); fl = ImageFont.truetype(FLA, 34, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'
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
