"""Narration clips (ElevenLabs eleven_v4, voice EILAI - FRIENDLY) and where the SPEECH starts.

start = the second at which the first audible word must land. The clip is shifted by its
measured silence so this holds whatever padding ElevenLabs put at the front.
"""
import os, subprocess
import numpy as np
SR = 48000
VO = [  # (clip index, speech start seconds, spoken text, caption keyword)
 (1,  0.35, "בלעת מסטיק בטעות? אמרו לך שהוא יישאר לך בבטן שבע שנים", "שבע"),
 (2,  4.87, "אז מה באמת קורה לו שם?", "באמת"),
 (3,  6.75, "מסטיק עשוי מבסיס סינטטי שהגוף לא מצליח לפרק", "סינטטי"),
 (4, 10.87, "החומצה והאנזימים בקיבה לא עושים לו כלום", "כלום"),
 (5, 14.19, "אבל הוא לא נתקע. הוא ממשיך הלאה, דרך המעיים, ובערך אחרי ארבעים שעות הוא יוצא", "ארבעים"),
 (6, 20.71, "ארבעים שעות. לא שבע שנים", "ארבעים"),
 (7, 23.07, "יש רק מקרה אחד שבו זה באמת בעייתי: הרבה מסטיק, שוב ושוב", "בעייתי"),
 (8, 28.87, "כמה חתיכות ביחד, או חתיכה כל יום, יכולות להצטבר ולסתום את המעיים. זה נדיר, והכי הרבה אצל ילדים", "לסתום"),
 (9, 37.55, "אז אם בלעת חתיכה אחת, אל תדאג. הסיבוב שלה בגוף נגמר תוך יומיים", "יומיים"),
 (10, 42.79, "ואיך אני יודע שמסטיק עמיד? לפני חמשת אלפים ושבע מאות שנה מישהי בדנמרק ירקה מסטיק, והוא נשאר בבוץ. מהדי אן איי שבו יודעים שהיו לה כנראה עיניים כחולות. חמשת אלפים שבע מאות שנה בבוץ. אצלך? יומיים", "כחולות"),
 (11, 59.23, "שלח את זה למי שעדיין מפחד", "מפחד"),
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
    idx = np.where(a > 0.035 * pk)[0]
    return (idx[0] / SR, idx[-1] / SR) if len(idx) else (0.0, len(x) / SR)
