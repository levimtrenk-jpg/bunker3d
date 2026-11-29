// THE SCORE for the gum short. Placeholder timings until the narration is recorded.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const q = (node ? (process.env.RQ || '') : (typeof location !== 'undefined' ? location.search : ''));
  const LANG = /lang=en/.test(q) ? 'en' : 'he';

  const DURATION = 10.0;
  const LINES = [
    [3.50, 5.10, 'המסטיק מורכב משני חלקים.'],
    [5.10, 7.40, 'החלק המתוק: סוכר וחומרי טעם. הגוף סופג אותם והופך אותם לאנרגיה.'],
    [7.40, 9.80, 'החלק השני הוא בסיס של מעין גומי ופלסטיק, שמייצרים בעיקר מנפט.'],
  ];
  // A wide body (0-1.6) -> B ride the esophagus (1.6-2.3) -> zoom-blur into C inside the stomach (2.3-5.1)
  // -> cut on "סוכר" to D macro on the wad as its colour drains (5.1-7.4) -> whip to E: the grey base, labelled (7.4-10)
  const ev = { drop: 1.6, dive: 2.3, land: 2.75, close: 2.9, two: 3.5, sweet: 5.1, base: 7.4 };

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const ramp = (t, a, b) => sm((t - a) / (b - a));

  function st(t) {
    const fall = ramp(t, 0.25, ev.land);
    const squeeze = ramp(t, ev.close, ev.close + 1.4);
    const years = t < ev.close ? 1 : 1 + Math.floor(ramp(t, ev.close, ev.close + 1.4) * 6.999);
    const inside = t >= ev.dive;
    const drain = ramp(t, ev.sweet + 0.3, ev.base - 0.2);
    const dyeT = ramp(t, ev.sweet + 0.1, ev.base + 0.6);
    return { t, fall, squeeze, years, inside, drain, dyeT };
  }

  const api = { FPS, FORMAT, W, H, SAFE, DURATION, ev, LINES, st, clamp, sm, ramp, LANG };
  if (node) module.exports = api; else globalThis.SCORE = api;
})();
