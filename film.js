// The film: camera, callouts, the 1928 archive look and captions. World = s3d/hair3d.js, timeline = score.js.
(function () {
  const S = globalThis.SCORE, ev = S.ev, W = S.W, H = S.H;
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const L3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
  const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
  const io = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
  const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  let E = null, SC = null;
  const FONT = (w, px) => `${w} ${px}px Rubik, Inter, sans-serif`;

  // ---------- camera ----------
  function camAt(t, s) {
    const HZ = 0.035;
    let p, g, f = 38;
    if (t < ev.zoom) {
      // A: above the skin, a field of stubble, slow push toward the hero hair
      const k = io(t / ev.zoom);
      p = [lerp(6.5, 4.2, k), lerp(5.4, 3.6, k), lerp(14.5, 10.5, k)];
      g = [lerp(0.6, 0.2, k), lerp(1.0, 1.5, k), lerp(-4.0, -1.4, k)];
      f = lerp(42, 38, k);
    } else if (t < ev.tipShot) {
      // B: the dive — down to eye level with the cut face as the front half slides away
      const k = io((t - ev.zoom) / (ev.tipShot - ev.zoom));
      p = L3([4.2, 3.6, 10.5], [0.55, 0.05, 3.45], k);
      g = L3([0.2, 1.5, -1.4], [-0.02, -0.35, 0.0], k);
      f = lerp(38, 40, k);
    } else if (t < ev.razor) {
      // C: climb the shaft to the point, then hold on it
      const k = io((t - ev.tipShot) / 1.9), h = io((t - ev.pencil) / 1.2);
      p = L3([0.55, 0.05, 3.45], [0.60, 3.42, 2.05], k);
      g = L3([-0.02, -0.35, 0.0], [-0.76, 3.56, HZ], k);
      p = L3(p, [0.55, 3.40, 1.95], h); g = L3(g, [-0.78, 3.50, HZ], h);
      f = lerp(40, 30, Math.max(k, h));
    } else if (t < ev.stem) {
      // D: pull back for the razor, follow the blade through the shaft
      const k = io((t - ev.razor) / 1.4);
      p = L3([0.55, 3.40, 1.95], [1.6, 1.85, 6.0], k);
      g = L3([-0.78, 3.62, HZ], [0.0, 1.55, HZ], k);
      f = lerp(28, 38, k);
    } else if (t < ev.regrow) {
      // E: close on the blunt stump at skin level
      const k = io((t - ev.stem) / 1.2);
      p = L3([1.6, 1.85, 6.0], [0.90, 0.42, 1.8], k);
      g = L3([0.0, 1.55, HZ], [-0.05, 0.26, HZ], k); f = lerp(38, 30, k);
    } else if (t < ev.y1928) {
      // F: hold while it grows back
      const k = io((t - ev.regrow) / 3.4);
      p = L3([0.82, 0.46, 1.7], [1.6, 1.9, 4.6], k);
      g = L3([-0.05, 0.26, HZ], [0.0, 1.5, HZ], k); f = lerp(30, 36, k);
    } else if (t < ev.dead) {
      // G: the archive — a wide, flat, documentary framing
      const k = io((t - ev.y1928) / (ev.dead - ev.y1928));
      p = [lerp(-3.2, 3.4, k), lerp(3.2, 2.8, k), 9.5]; g = [0, 1.4, -1.6]; f = 40;
    } else if (t < ev.horm) {
      // H: down to the living root under the skin
      const k = io((t - ev.dead) / 1.6);
      p = L3([3.4, 2.8, 9.5], [1.15, -1.35, 2.1], k);
      g = L3([0, 1.4, -1.6], [0.1, -1.5, HZ], k); f = lerp(40, 30, k);
    } else {
      // I: back out to the surface, the answer
      const k = io((t - ev.horm) / 3.2), e = io((t - ev.end) / 2.2);
      p = L3([1.15, -1.35, 2.1], [2.6, 2.1, 6.4], k);
      g = L3([0.1, -1.5, HZ], [0.1, 1.4, HZ], k);
      p = L3(p, [5.0, 4.2, 11.0], e); g = L3(g, [0.3, 0.8, -1.8], e);
      f = lerp(30, 38, Math.max(k, e));
    }
    return { p, g, f };
  }

  // ---------- 2D finishing ----------
  function finish(ctx, src, t, s) {
    ctx.save();
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(src, 0, 0, W, H);
    if (s.archive > 0.01) {                                   // the 1928 reel: sepia, gate weave, scratches
      const a = s.archive;
      ctx.globalAlpha = a * 0.55; ctx.globalCompositeOperation = 'color';
      ctx.fillStyle = '#c9a469'; ctx.fillRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
      const fr = Math.floor(t * 18);
      ctx.globalAlpha = a * 0.5; ctx.strokeStyle = '#2b1d0d'; ctx.lineWidth = 2;
      for (let i = 0; i < 5; i++) {
        if (hash(fr * 7 + i) > 0.55) continue;
        const x = hash(fr * 13 + i * 3) * W;
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + (hash(fr + i) - 0.5) * 24, H); ctx.stroke();
      }
      ctx.globalAlpha = a * (0.1 + 0.16 * hash(fr));          // flicker
      ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
      ctx.globalAlpha = 1;
    }
    ctx.restore();
  }

  // ---------- callouts: a leader line to a point in the world ----------
  function tag(ctx, S3, world, text, k, dx, dy) {
    if (k <= 0.002) return;
    const v = new E.THREE.Vector3(world[0], world[1], world[2]).project(S3.cam);
    const x = (v.x * 0.5 + 0.5) * W, y = (-v.y * 0.5 + 0.5) * H;
    const bx = clamp(x + dx, 150, W - 150), by = clamp(y + dy, 240, H - 420);
    ctx.save(); ctx.globalAlpha = k;
    ctx.strokeStyle = '#F57423'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(bx, by); ctx.stroke();
    ctx.beginPath(); ctx.arc(x, y, 9, 0, 6.2832); ctx.fillStyle = '#F57423'; ctx.fill();
    ctx.font = FONT(800, 50); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.direction = 'rtl';
    const w = ctx.measureText(text).width + 44;
    ctx.fillStyle = 'rgba(10,12,16,0.82)';
    ctx.beginPath(); ctx.roundRect(bx - w / 2, by - 36, w, 66, 14); ctx.fill();
    ctx.strokeStyle = 'rgba(245,116,35,0.9)'; ctx.lineWidth = 3; ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.fillText(text, bx, by - 2);
    ctx.restore();
  }

  function labels(ctx, t, s) {
    const TIPY = s.shaft, HZ = 0.035;
    tag(ctx, SC, [-Math.sin(E.TILT) * TIPY, Math.cos(E.TILT) * TIPY - 0.06, HZ], 'השפיץ', s.gTip, -280, 230);
    tag(ctx, SC, [-Math.sin(E.TILT) * 0.28, 0.28, HZ], 'הגזע, רחב יותר', s.gStem, 330, -210);
    tag(ctx, SC, [0.33, E.BULB, HZ], 'השורש, החלק החי', s.gRoot, 320, -130);
  }

  // ---------- a pencil drawn beside the hair, for the comparison ----------
  function pencil(ctx, t, s) {
    if (s.pencil <= 0.01) return;
    const k = s.pencil, x = W * 0.70, y = H * 0.44, L = 640, w = 80;
    ctx.save(); ctx.globalAlpha = k;
    ctx.translate(x, y); ctx.rotate(0.12); ctx.scale(1, 1);
    ctx.fillStyle = '#e8a93a'; ctx.beginPath(); ctx.roundRect(-w / 2, -L / 2, w, L * 0.72, 6); ctx.fill();
    ctx.fillStyle = '#c98c24'; ctx.fillRect(-w / 2, -L / 2, w * 0.3, L * 0.72);
    ctx.fillStyle = '#f0d6ad';                                  // the sharpened cone
    ctx.beginPath(); ctx.moveTo(-w / 2, L * 0.22); ctx.lineTo(w / 2, L * 0.22); ctx.lineTo(0, L * 0.47); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#2b2b2b';
    ctx.beginPath(); ctx.moveTo(-w * 0.17, L * 0.385); ctx.lineTo(w * 0.17, L * 0.385); ctx.lineTo(0, L * 0.47); ctx.closePath(); ctx.fill();
    ctx.restore();
    ctx.save(); ctx.globalAlpha = k; ctx.font = FONT(800, 44); ctx.textAlign = 'center'; ctx.direction = 'rtl';
    ctx.fillStyle = '#F57423'; ctx.fillText('אותו חוד', x, y - L * 0.60);
    ctx.restore();
  }

  // ---------- the archive card ----------
  function archive(ctx, t, s) {
    if (s.archive <= 0.01) return;
    const k = s.archive, show = clamp((t - ev.y1928) / 0.5) * (1 - clamp((t - ev.y1928 - 3.4) / 0.5));
    if (show <= 0.01) return;
    ctx.save(); ctx.globalAlpha = k * show; ctx.textAlign = 'center'; ctx.direction = 'ltr';
    ctx.font = FONT(900, 150); ctx.fillStyle = '#f6e6c8';
    ctx.strokeStyle = 'rgba(20,12,4,0.85)'; ctx.lineWidth = 12; ctx.lineJoin = 'round';
    ctx.strokeText('1928', W / 2, H * 0.3); ctx.fillText('1928', W / 2, H * 0.3);
    ctx.restore();
  }

  // ---------- captions, burned in, from the narration lines ----------
  const CAPS = [];
  for (const [a, b, text] of S.LINES) {
    const words = text.split(' '), parts = []; let cur = [];
    for (const w of words) { cur.push(w); if (cur.length >= 3 || (/[,.?!]$/.test(w) && cur.length >= 2)) { parts.push(cur.join(' ')); cur = []; } }
    if (cur.length) parts.push(cur.join(' '));
    const wts = parts.map((p) => p.replace(/[^\u05d0-\u05eaA-Za-z0-9]/g, '').length + 2);
    const tot = wts.reduce((x, y) => x + y, 0);
    let acc = 0;
    for (let i = 0; i < parts.length; i++) {
      const t0 = a + (b - a) * acc / tot; acc += wts[i];
      CAPS.push([t0, a + (b - a) * acc / tot - 0.02, parts[i].replace(/[,.]$/, '')]);
    }
  }
  function strokeText(ctx, s2, x, y, size, col) {
    ctx.font = FONT(900, size); ctx.lineJoin = 'round'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.lineWidth = size * 0.19; ctx.strokeStyle = 'rgba(6,8,12,0.92)'; ctx.strokeText(s2, x, y);
    ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 16; ctx.fillStyle = col; ctx.fillText(s2, x, y); ctx.shadowBlur = 0;
  }
  function caption(ctx, c, t) {
    const [a, b, text] = c; if (t < a || t >= b) return;
    const pop = clamp((t - a) / 0.08), size = 76;
    ctx.save(); ctx.font = FONT(900, size); ctx.direction = 'rtl';
    const words = text.split(' '), lines = []; let ln = '';
    for (const w of words) { const tr = ln ? ln + ' ' + w : w; if (ctx.measureText(tr).width > W - 220 && ln) { lines.push(ln); ln = w; } else ln = tr; }
    lines.push(ln);
    const cy = H * 0.775, lh = size * 1.2, top = cy - (lines.length - 1) * lh / 2;
    const k = 0.9 + 0.1 * pop; ctx.translate(W / 2, cy); ctx.scale(k, k); ctx.translate(-W / 2, -cy); ctx.globalAlpha = pop;
    lines.forEach((l, i) => strokeText(ctx, l, W / 2, top + i * lh, size, '#fff'));
    ctx.restore();
  }

  Studio.film({
    async init() {
      const f = new FontFace('Rubik', 'url(fonts/rubik-he-900.woff2)', { weight: '900' });
      document.fonts.add(f); await f.load();
      E = HAIR; SC = HAIR.build(W, H);
    },
    draw(ctx, t) {
      const s = HAIR.apply(SC, t);
      const c = camAt(t, s);
      const src = HAIR.shot(SC, c.p, c.g, c.f);
      finish(ctx, src, t, s);
      labels(ctx, t, s);
      pencil(ctx, t, s);
      archive(ctx, t, s);
      for (const cp of CAPS) caption(ctx, cp, t);
    },
    post: { vignette: 0.40, grain: 0.03 },
    fadeOut: 0,
  });
})();
