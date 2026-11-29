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
    const AY = E.ARMY;
    if (t < ev.zoom || t >= ev.end) {
      // one continuous move: the whole arm -> down the razor -> onto the blade as it shaves
      const SC2 = 0.42;
      const stroke = sm(clamp((t - 1.1) / 5.2));
      const ax = 2.6 - stroke * 11.0;
      const uu = Math.max(0, Math.min(1, (3.6 - ax) / 20.0));
      const rad = 0.92 + 1.05 * Math.pow(uu, 0.85) + 0.17 * Math.sin(uu * Math.PI * 1.15);
      const CY = Math.cos(0.62), SY = Math.sin(0.62);
      const rx = (-0.6 + ax * CY) * SC2, ry = AY + (-1.2 + rad) * SC2, rz = (2.0 - ax * SY) * SC2;
      let p2, g2, f2, dof2;
      if (t < 1.55) {                                   // A1: the arm from the side, every hair visible
        const k = io(t / 1.55);
        p2 = [lerp(2.4, 1.7, k), AY + lerp(1.05, 0.88, k), lerp(6.2, 5.2, k)];
        g2 = [lerp(-0.35, -0.28, k), AY + lerp(0.34, 0.33, k), lerp(0.4, 0.5, k)];
        f2 = lerp(40, 38, k); dof2 = 0.006;
      } else if (t < 2.55) {                            // A2: slide down the razor to the blade
        const k = io((t - 1.55) / 1.0);
        p2 = [lerp(1.7, rx + 0.78, k), AY + lerp(0.88, ry - AY + 0.16, k), lerp(5.2, rz + 1.22, k)];
        g2 = [lerp(-0.28, rx - 0.10, k), lerp(AY + 0.33, ry + 0.03, k), lerp(0.5, rz, k)];
        f2 = lerp(38, 30, k); dof2 = lerp(0.006, 0.016, k);
      } else if (t < ev.zoom) {                         // A3: on the edge, hairs falling as it passes
        const k = io((t - 2.55) / (ev.zoom - 2.55));
        p2 = [lerp(rx + 0.78, rx + 0.34, k), lerp(ry + 0.16, ry + 0.08, k), lerp(rz + 1.22, rz + 0.58, k)];
        g2 = [lerp(rx - 0.16, rx - 0.14, k), lerp(ry + 0.03, ry + 0.02, k), rz + 0.10];
        f2 = lerp(30, 24, k); dof2 = lerp(0.016, 0.026, k);
      } else {                                          // J: the last line. Back to the arm we opened on.
        const k = io((t - ev.end) / 2.6);
        p2 = [lerp(1.55, 2.75, k), AY + lerp(0.80, 1.22, k), lerp(4.6, 6.9, k)];
        g2 = [lerp(-0.26, -0.38, k), AY + lerp(0.33, 0.34, k), lerp(0.5, 0.4, k)];
        f2 = lerp(36, 41, k); dof2 = 0.005;
      }
      return { p: p2, g: g2, f: f2, dof: dof2 };
    } else if (t < ev.tipShot) {
      // B: the dive — down to eye level with the cut face as the front half slides away
      const k = io((t - ev.zoom) / (ev.tipShot - ev.zoom));
      p = L3([4.2, 3.6, 10.5], [0.55, 0.05, 3.45], k);
      g = L3([0.2, 1.5, -1.4], [-0.02, -0.35, 0.0], k);
      f = lerp(38, 40, k);
    } else if (t < ev.razor) {
      // C: climb the shaft to the point, then hold on it
      const k = io((t - ev.tipShot) / 1.9), h = io((t - ev.pencil) / 1.2);
      const T = HAIR.tipAt(SC, s);
      p = L3([0.55, 0.05, 3.45], [T.x + 1.30, T.y - 0.22, T.z + 1.95], k);
      g = L3([-0.02, -0.35, 0.0], [T.x - 0.06, T.y - 0.08, T.z], k);
      p = L3(p, [T.x + 1.18, T.y - 0.26, T.z + 1.72], h); g = L3(g, [T.x - 0.08, T.y - 0.05, T.z], h);
      f = lerp(40, 31, Math.max(k, h));
    } else if (t < ev.stem) {
      // D: side on. The razor comes in from the right, and we zoom into the blade as it cuts.
      const T2 = HAIR.tipAt(SC, s);
      const k = io((t - ev.razor) / 1.3);                       // swing round to the side
      const z1 = io((t - (ev.slice - 1.5)) / 1.9);              // the push into the edge
      const z2 = io((t - (ev.slice + 0.55)) / 0.9);             // ease back off it
      p = L3([T2.x + 1.18, T2.y - 0.26, T2.z + 1.72], [-0.30, 0.42, 2.98], k);
      g = L3([T2.x - 0.08, T2.y - 0.05, T2.z], [0.10, 0.30, HZ], k);
      p = L3(p, [-0.46, 0.365, 2.78], z1); g = L3(g, [-0.04, 0.285, HZ], z1);
      p = L3(p, [-0.30, 0.385, 2.34], z2); g = L3(g, [-0.08, 0.270, HZ], z2);
      f = lerp(lerp(38, 38, k), 31, z1); f = lerp(f, 32, z2); dof = lerp(0.012, 0.026, z1);
    } else if (t < ev.regrow) {
      // E: close on the blunt stump at skin level
      const k = io((t - ev.stem) / 1.2);
      p = L3([-0.30, 0.385, 2.34], [-0.10, 0.33, 1.76], k);
      g = L3([-0.08, 0.270, HZ], [-0.02, 0.165, HZ], k); f = lerp(32, 31, k); dof = 0.026;
    } else if (t < ev.y1928) {
      // F: hold while it grows back
      const k = io((t - ev.regrow) / 3.4);
      p = L3([-0.10, 0.33, 1.76], [1.6, 1.9, 4.6], k);
      g = L3([-0.02, 0.165, HZ], [0.0, 1.5, HZ], k); f = lerp(31, 36, k);
    } else if (t < ev.dead) {
      // G: the 1928 bench. The room, then the micrometer on a hair, then the ledger.
      const LY = HAIR.LABY, k = (t - ev.y1928) / (ev.dead - ev.y1928);
      const dr = Math.sin(t * 0.61) * 0.035 + Math.sin(t * 1.23) * 0.016;   // a hand-cranked camera never sits still
      const dr2 = Math.cos(t * 0.47) * 0.030;
      if (k < 0.33) {                                   // the room, pushing in on the microscope
        const q = io(k / 0.33);
        p = [lerp(5.4, 2.9, q) + dr, LY + lerp(4.6, 2.9, q) + dr2, lerp(11.0, 6.4, q)];
        g = [lerp(-1.0, -1.85, q), LY + lerp(2.0, 1.6, q), lerp(-1.0, -0.9, q)];
        f = lerp(44, 38, q); dof = 0.006;
      } else if (k < 0.70) {                            // the jaws closing on one hair
        const q = io((k - 0.33) / 0.37), d = lerp(7.4, 4.3, q);
        p = [1.89 + d * 0.33 + dr, LY + 1.18 + d * 0.26 + dr2, 0.91 + d * 0.91];
        g = [1.89, LY + 1.18, 0.91]; f = lerp(34, 29, q); dof = lerp(0.006, 0.013, q);
      } else {                                          // the ledger, read from above
        const q = io((k - 0.70) / 0.30);
        p = [lerp(-0.50, -0.68, q) + dr, LY + lerp(2.95, 2.45, q), lerp(5.95, 5.25, q)];
        g = [-0.80, LY + 0.12, 3.19]; f = lerp(52, 47, q); dof = 0.006;
      }
    } else if (t < ev.why) {
      // H: cut straight from the ledger to the living root under the skin
      const k = io((t - ev.dead) / 2.4);
      p = L3([1.75, -0.85, 3.05], [1.15, -1.35, 2.1], k);
      g = L3([0.12, -1.25, HZ], [0.1, -1.5, HZ], k); f = lerp(34, 30, k);
    } else {
      // I: "is it really growing back thicker?" - rise from the root to the hair standing on the skin
      const k = io((t - ev.why) / 2.8);
      p = L3([1.15, -1.35, 2.1], [2.35, 1.55, 5.3], k);
      g = L3([0.1, -1.5, HZ], [0.1, 1.15, HZ], k);
      f = lerp(30, 37, k);
    }
    return { p, g, f, dof: t < ev.tipShot ? 0.010 : 0.013 };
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
    const hal = ctx.createRadialGradient(x, y, 0, x, y, 54);
    hal.addColorStop(0, 'rgba(245,116,35,0.85)'); hal.addColorStop(0.45, 'rgba(245,116,35,0.28)'); hal.addColorStop(1, 'rgba(245,116,35,0)');
    ctx.fillStyle = hal; ctx.beginPath(); ctx.arc(x, y, 54, 0, 6.2832); ctx.fill();
    ctx.beginPath(); ctx.arc(x, y, 10, 0, 6.2832); ctx.fillStyle = '#fff'; ctx.fill();
    ctx.beginPath(); ctx.arc(x, y, 6, 0, 6.2832); ctx.fillStyle = '#F57423'; ctx.fill();
    ctx.font = FONT(800, 50); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.direction = SCORE.LANG === 'en' ? 'ltr' : 'rtl';
    const w = ctx.measureText(text).width + 44;
    ctx.fillStyle = 'rgba(10,12,16,0.82)';
    ctx.beginPath(); ctx.roundRect(bx - w / 2, by - 36, w, 66, 14); ctx.fill();
    ctx.strokeStyle = 'rgba(245,116,35,0.9)'; ctx.lineWidth = 3; ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.fillText(text, bx, by - 2);
    ctx.restore();
  }

  function labels(ctx, t, s) {
    const HZ = 0.035, T = HAIR.tipAt(SC, s);
    tag(ctx, SC, [T.x, T.y, T.z], 'השפיץ', s.gTip, -280, 230);
    tag(ctx, SC, [-Math.sin(E.TILT) * 0.28, 0.28, HZ], 'הגזע, רחב יותר', s.gStem, 330, -210);
    tag(ctx, SC, [0.33, E.BULB, HZ], 'השורש, החלק החי', s.gRoot, 320, -130);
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
    const RTL = SCORE.LANG !== 'en';
    ctx.save(); ctx.font = FONT(900, size); ctx.direction = RTL ? 'rtl' : 'ltr';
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
      const src = HAIR.shot(SC, c.p, c.g, c.f, c.dof);
      finish(ctx, src, t, s);
      {                                                  // the scale cut: one bright frame of whiteout
        const d = Math.abs(t - ev.zoom);
        if (d < 0.14) { ctx.save(); ctx.globalAlpha = (1 - d / 0.14) * 0.85; ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
      }
      labels(ctx, t, s);
      archive(ctx, t, s);
      for (const cp of CAPS) caption(ctx, cp, t);
    },
    post: { vignette: 0.40, grain: 0.03 },
    fadeOut: 0,
  });
})();
