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

  const DURATION = 13.0;
  const LINES = [
    [6.00, 7.60, 'המסטיק מורכב משני חלקים.'],
    [7.60, 9.90, 'החלק המתוק: סוכר וחומרי טעם. הגוף סופג אותם והופך אותם לאנרגיה.'],
    [9.90, 12.60, 'החלק השני הוא בסיס של מעין גומי ופלסטיק, שמייצרים בעיקר מנפט.'],
  ];
  // A wide (0-1.2) | B1 side, entering the throat (1.2-2.2) | B2 inside the esophagus, chasing it down (2.2-3.3)
  // | B3 from below at the stomach's entrance, it comes toward us (3.3-4.2) | C inside: it drops into the acid and sinks (4.2-6.0)
  // | D macro, colour drains (7.6-9.9) | E the grey base (9.9-13)
  const ev = { mouth: 0.0, b1: 1.2, b2: 2.2, b3: 3.3, dive: 4.2, land: 4.75, two: 6.0, sweet: 7.6, base: 9.9 };

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const ramp = (t, a, b) => sm((t - a) / (b - a));
  const lin = (t, a, b) => clamp((t - a) / (b - a));

  function st(t) {
    // slow, steady descent: lips (0-0.12) by 1.4 s, the esophagus (0.12-0.82) over 1.4-4.2 s, into the stomach by land
    let fall;
    if (t < 0.4) fall = 0;
    else if (t < 1.4) fall = 0.12 * sm((t - 0.4) / 1.0);
    else if (t < ev.dive) fall = 0.12 + 0.70 * lin(t, 1.4, ev.dive) ** 1.05;
    else fall = 0.82 + 0.18 * (lin(t, ev.dive, ev.land) ** 2);       // falls, accelerating, into the pool
    const sink = ramp(t, ev.land, ev.land + 1.1);                      // settles half under the surface
    const inside = t >= ev.dive;
    const drain = ramp(t, ev.sweet + 0.3, ev.base - 0.2);
    const dyeT = ramp(t, ev.sweet + 0.1, ev.base + 0.6);
    const splash = t >= ev.land ? (t - ev.land) : -1;
    return { t, fall, sink, inside, drain, dyeT, splash, squeeze: 0, years: 1 };
  }

  const api = { FPS, FORMAT, W, H, SAFE, DURATION, ev, LINES, st, clamp, sm, ramp, LANG };
  if (node) module.exports = api; else globalThis.SCORE = api;
})();
