# one page with every scene and its narration line.  python3 board.py OUT.jpg DIR [DIR2 ...]   (later folders win)
import sys, os, glob, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(z * .82)); N = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
L = [('s01', '0:00', 'החבר שלכם בסכנה, ואין לכם טלפון.', ('.6',)), ('s02', '0:02', 'הוא בחיפה, אתם בירושלים. איך מזהירים אותו?', ('.1', '.9')), ('s03', '0:05', 'מדליקים אש על ההר.', ('.5',)), ('s04', '0:06', 'מי שרואה אותה מדליק גם,', ('.9',)), ('s05', '0:08', 'והאזהרה קופצת מהר להר.', ('.85',)), ('s06', '0:10', 'ככה באמת שלחו הודעות, מירושלים עד בבל.', ('.95',)), ('s07', '0:13', 'עד שמישהו הדליק סתם אש, וכולם האמינו.', ('.85',)), ('s08', '0:15', 'אז צריך מילים. כותבים פתק,', ('.35',)), ('s09', '0:17', 'וקושרים אותו ליונה.', ('.7',)), ('s10', '0:18', 'אבל יונת דואר לא יודעת לחפש את החבר שלכם.', ('.66',)), ('s11', '0:20', 'היא יודעת רק לחזור הביתה.', ('.3',)), ('s12', '0:22', 'אז קודם הוא צריך לגדל אותה, ולהביא לכם אותה בכלוב.', ('.5',)), ('s13', '0:25', 'ארבעה ימים ברגל.', ('.2', '.8')), ('s14', '0:26', 'ואם נץ תפס אותה? ההודעה נמחקה.', ('.35', '.55')), ('s15', '0:28', 'אז במקום כנפיים מותחים חוט, ושולחים בו חשמל.', ('.4', '.74')), ('s16', '0:31', 'אבל החוט מבין רק: יש זרם, אין זרם.', ('.2',)), ('s17', '0:33', 'אז המציאו קוד: קצר, ארוך, קצר.', ('.3',)), ('s18', '0:40', 'אחר כך לימדו אותו להעביר קול.', ('.3',)), ('s19', '0:42', 'אבל אם החבר לא בבית, הטלפון מצלצל לקיר.', ('.45',)), ('s20', '0:44', 'והיום? מקלידים, ולוחצים שלח.', ('.92',)), ('s21', '0:47', 'ההודעה שוב הופכת ליש ואין. רק שהפעם זה לא חשמל, זה אור.', ('.13', '.5')), ('s22', '0:51', 'מיליארדי הבזקים בשנייה, בחוט זכוכית דק כמו שערה.', ('.8',)), ('s23', '0:54', 'אחרי אלפי שנים חזרנו להתחלה:', ('.15',)), ('s24', '0:56', 'אור שנדלק רחוק.', ('.9',)), ('s25', '0:57', 'והחבר? קיבל את האזהרה בפחות משנייה. ראה. ולא ענה.', ('.2', '.65')), ('s26', '1:01', 'אז אולי עדיף להדליק אש.', ('.1',))]
IW, IH, TW, P, C = 324, 576, 330, 22, 4; cards = [(k, tm, tx, sh, j) for k, tm, tx, shs in L for j, sh in enumerate(shs)]; ok = [c for c in cards]
def find(k, sh):
    for d in reversed(sys.argv[2:]):
        for n in (f'{k}_{sh}.png', f'{k}.png'):
            if os.path.exists(f'{d}/{n}'): return f'{d}/{n}'
rows = -(-len(ok) // C); W = C * (IW + TW + P) + P; H = rows * (IH + P) + P + 130; im = Image.new('RGB', (W, H), (20, 18, 17)); d = ImageDraw.Draw(im); d.text((W - P - 6, 66), 'איך שולחים הודעה לחבר בלי טלפון: כל הסצנות והקריינות', font=F(58), fill=(255, 217, 61), anchor='rm')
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
    tx_ = x1 - IW - 22; d.text((tx_, y + 44), str(int(k[1:])), font=N(46), fill=(255, 217, 61), anchor='rm'); d.text((x1 - IW - TW + 20, y + 44), tm, font=N(26), fill=(170, 160, 150), anchor='lm'); f = F(37)
    for n, l in enumerate(wrap(re.sub(r'[.,!:]', lambda m: m.group(), tx) if j == 0 else 'המשך הסצנה', f, TW - 44)): d.text((tx_, y + 120 + n * 52), l, font=f, fill=(245, 240, 232) if j == 0 else (150, 142, 134), anchor='rm')
im.save(sys.argv[1], quality=90); print(im.size)
