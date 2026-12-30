# text over the 3D pictures -> finished PNG files.  python3 page.py PICS OUT [names]
import sys, os, subprocess, json, base64
D = os.path.dirname(os.path.abspath(__file__)); PIC, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(OUT, exist_ok=True); want = sys.argv[3].split() if len(sys.argv) > 3 else None
FF = ''.join(f"@font-face{{font-family:R;font-weight:{w};src:url(file://{D}/fonts/rubik-{s}-{w}-normal.woff2);unicode-range:{u}}}" for w in (500, 700, 900) for s, u in (('hebrew', 'U+0590-05FF,U+200E-200F'), ('latin', 'U+0000-024F,U+2000-200D,U+2010-206F,U+20A0-20CF')))
CSS = FF + """
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;overflow:hidden}body{font-family:R;direction:rtl;color:#FFF6E6;position:relative;background:#000}
.pic{position:absolute;inset:0;width:1080px;height:100%;object-fit:cover}
.tag{position:absolute;top:58px;left:64px;direction:ltr;font-weight:700;font-size:27px;opacity:.86}
.pg{position:absolute;top:58px;right:64px;direction:ltr;display:flex;gap:9px;align-items:center;height:34px}.pg i{width:12px;height:12px;border-radius:9px;background:currentColor;opacity:.32}.pg i.on{width:44px;opacity:1}
h1{position:absolute;right:64px;left:64px;font-weight:900;line-height:1.02;letter-spacing:-.012em;text-wrap:balance}
p{position:absolute;right:64px;font-weight:500;line-height:1.34;font-size:39px;text-wrap:pretty}
.num{font-weight:900;direction:ltr;display:inline-block}
em{font-style:normal;color:var(--a)}
.chip{position:absolute;background:var(--a);color:#14110c;font-weight:900;border-radius:20px;display:flex;align-items:center}
.lab{position:absolute;font-weight:900;font-size:40px;direction:rtl;white-space:nowrap;color:#fff}
"""
def dots(k, n=7): return '<div class="pg">' + ''.join(f'<i class="{"on" if i == k else ""}"></i>' for i in range(n)) + '</div>'
TAG = '<div class="tag">the.dan.studio</div>'
Y = '#FFD93D'
def slide(k, img, body, a=Y, fg='#FFF6E6', h=1350, extra=''): return h, f'<body style="height:{h}px;--a:{a};color:{fg}"><img class="pic" src="file://{PIC}/{img}.png">{extra}{TAG}{dots(k) if k is not None else ""}{body}</body>'
shade = lambda c, hh=620: f'<div style="position:absolute;top:0;left:0;right:0;height:{hh}px;background:linear-gradient({c},transparent)"></div>'
GR = lambda c, t, hh, h0=0: f'<div style="position:absolute;top:{h0}px;left:0;right:0;height:{hh}px;background:linear-gradient({t},{c},transparent)"></div>'
CTA = '<h1 style="top:112px;font-size:84px">רוצים להרגיש<br>חכמים בכל חדר?</h1><div style="position:absolute;left:0;right:0;bottom:62px;display:flex;flex-direction:column;align-items:center;gap:14px"><div style="display:flex;align-items:center;gap:22px;font-weight:900;font-size:84px">תגיבו <span style="background:var(--a);color:#14110c;border-radius:20px;padding:4px 32px 12px">רוצה</span></div><div style="font-weight:500;font-size:39px">ואשלח לכם את האפליקציה</div></div>'
def tick(x, y, dx, t, c='#FFF6E6'):          # thin line from a point to its name
    x1 = x + dx; return f'<svg style="position:absolute;inset:0" width="1080" height="1350"><path d="M{x + (22 if dx > 0 else -22)} {y} H{x1}" stroke="{c}" stroke-width="3"/><circle cx="{x}" cy="{y}" r="21" fill="none" stroke="{c}" stroke-width="3"/></svg><div class="lab" style="top:{y - 27}px;font-size:36px;font-weight:700;color:{c};' + (f'left:{x1 + 12}px' if dx > 0 else f'right:{1080 - x1 + 12}px') + f'">{t}</div>'
S_ = {
 'space_1': slide(0, 'c0', '<h1 style="top:128px;font-size:124px">5 דברים שלא<br>ידעתם על <em>החלל</em></h1>'),
 'space_2': slide(1, 'c1', '<h1 style="top:126px;font-size:104px">היום בנוגה<br><em>ארוך משנה</em></h1><p style="top:362px;width:900px">סיבוב אחד סביב עצמה לוקח לה 243 ימים. סיבוב שלם סביב השמש לוקח רק 225.</p>'),
 'space_3': slide(2, 'c2', '<h1 style="top:126px;font-size:104px">השקיעה במאדים<br><em>כחולה</em></h1><p style="top:362px;width:900px">בכדור הארץ השקיעה אדומה. במאדים האבק באוויר עושה בדיוק הפוך.</p>', a='#8FD3FF', extra=GR('rgba(30,10,6,.55)', 'to bottom', 620)),
 'space_4': slide(3, 'c3', '<h1 style="top:126px;font-size:104px">העקבות על הירח<br><em>עדיין שם</em></h1><p style="top:362px;width:900px">אין שם רוח ואין גשם, אז הן יכולות להישאר מיליוני שנים.</p>', extra=GR('rgba(4,5,9,.94)', 'to bottom', 760)),
 'space_5': slide(4, 'c4', '<h1 style="top:126px;font-size:84px">כל כוכבי הלכת<br>נכנסים ביניכם<br><em>לבין הירח</em></h1><p style="top:470px;width:350px;font-size:36px">כשהירח הכי רחוק, שבעת כוכבי הלכת האחרים נכנסים בשורה ברווח. הגדלים והמרחק כאן אמיתיים.</p>' + tick(559, 1252, 60, 'אנחנו') + tick(248, 264, -60, 'הירח') + '<svg style="position:absolute;inset:0" width="1080" height="1350"><circle cx="248" cy="264" r="4.5" fill="#E2E0D8"/></svg>' ),
 'space_6': slide(5, 'c5', '<h1 style="top:126px;font-size:104px">השמש היא <span class="num" style="color:var(--a)">99.8%</span><br>ממערכת השמש</h1><p style="top:362px;width:930px">לפי משקל. כל כוכבי הלכת ביחד, כולל אנחנו, הם פחות מחמישית האחוז.</p><div class="lab" style="left:0;right:0;text-align:center;top:1254px;font-size:34px;font-weight:700">אנחנו הנקודה השלישית משמאל</div>'),
 'space_7': slide(6, 'c6', CTA, extra=GR('rgba(4,5,9,.86)', 'to top', 420, 930)),
}
P = {
 'pizza_1': slide(0, 'p0', '<h1 style="top:128px;font-size:128px">5 דברים שלא<br>ידעתם על <em>פיצה</em></h1>'),
 'pizza_2': slide(1, 'p1', '<h1 style="top:126px;font-size:104px">משלוח <em>לחלל</em></h1><p style="top:254px;width:860px">ב־2001 פיצה האט שלחה פיצה לתחנת החלל הבינלאומית. האסטרונאוט חימם אותה בתנור ואכל.</p>'),
 'pizza_3': slide(2, 'p2', '<h1 style="top:126px;font-size:98px">המילה עתיקה יותר<br>מהעגבנייה</h1><p style="top:352px;width:900px">"פיצה" כתובה כבר במסמך מאיטליה משנת 997. העגבניות הגיעו לאירופה כ־500 שנה אחר כך.</p>', a='#8E1408', fg='#2A1303'),
 'pizza_4': slide(3, 'p3', '<h1 style="top:126px;font-size:104px">פיצה הוואית היא<br>בכלל <em>מקנדה</em></h1><p style="top:362px;width:800px">המציא אותה ב־1962 מהגר יווני עם מסעדה באונטריו.</p>'),
 'pizza_5': slide(4, 'p4', '<h1 style="top:126px;font-size:104px"><span class="num" style="color:var(--a)">10,000</span> ביטקוין<br>על שתי פיצות</h1><p style="top:362px;width:900px">זו הקנייה הראשונה בעולם בביטקוין, במאי 2010. אז כל זה היה שווה 41 דולר.</p>'),
 'pizza_6': slide(5, 'p5', '<h1 style="top:126px;font-size:104px">אחת ענקית גדולה<br><em>משתיים</em> בינוניות</h1><p style="top:362px;width:930px">בפיצה של 45 ס״מ יש 12% יותר מאשר בשתי פיצות של 30&nbsp;ס״מ. תבדקו לפני שמזמינים.</p><div class="chip" style="left:215px;top:1130px;height:76px;padding:0 26px 6px;font-size:42px">45 ס״מ</div><div class="chip" style="left:668px;top:1240px;height:64px;padding:0 22px 5px;font-size:36px">30 ס״מ</div><div class="chip" style="left:660px;top:790px;height:64px;padding:0 22px 5px;font-size:36px">30 ס״מ</div>'),
 'pizza_7': slide(6, 'p6', '<h1 style="top:118px;font-size:92px">רוצים להרגיש<br>חכמים בכל חדר?</h1><div style="position:absolute;left:0;right:0;bottom:52px;display:flex;flex-direction:column;align-items:center;gap:14px"><div style="display:flex;align-items:center;gap:22px;font-weight:900;font-size:76px">תגיבו <span style="background:var(--a);color:#14110c;border-radius:20px;padding:4px 30px 10px">רוצה</span></div><div style="font-weight:500;font-size:37px">ואשלח לכם את האפליקציה</div></div>'),
}
def ring():
    q = json.load(open(PIC + '/s1.png.json')) if os.path.exists(PIC + '/s1.png.json') else dict(ankL=[.4658, .2775], ankR=[.4466, .2694]); x = (q['ankL'][0] + q['ankR'][0]) / 2 * 1080; y = (1 - (q['ankL'][1] + q['ankR'][1]) / 2) * 1920; return x, y
x, y = ring()
P['story_1_flamingo'] = slide(None, 's1', f'<h1 style="top:250px;font-size:112px">זאת לא<br>הברך שלו</h1><p style="top:498px;width:930px;font-size:42px">מה שמתקפל לפלמינגו באמצע הרגל הוא <b style="font-weight:900;color:var(--a)">הקרסול</b>. הברך מתחבאת מתחת לנוצות.</p><svg style="position:absolute;inset:0" width="1080" height="1920"><circle cx="{x}" cy="{y}" r="62" fill="none" stroke="#FFD93D" stroke-width="9"/><path d="M{x - 62} {y} H{x - 100}" stroke="#FFD93D" stroke-width="9"/></svg><div class="chip" style="right:{1080 - x + 96}px;top:{y - 40}px;height:80px;padding:0 26px 6px;font-size:44px">קרסול</div>', h=1920)
P.update(S_)
P['story_1_history'] = slide(None, 'h1', '<h1 style="top:240px;font-size:84px">קליאופטרה חיה<br>קרוב יותר <em>לנחיתה<br>על הירח</em> מאשר<br>לבניית הפירמידות</h1>', h=1920, extra=GR('rgba(2,5,24,.55)', 'to bottom', 900))
P['story_2_next_topic'] = slide(None, 's2', '<h1 style="top:250px;font-size:120px">על מה<br>לספר לכם<br>בפעם הבאה?</h1>', a='#8E1408', fg='#2A1303', h=1920)
for n, (h, b) in P.items():
    if want and n not in want: continue
    f = f'/tmp/pg_{n}.html'; open(f, 'w').write(f'<!doctype html><html lang="he"><meta charset="utf-8"><style>{CSS}</style>{b}</html>')
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars', '--allow-file-access-from-files', '--force-device-scale-factor=1', f'--window-size=1080,{h}', '--virtual-time-budget=3000', f'--screenshot={OUT}/{n}.png', 'file://' + f], stderr=subprocess.DEVNULL, check=True); print(n, os.path.getsize(f'{OUT}/{n}.png') // 1024, 'KB')
