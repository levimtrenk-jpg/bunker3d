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

const ORANGE = 0xF57423;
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
    g.globalAlpha = 0.20; g.strokeStyle = '#a86a4c'; g.lineWidth = 1.6;  // furrows, two crossing families
    for (let k = -N; k < N * 2; k += 17) {
      g.beginPath(); g.moveTo(k, 0); g.lineTo(k + N, N); g.stroke();
      g.beginPath(); g.moveTo(k, N); g.lineTo(k + N, 0); g.stroke();
    }
    g.globalAlpha = 0.5; g.fillStyle = '#8f5a42';                        // pores
    for (let i = 0; i < 900; i++) { const x = rnd() * N, y = rnd() * N; g.beginPath(); g.arc(x, y, 0.9 + rnd() * 1.6, 0, 6.2832); g.fill(); }
    g.globalAlpha = 1;
  };
  const hgt = (g, N) => {
    const r2 = R(7); g.fillStyle = '#808080'; g.fillRect(0, 0, N, N);
    g.strokeStyle = '#4a4a4a'; g.lineWidth = 2.2; g.globalAlpha = 0.85;
    for (let k = -N; k < N * 2; k += 17) {
      g.beginPath(); g.moveTo(k, 0); g.lineTo(k + N, N); g.stroke();
      g.beginPath(); g.moveTo(k, N); g.lineTo(k + N, 0); g.stroke();
    }
    g.globalAlpha = 1; g.fillStyle = '#2e2e2e';
    for (let i = 0; i < 900; i++) { const x = r2() * N, y = r2() * N; g.beginPath(); g.arc(x, y, 1.1 + r2() * 1.8, 0, 6.2832); g.fill(); }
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
    for (let i = 0; i < 420; i++) {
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
  const alb = (g) => {
    g.fillStyle = '#3a2418'; g.fillRect(0, 0, N, N);
    for (let i = 0; i < 300; i++) {                                   // melanin streaks along the shaft
      g.globalAlpha = 0.10 + rnd() * 0.14; g.fillStyle = rnd() < 0.5 ? '#171009' : '#6a452c';
      g.fillRect(rnd() * N, 0, 1 + rnd() * 5, N);
    }
    g.globalAlpha = 0.30; g.strokeStyle = '#17100a'; g.lineWidth = 2.2;  // scale edges
    for (let y = 0; y < N; y += 15) {
      g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= N; x += 8) g.lineTo(x, y + Math.sin(x * 0.07) * 2.4); g.stroke();
    }
    g.globalAlpha = 1;
  };
  const hgt = (g) => {
    g.fillStyle = '#6e6e6e'; g.fillRect(0, 0, N, N);
    for (let y = 0; y < N; y += 15) {
      const lg = g.createLinearGradient(0, y - 7, 0, y + 7);
      lg.addColorStop(0, '#9a9a9a'); lg.addColorStop(0.75, '#8a8a8a'); lg.addColorStop(1, '#3a3a3a');
      g.fillStyle = lg; g.fillRect(0, y - 7, N, 15);
    }
  };
  const ac = cv(N, N); alb(ac.getContext('2d'));
  const hc = cv(N, N); hgt(hc.getContext('2d'));
  const t = new THREE.CanvasTexture(ac); t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 26); t.anisotropy = 8;
  const n = normalFrom(hc, 2.6); n.repeat.set(1, 26);
  return new THREE.MeshStandardMaterial({
    map: t, normalMap: n, normalScale: new THREE.Vector2(1.1, 1.1),
    roughness: 0.34, metalness: 0.05, color: 0xffffff,
  });
}

// ---------- a hair shaft of a given length, with or without its tapered point ----------
// profile: full width for most of it, then a long pencil point over the last `pt` units.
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
    lg.addColorStop(0, '#07070c'); lg.addColorStop(0.55, '#1c1116'); lg.addColorStop(1, '#3a2220');
    g2.fillStyle = lg; g2.fillRect(0, 0, 8, 256);
    const t2 = new THREE.CanvasTexture(c); t2.colorSpace = THREE.SRGBColorSpace;
    const sky = new THREE.Mesh(new THREE.SphereGeometry(140, 24, 16), new THREE.MeshBasicMaterial({ map: t2, side: THREE.BackSide, fog: false }));
    scene.add(sky);
  }
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;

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
    const pts = [];
    for (let i = 0; i <= 40; i++) {
      const u = i / 40, y = -u * FD;
      const r = 0.062 + 0.040 * sm((u - 0.62) / 0.38) + 0.007 * Math.sin(u * 9);
      pts.push(new THREE.Vector2(r, y));
    }
    const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 26), M.sheath);
    m.castShadow = m.receiveShadow = true; foll.add(m);
    const inner = new THREE.Mesh(new THREE.LatheGeometry(pts.map((p) => new THREE.Vector2(p.x * 0.66, p.y)), 24), M.sheathIn);
    foll.add(inner);
  }
  // the bulb and, inside it, the dermal papilla with its capillary
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.135, 28, 22), M.bulb);
  bulb.position.y = -FD; bulb.scale.set(1, 1.15, 1); bulb.castShadow = true; foll.add(bulb);
  const papilla = new THREE.Mesh(new THREE.SphereGeometry(0.068, 22, 16), M.papilla);
  papilla.position.y = -FD - 0.07; foll.add(papilla);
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
  const shaft = new THREE.Mesh(shaftGeom(3.8 + FD, 0.030, 0.78), M.hair);
  shaft.position.y = -FD; shaft.castShadow = true; hair.add(shaft);
  shaft.userData.key = '';
  // the marker that lights the point alone (never the shared hair material)
  const tipGlow = new THREE.Mesh(shaftGeom(0.34, 0.030, 0.34), new THREE.MeshBasicMaterial({
    color: ORANGE, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  hair.add(tipGlow);
  // the blunt top disc, only after the cut
  const stumpCap = new THREE.Mesh(new THREE.CircleGeometry(0.030, 20), new THREE.MeshStandardMaterial({ color: 0x241509, roughness: 0.3 }));
  stumpCap.rotation.x = -Math.PI / 2; stumpCap.visible = false; hair.add(stumpCap);
  // the piece that is sliced off and flies away
  const chip = new THREE.Mesh(shaftGeom(1.1, 0.026, 0.95), M.hair);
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
      const sh = new THREE.Mesh(shaftGeom(len + d, (full ? 0.026 : 0.014) + rr() * 0.006, full ? 0.85 : 0.35), M.hair);
      sh.position.y = -d; sh.castShadow = true; g.add(sh);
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

  // ======== the razor ========
  const razor = new THREE.Group(); razor.visible = false; scene.add(razor);
  {
    const head = new THREE.Mesh(new RoundedBoxGeometry(3.6, 0.34, 1.5, 3, 0.1), M.plastic);
    head.position.set(0, 0.5, 0); head.castShadow = true; razor.add(head);
    for (let i = 0; i < 4; i++) {
      const bl = new THREE.Mesh(new THREE.BoxGeometry(3.3, 0.035, 0.42), M.steel);
      bl.position.set(0, 0.34 - i * 0.0, -0.45 + i * 0.3); bl.rotation.x = -0.32;
      bl.castShadow = true; razor.add(bl);
      if (i === 0) razor.userData.firstBlade = bl;
    }
    const guard = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.09, 0.14), new THREE.MeshStandardMaterial({ color: 0x2e3a44, roughness: 0.6 }));
    guard.position.set(0, 0.3, 0.62); razor.add(guard);
    const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.22, 3.2, 16), M.plastic);
    handle.position.set(0, 1.5, 1.9); handle.rotation.x = 0.75; razor.add(handle);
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
  composer.addPass(new OutputPass());
  composer.addPass(new SMAAPass(W, H));

  return {
    renderer, scene, cam, composer, M, slab, front, foll, hair, shaft, stumpCap, chip,
    bulb, papilla, others, razor, key, glow, tipGlow, THREE,
  };
}

export function apply(S, t) {
  const sc = globalThis.SCORE, s = sc.st(t), ev = sc.ev;

  // the cutaway: the front half slides out of frame and drops away
  S.front.visible = s.open < 0.999;
  S.front.position.set(0, -s.open * 0.9, s.open * 13);
  S.front.rotation.x = s.open * 0.22;

  // the shaft: length and whether it still has its point
  const key = `${s.shaft.toFixed(3)}|${s.tipTaper}`;
  if (S.shaft.userData.key !== key) {
    S.shaft.geometry.dispose();
    const FD = SURF - BULB;
    S.shaft.geometry = shaftGeom(s.shaft + FD, 0.030, s.tipTaper ? 0.78 : 0);
    S.shaft.userData.key = key;
  }
  S.stumpCap.visible = !s.tipTaper;
  S.stumpCap.position.set(-Math.sin(TILT) * s.shaft, Math.cos(TILT) * s.shaft, 0);

  // the razor sweeps left to right, blade at skin level
  S.razor.visible = s.razor > 0.001 && s.razor < 0.999;
  if (S.razor.visible) {
    S.razor.position.set(-7.5 + s.razor * 15, 0.02, HZ + 0.1);
    S.razor.rotation.z = 0.05;
  }
  // the sliced-off point flies away
  S.chip.visible = s.cut === 1 && t < sc.ev.slice + 1.6;
  if (S.chip.visible) {
    const u = t - sc.ev.slice;
    S.chip.position.set(HX + 1.2 + u * 5.0, 2.6 + u * 1.6 - 4.9 * u * u * 0.6, HZ + u * 0.6);
    S.chip.rotation.set(u * 5, u * 3, u * 7);
  }

  // marking colour sits only on what we are talking about: the point, then the root
  S.tipGlow.visible = s.gTip > 0.01;
  S.tipGlow.material.opacity = 0.20 * s.gTip;
  S.tipGlow.position.y = s.shaft - 0.34;
  S.M.papilla.emissiveIntensity = 0.3 + 0.8 * s.gRoot;
  S.M.bulb.emissive = S.M.bulb.emissive || new THREE.Color(0);
  S.M.bulb.emissive.setHex(ORANGE); S.M.bulb.emissiveIntensity = 0.5 * s.gRoot;

  const g = Math.max(s.gTip, s.gStem, s.gRoot);
  S.glow.intensity = 14 * g;
  S.glow.position.set(HX + 0.6, s.gRoot > 0.3 ? BULB : s.shaft * 0.85, HZ + 1.1);
  return s;
}

export function shot(S, pos, tgt, fov) {
  S.cam.position.set(pos[0], pos[1], pos[2]);
  if (fov && Math.abs(fov - S.cam.fov) > 1e-6) { S.cam.fov = fov; S.cam.updateProjectionMatrix(); }
  S.cam.lookAt(tgt[0], tgt[1], tgt[2]);
  S.key.target.position.set(tgt[0], tgt[1], tgt[2]); S.key.target.updateMatrixWorld();
  S.composer.render();
  return S.renderer.domElement;
}

window.HAIR = { build, apply, shot, THREE, SURF, EPI, DERM, BOT, BULB, TILT, HX, HZ };
