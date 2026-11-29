// A cutaway of living skin built like the real thing: epidermis (with its dead flaking surface layer),
// dermis with collagen, capillary loops and a nerve, hypodermis with fat lobules; one hero follicle with
// its bulb, dermal papilla, inner and outer root sheaths, sebaceous gland, arrector pili muscle; a sweat
// gland with its spiral duct; neighbour follicles at different depths. Everything is a pure function of
// time: apply(S, t) reads SCORE.st(t).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';

const ORANGE = 0xF57423;
export const ARMY = 220.0;        // the arm set lives far above the macro set, so one scene holds both
export const SURF = 0.0;          // skin surface
export const EPI = -0.30;         // epidermis / dermis boundary
export const DERM = -2.05;        // dermis / fat boundary
export const BOT = -3.30;         // bottom of the slab
export const BULB = -1.62;        // the hero follicle's bulb centre
export const TILT = 0.20;         // follicles lean, like real ones
const HX = 0, HZ = 0.035;         // hero follicle mouth, sectioned on the cut face
const BACK = -34.0, SIDE = 26.0;  // slab extents
const FRONT = 26.0;               // the half that slides away

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const R = (s) => { let a = s >>> 0; return () => { a ^= a << 13; a ^= a >>> 17; a ^= a << 5; a >>>= 0; return a / 4294967296; }; };

function cv(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function tex(w, h, draw, rep, srgb = true) {
  const c = cv(w, h); draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  if (rep) t.repeat.set(rep[0], rep[1]);
  return t;
}
function normalFrom(hc, strength = 2.0) {
  const w = hc.width, h = hc.height, src = hc.getContext('2d').getImageData(0, 0, w, h).data;
  const out = cv(w, h), ctx = out.getContext('2d'), img = ctx.createImageData(w, h);
  const H = (x, y) => src[(((y % h + h) % h) * w + ((x % w + w) % w)) * 4] / 255;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = (H(x + 1, y - 1) + 2 * H(x + 1, y) + H(x + 1, y + 1)) - (H(x - 1, y - 1) + 2 * H(x - 1, y) + H(x - 1, y + 1));
    const dy = (H(x - 1, y + 1) + 2 * H(x, y + 1) + H(x + 1, y + 1)) - (H(x - 1, y - 1) + 2 * H(x, y - 1) + H(x + 1, y - 1));
    let nx = -dx * strength, ny = -dy * strength, nz = 1; const l = Math.hypot(nx, ny, nz);
    const i = (y * w + x) * 4;
    img.data[i] = (nx / l * 0.5 + 0.5) * 255; img.data[i + 1] = (ny / l * 0.5 + 0.5) * 255; img.data[i + 2] = (nz / l * 0.5 + 0.5) * 255; img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(out); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}

// ---------- textures ----------
// skin seen from above: the fine diamond grid of skin furrows, pores, freckles
function skinTop() {
  const rnd = R(7);
  const alb = (g, N) => {
    g.fillStyle = '#e8b492'; g.fillRect(0, 0, N, N);
    for (let i = 0; i < 2600; i++) {                                   // blotchy pigment
      const x = rnd() * N, y = rnd() * N, r = 6 + rnd() * 26;
      g.globalAlpha = 0.05 + rnd() * 0.07;
      g.fillStyle = rnd() < 0.5 ? '#c98a69' : '#f4cdb2';
      g.beginPath(); g.arc(x, y, r, 0, 6.2832); g.fill();
    }
    for (let i = 0; i < 4200; i++) {                                     // broken furrows, loose families
      const x = rnd() * N, y = rnd() * N;
      const a = (x / N) * 0.6 + 0.8 + (rnd() - 0.5) * 0.6 + (rnd() < 0.4 ? 1.5 : 0), L = 8 + rnd() * 24;
      g.globalAlpha = 0.06 + rnd() * 0.12; g.strokeStyle = rnd() < 0.7 ? '#a86a4c' : '#cf9e81';
      g.lineWidth = 0.7 + rnd() * 1.2;
      g.beginPath(); g.moveTo(x, y);
      g.quadraticCurveTo(x + Math.cos(a) * L * 0.5, y + Math.sin(a) * L * 0.5, x + Math.cos(a) * L, y + Math.sin(a) * L);
      g.stroke();
    }
    g.globalAlpha = 0.45; g.fillStyle = '#8f5a42';                        // pores
    for (let i = 0; i < 1800; i++) { const x = rnd() * N, y = rnd() * N; g.beginPath(); g.arc(x, y, 0.8 + rnd() * 1.5, 0, 6.2832); g.fill(); }
    g.globalAlpha = 1;
  };
  const hgt = (g, N) => {
    const r2 = R(7); g.fillStyle = '#808080'; g.fillRect(0, 0, N, N);
    for (let i = 0; i < 4200; i++) {
      const x = r2() * N, y = r2() * N;
      const a = (x / N) * 0.6 + 0.8 + (r2() - 0.5) * 0.6 + (r2() < 0.4 ? 1.5 : 0), L = 8 + r2() * 24;
      g.globalAlpha = 0.3 + r2() * 0.45; g.strokeStyle = '#4a4a4a'; g.lineWidth = 0.8 + r2() * 1.3;
      g.beginPath(); g.moveTo(x, y);
      g.quadraticCurveTo(x + Math.cos(a) * L * 0.5, y + Math.sin(a) * L * 0.5, x + Math.cos(a) * L, y + Math.sin(a) * L);
      g.stroke();
    }
    g.globalAlpha = 1; g.fillStyle = '#2e2e2e';
    for (let i = 0; i < 1800; i++) { const x = r2() * N, y = r2() * N; g.beginPath(); g.arc(x, y, 1.0 + r2() * 1.7, 0, 6.2832); g.fill(); }
  };
  const ac = cv(1024, 1024); alb(ac.getContext('2d'), 1024);
  const hc = cv(1024, 1024); hgt(hc.getContext('2d'), 1024);
  const t = new THREE.CanvasTexture(ac); t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(16, 16); t.anisotropy = 8;
  const n = normalFrom(hc, 1.6); n.repeat.set(16, 16);
  return new THREE.MeshStandardMaterial({ map: t, normalMap: n, normalScale: new THREE.Vector2(0.8, 0.8), roughness: 0.78, metalness: 0 });
}

// the cut face: stacked layers drawn once, in world proportion
function faceTex() {
  const N = 1024, rnd = R(21);
  const yOf = (w) => (1 - (w - BOT) / (SURF + 0.25 - BOT)) * N;        // world y -> pixel
  const alb = (g) => {
    g.fillStyle = '#efd9c6'; g.fillRect(0, 0, N, N);                    // epidermis body
    const yS = yOf(SURF), yE = yOf(EPI), yD = yOf(DERM), yB = yOf(BOT);
    g.fillStyle = '#f7ead9'; g.fillRect(0, yS, N, (yE - yS) * 0.42);    // stratum corneum, pale and dead
    g.fillStyle = '#e2b79b'; g.fillRect(0, yS + (yE - yS) * 0.42, N, (yE - yS) * 0.58);
    const dg = g.createLinearGradient(0, yE, 0, yD);                     // dermis
    dg.addColorStop(0, '#c8706a'); dg.addColorStop(0.45, '#bd625e'); dg.addColorStop(1, '#a9504f');
    g.fillStyle = dg; g.fillRect(0, yE, N, yD - yE);
    const fg = g.createLinearGradient(0, yD, 0, yB);                     // hypodermis
    fg.addColorStop(0, '#e8c763'); fg.addColorStop(1, '#d9b148');
    g.fillStyle = fg; g.fillRect(0, yD, N, yB - yD);
    // the wavy dermal-epidermal junction (rete ridges), drawn over the straight edge
    g.fillStyle = '#e2b79b'; g.beginPath(); g.moveTo(0, yE);
    for (let x = 0; x <= N; x += 4) g.lineTo(x, yE + Math.sin(x * 0.055) * 9 + Math.sin(x * 0.021) * 5);
    g.lineTo(N, yE - 26); g.lineTo(0, yE - 26); g.fill();
    // collagen in the dermis
    g.globalAlpha = 0.16; g.strokeStyle = '#f0ddd0'; g.lineWidth = 1.4;
    for (let i = 0; i < 1100; i++) {
      const x = rnd() * N, y = yE + rnd() * (yD - yE), a = (rnd() - 0.5) * 1.1, l = 18 + rnd() * 50;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l * 0.4); g.stroke();
    }
    // fat lobules, walled off from each other
    g.globalAlpha = 0.55; g.strokeStyle = '#b08c2e'; g.lineWidth = 2;
    for (let i = 0; i < 60; i++) {
      const x = rnd() * N, y = yD + 12 + rnd() * (yB - yD - 20), r = 16 + rnd() * 26;
      g.beginPath(); g.arc(x, y, r, 0, 6.2832); g.stroke();
      g.globalAlpha = 0.18; g.fillStyle = '#f4de92'; g.fill(); g.globalAlpha = 0.55;
    }
    g.globalAlpha = 1;
  };
  const hgt = (g) => {
    g.fillStyle = '#7a7a7a'; g.fillRect(0, 0, N, N);
    const r2 = R(21);
    g.globalAlpha = 0.5; g.strokeStyle = '#555'; g.lineWidth = 2;
    for (let i = 0; i < 500; i++) {
      const x = r2() * N, y = r2() * N, a = (r2() - 0.5) * 1.2, l = 14 + r2() * 46;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l * 0.4); g.stroke();
    }
    g.globalAlpha = 1;
  };
  const ac = cv(N, N); alb(ac.getContext('2d'));
  const hc = cv(N, N); hgt(hc.getContext('2d'));
  const t = new THREE.CanvasTexture(ac); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return new THREE.MeshStandardMaterial({ map: t, normalMap: normalFrom(hc, 1.2), normalScale: new THREE.Vector2(0.5, 0.5), roughness: 0.82, metalness: 0 });
}

// a hair shaft: overlapping cuticle scales, drawn as a band that repeats up the shaft
function hairTex() {
  const N = 512, rnd = R(33);
  const TILT_DEG = 3;                                  // real cuticle scales are tilted ~3 deg to the axis
  const dy = Math.tan(TILT_DEG * Math.PI / 180) * N;
  const alb = (g) => {
    g.fillStyle = '#2e1c11'; g.fillRect(0, 0, N, N);
    for (let i = 0; i < 420; i++) {                    // melanin granules, not an even dye
      g.globalAlpha = 0.07 + rnd() * 0.13; g.fillStyle = rnd() < 0.55 ? '#120b06' : '#73492c';
      g.fillRect(rnd() * N, rnd() * N, 1 + rnd() * 4, 12 + rnd() * 120);
    }
    g.globalAlpha = 0.26; g.strokeStyle = '#140d07'; g.lineWidth = 2.0;   // scale edges, tilted
    for (let y = -dy; y < N + dy; y += 13) {
      g.beginPath(); g.moveTo(0, y);
      for (let x = 0; x <= N; x += 8) g.lineTo(x, y + (x / N) * dy + Math.sin(x * 0.06) * 1.8);
      g.stroke();
    }
    g.globalAlpha = 1;
  };
  const hgt = (g) => {
    g.fillStyle = '#6e6e6e'; g.fillRect(0, 0, N, N);
    for (let y = -dy; y < N + dy; y += 13) {           // each scale: a ramp that drops at its free edge
      g.save(); g.beginPath(); g.moveTo(0, y - 7);
      for (let x = 0; x <= N; x += 8) g.lineTo(x, y - 7 + (x / N) * dy);
      for (let x = N; x >= 0; x -= 8) g.lineTo(x, y + 6 + (x / N) * dy);
      g.closePath(); g.clip();
      const lg = g.createLinearGradient(0, y - 7, 0, y + 6);
      lg.addColorStop(0, '#9e9e9e'); lg.addColorStop(0.78, '#8d8d8d'); lg.addColorStop(1, '#343434');
      g.fillStyle = lg; g.fillRect(0, y - 10, N, 20); g.restore();
    }
  };
  const ac = cv(N, N); alb(ac.getContext('2d'));
  const hc = cv(N, N); hgt(hc.getContext('2d'));
  const t = new THREE.CanvasTexture(ac); t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 60); t.anisotropy = 8;
  const n = normalFrom(hc, 2.2); n.wrapS = n.wrapT = THREE.RepeatWrapping; n.repeat.set(1, 60);
  const m = new THREE.MeshPhysicalMaterial({
    map: t, normalMap: n, normalScale: new THREE.Vector2(0.9, 0.9),
    color: 0x7a5236, roughness: 0.30, metalness: 0.0,
    clearcoat: 0.75, clearcoatRoughness: 0.16,          // the colourless primary highlight (R)
    sheen: 0.55, sheenRoughness: 0.4, sheenColor: new THREE.Color(0x8a5428),  // the warm secondary (TRT)
    specularIntensity: 1.0, specularColor: new THREE.Color(0xffffff),
  });
  if ('anisotropy' in m) { m.anisotropy = 0.9; m.anisotropyRotation = Math.PI / 2; }  // the highlight runs across the fiber
  return m;
}

// ---------- a hair shaft of a given length, with or without its tapered point ----------
// profile: full width for most of it, then a long pencil point over the last `pt` units.
// a hair that is not a straight spike: it leans and curves, like a real one
function curvedHair(len, r0, pt, bend = 0.12, seg = 26) {
  const pts = [];
  for (let i = 0; i <= seg; i++) {
    const u = i / seg, y = u * len;
    pts.push(new THREE.Vector3(bend * len * u * u, y, bend * 0.35 * len * u * u * u));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const g = new THREE.TubeGeometry(curve, seg * 2, r0, 10, false);
  // taper the last `pt` of the tube by scaling its ring radii
  const pos = g.attributes.position, nrm = g.attributes.normal, RINGS = seg * 2 + 1, RAD = 11;
  for (let i = 0; i < RINGS; i++) {
    const u = i / (RINGS - 1), d = len - u * len;
    let k = 1 - 0.05 * u;
    if (pt > 0 && d < pt) k *= Math.pow(clamp(d / pt), 0.78);
    k = Math.max(k, 0.03);
    const c = curve.getPoint(u);
    for (let j = 0; j < RAD; j++) {
      const idx = i * RAD + j;
      pos.setXYZ(idx, c.x + (pos.getX(idx) - c.x) * k, c.y + (pos.getY(idx) - c.y) * k, c.z + (pos.getZ(idx) - c.z) * k);
    }
  }
  pos.needsUpdate = true; g.computeVertexNormals();
  return g;
}

// the path a real hair takes out of its follicle: straight in the canal, then a long gentle arc
function hairPath(len, depth, seed = 1, curl = 1) {
  const rn = R(seed * 2654435761 >>> 0), ax = (rn() - 0.5) * 0.5, az = (rn() - 0.5) * 0.5;
  const pts = [];
  const N = 26;
  for (let i = 0; i <= N; i++) {
    const u = i / N, y = -depth + u * (len + depth);
    const a = clamp((y) / Math.max(len, 0.001));          // 0 at the skin, 1 at the tip
    const k = a * a;                                       // the arc only begins once it is free of the skin
    const bend = (0.16 + 0.1 * ax) * curl;
    pts.push(new THREE.Vector3(
      bend * len * k + 0.04 * len * k * k * k * curl,
      y,
      (0.05 + 0.08 * az) * len * k * curl,
    ));
  }
  return new THREE.CatmullRomCurve3(pts);
}

// a fiber built on that path: oval section, thickness that wanders, a long tapered point
function fiberGeom(len, depth, r0, seed = 1, curl = 1, taper = 1) {
  const curve = hairPath(len, depth, seed, curl);
  const TUB = 54, RAD = 12;
  const g = new THREE.TubeGeometry(curve, TUB, r0, RAD, false);
  const pos = g.attributes.position, rn = R((seed * 40503 + 7) >>> 0);
  const wob = []; for (let i = 0; i < 8; i++) wob.push(rn() * 6.2832);
  const total = len + depth;
  for (let i = 0; i <= TUB; i++) {
    const u = i / TUB;
    const y = -depth + u * total, a = clamp(y / Math.max(len, 0.001));
    let k = 1 - 0.10 * a;                                  // hairs thin slowly along their length
    for (let w = 0; w < 4; w++) k *= 1 + 0.035 * Math.sin(u * (7 + w * 5) + wob[w]);   // never perfectly even
    const PT = 0.34;                                       // the point runs over the last third
    if (taper > 0 && a > 1 - PT) k *= Math.pow(clamp((1 - a) / PT), 0.85 / taper);
    if (y < 0) k *= 1 + 0.5 * Math.pow(clamp(-y / Math.max(depth, 0.001)), 2);         // thicker inside the root
    k = Math.max(k, 0.02);
    const c = curve.getPointAt(Math.min(u, 1));
    const T = curve.getTangentAt(Math.min(u, 1));
    const up = Math.abs(T.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
    const nx = new THREE.Vector3().crossVectors(up, T).normalize();
    for (let j = 0; j <= RAD; j++) {
      const idx = i * (RAD + 1) + j;
      const dx = pos.getX(idx) - c.x, dy = pos.getY(idx) - c.y, dz = pos.getZ(idx) - c.z;
      // squash across one axis: a hair's section is an oval, not a circle
      const along = dx * nx.x + dy * nx.y + dz * nx.z, sq = 0.80;
      const ex = dx + (sq - 1) * along * nx.x, ey = dy + (sq - 1) * along * nx.y, ez = dz + (sq - 1) * along * nx.z;
      pos.setXYZ(idx, c.x + ex * k, c.y + ey * k, c.z + ez * k);
    }
  }
  pos.needsUpdate = true; g.computeVertexNormals();
  return g;
}

// the follicle: a canal that hugs the hair, swelling into a flask-shaped bulb at the bottom
function follicleGeom(depth, rOuter) {
  const prof = [];
  for (let i = 0; i <= 44; i++) {
    const u = i / 44, y = -depth * u;
    let r;
    if (u < 0.08) r = rOuter * (1.25 - 2.0 * u);                       // the funnel at the skin
    else if (u < 0.70) r = rOuter * (1.09 - 0.12 * u);                 // the straight canal
    else {
      const v = (u - 0.70) / 0.30;                                     // the bulb: swells, then closes
      r = rOuter * (0.98 + 1.35 * Math.sin(v * Math.PI) - 0.55 * v * v);
    }
    prof.push(new THREE.Vector2(Math.max(r, 0.004), y));
  }
  return new THREE.LatheGeometry(prof, 30);
}

function shaftGeom(len, r0, pt) {
  const SEG = 120, RAD = 18, pts = [];
  for (let i = 0; i <= SEG; i++) {
    const u = i / SEG, y = u * len;
    let r = r0 * (1 - 0.05 * u);                                  // real hairs thin very slightly with length
    if (pt > 0) {
      const d = len - y;
      if (d < pt) r *= Math.pow(clamp(d / pt), 0.78);             // the long gentle point
    }
    pts.push(new THREE.Vector2(Math.max(r, 0.0012), y));
  }
  return new THREE.LatheGeometry(pts, RAD);
}

// A five-blade cartridge built the way a real one is: a shell with side cheeks, blades seated in
// slots with daylight between them, each ground to a bevel that ends in a bright edge, a ribbed
// guard in front, a lubricating strip behind, and a pivot with a visible axle.
function makeCartridge(W0, mats) {
  const G = new THREE.Group();
  const u = W0 / 9;                                   // everything is proportioned to the width
  const { steel, edgeMat, shell, rubber, lube, chrome } = mats;
  const blades = new THREE.Group(); G.add(blades);
  for (let i = 0; i < 5; i++) {
    const g = new THREE.Group();
    g.position.set(0, 0.022 * u + i * 0.165 * u, (-0.92 + i * 0.40) * u);
    g.rotation.x = -0.40; blades.add(g);
    const body = new THREE.Mesh(new THREE.BoxGeometry(W0, 0.05 * u, 0.9 * u), steel);
    body.position.z = 0.48 * u; body.castShadow = true; g.add(body);
    const bev = new THREE.BufferGeometry();
    const hw = W0 / 2, T = 0.025 * u, Lb = 0.30 * u, tipT = 0.0016 * u;
    bev.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
      -hw, T, 0.03 * u, hw, T, 0.03 * u, hw, tipT, -Lb, -hw, tipT, -Lb,
      -hw, -T, 0.03 * u, hw, -T, 0.03 * u, hw, -tipT, -Lb, -hw, -tipT, -Lb,
    ]), 3));
    bev.setIndex([0, 1, 2, 0, 2, 3, 5, 4, 7, 5, 7, 6, 3, 2, 6, 3, 6, 7]);
    bev.computeVertexNormals();
    const edge = new THREE.Mesh(bev, steel); edge.castShadow = true; g.add(edge);
    // the cutting line itself: a hair-thin strip that always catches the light
    const line = new THREE.Mesh(new THREE.BoxGeometry(W0, 0.0035 * u, 0.012 * u), edgeMat);
    line.position.z = -Lb; g.add(line);
    // the spacer the blade is seated against, visible between blades
    const seat = new THREE.Mesh(new THREE.BoxGeometry(W0 * 0.985, 0.055 * u, 0.26 * u), shell);
    seat.position.set(0, -0.055 * u, 0.92 * u); g.add(seat);
    if (i === 0) G.userData.edge = g; else G.userData.rest = (G.userData.rest || []).concat(g);
  }
  const body = new THREE.Group(); G.add(body); G.userData.body = body;
  const hous = new THREE.Mesh(new RoundedBoxGeometry(W0 * 1.035, 0.80 * u, 2.3 * u, 5, 0.2 * u), shell);
  hous.position.set(0, 1.30 * u, 1.25 * u); hous.castShadow = true; body.add(hous);
  for (let i = 0; i < 2; i++) {                        // the two cheeks that hold the blade stack
    const ch = new THREE.Mesh(new RoundedBoxGeometry(0.30 * u, 1.5 * u, 3.6 * u, 4, 0.12 * u), shell);
    ch.position.set((i ? 1 : -1) * (W0 / 2 + 0.12 * u), 0.62 * u, 0.1 * u);
    ch.castShadow = true; body.add(ch);
    const trim = new THREE.Mesh(new RoundedBoxGeometry(0.10 * u, 0.9 * u, 2.4 * u, 3, 0.05 * u), chrome);
    trim.position.set((i ? 1 : -1) * (W0 / 2 + 0.26 * u), 0.9 * u, 0.3 * u); body.add(trim);
  }
  const strip = new THREE.Mesh(new RoundedBoxGeometry(W0 * 0.96, 0.26 * u, 0.55 * u, 3, 0.1 * u), lube);
  strip.position.set(0, 0.56 * u, 1.34 * u); body.add(strip);
  const accent = new THREE.Mesh(new RoundedBoxGeometry(W0 * 0.99, 0.17 * u, 0.17 * u, 3, 0.06 * u), mats.accent);
  accent.position.set(0, 0.11 * u, -2.92 * u); body.add(accent);
  const trimB = new THREE.Mesh(new THREE.BoxGeometry(W0 * 0.8, 0.035 * u, 0.3 * u), steel);
  trimB.position.set(0, 0.62 * u, 2.05 * u); body.add(trimB);
  for (let i = 0; i < 10; i++) {                       // the ribbed guard that stands each hair up
    const fin = new THREE.Mesh(new RoundedBoxGeometry(W0 * 0.96, 0.13 * u, 0.085 * u, 2, 0.04 * u), rubber);
    fin.position.set(0, 0.085 * u, (-1.45 - i * 0.135) * u); body.add(fin);
  }
  const hinge = new THREE.Mesh(new THREE.CylinderGeometry(0.16 * u, 0.16 * u, W0 * 0.5, 18), chrome);
  hinge.rotation.z = Math.PI / 2; hinge.position.set(0, 1.55 * u, 2.35 * u); body.add(hinge);
  return G;
}

export function build(VW, VH, SS = Number(globalThis.RQ_SS || 0.8)) {
  const W = Math.round(VW * SS), H = Math.round(VH * SS);
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.12;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x120d12);
  scene.fog = new THREE.Fog(0x120d12, 16, 48);
  const cam = new THREE.PerspectiveCamera(38, W / H, 0.02, 400);

  {
    const c = cv(8, 256), g2 = c.getContext('2d');
    const lg = g2.createLinearGradient(0, 0, 0, 256);
    lg.addColorStop(0, '#141017'); lg.addColorStop(0.5, '#272028'); lg.addColorStop(0.82, '#4a3a33'); lg.addColorStop(1, '#6a5244');
    g2.fillStyle = lg; g2.fillRect(0, 0, 8, 256);
    const t2 = new THREE.CanvasTexture(c); t2.colorSpace = THREE.SRGBColorSpace;
    const sky = new THREE.Mesh(new THREE.SphereGeometry(140, 24, 16), new THREE.MeshBasicMaterial({ map: t2, side: THREE.BackSide, fog: false }));
    scene.add(sky);
  }
  RectAreaLightUniformsLib.init();
  const pmrem = new THREE.PMREMGenerator(renderer);
  {
    const c = cv(1024, 512), q = c.getContext('2d');
    const bg = q.createLinearGradient(0, 0, 0, 512);
    bg.addColorStop(0, '#0d1016'); bg.addColorStop(0.5, '#2a2f38'); bg.addColorStop(1, '#171a1f');
    q.fillStyle = bg; q.fillRect(0, 0, 1024, 512);
    const band = (cx, cy, w, h, col) => {
      const g2 = q.createRadialGradient(cx, cy, 0, cx, cy, w);
      g2.addColorStop(0, col); g2.addColorStop(0.5, col.replace('1)', '0.45)')); g2.addColorStop(1, 'rgba(0,0,0,0)');
      q.save(); q.translate(cx, cy); q.scale(1, h / w); q.translate(-cx, -cy);
      q.fillStyle = g2; q.beginPath(); q.arc(cx, cy, w, 0, 6.2832); q.fill(); q.restore();
    };
    band(300, 120, 300, 70, 'rgba(255,255,255,1)');
    band(760, 150, 230, 55, 'rgba(226,240,255,1)');
    band(520, 430, 420, 90, 'rgba(255,214,170,1)');
    const envT = new THREE.CanvasTexture(c);
    envT.mapping = THREE.EquirectangularReflectionMapping; envT.colorSpace = THREE.SRGBColorSpace;
    scene.environment = pmrem.fromEquirectangular(envT).texture;
  }
  scene.environmentIntensity = 1.35;

  const M = {
    top: skinTop(),
    face: faceTex(),
    hair: hairTex(),
    epiSide: new THREE.MeshStandardMaterial({ color: 0xe8c3a8, roughness: 0.8 }),
    dermSide: new THREE.MeshStandardMaterial({ color: 0xb9605c, roughness: 0.85 }),
    fatSide: new THREE.MeshStandardMaterial({ color: 0xe0bd55, roughness: 0.8 }),
    sheath: new THREE.MeshStandardMaterial({ color: 0xf2d9c6, roughness: 0.55, transparent: true, opacity: 0.93 }),
    sheathIn: new THREE.MeshStandardMaterial({ color: 0xe6a98f, roughness: 0.6 }),
    bulb: new THREE.MeshStandardMaterial({ color: 0xf0cdb6, roughness: 0.5 }),
    papilla: new THREE.MeshStandardMaterial({ color: 0xc8484a, roughness: 0.55, emissive: 0x3a0d0e, emissiveIntensity: 0.3 }),
    seb: new THREE.MeshStandardMaterial({ color: 0xf2dd8e, roughness: 0.42, emissive: 0x2a2408, emissiveIntensity: 0.25 }),
    muscle: new THREE.MeshStandardMaterial({ color: 0xa8483f, roughness: 0.7 }),
    vessel: new THREE.MeshStandardMaterial({ color: 0xa8232c, roughness: 0.45, emissive: 0x320207, emissiveIntensity: 0.4 }),
    vein: new THREE.MeshStandardMaterial({ color: 0x3f5aa8, roughness: 0.5 }),
    nerve: new THREE.MeshStandardMaterial({ color: 0xf0e7b8, roughness: 0.6 }),
    sweat: new THREE.MeshStandardMaterial({ color: 0xcfd9e4, roughness: 0.4, metalness: 0.05 }),
    steel: new THREE.MeshStandardMaterial({ color: 0xcdd4db, roughness: 0.14, metalness: 0.95 }),
    plastic: new THREE.MeshStandardMaterial({ color: 0x1d2228, roughness: 0.5 }),
    mark: new THREE.MeshBasicMaterial({ color: ORANGE, transparent: true, opacity: 0 }),
    edgeMat: new THREE.MeshBasicMaterial({ color: 0xffffff }),
    shellM: new THREE.MeshStandardMaterial({ color: 0x2b3139, roughness: 0.38, metalness: 0.3 }),
    rubberM: new THREE.MeshStandardMaterial({ color: 0x1b2026, roughness: 0.92 }),
    lubeM: new THREE.MeshPhysicalMaterial({ color: 0x63c3d6, roughness: 0.22, clearcoat: 0.9, clearcoatRoughness: 0.08 }),
    chromeM: new THREE.MeshPhysicalMaterial({ color: 0xf0f4f8, roughness: 0.045, metalness: 1.0, clearcoat: 1, clearcoatRoughness: 0.03 }),
    accentM: new THREE.MeshPhysicalMaterial({ color: 0xf2561d, roughness: 0.3, clearcoat: 0.8, clearcoatRoughness: 0.1 }),
  };

  // ======== the slab of skin ========
  const slab = new THREE.Group(); scene.add(slab);
  const DEPTH = Math.abs(BACK);                           // back half, z in [BACK, 0]
  function layer(y0, y1, matSide, matTop) {
    const h = y0 - y1, g = new THREE.Group(); slab.add(g);
    const body = new THREE.Mesh(new THREE.BoxGeometry(SIDE * 2, h, DEPTH), [
      matSide, matSide, matTop || matSide, matSide, matSide, matSide,
    ]);
    body.position.set(0, (y0 + y1) / 2, BACK / 2);
    body.castShadow = body.receiveShadow = true; g.add(body);
    return g;
  }
  layer(SURF, EPI, M.epiSide, M.top);
  layer(EPI, DERM, M.dermSide);
  layer(DERM, BOT, M.fatSide);

  // the cut face at z = 0 (one quad, the layered painting)
  const face = new THREE.Mesh(new THREE.PlaneGeometry(SIDE * 2, SURF + 0.25 - BOT), M.face);
  face.position.set(0, (SURF + 0.25 + BOT) / 2, -0.004); slab.add(face);

  // the half that slides away to make the cutaway
  const front = new THREE.Group(); scene.add(front);
  {
    const h = SURF - BOT;
    const b = new THREE.Mesh(new THREE.BoxGeometry(SIDE * 2, h, FRONT), [
      M.epiSide, M.epiSide, M.top, M.epiSide, M.epiSide, M.epiSide]);
    b.position.set(0, (SURF + BOT) / 2, FRONT / 2); b.castShadow = b.receiveShadow = true; front.add(b);
  }

  // ======== the hero follicle ========
  const foll = new THREE.Group(); foll.position.set(HX, 0, HZ); foll.rotation.z = TILT; slab.add(foll);
  const FD = SURF - BULB;                                         // follicle depth along its own axis
  // outer root sheath: a tube from the mouth down to just above the bulb
  {
    const outer = new THREE.Mesh(follicleGeom(FD, 0.074), M.sheath);
    outer.castShadow = outer.receiveShadow = true; foll.add(outer);
    const inner = new THREE.Mesh(follicleGeom(FD * 0.985, 0.050), M.sheathIn);
    foll.add(inner);
  }
  // the bulb is a flask, and the papilla pushes up into it from below like a finger in a balloon
  const bulbProf = [];
  for (let i = 0; i <= 30; i++) {
    const v = i / 30;
    bulbProf.push(new THREE.Vector2(Math.max(0.004, 0.128 * Math.sin(v * Math.PI * 0.96) * (1.08 - 0.3 * v)), -0.20 + v * 0.26));
  }
  const bulb = new THREE.Mesh(new THREE.LatheGeometry(bulbProf, 30), M.bulb);
  bulb.position.y = -FD + 0.02; bulb.castShadow = true; foll.add(bulb);
  const papProf = [];
  for (let i = 0; i <= 22; i++) { const v = i / 22; papProf.push(new THREE.Vector2(Math.max(0.003, 0.072 * Math.sin(v * Math.PI * 0.85) * (1 - 0.25 * v)), -0.14 + v * 0.17)); }
  const papilla = new THREE.Mesh(new THREE.LatheGeometry(papProf, 24), M.papilla);
  papilla.position.y = -FD - 0.03; foll.add(papilla);
  {
    const pts = [];
    for (let i = 0; i <= 26; i++) { const u = i / 26, a = u * Math.PI * 1.9; pts.push(new THREE.Vector3(Math.cos(a) * 0.05, -FD - 0.22 - u * 0.5, Math.sin(a) * 0.05)); }
    foll.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 36, 0.021, 6), M.vessel));
  }
  // sebaceous gland: a cluster of lobules on an oil duct into the follicle
  {
    const g = new THREE.Group(); g.position.set(0.19, -0.62, 0.0); foll.add(g);
    const rr = R(5);
    for (let i = 0; i < 7; i++) {
      const s = 0.055 + rr() * 0.05;
      const m = new THREE.Mesh(new THREE.SphereGeometry(s, 14, 11), M.seb);
      m.position.set(0.05 + rr() * 0.16, (rr() - 0.5) * 0.17, (rr() - 0.5) * 0.14);
      m.castShadow = true; g.add(m);
    }
    const duct = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.03, 0.2, 10), M.seb);
    duct.rotation.z = Math.PI / 2 + 0.25; duct.position.set(-0.06, 0.02, 0); g.add(duct);
  }
  // arrector pili: the muscle that lifts the hair, from the bulge to the epidermis
  {
    const pts = [new THREE.Vector3(-0.1, -0.85, 0), new THREE.Vector3(-0.42, -0.62, 0.02), new THREE.Vector3(-0.72, -0.3, 0.0)];
    const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.045, 8), M.muscle);
    m.castShadow = true; foll.add(m);
  }

  // the hair shaft itself: rebuilt when its length changes
  const hair = new THREE.Group(); hair.position.set(HX, 0, HZ); hair.rotation.z = TILT; slab.add(hair);
  const shaft = new THREE.Mesh(fiberGeom(3.8, FD, 0.034, 3, 1), M.hair);
  shaft.castShadow = true; hair.add(shaft);
  shaft.userData.key = '';
  // the marker that lights the point alone (never the shared hair material)
  const tipGlow = new THREE.Mesh(fiberGeom(3.8, FD, 0.052, 3, 1), new THREE.MeshBasicMaterial({
    color: ORANGE, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  tipGlow.userData.key = ''; hair.add(tipGlow);
  // the blunt top disc, only after the cut
  const stumpCap = new THREE.Mesh(new THREE.CircleGeometry(0.034, 24),
    new THREE.MeshPhysicalMaterial({ color: 0x3a2516, roughness: 0.22, clearcoat: 0.8, clearcoatRoughness: 0.1 }));
  stumpCap.rotation.x = -Math.PI / 2; stumpCap.visible = false; hair.add(stumpCap);
  // the piece that is sliced off and flies away
  const chip = new THREE.Mesh(fiberGeom(1.1, 0.0, 0.030, 3, 1), M.hair);
  chip.visible = false; slab.add(chip);

  // ======== neighbours: other follicles, cut by the same plane ========
  const others = [];
  {
    const rr = R(11);
    const spots = [];
    for (let i = 0; i < 90; i++) {
      const x = (rr() - 0.5) * 36, z = -0.9 - rr() * 26;
      if (Math.abs(x - HX) < 1.1 && Math.abs(z - HZ) < 1.6) continue;
      const full = rr() > 0.25;
      spots.push([x, z, (full ? 2.0 + rr() * 2.4 : 0.5 + rr() * 0.7), full ? 1 : 0]);
    }
    for (const [x, z, len, full] of spots) {
      const g = new THREE.Group(); g.position.set(x, 0, z);
      g.rotation.z = (rr() - 0.5) * 0.5; g.rotation.x = (rr() - 0.5) * 0.4; slab.add(g);
      const d = 1.1 + rr() * 0.5;
      const sh = new THREE.Mesh(fiberGeom(len, d, (full ? 0.027 : 0.015) + rr() * 0.007, 40 + spots.indexOf(spots[0]) + Math.floor(rr() * 9999), 0.8 + rr() * 0.8), M.hair);
      sh.castShadow = true; g.add(sh);
      const pts = [];
      for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push(new THREE.Vector2(0.05 + 0.035 * sm((u - 0.6) / 0.4), -u * d)); }
      g.add(new THREE.Mesh(new THREE.LatheGeometry(pts, 16), M.sheath));
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), M.bulb); b.position.y = -d; g.add(b);
      others.push(g);
    }
  }

  // ======== dermal plumbing: capillary network, a vein, a nerve, a sweat gland ========
  {
    const rr = R(17);
    for (let i = 0; i < 9; i++) {
      const x0 = -6.5 + i * 1.6 + rr(), z0 = 0.02 + rr() * 0.05, y0 = -1.30 - rr() * 0.55;
      const pts = [new THREE.Vector3(x0 - 0.9, y0, z0), new THREE.Vector3(x0 - 0.3, y0 + 0.25, z0 + 0.3),
      new THREE.Vector3(x0 + 0.1, y0 + 0.8, z0), new THREE.Vector3(x0 + 0.45, y0 + 0.2, z0 - 0.3),
      new THREE.Vector3(x0 + 1.0, y0, z0)];
      slab.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.026, 6), M.vessel));
    }
    const vp = []; for (let i = 0; i <= 30; i++) { const u = i / 30; vp.push(new THREE.Vector3(-8 + u * 16, -1.88 + Math.sin(u * 7) * 0.1, 0.03)); }
    slab.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(vp), 60, 0.075, 8), M.vein));
    const np = []; for (let i = 0; i <= 30; i++) { const u = i / 30; np.push(new THREE.Vector3(-7 + u * 13, -1.05 - Math.sin(u * 9) * 0.26, 0.04)); }
    slab.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(np), 60, 0.034, 6), M.nerve));
    // sweat gland: a coil deep in the dermis, its duct spiralling up to a pore
    const cp = [];
    for (let i = 0; i <= 60; i++) { const u = i / 60, a = u * Math.PI * 7; cp.push(new THREE.Vector3(-1.95 + Math.cos(a) * 0.15, -1.78 + u * 0.3, 0.03 + Math.sin(a) * 0.05)); }
    for (let i = 1; i <= 34; i++) { const u = i / 34, a = u * Math.PI * 4; cp.push(new THREE.Vector3(-1.95 + Math.cos(a) * 0.05 * (1 - u), -1.48 + u * 1.48, 0.03)); }
    slab.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(cp), 170, 0.034, 6), M.sweat));
  }

  // ======== SET A: the arm, the razor in a hand, the room ========
  const armSet = new THREE.Group(); armSet.position.y = ARMY; armSet.scale.setScalar(0.42); scene.add(armSet);
  const armHairs = [];
  {
    // --- skin material for the limb: fine texture, soft sheen
    const rnd = R(91);
    const ac = cv(1024, 1024), g = ac.getContext('2d');
    g.fillStyle = '#e3a888'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 4200; i++) {
      g.globalAlpha = 0.04 + rnd() * 0.06; g.fillStyle = rnd() < 0.5 ? '#c07d60' : '#f3cbb0';
      g.beginPath(); g.arc(rnd() * 1024, rnd() * 1024, 4 + rnd() * 30, 0, 6.2832); g.fill();
    }
    // veins: wide, very low contrast, branching under the surface
    const vein = (x0, y0, len, ang, w, depth) => {
      g.save(); g.globalAlpha = 0.055 * depth; g.strokeStyle = '#5d7a86'; g.lineCap = 'round';
      let x = x0, y = y0, a = ang;
      for (let seg = 0; seg < 14; seg++) {
        g.lineWidth = w * (1 - seg / 20); g.beginPath(); g.moveTo(x, y);
        a += (rnd() - 0.5) * 0.5; const nx = x + Math.cos(a) * len, ny = y + Math.sin(a) * len;
        g.quadraticCurveTo(x + Math.cos(a - 0.3) * len * 0.6, y + Math.sin(a - 0.3) * len * 0.6, nx, ny);
        g.stroke(); x = nx; y = ny;
        if (seg === 5 && depth > 0.6) vein(x, y, len * 0.7, a + 0.8, w * 0.5, depth * 0.7);
      }
      g.restore();
    };
    for (let i = 0; i < 7; i++) vein(rnd() * 1024, rnd() * 1024, 38 + rnd() * 26, rnd() * 6.28, 11 + rnd() * 9, 0.7 + rnd() * 0.4);
    // micro-furrows: short, broken, running in loose families, never a ruled grid
    for (let i = 0; i < 5200; i++) {
      const x = rnd() * 1024, y = rnd() * 1024;
      const a = (x / 1024) * 0.5 + 0.7 + (rnd() - 0.5) * 0.55 + (rnd() < 0.42 ? 1.5 : 0);
      const L = 7 + rnd() * 26;
      g.globalAlpha = 0.05 + rnd() * 0.10; g.strokeStyle = rnd() < 0.7 ? '#a8694c' : '#c89a7d';
      g.lineWidth = 0.6 + rnd() * 1.1;
      g.beginPath(); g.moveTo(x, y);
      g.quadraticCurveTo(x + Math.cos(a) * L * 0.5 + (rnd() - 0.5) * 3, y + Math.sin(a) * L * 0.5 + (rnd() - 0.5) * 3, x + Math.cos(a) * L, y + Math.sin(a) * L);
      g.stroke();
    }
    // pores, freckles and the odd mole
    for (let i = 0; i < 3400; i++) {
      g.globalAlpha = 0.10 + rnd() * 0.22; g.fillStyle = '#9a6248';
      g.beginPath(); g.arc(rnd() * 1024, rnd() * 1024, 0.7 + rnd() * 1.5, 0, 6.2832); g.fill();
    }
    for (let i = 0; i < 70; i++) {
      g.globalAlpha = 0.12 + rnd() * 0.3; g.fillStyle = rnd() < 0.85 ? '#a06a4a' : '#6d4330';
      g.beginPath(); g.arc(rnd() * 1024, rnd() * 1024, 1.6 + rnd() * 4.5, 0, 6.2832); g.fill();
    }
    g.globalAlpha = 1;
    const hc = cv(1024, 1024), h2 = hc.getContext('2d');
    h2.fillStyle = '#7f7f7f'; h2.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 5200; i++) {                       // the same broken furrows, as relief
      const x = rnd() * 1024, y = rnd() * 1024;
      const a = (x / 1024) * 0.5 + 0.7 + (rnd() - 0.5) * 0.55 + (rnd() < 0.42 ? 1.5 : 0);
      const L = 7 + rnd() * 26;
      h2.globalAlpha = 0.30 + rnd() * 0.4; h2.strokeStyle = '#4a4a4a'; h2.lineWidth = 0.7 + rnd() * 1.2;
      h2.beginPath(); h2.moveTo(x, y);
      h2.quadraticCurveTo(x + Math.cos(a) * L * 0.5, y + Math.sin(a) * L * 0.5, x + Math.cos(a) * L, y + Math.sin(a) * L);
      h2.stroke();
    }
    h2.globalAlpha = 1;
    for (let i = 0; i < 3400; i++) {                       // pores are pits
      h2.fillStyle = '#2f2f2f';
      h2.beginPath(); h2.arc(rnd() * 1024, rnd() * 1024, 0.8 + rnd() * 1.6, 0, 6.2832); h2.fill();
    }
    for (let i = 0; i < 900; i++) {                        // and the skin between them is not flat
      h2.globalAlpha = 0.25 + rnd() * 0.3; h2.fillStyle = '#9d9d9d';
      h2.beginPath(); h2.arc(rnd() * 1024, rnd() * 1024, 3 + rnd() * 11, 0, 6.2832); h2.fill();
    }
    h2.globalAlpha = 1;
    const mapT = new THREE.CanvasTexture(ac); mapT.colorSpace = THREE.SRGBColorSpace;
    mapT.wrapS = mapT.wrapT = THREE.RepeatWrapping; mapT.repeat.set(2, 2); mapT.anisotropy = 8;
    const nT = normalFrom(hc, 2.1); nT.repeat.set(6, 6);
    const rc = cv(512, 512), rg = rc.getContext('2d');          // oiliness varies across skin
    rg.fillStyle = '#9a9a9a'; rg.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 900; i++) {
      rg.globalAlpha = 0.12 + rnd() * 0.2; rg.fillStyle = rnd() < 0.5 ? '#6e6e6e' : '#c0c0c0';
      rg.beginPath(); rg.arc(rnd() * 512, rnd() * 512, 6 + rnd() * 46, 0, 6.2832); rg.fill();
    }
    rg.globalAlpha = 1;
    const rT = new THREE.CanvasTexture(rc); rT.wrapS = rT.wrapT = THREE.RepeatWrapping; rT.repeat.set(3, 3);
    M.skin = new THREE.MeshPhysicalMaterial({
      map: mapT, normalMap: nT, normalScale: new THREE.Vector2(1.15, 1.15),
      roughnessMap: rT, roughness: 0.58, metalness: 0,
      clearcoat: 0.45, clearcoatRoughness: 0.52,
      sheen: 0.7, sheenRoughness: 0.5, sheenColor: new THREE.Color(0xe08a6a),
      specularIntensity: 0.6,
      transmission: 0.0, thickness: 0.6,
      emissive: new THREE.Color(0x3b0e08), emissiveIntensity: 0.06,   // the faint warmth of blood under skin
    });

    // --- forearm: wrist -> elbow, an oval cross-section, lying across the frame
    const arm = new THREE.Group(); arm.rotation.set(0.04, 0.62, -0.09); arm.position.set(-0.6, -1.2, 2.0); armSet.add(arm);
    const prof = [];
    for (let i = 0; i <= 90; i++) {
      const u = i / 90;                                     // 0 = wrist, 1 = elbow
      // wrist -> forearm -> elbow, with the swell of the muscle belly
      const r = 0.92 + 1.05 * Math.pow(u, 0.85) + 0.17 * Math.sin(u * Math.PI * 1.15) - 0.06 * Math.sin(u * 7);
      prof.push(new THREE.Vector2(r, -3.6 + u * 20.0));
    }
    const limb = new THREE.Mesh(new THREE.LatheGeometry(prof, 96), M.skin);
    limb.rotation.z = Math.PI / 2; limb.scale.set(1, 1, 0.82);
    limb.castShadow = limb.receiveShadow = true; arm.add(limb); armSet.userData.limb = limb;
    // the heel of the hand and four fingers, relaxed
    const hand = new THREE.Group(); hand.visible = false; hand.position.set(4.0, -0.12, 0); hand.rotation.set(0, Math.PI, -0.1); arm.add(hand);
    const palm = new THREE.Mesh(new RoundedBoxGeometry(2.5, 1.0, 2.5, 4, 0.42), M.skin);
    palm.position.set(-0.9, -0.05, 0); palm.castShadow = palm.receiveShadow = true; hand.add(palm);
    for (let i = 0; i < 4; i++) {
      const z = -0.95 + i * 0.63, L = 1.75 - Math.abs(i - 1.2) * 0.2;
      const fg = new THREE.Group(); fg.position.set(-2.05, -0.02, z); fg.rotation.z = -0.12 - i * 0.02; hand.add(fg);
      const f1 = new THREE.Mesh(new THREE.CapsuleGeometry(0.27, L * 0.55, 6, 14), M.skin);
      f1.rotation.z = Math.PI / 2; f1.position.x = -L * 0.33; f1.castShadow = true; fg.add(f1);
      const f2 = new THREE.Mesh(new THREE.CapsuleGeometry(0.235, L * 0.42, 6, 14), M.skin);
      f2.rotation.z = Math.PI / 2 + 0.3; f2.position.set(-L * 0.78, -0.1, 0); f2.castShadow = true; fg.add(f2);
    }
    const thumb = new THREE.Mesh(new THREE.CapsuleGeometry(0.33, 1.1, 6, 14), M.skin);
    thumb.rotation.set(0, 0, Math.PI / 2 + 0.55); thumb.position.set(-1.5, -0.3, 1.25); thumb.castShadow = true; hand.add(thumb);

    // --- arm hair: a real field, each with its own lean, curve and sway phase
    const rr = R(303);
    for (let i = 0; i < 420; i++) {
      const x = 3.2 - rr() * 17.5, a = (rr() - 0.5) * 2.7;   // around the top and sides of the limb
      const u = clamp((3.6 - x) / 20.0);
      const rad = (1.08 + 0.80 * Math.pow(u, 1.2)) * 0.82;
      const y = Math.cos(a) * rad * 1.02, z = Math.sin(a) * rad / 0.82 * 1.02;
      if (y < -0.35) continue;
      const g2 = new THREE.Group(); g2.position.set(x, y - 0.05, z);
      g2.rotation.set(a * 0.75 + (rr() - 0.5) * 0.3, rr() * 6.28, (rr() - 0.5) * 0.55);
      arm.add(g2);
      const L = 0.22 + rr() * 0.30;
      const mesh = new THREE.Mesh(fiberGeom(L, 0.06, 0.0105 + rr() * 0.005, Math.floor(rr() * 99999), 0.5 + rr() * 0.9), M.hair);
      mesh.castShadow = true; mesh.scale.z = 0.84; g2.add(mesh);
      armHairs.push({ g: g2, m: mesh, x, L, ph: rr() * 6.28, sw: 0.5 + rr() });
    }

    // --- the razor, and the hand that holds it
    const rig = new THREE.Group(); armSet.add(rig);
    const steelA = new THREE.MeshPhysicalMaterial({ color: 0xeef3f8, roughness: 0.05, metalness: 1.0, clearcoat: 1, clearcoatRoughness: 0.03 });
    const head = makeCartridge(3.1, {
      steel: steelA, edgeMat: M.edgeMat, shell: M.shellM, rubber: M.rubberM, lube: M.lubeM, chrome: M.chromeM, accent: M.accentM,
    });
    head.scale.setScalar(0.42); head.position.set(0, 0.16, 0); rig.add(head);

    // one continuous handle: a short neck off the head, then a single shaft leaning back
    const HA = -0.52;                                   // the lean of the whole handle
    const stem = new THREE.Group(); stem.position.set(0, 0.55, 0.30); stem.rotation.x = HA; rig.add(stem);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.24, 1.0, 20), M.chromeM);
    neck.position.y = 0.45; neck.castShadow = true; stem.add(neck);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.06, 10, 26), M.chromeM);
    ring.rotation.x = Math.PI / 2; ring.position.y = 1.0; stem.add(ring);
    const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.5, 22), M.accentM);
    btn.rotation.x = Math.PI / 2; btn.position.set(0, 1.0, 0.1); stem.add(btn);
    // the shaft itself, one lathe from the collar to the butt: chrome waist, rubber grip, chrome cap
    const prof2 = [];
    for (let i2 = 0; i2 <= 48; i2++) {
      const v = i2 / 48, y = 1.15 + v * 4.6;
      let r = 0.26 + 0.10 * Math.sin(v * Math.PI * 0.9) - 0.05 * Math.pow(v, 3);
      if (v > 0.22 && v < 0.88) r += 0.022 * Math.sin(v * 46);     // the moulded grip ribs
      prof2.push(new THREE.Vector2(Math.max(r, 0.08), y));
    }
    const shaft2 = new THREE.Mesh(new THREE.LatheGeometry(prof2, 36), M.rubberM);
    shaft2.castShadow = true; stem.add(shaft2);
    const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.265, 0.235, 0.42, 26), M.chromeM);
    collar.position.y = 1.3; stem.add(collar);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.17, 0.42, 26), M.chromeM);
    cap.position.y = 5.68; stem.add(cap);

    armSet.userData.rig = rig;

    armSet.userData.foam = null;

    // --- the room: a tiled wall far behind, a counter, a warm bulb
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(90, 50), (() => {
      const c = cv(512, 512), q = c.getContext('2d');
      q.fillStyle = '#5d6b76'; q.fillRect(0, 0, 512, 512);
      q.strokeStyle = '#74848f'; q.lineWidth = 6;
      for (let i = 0; i <= 512; i += 64) { q.beginPath(); q.moveTo(i, 0); q.lineTo(i, 512); q.stroke(); q.beginPath(); q.moveTo(0, i); q.lineTo(512, i); q.stroke(); }
      const t2 = new THREE.CanvasTexture(c); t2.colorSpace = THREE.SRGBColorSpace;
      t2.wrapS = t2.wrapT = THREE.RepeatWrapping; t2.repeat.set(6, 4);
      return new THREE.MeshStandardMaterial({ map: t2, roughness: 0.45, metalness: 0.05 });
    })());
    wall.position.set(0, 6, -19); wall.visible = false; armSet.add(wall);
    {
      const c = cv(256, 256), q2 = c.getContext('2d');
      const lg = q2.createLinearGradient(0, 0, 0, 256);
      lg.addColorStop(0, '#141c26'); lg.addColorStop(0.45, '#222c38'); lg.addColorStop(1, '#3b3831');
      q2.fillStyle = lg; q2.fillRect(0, 0, 256, 256);
      const rr2 = R(71);
      for (let i = 0; i < 220; i++) { q2.globalAlpha = 0.05 + rr2() * 0.08; q2.fillStyle = rr2() < 0.5 ? '#121a24' : '#8c9aa6'; q2.beginPath(); q2.arc(rr2() * 256, rr2() * 256, 8 + rr2() * 40, 0, 6.2832); q2.fill(); }
      const bt = new THREE.CanvasTexture(c); bt.colorSpace = THREE.SRGBColorSpace;
      const bd = new THREE.Mesh(new THREE.CylinderGeometry(15, 15, 26, 40, 1, true, Math.PI * 0.25, Math.PI * 1.5),
        new THREE.MeshStandardMaterial({ map: bt, side: THREE.BackSide, roughness: 0.9, fog: false }));
      bd.position.set(0, 3, -2); armSet.add(bd);
    }
    const wallLight = new THREE.SpotLight(0xfff2e0, 240, 50, 1.0, 0.8, 2);
    wallLight.position.set(-3, 12, 5); wallLight.target.position.set(0, 2, -9);
    armSet.add(wallLight); armSet.add(wallLight.target);
    
    
    const counter = new THREE.Mesh(new RoundedBoxGeometry(60, 1.2, 22, 3, 0.3), new THREE.MeshStandardMaterial({ color: 0x2b3138, roughness: 0.28, metalness: 0.2 }));
    counter.position.set(0, -3.6, -3); counter.receiveShadow = true; armSet.add(counter);
    const towel = new THREE.Mesh(new RoundedBoxGeometry(9, 1.5, 7, 4, 0.5), new THREE.MeshStandardMaterial({ color: 0x5d7183, roughness: 0.97 }));
    towel.position.set(-10.5, -2.4, -7); towel.rotation.y = 0.35; towel.castShadow = true; armSet.add(towel);
    const can = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.5, 6.4, 28), new THREE.MeshStandardMaterial({ color: 0xc8d2da, roughness: 0.25, metalness: 0.8 }));
    can.position.set(9.5, -0.3, -8.5); can.castShadow = true; armSet.add(can);
    const capq = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.45, 1.2, 28), new THREE.MeshStandardMaterial({ color: 0xd9663a, roughness: 0.5 }));
    capq.position.set(9.5, 3.3, -8.5); armSet.add(capq);
    const bulb = new THREE.PointLight(0xffd9a8, 420, 90, 2); bulb.position.set(-11, 15, 11); armSet.add(bulb);
    const bulb2 = new THREE.PointLight(0x8fb6ff, 150, 80, 2); bulb2.position.set(15, 7, -10); armSet.add(bulb2);
    const soft = new THREE.RectAreaLight(0xfff0dc, 2.6, 26, 14); soft.position.set(-6, 14, 16); soft.lookAt(0, 0, 0); armSet.add(soft);
    const amb = new THREE.HemisphereLight(0xcfe0ff, 0x2c211d, 0.85); armSet.add(amb);
    const rimLight = new THREE.DirectionalLight(0xbcd4ff, 2.2); rimLight.position.set(10, 9, -16); armSet.add(rimLight);
    const kick = new THREE.SpotLight(0xffe9cf, 900, 70, 0.7, 0.55, 2);    // the light that makes every hair glow
    kick.position.set(-4, 11, -17); kick.target.position.set(0, 1, 2); kick.castShadow = true;
    kick.shadow.mapSize.set(1024, 1024); kick.shadow.bias = -0.0012;
    armSet.add(kick); armSet.add(kick.target);
  }

  // ======== the razor (macro set): the real cartridge, at the hair's own scale ========
  const steelM = new THREE.MeshPhysicalMaterial({
    color: 0xeef3f8, roughness: 0.045, metalness: 1.0, clearcoat: 1.0, clearcoatRoughness: 0.03,
  });
  if ('anisotropy' in steelM) { steelM.anisotropy = 0.8; steelM.anisotropyRotation = 0; }
  M.bladeSteel = steelM;
  const CM = { steel: steelM, edgeMat: M.edgeMat, shell: M.shellM, rubber: M.rubberM, lube: M.lubeM, chrome: M.chromeM, accent: M.accentM };
  const razor = makeCartridge(1.9, CM); razor.visible = false; scene.add(razor);
  razor.scale.set(1, 0.55, 1);                      // seen this close, the stack sits low and flat

  // a bright strip for the steel to reflect: without it, polished metal renders black
  {
    const glint = new THREE.SpotLight(0xffffff, 60, 8, 0.6, 0.4, 2);
    glint.position.set(1.4, 1.1, 2.2); glint.target.position.set(0, 0.05, HZ);
    scene.add(glint); scene.add(glint.target); razor.userData.glint = glint;
    const soft = new THREE.Mesh(new THREE.PlaneGeometry(9, 2.6), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    soft.position.set(-1.2, 3.4, 3.2); soft.rotation.set(-0.95, -0.25, 0); scene.add(soft);
    razor.userData.soft = soft;
    const sl = new THREE.RectAreaLight(0xffffff, 9, 9, 2.6);
    sl.position.copy(soft.position); sl.rotation.copy(soft.rotation); scene.add(sl);
    razor.userData.softLight = sl;
  }

  // ======== lights ========
  const key = new THREE.DirectionalLight(0xfff1e2, 2.6);
  key.position.set(-6, 9, 9); key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -9; key.shadow.camera.right = 9; key.shadow.camera.top = 9; key.shadow.camera.bottom = -9;
  key.shadow.camera.near = 1; key.shadow.camera.far = 40; key.shadow.bias = -0.0012;
  scene.add(key); scene.add(key.target);
  const rim = new THREE.DirectionalLight(0x9fc4ff, 1.5); rim.position.set(7, 3, -7); scene.add(rim);
  const fill = new THREE.HemisphereLight(0xffe6d2, 0x20161a, 0.55); scene.add(fill);
  const glow = new THREE.PointLight(ORANGE, 0, 5, 2); scene.add(glow);

  // ======== composer ========
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, cam));
  const ao = new GTAOPass(scene, cam, W, H);
  ao.output = GTAOPass.OUTPUT.Default;
  ao.updateGtaoMaterial({ radius: 0.22, distanceExponent: 1.0, thickness: 1.0, scale: 1.1, samples: 16 });
  composer.addPass(ao);
  const bokeh = new BokehPass(scene, cam, { focus: 4.0, aperture: 0.00012, maxblur: 0.009 });
  composer.addPass(bokeh);
  composer.addPass(new OutputPass());
  composer.addPass(new SMAAPass(W, H));

  return {
    renderer, scene, cam, composer, M, slab, front, foll, hair, shaft, stumpCap, chip,
    bulb, papilla, others, razor, key, glow, tipGlow, armSet, armHairs, bokeh, THREE,
  };
}

export function apply(S, t) {
  const sc = globalThis.SCORE, s = sc.st(t), ev = sc.ev;

  // ---- SET A: the arm, the razor in the hand, the stroke that takes the stubble off
  S.armSet.visible = s.set === 'arm';
  if (s.set === 'arm') { S.scene.fog.near = 34; S.scene.fog.far = 150; S.scene.fog.color.setHex(0x2a2f36); S.scene.background.setHex(0x222830); }
  else { S.scene.fog.near = 14; S.scene.fog.far = 46; S.scene.fog.color.setHex(0x241a1c); S.scene.background.setHex(0x241a1c); }
  if (S.armSet.visible) {
    const rig = S.armSet.userData.rig;
    // the razor comes down, lands on the skin, then draws along the arm
    const stroke = sm(clamp((t - 1.1) / 5.2));
    // the razor drives itself along the arm's own axis, its blade a hair above the skin
    const ax = 2.6 - stroke * 11.0;                       // position along the limb, wrist -> elbow
    const uu = Math.max(0, Math.min(1, (3.6 - ax) / 20.0));
    const rad = 0.92 + 1.05 * Math.pow(uu, 0.85) + 0.17 * Math.sin(uu * Math.PI * 1.15);
    const CY = Math.cos(0.62), SY = Math.sin(0.62);
    rig.position.set(-0.6 + ax * CY, -1.2 + rad + 0.10, 2.0 - ax * SY);
    rig.rotation.set(-0.05, 0.62, -0.06);
    S.armSet.userData.bladeX = -0.6 + ax * CY;
    S.armSet.userData.bladeZ = 2.0 - ax * SY;
    S.armSet.userData.bladeY = -1.2 + rad;
    // every hair the blade has passed is now stubble, and they all sway
    for (const h of S.armHairs) {
      const gone = stroke > 0.001 && h.x > (2.6 - stroke * 11.0) + 0.2;
      const k = gone ? 0.12 : 1;
      h.m.scale.setScalar(k);
      h.g.rotation.z = h.g.rotation.z;
      h.m.rotation.z = Math.sin(t * 1.5 * h.sw + h.ph) * 0.07 + Math.sin(t * 3.1 + h.ph) * 0.02;
      h.m.rotation.x = Math.cos(t * 1.2 * h.sw + h.ph) * 0.05;
    }
  }

  // ---- SET B: the macro skin
  S.slab.visible = s.set === 'macro';
  S.front.visible = s.set === 'macro' && s.open < 0.999;
  // the cutaway: the front half slides out of frame and drops away
  S.front.position.set(0, -s.open * 0.9, s.open * 13);
  S.front.rotation.x = s.open * 0.22;

  // the shaft: length and whether it still has its point
  const key = `${s.shaft.toFixed(3)}|${s.tipTaper}`;
  if (S.shaft.userData.key !== key) {
    S.shaft.geometry.dispose();
    const FD = SURF - BULB;
    S.shaft.geometry = fiberGeom(s.shaft, FD, 0.034, 3, s.tipTaper ? 1 : 0.3, s.tipTaper ? 1 : 0);
    S.shaft.userData.key = key;
  }
  S.stumpCap.visible = !s.tipTaper;
  if (S.stumpCap.visible) {
    const c = hairPath(s.shaft, SURF - BULB, 3, 0.3).getPoint(1);
    S.stumpCap.position.set(c.x, c.y - 0.002, c.z);
    S.stumpCap.scale.setScalar(Math.max(0.35, 1 - 0.3 * s.grow));
  }

  // the razor sweeps left to right, blade at skin level
  S.razor.visible = s.razor > 0.001 && s.razor < 0.999;
  if (S.razor.userData.soft) { S.razor.userData.soft.visible = false; S.razor.userData.softLight.intensity = S.razor.visible ? 9 : 0; }
  if (S.razor.userData.glint) S.razor.userData.glint.intensity = S.razor.visible ? 60 : 0;
  if (S.razor.visible) {
    S.razor.position.set(0, 0.004, HZ + 1.55 - s.razor * 3.1);
    S.razor.rotation.set(0, 0, 0.02);
    const bare = t > ev.razor + 1.4 && t < ev.slice + 1.1;        // the macro moment: just the steel
    if (S.razor.userData.body) S.razor.userData.body.visible = !bare;
    for (const g of (S.razor.userData.rest || [])) g.visible = !bare;
  }
  // the sliced-off point flies away
  S.chip.visible = s.cut === 1 && t < sc.ev.slice + 1.8;
  if (S.chip.visible) {
    const u = t - sc.ev.slice;
    S.chip.position.set(HX + 0.25 + u * 2.6, 0.55 + u * 1.1 - 4.9 * u * u * 0.35, HZ + u * 0.35);
    S.chip.rotation.set(u * 4.2, u * 2.4, 0.3 + u * 5.5);
  }

  // marking colour sits only on what we are talking about: the point, then the root
  S.tipGlow.visible = false;   // the point is marked in 2D, so the fiber keeps its own colour
  S.tipGlow.material.opacity = 0.30 * s.gTip;
  if (S.tipGlow.visible && S.tipGlow.userData.key !== key) {
    S.tipGlow.geometry.dispose();
    S.tipGlow.geometry = fiberGeom(s.shaft, SURF - BULB, 0.052, 3, s.tipTaper ? 1 : 0.3, s.tipTaper ? 1 : 0);
    S.tipGlow.userData.key = key;
  }
  S.M.papilla.emissiveIntensity = 0.3 + 0.8 * s.gRoot;
  S.M.bulb.emissive = S.M.bulb.emissive || new THREE.Color(0);
  S.M.bulb.emissive.setHex(ORANGE); S.M.bulb.emissiveIntensity = 0.5 * s.gRoot;

  // the neighbours breathe too, so nothing on screen is ever frozen
  for (let i = 0; i < S.others.length; i++) {
    const o = S.others[i], ph = i * 1.7;
    o.rotation.z = (o.userData.z0 ?? (o.userData.z0 = o.rotation.z)) + Math.sin(t * 0.9 + ph) * 0.035;
    o.rotation.x = (o.userData.x0 ?? (o.userData.x0 = o.rotation.x)) + Math.cos(t * 0.75 + ph) * 0.028;
  }
  S.hair.rotation.z = TILT + Math.sin(t * 0.8) * 0.012;

  const g = Math.max(s.gTip, s.gStem, s.gRoot);
  S.glow.intensity = 14 * g;
  S.glow.position.set(HX + 0.6, s.gRoot > 0.3 ? BULB : s.shaft * 0.85, HZ + 1.1);
  return s;
}

// where the hero hair's point actually is in the world, now that it curves
export function tipAt(S, s) {
  const c = hairPath(s.shaft, SURF - BULB, 3, s.tipTaper ? 1 : 0.3).getPoint(1);
  S.hair.updateMatrixWorld();
  return new THREE.Vector3(c.x, c.y, c.z).applyMatrix4(S.hair.matrixWorld);
}

export function shot(S, pos, tgt, fov, dof) {
  S.cam.position.set(pos[0], pos[1], pos[2]);
  if (fov && Math.abs(fov - S.cam.fov) > 1e-6) { S.cam.fov = fov; S.cam.updateProjectionMatrix(); }
  S.cam.lookAt(tgt[0], tgt[1], tgt[2]);
  if (S.bokeh) {
    const d = Math.hypot(pos[0] - tgt[0], pos[1] - tgt[1], pos[2] - tgt[2]);
    S.bokeh.uniforms.focus.value = d;
    S.bokeh.uniforms.maxblur.value = (dof === undefined ? 0.009 : dof);
    S.bokeh.uniforms.aperture.value = 0.00012 * (dof === undefined ? 1 : dof / 0.009);
  }
  S.key.target.position.set(tgt[0], tgt[1], tgt[2]); S.key.target.updateMatrixWorld();
  S.composer.render();
  return S.renderer.domElement;
}

window.HAIR = { build, apply, shot, tipAt, THREE, SURF, EPI, DERM, BOT, BULB, TILT, HX, HZ, ARMY };
