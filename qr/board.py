# stills sheet: every scene with the sentence that is heard over it.  python3 board.py STILLS OUT.jpg
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); FHE = D + '/../popcorn/rubik-he.ttf'; FLA = D + '/../popcorn/rubik-la.ttf'
P = [('s01_.10', '1', 'תולשים מהקוד הזה פינה שלמה,'), ('s01_.95', '1', 'והוא עדיין נסרק.'), ('s02', '2', 'אבל מסתירים לו פינה אחרת, והטלפון לא רואה כלום. למה?'), ('s03_.97', '3', 'כי בפינות יושבים שלושה ריבועים, שבכלל לא שייכים להודעה.'), ('s04_.6', '4', 'הם הסימן שהטלפון מחפש.'), ('s05', '5', 'הממציא עבר על עיתונים וקרטונים,'), ('s06', '6', 'וחיפש צורה שכמעט לא מופיעה בשום מקום.'), ('s07', '7', 'ולמה רק שלושה?'), ('s08_.12', '8', 'לפי הפינה הריקה, הטלפון יודע'), ('s08_.4', '8', 'איפה למעלה, ואיפה למטה. (וכאן כרטיס העוקבים)'), ('s09', '9', 'וכל השאר? שחור זה אחת, לבן זה אפס,'), ('s10', '10', 'וביחד הם כותבים הודעה.'), ('s11_.35', '11', 'אבל תלשנו ממנה חתיכה.'), ('s11_.8', '11', 'אז איך הוא יודע מה היה כתוב?'), ('s12', '12', 'תקראו את זה. השלמתם לבד, נכון?'), ('s13', '13', 'גם הטלפון משלים.'), ('s14', '14', 'כי רק שליש מהריבועים הם ההודעה, וכל השאר רמזים, למקרה שמשהו ייקרע.'), ('s15_.2', '15', 'אז לתלוש לו פינה לא עובד.'), ('s15_.95', '15', 'אבל מדבקה? עובדת מצוין.'), ('s16_.22', '16', 'נוכלים מדביקים קוד שלהם מעל הקוד האמיתי,'), ('s16_.88', '16', 'והטלפון לא מרגיש כלום.'), ('s17', '17', 'אז קוד קרוע? בסדר גמור.'), ('s18', '18', 'קוד שמודבק על קוד?'), ('s18_.95', '18', 'קודם תקלפו.')]
W, H, TX, C, G = 540, 960, 170, 6, 16; B = ImageFont.Layout.BASIC; f = ImageFont.truetype(FHE, 34, layout_engine=B); fl = ImageFont.truetype(FLA, 34, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'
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
