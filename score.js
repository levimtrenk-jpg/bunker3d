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

  const DURATION = 15.5;
  const LINES = [
    [8.40, 10.00, 'המסטיק מורכב משני חלקים.'],
    [10.00, 12.40, 'החלק המתוק: סוכר וחומרי טעם. הגוף סופג אותם והופך אותם לאנרגיה.'],
    [12.40, 15.20, 'החלק השני הוא בסיס של מעין גומי ופלסטיק, שמייצרים בעיקר מנפט.'],
  ];
  // A wide, cut body, front -> side as he swallows | B1 the neck in profile | B2 down the esophagus
  // | B3 wide side, the halved body, it nears the stomach | C it drops into the acid and sinks | D colour drains | E the grey base
  const ev = { mouth: 0.0, b1: 2.0, b2: 3.6, b3: 6.4, dive: 7.4, land: 7.95, two: 8.4, sweet: 10.0, base: 12.4 };

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const ramp = (t, a, b) => sm((t - a) / (b - a));
  const lin = (t, a, b) => clamp((t - a) / (b - a));

  function st(t) {
    let fall;
    if (t < 0.9) fall = 0;
    else if (t < 2.3) fall = 0.12 * sm((t - 0.9) / 1.4);              // over the tongue, slowly
    else if (t < ev.dive) fall = 0.12 + 0.70 * lin(t, 2.3, ev.dive);   // the whole esophagus, steady
    else fall = 0.82 + 0.18 * (lin(t, ev.dive, ev.land) ** 2);
    const sink = ramp(t, ev.land, ev.land + 1.2);
    const inside = t >= ev.dive;
    const drain = ramp(t, ev.sweet + 0.3, ev.base - 0.2);
    const dyeT = ramp(t, ev.sweet + 0.1, ev.base + 0.6);
    const splash = t >= ev.land ? (t - ev.land) : -1;
    return { t, fall, sink, inside, drain, dyeT, splash, squeeze: 0, years: 1 };
  }

  const api = { FPS, FORMAT, W, H, SAFE, DURATION, ev, LINES, st, clamp, sm, ramp, LANG };
  if (node) module.exports = api; else globalThis.SCORE = api;
})();
