// THE SCORE for the shaving short. One timeline read by the picture (film.js, s3d/hair3d.js).
// Times come from the real word boundaries of the recorded narration (out/vo_el_words.json).
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const DURATION = 43.0;

  // narration lines: [start, end] measured from the ElevenLabs recording
  const LINES = [
    [0.00, 3.08, 'האם השיער באמת נהיה עבה יותר כשמגלחים אותו?'],
    [3.64, 5.20, 'בוא נתקרב לשערה אחת.'],
    [5.58, 10.60, 'הקצה שלה לא נגמר ישר, יש לו שפיץ קטן, כמו חוד של עיפרון.'],
    [11.08, 18.48, 'עכשיו כשאתה מעביר סכין גילוח, הוא מוריד את השפיץ, וחותך עד לגזע של השיער, שהוא יותר עבה ורחב.'],
    [19.00, 24.12, 'ואז כשהשיער גודל בחזרה, הוא גודל בלי השפיץ, והוא נראה רחב יותר.'],
    [24.66, 32.60, 'בשנת אלף תשע מאות עשרים ושמונה חוקרים מדדו שיערות של אנשים, לפני ואחרי גילוח. והתוצאה? אותו דבר.'],
    [32.62, 36.88, 'מה שאתה מגלח כבר מת, והשורש יושב מתחת לעור.'],
    [36.88, 39.46, 'אז האם זה באמת גודל עבה יותר?'],
    [40.06, 41.60, 'לא. זה אשליה.'],
  ];

  const ev = {
    q: 0.00,            // the question, wide over the arm
    zoom: 3.47,         // "בוא נתקרב" - the dive begins
    open: 4.02,         // the front half of the skin slides away: the cutaway
    tipShot: 5.58,      // "הקצה שלה לא נגמר ישר"
    tipMark: 8.10,      // "יש לו שפיץ קטן" - the tip is marked
    pencil: 9.55,       // "כמו חוד של עיפרון"
    razor: 11.08,       // the razor enters
    slice: 14.35,       // the blade passes through the shaft, on "השפיץ"
    stem: 15.80,        // "וחותך עד לגזע" - the wide blunt stump
    regrow: 18.95,      // it grows back without the tip
    y1928: 24.55,       // the 1928 bench
    dead: 32.60,        // the shaft is dead, the root is alive
    why: 36.85,         // "אז האם זה באמת גודל עבה יותר?"
    end: 40.00,         // "לא. זה אשליה." - back out to the arm we opened on
  };

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const ramp = (t, a, b) => sm((t - a) / (b - a));

  // ---------- the world state at time t ----------
  function st(t) {
    const open = ramp(t, ev.open, ev.open + 0.85);             // cutaway: front half gone
    const dive = ramp(t, ev.zoom, ev.open + 1.1);              // the push from surface to cross-section
    const gTip = ramp(t, ev.tipMark, ev.tipMark + 0.4) * (1 - ramp(t, ev.razor + 0.2, ev.razor + 0.8));
    const pencil = ramp(t, ev.pencil, ev.pencil + 0.5) * (1 - ramp(t, ev.razor - 0.5, ev.razor + 0.1));
    // the razor sweeps across; the blade crosses the shaft at ev.slice
    const razor = ramp(t, ev.razor + 0.6, ev.slice + 2.5);   // half-way across exactly at ev.slice
    const cut = t >= ev.slice ? 1 : 0;
    // after the cut the shaft is a stump; then it grows again, blunt
    const grow = ramp(t, ev.regrow + 0.5, ev.y1928 - 0.6);
    const gStem = ramp(t, ev.stem, ev.stem + 0.4) * (1 - ramp(t, ev.y1928 - 1.2, ev.y1928 - 0.6));
    const archive = ramp(t, ev.y1928, ev.y1928 + 0.5) * (1 - ramp(t, ev.dead - 0.6, ev.dead));
    const gRoot = ramp(t, ev.dead + 0.9, ev.dead + 1.4) * (1 - ramp(t, ev.why, ev.why + 0.4));
    // shaft length above the skin, in world units
    const L0 = 3.80;
    const shaft = cut ? 0.22 + grow * 2.55 : L0;
    return {
      t, open, dive, gTip, pencil, razor, cut, grow, gStem, archive, gRoot,
      set: (t < ev.zoom || t >= ev.end) ? 'arm' : (t >= ev.y1928 && t < ev.dead) ? 'lab' : 'macro',
      shaft, tipTaper: cut ? 0 : 1,
      part: t < ev.razor ? 1 : t < ev.y1928 ? 2 : t < ev.end ? 3 : 4,
    };
  }

  const api = { FPS, FORMAT, W, H, SAFE, DURATION, ev, LINES, st, clamp, sm, ramp };
  if (node) module.exports = api; else globalThis.SCORE = api;
})();
