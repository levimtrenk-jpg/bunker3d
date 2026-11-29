// The gum film: camera, clock, hook title, captions. World = s3d/gum3d.js, timeline = score.js.
(function () {
  const S = globalThis.SCORE, ev = S.ev, W = S.W, H = S.H;
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const L3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
  const io = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
  const FONT = (px) => `900 ${px}px Rubik, sans-serif`;
  let SC = null;

  // one continuous tracking move: face 3/4 -> ride down with the gum -> settle on the stomach, slow orbit
  function camAt(t) {
    const g = SC.gum.position, C = GUM.STOM_C;
    if (t < ev.b1) {                         // A: wide on the cut body, swinging from the front to the side
      const k = io(t / ev.b1), an = lerp(0.12, 0.62, k), r = lerp(17.5, 15.0, k);
      return { p: [r * Math.sin(an), lerp(11.6, 11.2, k), r * Math.cos(an)], g: [0.1, lerp(10.6, 10.2, k), 0], f: 34, dof: 0.002 };
    }
    if (t < ev.b2) {                         // B1: the neck in profile - tongue, trachea, the wad entering the esophagus
      const k = io((t - ev.b1) / (ev.b2 - ev.b1));
      return { p: [lerp(3.3, 2.5, k), lerp(13.7, 12.9, k), lerp(4.4, 3.3, k)], g: [0.1, lerp(13.0, 12.3, k), 0.15], f: 30, dof: 0.004 };
    }
    if (t < ev.b3) {                         // B2: riding the open esophagus just behind it
      const s2 = SCORE.st(t), u = Math.max(0, (s2.fall - 0.12) / 0.70 - 0.075);
      const P = GUM.ESO.getPointAt(u);
      return { p: [P.x + 0.22, P.y + 0.06, P.z + 0.52], g: [g.x, g.y - 0.02, g.z], f: 40, dof: 0.004 };
    }
    if (t < ev.dive) {                       // B3: back out wide, the halved body, the wad nearing the stomach
      const k = io((t - ev.b3) / (ev.dive - ev.b3));
      return { p: [lerp(3.2, 4.6, k), lerp(8.6, 9.4, k), lerp(5.6, 9.0, k)], g: [lerp(0.2, 0.5, k), lerp(8.0, 7.3, k), 0.1], f: 32, dof: 0.003 };
    }
    if (t < ev.sweet) {                      // C: into the acid, settling with it
      const k = io((t - ev.dive) / (ev.sweet - ev.dive)), fol = io((t - ev.dive) / (ev.land - ev.dive + 0.3));
      return { p: [C.x + lerp(0.7, 0.55, k), C.y + lerp(0.6, 0.26, k), C.z + lerp(1.25, 0.85, k)],
        g: [lerp(g.x, C.x, fol), lerp(g.y, C.y - 0.04, fol), lerp(g.z, C.z, fol)], f: lerp(42, 36, k), dof: 0.01 };
    }
    if (t < ev.base) {                       // D: macro, the colour draining
      const k = io((t - ev.sweet) / (ev.base - ev.sweet)), an = 0.75 - 0.6 * k, r = lerp(0.85, 0.68, k);
      return { p: [g.x + r * Math.sin(an), g.y + 0.12, g.z + r * Math.cos(an)], g: [g.x, g.y, g.z], f: 34, dof: 0.02 };
    }
    const k = io((t - ev.base) / (S.DURATION - ev.base)), an = -0.3 + 0.25 * k, r = lerp(0.8, 1.0, k);
    return { p: [g.x + r * Math.sin(an), g.y + 0.14 + 0.04 * k, g.z + r * Math.cos(an)], g: [g.x, g.y - 0.02, g.z], f: 34, dof: 0.016 };
  }

  // transitions done on the finished frame
  let TMP = null;
  function tmp() { if (!TMP) { TMP = document.createElement('canvas'); TMP.width = W; TMP.height = H; } return TMP; }
  function zoomBlur(ctx, amt) {                // push-through
    const c = tmp(), x = c.getContext('2d'); x.clearRect(0, 0, W, H); x.drawImage(ctx.canvas, 0, 0);
    ctx.save(); for (let i = 1; i <= 7; i++) { const s = 1 + amt * i * 0.06; ctx.globalAlpha = 0.22; ctx.drawImage(c, W / 2 - W * s / 2, H * 0.5 - H * s / 2, W * s, H * s); } ctx.restore();
  }
  function whip(ctx, amt) {                    // horizontal whip pan
    const c = tmp(), x = c.getContext('2d'); x.clearRect(0, 0, W, H); x.drawImage(ctx.canvas, 0, 0);
    ctx.save(); for (let i = -6; i <= 6; i++) { ctx.globalAlpha = 0.14; ctx.drawImage(c, i * amt * 26, 0); } ctx.restore();
  }
  function flash(ctx, a, col) { if (a <= 0) return; ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); }

  // a label tied to a 3D point, with a leader line
  function tag(ctx, pos3, text, col, a, side) {
    if (a <= 0) return;
    const v = pos3.clone().project(SC.cam), x = (v.x * 0.5 + 0.5) * W, y = (-v.y * 0.5 + 0.5) * H;
    side = x > W / 2 ? -1 : 1; const lx = x + side * 220, ly = y - 260;
    ctx.save(); ctx.globalAlpha = a;
    ctx.strokeStyle = col; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(lx, ly); ctx.lineTo(lx + side * 30, ly); ctx.stroke();
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, 10, 0, 7); ctx.fill();
    ctx.font = FONT(64); const w = ctx.measureText(text).width + 60, bx = Math.max(40, Math.min(W - 40 - w, side > 0 ? lx + 30 : lx - 30 - w));
    ctx.fillStyle = 'rgba(12,8,14,0.82)'; ctx.beginPath(); ctx.roundRect(bx, ly - 50, w, 100, 24); ctx.fill();
    ctx.strokeStyle = col; ctx.lineWidth = 4; ctx.stroke();
    stroke(ctx, text, bx + w / 2, ly + 2, 64, col);
    ctx.restore();
  }

  function caption(ctx, t) {
    for (const [a, b, text] of S.LINES) {
      if (t < a || t >= b) continue;
      // 2-3 words at a time, timed by length
      const words = text.split(' '), parts = []; let cur = [];
      const glue = /^(של|את|הוא|היא|מעין|עם|על|כמו|ו|ה|ב|ל|מ|שני|כל)$/;
      for (const w of words) { cur.push(w); if ((cur.length >= 3 || /[,.:?]$/.test(w)) && !glue.test(w.replace(/[,.:?]/g, ''))) { parts.push(cur.join(' ')); cur = []; } }
      if (cur.length) parts.push(cur.join(' '));
      const wt = parts.map((p) => p.length + 3), tot = wt.reduce((x, y) => x + y, 0);
      let acc = 0, i = 0; for (; i < parts.length; i++) { acc += wt[i]; if ((t - a) / (b - a) < acc / tot) break; }
      const p = parts[Math.min(i, parts.length - 1)].replace(/[,.:]$/, '');
      const st0 = a + (b - a) * (acc - wt[Math.min(i, parts.length - 1)]) / tot, pop = clamp((t - st0) / 0.09);
      ctx.save(); const cy = H * 0.73, k = 0.88 + 0.12 * pop; ctx.globalAlpha = pop;
      ctx.translate(W / 2, cy); ctx.scale(k, k); stroke(ctx, p, 0, 0, 84, '#fff'); ctx.restore();
    }
  }

  function stroke(ctx, s, x, y, size, col) {
    ctx.font = FONT(size); ctx.lineJoin = 'round'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'rtl';
    ctx.lineWidth = size * 0.2; ctx.strokeStyle = 'rgba(8,4,10,0.95)'; ctx.strokeText(s, x, y);
    ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 18; ctx.fillStyle = col; ctx.fillText(s, x, y); ctx.shadowBlur = 0;
  }

  // the clock that counts years: the hook's "what happens?" device
  function clock(ctx, t, s) {
    const a = clamp((t - 0.4) / 0.3) * (1 - clamp((t - ev.two) / 0.3)); if (a <= 0) return;
    const cx = W - 200, cy = 330, r = 108;
    ctx.save(); ctx.globalAlpha = a;
    ctx.fillStyle = 'rgba(14,10,18,0.86)'; ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.fill();
    ctx.lineWidth = 8; ctx.strokeStyle = '#f2c86a'; ctx.stroke();
    for (let i = 0; i < 12; i++) { const q = i / 12 * Math.PI * 2; ctx.beginPath(); ctx.moveTo(cx + Math.cos(q) * r * 0.8, cy + Math.sin(q) * r * 0.8); ctx.lineTo(cx + Math.cos(q) * r * 0.93, cy + Math.sin(q) * r * 0.93); ctx.lineWidth = 5; ctx.stroke(); }
    const spin = t < ev.close ? t * 0.8 : t * 0.8 + (t - ev.close) * 9;   // the hand races once it starts counting years
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(spin / 12 - 1.6) * 62, cy + Math.sin(spin / 12 - 1.6) * 62); ctx.stroke();
    ctx.strokeStyle = '#ff5a6a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(spin - 1.6) * 88, cy + Math.sin(spin - 1.6) * 88); ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(cx, cy, 10, 0, 7); ctx.fill();
    const pop = s.years > 1 ? 1 + 0.18 * Math.max(0, 1 - ((t - ev.close) * 3.9 % 1) * 4) : 1;
    stroke(ctx, `שנה ${s.years}`, cx, cy + r + 52, 54 * pop, s.years >= 7 ? '#ff5a6a' : '#f2c86a');
    ctx.restore();
  }

  // hook title at the top third: big, in two lines
  function title(ctx, t) {
    const a = clamp(t / 0.12) * (1 - clamp((t - ev.b3) / 0.3)); if (a <= 0) return;
    ctx.save(); ctx.globalAlpha = a;
    const k = 0.85 + 0.15 * io(t / 0.35);
    ctx.translate(W / 2 - 60, 1550); ctx.scale(k, k); ctx.translate(-(W / 2 - 60), -1550);
    stroke(ctx, 'בלעת מסטיק?', W / 2 - 60, 1500, 100, '#ffffff');
    stroke(ctx, 'נשאר 7 שנים בבטן?', W / 2 - 60, 1620, 88, '#ffcf3a');
    ctx.restore();
  }

  Studio.film({
    async init() {
      const f = new FontFace('Rubik', 'url(fonts/rubik_all.ttf)', { weight: '900' });
      document.fonts.add(f); await f.load();
      SC = GUM.build(W, H);
    },
    draw(ctx, t) {
      const s = GUM.apply(SC, t);
      const c = camAt(t);
      { const d = Math.hypot(c.p[0] - c.g[0], c.p[1] - c.g[1], c.p[2] - c.g[2]), a = d * 0.004;
        c.p = [c.p[0] + a * (Math.sin(t * 1.3) + 0.5 * Math.sin(t * 3.1 + 1)), c.p[1] + a * (Math.sin(t * 1.7 + 2) + 0.4 * Math.sin(t * 2.9)), c.p[2] + a * 0.6 * Math.sin(t * 1.1 + 3)]; }
      if (t >= ev.sweet && t < ev.sweet + 0.7) c.dof = lerp(0.06, c.dof, io((t - ev.sweet) / 0.7));   // rack focus in on the cut
      const src = GUM.shot(SC, c.p, c.g, c.f, c.dof);
      // punch-in on the hard cut at "sweet" (scale 1.07 -> 1 over 0.35 s)
      const pk = t >= ev.sweet ? 1 + 0.07 * (1 - io((t - ev.sweet) / 0.35)) : 1;
      ctx.drawImage(src, W / 2 - W * pk / 2, H / 2 - H * pk / 2, W * pk, H * pk);
      { const d = t - ev.dive; if (d > -0.22 && d < 0.18) { zoomBlur(ctx, 1 - Math.abs(d) / 0.22); flash(ctx, 0.55 * (1 - Math.abs(d) / 0.18), '#ffd0e0'); } }
      { const d = t - ev.b2; if (d > -0.2 && d < 0.15) zoomBlur(ctx, 1 - Math.abs(d) / 0.2); }
      { const d = t - ev.b3; if (d > -0.14 && d < 0.14) whip(ctx, 1 - Math.abs(d) / 0.14); }
      { const d = t - ev.b1; if (d > -0.12 && d < 0.12) whip(ctx, 0.7 * (1 - Math.abs(d) / 0.12)); }
      { const d = t - ev.base; if (d > -0.14 && d < 0.14) whip(ctx, 1 - Math.abs(d) / 0.14); }
      title(ctx, t);
      const G = SC.gum.position;
      tag(ctx, G.clone().add(new SC.THREE.Vector3(0.07, 0.04, 0)), 'סוכר וטעם', '#ff6fb0', clamp((t - ev.sweet - 0.5) / 0.25) * (1 - clamp((t - ev.base + 0.2) / 0.2)), 1);
      tag(ctx, new SC.THREE.Vector3(GUM.STOM_C.x + 0.25, GUM.STOM_C.y - 0.05, GUM.STOM_C.z + 0.1), 'חומצת קיבה', '#d8e26a', clamp((t - ev.land - 0.4) / 0.25) * (1 - clamp((t - ev.two - 0.6) / 0.2)), 1);
      tag(ctx, G.clone(), 'בסיס גומי', '#c9ced6', clamp((t - ev.base - 0.35) / 0.25), -1);
      caption(ctx, t);
    },
    post: { vignette: 0.45, grain: 0.025 },
    fadeOut: 0,
  });
})();
