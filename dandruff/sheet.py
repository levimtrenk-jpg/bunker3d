# python3 sheet.py STILLS_DIR OUT.jpg : one combined sheet, every still with its script line under it
import sys, glob, os; from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); F = lambda s: ImageFont.truetype(f"{D}/../popcorn/rubik-he.ttf", s); FL = lambda s: ImageFont.truetype(f"{D}/../popcorn/rubik-la.ttf", s)
T = {"head": "על הראש שלכם", "hook": "חיה עכשיו פטרייה", "shirt": "והקשקשים שנופלים לכם על החולצה?", "fabric": "היא התחילה את זה", "lift": "היא חיה כמעט על כל ראש של מבוגר", "eat": "אז מה היא עושה שם? אוכלת", "gland": "בלוטה קטנה שמייצרת שומן, וזה האוכל שלה", "acid": "אחרי כל ארוחה, היא משאירה חומצה",
     "split": "אצל חצי לא קורה כלום. אצל השני, העור נכנס ללחץ", "layers": "ומתחיל להתחלף מהר. חודש? עכשיו שבוע", "clump": "התאים המתים לא מספיקים להיפרד, ונדבקים", "flake": "וזה הקשקש: גוש של אלפי תאים מתים", "wash": "אז לחפוף כל יום, עוזר או מזיק?", "rinse": "השמפו שוטף את השומן", "home": "הראש שלכם, הוא הבית שלה"}
fs = sorted(glob.glob(sys.argv[1] + "/*.png")); W, H, TX, P = 540, 960, 130, 18; C = 5; R = (len(fs) + C - 1) // C; S = Image.new("RGB", (C * (W + P) + P, R * (H + TX + P) + P), (24, 20, 18)); d = ImageDraw.Draw(S); f = F(33)
for i, p in enumerate(fs):
    c = C - 1 - i % C; r = i // C; x = P + c * (W + P); y = P + r * (H + TX + P); S.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y)); n = os.path.basename(p)[3:-4]
    d.rounded_rectangle((x + W - 62, y + 12, x + W - 12, y + 62), 12, fill=(255, 217, 61)); d.text((x + W - 37, y + 37), str(i + 1), font=FL(32), fill=(12, 12, 12), anchor="mm")
    ln, cur = [], ""
    for w in "".join(ch for ch in T[n] if ch not in ",.?:").split():
        if d.textlength(cur + " " + w, font=f) > W - 20: ln.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    ln.append(cur)
    for k, s in enumerate(ln): d.text((x + W / 2, y + H + 34 + 44 * k), s, font=f, fill=(255, 255, 255), anchor="mm")
S.save(sys.argv[2], quality=90); print(S.size)
