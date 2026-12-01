"""Narration clips (ElevenLabs v3, voice Itamar) and where each one starts in the film."""
import os, subprocess
import numpy as np
SR = 48000
VO = [  # (clip index, start seconds, spoken text, keyword)
 (1, 0.3, "קח קופסת קרטון, חורר בה חור קטן אחד, ויש לך תמונה", "תמונה"),
 (2, 4.7, "האור מהאופניים בחוץ נכנס דרך החור", "החור"),
 (3, 8.3, "ומצייר אותן על הקיר שבפנים. הפוך", "הפוך"),
 (4, 12.5, "זו קמרה אובסקורה. אבל התמונה עמומה ומטושטשת", "מטושטשת"),
 (5, 16.7, "אז מוסיפים עדשה", "עדשה"),
 (6, 18.25, "היא אוספת עוד אור, והתמונה חדה", "חדה"),
 (7, 21.2, "ב-1826 מישהו שם לוח מתכת מצופה בזפת רגישה לאור בצד האחורי", "1826"),
 (8, 27.6, "האור מקשיח אותה, והתמונה נשארת", "נשארת"),
 (9, 30.0, "התמונה הראשונה אי פעם", "הראשונה"),
 (10, 32.15, "זה לקח שעות", "שעות"),
 (11, 33.85, "מוסיפים תריס, כדי שאור ייכנס רק לרגע", "תריס"),
 (12, 37.1, "וגליל פילם, כדי לצלם תמונה אחרי תמונה", "פילם"),
 (13, 40.8, "אחר כך מחליפים את הפילם ברשת של דליי אור זעירים", "דליי"),
 (14, 44.6, "כל אחד סופר את האור שפוגע בו, והופך אותו למספר", "למספר"),
 (15, 48.6, "מניחים מעליהם פילטרים אדום, ירוק וכחול, ועכשיו למספרים יש צבע", "צבע"),
 (16, 53.9, "מכווצים הכול לגודל כיס, ומזל טוב, בנית מצלמה", "מזל"),
]
VDIR = os.environ.get("VODIR", "/tmp/vo")
def clip_path(i): return os.path.join(VDIR, "v%02d.mp3" % i)
def load(i):
    p = clip_path(i)
    if not os.path.exists(p): return None
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32)
def span(x):
    """(first, last) seconds of actual speech inside a clip"""
    a = np.abs(x); pk = a.max() + 1e-9
    idx = np.where(a > 0.04 * pk)[0]
    return (idx[0] / SR, idx[-1] / SR) if len(idx) else (0.0, len(x) / SR)
