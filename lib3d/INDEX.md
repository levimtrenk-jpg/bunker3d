# ספריית חלקים מוכנים, פס א (bunker3d)

נקודת התחלה ולא תוצאה סופית. כל סרטון שמשתמש בחלק משפר אותו ושומר בחזרה גרסה חדשה (v2, v3 וכן הלאה).
חלק עם ציון מתחת ל-7 לא נכנס לסרטון כמו שהוא, אלא משפרים אותו קודם.
פעם בשבוע, ביום שישי לפני כניסת שבת: משפרים את שלושת החלקים הכי חלשים מתוך אלה שהכי בשימוש.
הציון נקבע מול תמונות רפרנס אמיתיות (1 = סכמטי, 10 = לא ניתן להבדיל מצילום בגודל טלפון).

## איך משתמשים
הקוד נמצא בקבצי הסרטונים. מעתיקים את הפונקציה (ואת עזרי החומר שלה: nmat, soil_mat, roughen, finish) לסרטון החדש, משפרים, ומעדכנים כאן את הגרסה, הציון ושורת "מה חסר".
עזרים משותפים: `onion/oscene3.py` (NM, N, L, ramp, math_, simple, blob, smoke, post, soil_mat), `fuel/ffilm.py` (link, from_bm, sweep, catmull, sph), `rice/lib.py` (box, light, aim, camera).
תמונת תצוגה: מהסטילס האחרונים של הסרטון שבו החלק הופיע.

## חלקים
| חלק | איפה (פונקציה) | גרסה | ציון | מה חסר | תצוגה |
|-|-|-|-|-|-|
| גלובוס עם מפה אמיתית | dig/dfilm.py: earth_mat, globe, face_quat (+ dig/assets/earth_*) | v1 | 8 | זוהר אטמוספרה בקצה, אורות ערים בצד הלילה | dig/סטילס - סבב 4/02-04 |
| דגל שממלא גבולות אמיתיים | dig/dfilm.py: flag_png, flag_mat, poly_patch, country_pts (+ dig/assets/countries4.json) | v1 | 8 | דגל בלי קפלי בד עדינים; רק 4 מדינות בקובץ | dig/סטילס - סבב 4/02-04 |
| כדור הארץ בחתך | dig/dfilm.py: planet_cut, mantlex | v1 | 6 | המעטפת שטוחה מדי, בלי עומק וזרמים; חסרות תוויות שכבה מובנות | dig/סטילס - סבב 4/09, 13 |
| שמש | dig/dfilm.py: sunmat, corona | v2 | 6 | הילה חלשה; אין התפרצויות בקצה | dig/סטילס - סבב 4/12 |
| עננים | dig/dfilm.py: cloud | v1 | 6 | נראים כמו כדורים מחוברים; צריך נפח רך | dig/סטילס - סבב 4/01 |
| דשא עם בור אמיתי | dig/dfilm.py: lawn | v2 | 7 | אין דשא מכופף ליד הבור; אדמת הבור חלקה מדי | dig/סטילס - סבב 4/01 |
| עץ ושיח עם עלים | dig/dfilm.py: foliage, tree | v2 | 7 | הגזע פשוט מדי, בלי קליפה עמוקה ושורשים | dig/סטילס - סבב 4/01 |
| גדר עץ | dig/dfilm.py: fence | v1 | 6 | קרשים נקיים מדי, בלי בלאי ומסמרים | dig/סטילס - סבב 4/01 |
| את חפירה | dig/dfilm.py: shovel, dirtsteel | v1 | 7 | הידית חלקה, בלי שחיקה וסדקים בעץ | dig/סטילס - סבב 4/01 |
| דלי פח | dig/dfilm.py: yard (lathe+rim+handle) | v1 | 7 | בלי שקעים וחלודה | dig/סטילס - סבב 4/01 |
| ערימת אדמה וזריקת גושים | dig/dfilm.py: SC==1 (foliage/blob/stone), dirt_spray | v1 | 7 | גרגרי חול קטנים מעטים | dig/חופרים ישר למטה - סרטון מלא.mp4 |
| אבנים בצורות שונות | dig/dfilm.py: stone_mesh, stone | v1 | 7 | אין שכבת אבק ובוץ על חלק מהאבנים | dig/סטילס - סבב 4/05 |
| חתך שכבות אדמה | dig/dfilm.py: ground_cut, soil_mat | v1 | 7 | שורשים מעטים; אין שכבת חלוקי נחל מעוגלים | dig/סטילס - סבב 4/05 |
| סלע חם עם סדקים | dig/dfilm.py: hotrock | v2 | 7 | הזוהר לא חודר לעומק הסדק | dig/סטילס - סבב 4/07 |
| מקדח | dig/dfilm.py: drill | v1 | 6 | רק ספירלה, בלי גוף מכונה ומוט | dig/סטילס - סבב 4/07 |
| מעטפת, לבה עם לוחות | dig/dfilm.py: molten, mantle_block, embers | v3 | 6 | הקירות בצד מרוחים; אין אדים חמים | dig/סטילס - סבב 4/10-11 |
| חתך קרום וקנה מידה (אוורסט) | dig/dfilm.py: SC==5 (strata, mtn_mat) | v2 | 6 | הגרניט מנוקד מדי; האוורסט מסוגנן | dig/סטילס - סבב 4/08 |
| ים עם גלים | dig/dfilm.py: ocean_surface | v1 | 6 | אין קצף על שיאי הגלים ואין השתקפות שמיים חזקה | dig/סטילס - סבב 4/14 |
| התזה וקצף לבן | dig/dfilm.py: SC==9 (streams, whitewater) | v2 | 6 | הטיפות נראות כמו זכוכית; צריך ערפל רסס | dig/סטילס - סבב 4/14 |
| עץ דקל ואי | dig/dfilm.py: SC==9 (palm, fronds) | v1 | 5 | קטן מדי ופשוט; עלים בלי חיתוכים | dig/סטילס - סבב 4/14 |
| אוזן חיצונית | swab/sfilm.py: ear2, earskin, ear_hairs | v2 | 7 | אין נימים וכתמי עור עדינים | swab/סטילס - סבב 6 |
| חתך תעלת האוזן | swab/sfilm.py: canal_block, tissue, bone | v2 | 7 | פס רקע ירוק נראה בקצה; צריך לסגור את החתך | swab/סרטון מלא - פריימים.jpg |
| עור התוף | swab/sfilm.py: drum | v1 | 6 | שקוף מדי, בלי כלי דם עדינים | swab/סרטון מלא - פריימים.jpg |
| שעווה | swab/sfilm.py: wax_mat, wax_blob, wax_lining | v1 | 7 | גושים עגולים מדי | swab/סרטון מלא - פריימים.jpg |
| מקלון | swab/sfilm.py: swab, cotton | v2 | 8 | - | swab/סרטון מלא - פריימים.jpg |
| טפטפת וטיפה | swab/sfilm.py: dropper, drop | v1 | 6 | גומי בלי מרקם; טיפה בלי השתקפויות | swab/סרטון מלא - פריימים.jpg |
| יד | swab/sfilm.py: hand | v1 | 5 | אצבעות צינוריות, בלי מפרקים וציפורניים מפורטות | swab/סרטון מלא - פריימים.jpg |
| מגבת | swab/sfilm.py: terry | v1 | 6 | בלי לולאות בד | swab/סרטון מלא - פריימים.jpg |
| חיידקים | swab/sfilm.py: germ | v1 | 6 | צורה פשוטה מדי | swab/סרטון מלא - פריימים.jpg |

| גרגר חומוס (יבש, מושרה, מבושל, ירוק) | hummus/hfilm.py: pea_mesh, pea, pile, seed_mat | v1 | 7 | קמטים עדינים מדי בגרגר המבושל; אין קליפה שנפרדת | hummus/סטילס - סבב 2 |
| שיח חומוס עם עלים מנוצים, פרחים ותרמילים | hummus/hfilm.py: chickpea_plant, compound_leaf, leaflet_bm, pod_bm | v1 | 7 | בלי שערות על העלים והגבעולים | hummus/סטילס - סבב 2 |
| צמח שומשום ותרמיל שנפתח | hummus/hfilm.py: sesame_plant, capsule_bm (+ solidify, hair, septum ב-SC13) | v2 | 7 | v1 נראה כמו קליפה: דופן דקה, פתיחה גדולה. v2: דופן עבה, שערות, מחיצות, פתיחה קטנה בקצה | hummus/סטילס - סבב 2 |
| זרע שומשום | hummus/hfilm.py: sesame_seed_bm | v1 | 7 | - | hummus/סטילס - סבב 2 |
| מטבח עם תאורה יחסית למצלמה | hummus/hfilm.py: studio_rig, lightcheck (+ onion kitchen, decor) | v1 | 8 | - | hummus/סטילס - סבב 2 |
| קערת זכוכית עם מים | hummus/hfilm.py: bowl_glass + water (בלי צל) | v1 | 6 | בועות קטנות יצאו פסים שחורים, הוסרו | hummus/סטילס - סבב 2 |
| סיר רותח עם כיריים ולהבה | hummus/hfilm.py: pot, burner (SC6) | v1 | 7 | בועות נראות ככדורים | hummus/סטילס - סבב 2 |
| רחיים וטחינה נשפכת | hummus/hfilm.py: SC14 | v1 | 6 | הזרם חלק מדי, בלי קפלים | hummus/סטילס - סבב 2 |
| מעבד מזון ועיסה | hummus/hfilm.py: SC9 | v2 | 7 | v1 עיסה חלקה מדי; v2 עם גרגיריות, מערבולת ופירורים | hummus/סטילס - סבב 2 |
| צלחת חומוס ופיתה | hummus/hfilm.py: SC10 | v1 | 7 | הפיתה שטוחה מדי, בלי קצה קרוע | hummus/סטילס - סבב 2 |

## חלקים הכי חלשים מבין הנפוצים (לשיפור השבועי)
1. עננים (cloud): בשימוש בכל סצנת חוץ.
2. ים וקצף: ocean_surface ו-whitewater.
3. יד (hand): כל סרטון על הגוף צריך יד.

## בדיקת תאורה (חובה לכל חלק)
כל חלק חדש נבדק עם lightcheck (hummus/hfilm.py): אור ראשי 40-150 מעלות מציר המצלמה, בלי חומר זוהר שלא אמור לזהור, בלי לבן מעל 0.92, וכל חפץ מטיל צל (חוץ מזכוכית ומים).
| עין אנושית במקרו (עפעפיים עם עובי, ריסים, גבה, קשתית עם סיבים, לובן לח עם כלי דם, קרנית, קרונקל, שני נקבי דמעות, לחלוחית, לכלוך יבש/רטוב, פירורים) | crust/eyemacro.py: build, eyeball, build_lids, margin, lashes, brows, puncta, caruncle, tear_meniscus, skin_mat, sclera_mat, iris_mat, crust_mat, blob | v1 | 7 | לוי אהב (22.12) ורוצה שכל עין הבאה תתחיל מזה ותשתפר. חסר: ריסים בקבוצות טבעיות, ורידים עדינים בעור, קמטוטי עפעף, תנועת מצמוץ אמיתית לאורך זמן | eye-crust/סטילס - סבב 2/01a, 002, 013 |
| אצבע אמיתית שמושכת עור (פי 10) | crust/eyemacro.py: finger (על eye/finger_lib.py) | v1 | 5 | נראית מפלסטיק; צריך קפלי עור ונקבוביות חזקים יותר, עיוות העור מתחת לאצבע | eye-crust/סטילס - סבב 2/014 |
| שכבות הדמעות בחתך (תאים, ריר עם סיבים, מים עם חלקיקים, שמן ססגוני) + אבק ועור מת | crust/tearfilm.py: build, layer, volmat, cells_mat, strands, flake | v1 | 5 | התאים גדולים ובולטים מדי, השכבות לא ברורות בלי תוויות | eye-crust/סטילס - סבב 2/005-007 |
| חדר שינה בלילה, אדם ישן, כרית ושמיכה שנופלת על הגוף | crust/humanscene.py: bedroom, sleeper, duvet (raycast על הגוף), pillow | v1 | 6 | קיר ריק מדי, כרית פשוטה | eye-crust/סטילס - סבב 2/010 |
| פנים בשקיפות עם צינורות הדמעות זוהרים | crust/humanscene.py: xray_skin, ducts | v1 | 5 | הצינורות חלשים | eye-crust/סטילס - סבב 2/15b |
| דמעות זולגות על לחיים + טיפה מהאף | crust/humanscene.py: tears | v1 | 6 | | eye-crust/סטילס - סבב 2/016 |
| מישהו משפשף את העין באגרוף (תנועה מעגלית לפי T) | crust/humanscene.py: rub_scene (hacts.aim_arm + damped track לכף היד) | v1 | 6 | | eye-crust/סטילס - סבב 2/01c |
| גוון עור כהה יותר לדמויות הספרייה | crust/humanscene.py: darken | v1 | - | לוי 22.12: הפנים טיפה יותר כהות | |
| עין אנושית במקרו: עפעפיים שנפתחים/נעצמים, ריסים, קשתית ירוקה, לובן עם כלי דם, הבליטה הוורודה ושני נקבי הדמעות בפינה | crust/eyemacro.py: build(o_up, o_lo, pull, look, crust, dry, crumbs, night), skin_mat (גוון העור שלה), eyeball, margin_point | v3 | 7 | עור בפינה חלק מדי; הנקבים קטנים, צריך לסמן בגרפיקה | eye-crust/תצוגת ספרייה/עין-מקרו.jpg |
| גוש לכלוך עיניים יבש + פירורים + חוטי ריר | crust/eyemacro.py: crust_cluster, crust_mat (פרמטר יובש 0..1) | v3 | 7 | במקרו קרוב עדיין מזכיר פופקורן; צריך יותר שכבות דקות ושקיפות בקצוות | eye-crust/תצוגת ספרייה/גוש-לכלוך-מקרו.jpg |
| דמעה שזולגת על עור אמיתי ומתייבשת (פס רטוב שגדל, שארית מלח) | crust/anim.py: shot_drycheek (מסלול על העור ב-ray cast, bevel_factor_end מונפש, Alpha מונפש) | v1 | 6 | הטיפה נראית כמו דיסק; צריך השתקפות חלון ועיוות של העור מתחתיה | eye-crust/תצוגת ספרייה/דמעה-זולגת.jpg |
| חתך עין חצויה מהצד + שכבות הדמעה (שמן, מים, ריר עם סיבים) + אבק ועור מת שנופלים ונתקעים | crust/halfeye.py: build(show, phase, close), debris(phase רציף 0..2) | v2 | 7 | אין תנועה פנימית בשכבות (זרימה עדינה) | eye-crust/תצוגת ספרייה/שכבות-הדמעה.jpg |
| חתך שכבות דמעה בסגנון ספר | crust/tearsect.py: build, skin_flake | v1 | 6 | שטוח מדי | eye-crust/סטילס - סבב 6 רמה רפואית |
| צינורות הדמעות זוהרים בתוך הפנים (רנטגן), זרימה לפי T | crust/humanscene.py: ducts, xray_skin, face_scene("xray") | v1 | 6 | הזוהר עבה מדי, מסתיר את האף | eye-crust/תצוגת ספרייה/צינורות-הדמעות.jpg |
| ילד בוכה: יבבות, ראש קופץ, דמעות רטובות | crust/humanscene.py: tears, face_scene("cry"); crust/anim.py: shot_cry | v1 | 5 | הדמות של הילד פשוטה; חסרה נזלת שזזה | eye-crust/תצוגת ספרייה/בכי.jpg |
| אצבע שמושכת עפעף תחתון | crust/eyemacro.py: finger; crust/cshot.py: SHOT 14t | v1 | 6 | ציפורן וקפלי עור פשוטים | eye-crust/תצוגת ספרייה/אצבע-מושכת-עפעף.jpg |
| שעון קיר עם מחוגים מסתובבים (טיים-לאפס) | crust/anim.py: wall_clock | v1 | 7 | בלי זכוכית ומספרים | eye-crust/תצוגת ספרייה/שעון-קיר-וזמן-עובר.jpg |
| שעון מעורר עם פעמונים שרועד | crust/anim.py: alarm_clock | v1 | 6 | פלסטיק חלק מדי | - |
| פעולות של האישה: מתיחה ופיהוק, שפשוף עין באגרוף, עין דביקה שנפתחת, מבט מופתע, מצמוצים, שינה עם נשימה | crust/anim.py: shot_yawn, shot_rub, shot_openeye, shot_glance, shot_day, shot_sleep, _rot, _blinks; humans/hacts.py, hface.py | v1 | 7 | ידיים בשפשוף עדיין נוקשות | eye-crust/תצוגת ספרייה/שינה-בלילה.jpg |
| חדר שינה בבוקר ובלילה + מיטה, כרית, שמיכה | crust/humanscene.py: bedroom, wake_scene, sleeper, rub_scene | v2 | 7 | שמיכה לא נראית בצילום קרוב | eye-crust/תצוגת ספרייה/שינה-בלילה.jpg |
| דג חכאי נקבה (עור רציף, לסת זזה, שיניים, סנפירים, פנס זוהר) | angler/creature.py: build_female, teeth, female_fins, lure, barbel + rig.Female | v1 | 9 | אין התנגשות שיניים כשהפה נסגר עד הסוף | anglerfish/סטילס |
| דג קטן שוחה (זכר חכאי, גוף מתגלגל, עיניים זזות) | angler/creature.py: build_male, male_fins + rig.FreeMale | v1 | 9 | אין קשקשים (לחכאי אין) | anglerfish/סטילס |
| חלון רנטגן בעור + כלי דם שצומחים ופועמים | angler/look.py: skin(xr_), xray_faces, vessel; creature.vessels | v1 | 8 | כבד יותר לרינדור | anglerfish/סטילס |
| ים עמוק: רקע, אובך לפי מרחק, שלג ימי | angler/look.py: sea, snow, out(fog) | v1 | 8 | אין זרם שמזיז את החלקיקים | anglerfish/סטילס |
| פיסול אורגני מהיר (SDF ומארצ'ינג קיובס) | angler/sdf.py | v1 | 9 | בסיס לכל יצור או איבר | - |
| רובוט מחקר תת ימי קטן | angler/film.py: rov | v1 | 7 | בלי בלאי וחלודה | anglerfish/סטילס |
| תאי חיסון (תא עגול עם אצבעות, ותא זולל עם זרועות) | angler/creature.py: cell, cell2; תנועת נחיל והצמדה לעור: film.py s14 | v2 | 8 | התאים לא משתטחים כשהם נוחתים | anglerfish/סטילס |
| עין שמתעכרת, מתמלאת כלי דם, והעור נסגר עליה | angler/look.py: eyemat (cloud, film); creature.male (eye) | v2 | 8 | אין עפעף אמיתי | anglerfish/סטילס |
| מצלמה: מסלול רציף בלי עצירות, רעד יד, טשטוש תנועה במעבר מהיר | angler/film.py: fly, keys, hand, cam | v1 | 9 | - | - |
| קריינות לכמה גרסאות (עברית, אנגלית, טרייל) מאותו סרטון | angler/lines.py + compose.py עם EN=1 / TRIAL=1 | v1 | 9 | זמני המילים באנגלית דורשים ריצת stt.yml | - |
| אש אמיתית (סימולציה תלת ממדית, קלף שפונה למצלמה, אורות מהבהבים, ניצוצות) | pigeon/fire3d.py (אפייה), pigeon/kit.py: class Fire; film.py: licks (להבות בין הבולים) | v2 | 9 | הלהבה הגדולה מאחורי הערמה, לא נפחית | pigeon/ |
| עולם הרים בשקיעה: אדמה סרוקה, עשב, סלעים, עצים, אובך לפי מרחק, שמיים | pigeon/world.py: terrain, landmat, flora, scatter, nature; kit.sky, sun | v1 | 9 | עצים רחוקים פשוטים | pigeon/ |
| עיר עתיקה בחומה, עיירה על גבעה עם חלונות מוארים, מגדל מדרגות בבלי | pigeon/world.py: city, haifa, babel, ashlar, Blocks | v2 | 8 | בתים מאותה תבנית | pigeon/ |
| ערמת בולים, לפיד ביד, טבעת אבנים | pigeon/world.py: pyre, ring, log; people.py: torch | v1 | 8 | - | pigeon/ |
| יונה ונץ עם נוצות אמיתיות: עמידה, כיפוף ראש, מעוף, נחיתה | pigeon/bird.py: Bird (body, wings, fly, put) | v1 | 8 | החזה נראה קצת מקופל מקרוב | pigeon/ |
| דמות: תנוחה לפי צירי עולם, רגליים נעולות לרצפה, יד שבאמת מחזיקה מקל/כלוב/נייד/עט | pigeon/people.py: Guy (pose, step, arm, stick, hold, grip, fingers, tips, fix, face) | v3 | 9 | - | pigeon/ |
| חולצה צבועה עם קפלים, נקבוביות לתקריב יד, נעליים בלי מותג, קו שיער מתוקן | pigeon/people.py: recolor, pores, shoes, _face_forward | v2 | 8 | הקפלים בחומר, לא בגיאומטריה | pigeon/ |
| גלימת צמר עם ברדס וחבל | pigeon/people.py: robe | v1 | 8 | הבד זז עם העצמות, בלי סימולציה | pigeon/ |
| כלוב קלוע, שובך, פתק שנקשר לרגל, חוט אדום | pigeon/scenes2.py: cage, s09, s11, s12 | v1 | 8 | - | pigeon/ |
| עמודי טלגרף, חוט שנמתח, מפתח מורס עם ניצוץ, סרט נייר, טלפון עתיק וטלפון חוגה | pigeon/scenes2.py: s15 עד s19 | v1 | 8 | - | pigeon/ |
| נייד עם מסך צ'אט חי בלי לוגו | pigeon/scenes2.py: chat, Phone | v2 | 9 | - | pigeon/ |
| סיב אור: הודעה שהופכת להבזקים, כבל תת ימי חתוך | pigeon/scenes2.py: s21, s22 | v1 | 8 | - | pigeon/ |
| צלילים מאפס בלי הקלטות: אש, התלקחות, רוח, צרצרים, חליפה באוויר | pigeon/sound.py | v1 | 8 | - | - |
| דף אחד עם כל הסצנות והקריינות | pigeon/board.py | v1 | 9 | - | - |
