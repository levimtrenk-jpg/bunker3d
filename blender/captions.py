import sys, textwrap, subprocess
from PIL import Image, ImageDraw, ImageFont
from PIL import features
from bidi.algorithm import get_display as _gd
RAQM = features.check('raqm')
get_display = (lambda x: x) if RAQM else _gd
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CAP = [(0,4.4,"קח קופסת קרטון, חורר בה חור קטן אחד. זהו — יש לך תמונה."),(4.4,9.6,"האור מהאופניים נכנס דרך החור ומצייר אותן על הקיר שבפנים. הפוך."),(9.6,15.2,"קוראים לזה קמרה אובסקורה — חדר חשוך. אבל התמונה עמומה. אז מוסיפים עדשה."),(15.2,18.4,"היא אוספת הרבה יותר אור — ועכשיו זה חד."),(18.4,26.8,"ב-1826 מישהו שם לוח מתכת עם ציפוי שמתקשה באור. התמונה נשארה — התמונה הראשונה בהיסטוריה."),(26.8,32.6,"רק שזה לקח שעות ארוכות. אז מוסיפים תריס, וגליל פילם."),(32.6,38.4,"מחליפים את הפילם ברשת של מיליוני דליים קטנטנים. כל אחד סופר אור והופך אותו למספר."),(38.4,42.0,"מעליהם פילטרים — אדום, ירוק וכחול — ופתאום למספרים יש צבע."),(42.0,46.0,"מכווצים הכול לגודל של כיס. מזל טוב — בנית מצלמה. מקרטון.")]
LAB = [(0,2,"קופסת קרטון"),(2,4.4,"מנקבים חור"),(4.4,7.9,"האור נכנס דרך החור"),(7.9,13.5,"התמונה על הקיר — הפוכה"),(13.5,15.2,"מוסיפים עדשה"),(15.2,18.4,"עכשיו התמונה חדה"),(18.4,26.8,"1826 · הצילום הראשון"),(26.8,32.6,"תריס + סרט צילום"),(32.6,38.4,"חיישן: מיליוני דליים"),(38.4,42.0,"פילטרים: אדום · ירוק · כחול"),(42.0,46.0,"מצלמה!")]
def pill(lines, size, y, fill, tcol, name):
    f = ImageFont.truetype(FONT, size)
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lh = int(size * 1.35)
    ws = [d.textlength(l, font=f) for l in lines]
    W = int(max(ws)) + 70; H = lh * len(lines) + 40
    x0 = (1080 - W) // 2
    d.rounded_rectangle((x0, y, x0 + W, y + H), radius=34, fill=fill)
    for i, (l, w) in enumerate(zip(lines, ws)):
        d.text(((1080 - w) / 2, y + 20 + i * lh), l, font=f, fill=tcol)
    im.save(name)
def lines_of(t, n): return [get_display(l) for l in textwrap.wrap(t, n)]
ins, flt, last, k = [], [], "0:v", 1
for i, (a, b, t) in enumerate(CAP):
    fn = "/tmp/cap%d.png" % i; pill(lines_of(t, 24), 54, 1180, (0, 0, 0, 175), (255, 255, 255, 255), fn)
    ins += ["-i", fn]; flt.append("[%s][%d:v]overlay=0:0:enable='between(t,%s,%s)'[v%d]" % (last, k, a, b - 0.05, k)); last = "v%d" % k; k += 1
for i, (a, b, t) in enumerate(LAB):
    fn = "/tmp/lab%d.png" % i; pill([get_display(t)], 60, 250, (255, 207, 51, 235), (20, 20, 20, 255), fn)
    ins += ["-i", fn]; flt.append("[%s][%d:v]overlay=0:0:enable='between(t,%s,%s)'[v%d]" % (last, k, a, b - 0.05, k)); last = "v%d" % k; k += 1
src, out = sys.argv[1], sys.argv[2]
subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", src] + ins + ["-filter_complex", ";".join(flt), "-map", "[%s]" % last, "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
