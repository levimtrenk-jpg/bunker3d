// A glass body with real-shaped organs inside: esophagus, J-shaped stomach, coiled small intestine framed
// by the large intestine. A pink gum ball travels mouth -> stomach. Pure function of time via SCORE.st(t).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/addons/postprocessing/SMAAPass.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

const R = (s) => { let a = s >>> 0; return () => { a ^= a << 13; a ^= a >>> 17; a ^= a << 5; a >>>= 0; return a / 4294967296; }; };
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
function cv(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

// wet tissue: mottled colour + bumpy normal from a noise canvas
function tissueTex(seed, base, dark) {
  const rnd = R(seed), c = cv(1024, 1024), g = c.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 3200; i++) {
    const x = rnd() * 1024, y = rnd() * 1024, r = 3 + rnd() * 40;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, rnd() < 0.5 ? dark : 'rgba(255,200,200,0.10)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  // fine vessels
  g.strokeStyle = 'rgba(120,10,30,0.35)'; g.lineWidth = 1.4;
  for (let i = 0; i < 70; i++) {            // branching capillaries, thinning as they go
    const walk = (x, y, w, depth) => { g.lineWidth = w; g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 14; k++) { x += (rnd() - 0.5) * 34; y += (rnd() - 0.3) * 26; g.lineTo(x, y); if (depth < 2 && rnd() < 0.15) { g.stroke(); walk(x, y, w * 0.55, depth + 1); g.beginPath(); g.moveTo(x, y); } }
      g.stroke(); };
    g.strokeStyle = 'rgba(120,10,30,0.33)'; walk(rnd() * 1024, rnd() * 1024, 2.4, 0);
  }
  for (let i = 0; i < 9000; i++) { g.fillStyle = rnd() < 0.5 ? 'rgba(255,230,230,0.06)' : 'rgba(60,0,15,0.07)'; g.fillRect(rnd() * 1024, rnd() * 1024, 1.5, 1.5); }   // pixel-level grain
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
function bumpTex(seed) {
  const rnd = R(seed), c = cv(256, 256), g = c.getContext('2d');
  g.fillStyle = '#808080'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 500; i++) {
    const x = rnd() * 256, y = rnd() * 256, r = 3 + rnd() * 14;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, rnd() < 0.5 ? 'rgba(255,255,255,0.35)' : 'rgba(0,0,0,0.35)'); gr.addColorStop(1, 'rgba(128,128,128,0)');
    g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// a tube whose radius changes along the curve (stomach, intestines)
function varTube(curve, radiusAt, segs = 160, radial = 40, ang = null, uvL = 6) {
  const fr = curve.computeFrenetFrames(segs, false);
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= segs; i++) {
    const u = i / segs, P = curve.getPointAt(u), N = fr.normals[i], B = fr.binormals[i], r0 = radiusAt(u);
    for (let j = 0; j <= radial; j++) {
      const v = j / radial * Math.PI * 2, s = Math.sin(v), c = -Math.cos(v), r = r0 * (ang ? ang(u, v) : 1);
      pos.push(P.x + r * (c * N.x + s * B.x), P.y + r * (c * N.y + s * B.y), P.z + r * (c * N.z + s * B.z));
      uv.push(u * uvL, j / radial * 2);
    }
  }
  for (let i = 0; i < segs; i++) for (let j = 0; j < radial; j++) {
    const a = i * (radial + 1) + j, b = a + radial + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals(); return g;
}

// glowing rim of the glass body: fresnel, additive
function fresnelMat(col, power, k) {
  return new THREE.ShaderMaterial({
    uniforms: { col: { value: new THREE.Color(col) }, p: { value: power }, k: { value: k } },
    vertexShader: `varying vec3 vN; varying vec3 vV;
      void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 col; uniform float p; uniform float k; varying vec3 vN; varying vec3 vV;
      void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), p); gl_FragColor = vec4(col*f*k, f*k); }`,
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
  });
}

// ---------- anatomy (units ~ decimetres, body height ~17) ----------
export const MOUTH = new THREE.Vector3(0, 13.25, 0.55);
const ESO = new THREE.CatmullRomCurve3([
  new THREE.Vector3(0, 13.1, 0.09), new THREE.Vector3(0, 11.8, 0.03), new THREE.Vector3(0.05, 10.0, 0.0),
  new THREE.Vector3(0.20, 8.6, 0.01), new THREE.Vector3(0.55, 7.75, 0.04),
]);
// the stomach: J shape, fundus up-left (viewer's right = body's left), pylorus to the right
const STOM_RAW = [[0.45, 7.95, 0.05], [1.15, 8.05, 0.15], [1.55, 7.35, 0.25], [1.40, 6.35, 0.35], [0.75, 5.85, 0.40], [-0.15, 5.95, 0.35], [-0.75, 6.35, 0.25]];
const SK = 0.78, SO = [0.55, 7.0];   // shrink about the cardia so the whole J sits inside the abdomen
const STOM = new THREE.CatmullRomCurve3(STOM_RAW.map(([x, y, z]) => new THREE.Vector3(SO[0] + (x - SO[0]) * SK, SO[1] + (y - SO[1]) * SK, z)));
const stomR = (u) => SK * (0.30 + 0.62 * Math.sin(Math.PI * Math.pow(u, 0.8)) * (1 - 0.35 * u) + (u < 0.18 ? 0.25 * Math.sin(u / 0.18 * Math.PI) : 0));
export const STOM_C = STOM.getPointAt(0.5).add(new THREE.Vector3(0, -0.42 * stomR(0.5), 0));   // low in the body of the stomach, where things settle

export function build(VW, VH, SS = Number(globalThis.RQ_SS || 0.8)) {
  const W = Math.round(VW * SS), H = Math.round(VH * SS);
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.localClippingEnabled = true;
  const CUTZ = 0.06, CUT = new THREE.Plane(new THREE.Vector3(0, 0, -1), CUTZ);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(34, W / H, 0.05, 400);

  // background: deep plum gradient dome + floating motes
  {
    const c = cv(8, 512), g = c.getContext('2d'), lg = g.createLinearGradient(0, 0, 0, 512);
    lg.addColorStop(0, '#06050b'); lg.addColorStop(0.45, '#160a18'); lg.addColorStop(0.75, '#2a0f24'); lg.addColorStop(1, '#0a0610');
    g.fillStyle = lg; g.fillRect(0, 0, 8, 512);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    scene.add(new THREE.Mesh(new THREE.SphereGeometry(150, 32, 16), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide })));
  }
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;

  const motes = (() => {
    const rnd = R(11), n = 420, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { p[i * 3] = (rnd() - 0.5) * 30; p[i * 3 + 1] = rnd() * 22 - 2; p[i * 3 + 2] = -4 - rnd() * 20; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    const c = cv(64, 64), x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,190,220,1)'); gr.addColorStop(1, 'rgba(255,190,220,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const m = new THREE.PointsMaterial({ size: 0.16, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending });
    const pts = new THREE.Points(g, m); scene.add(pts); return pts;
  })();

  // ---- glass body: head, neck, torso as one lathe + sphere ----
  const body = new THREE.Group(); scene.add(body);
  const prof = [[0, -0.2], [2.0, -0.2], [2.3, 1.0], [2.38, 3.0], [2.25, 5.0], [2.15, 6.5], [2.35, 8.0], [2.7, 9.4],
    [2.85, 10.25], [2.5, 10.95], [1.6, 11.3], [0.85, 11.5], [0.62, 11.8], [0.58, 12.4], [0.55, 12.9]].map(([x, y]) => new THREE.Vector2(x, y));
  const torsoG = new THREE.LatheGeometry(prof, 96); torsoG.scale(1, 1, 0.68);
  const skinTx = (() => { const rnd = R(201), c = cv(1024, 1024), g = c.getContext('2d');
    g.fillStyle = '#d9a383'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 2600; i++) { const x = rnd() * 1024, y = rnd() * 1024, r = 8 + rnd() * 50, h = g.createRadialGradient(x, y, 0, x, y, r);
      h.addColorStop(0, rnd() < 0.5 ? 'rgba(168,106,78,0.09)' : 'rgba(246,214,190,0.10)'); h.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = h; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    for (let i = 0; i < 40000; i++) { g.fillStyle = rnd() < 0.5 ? 'rgba(255,235,220,0.05)' : 'rgba(110,60,40,0.055)'; g.fillRect(rnd() * 1024, rnd() * 1024, 1.4, 1.4); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; })();
  const skinBump = (() => { const rnd = R(202), c = cv(1024, 1024), g = c.getContext('2d'); g.fillStyle = '#808080'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 40000; i++) { g.fillStyle = 'rgba(0,0,0,0.3)'; g.beginPath(); g.arc(rnd() * 1024, rnd() * 1024, 0.7 + rnd() * 1.1, 0, 7); g.fill(); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 4); return t; })();
  const skinM = new THREE.MeshPhysicalMaterial({ map: skinTx, bumpMap: skinBump, bumpScale: 0.35, roughness: 0.62, clearcoat: 0.25, clearcoatRoughness: 0.5,
    sheen: 0.35, sheenColor: new THREE.Color(0xffbfa0), side: THREE.DoubleSide });
  const glass = skinM, rimM = skinM;
  const torso = new THREE.Mesh(torsoG, skinM); body.add(torso);
  const headG = new THREE.SphereGeometry(1.25, 128, 96);
  { const p = headG.attributes.position, v = new THREE.Vector3(), bump = (n, c, r, h) => { const d = n.distanceTo(c); return d < r ? h * Math.cos(d / r * Math.PI / 2) ** 2 : 0; };
    const N = (x, y, z) => new THREE.Vector3(x, y, z).normalize();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = v.clone().normalize(); let k = 1;
      if (n.y < -0.15) { const j = (-n.y - 0.15) / 0.85; k -= 0.30 * j * (0.6 + 0.4 * Math.abs(n.x)); }      // taper to the jaw
      k -= 0.10 * Math.max(0, -n.z) * Math.max(0, -n.y);                                                     // back of the neck
      k += bump(n, N(0, -0.05, 1), 0.30, 0.16) + bump(n, N(0, -0.22, 1), 0.16, 0.05);                       // nose bridge + tip
      k += bump(n, N(0, 0.38, 1), 0.55, 0.05);                                                                  // brow
      for (const sx of [-1, 1]) { k -= bump(n, N(sx * 0.36, 0.16, 1), 0.2, 0.07); k += bump(n, N(sx * 0.55, -0.08, 0.85), 0.28, 0.05);   // eye sockets, cheekbones
        k += bump(n, N(sx, 0.0, -0.05), 0.2, 0.06); }                                                          // ears
      k += bump(n, N(0, -0.75, 0.75), 0.25, 0.07);                                                              // chin
      k -= bump(n, N(0, -0.42, 1), 0.12, 0.03);                                                                 // mouth line
      v.copy(n).multiplyScalar(1.25 * k); v.x *= 0.86; v.y *= 1.12; v.z *= 1.02; p.setXYZ(i, v.x, v.y, v.z); }
    headG.computeVertexNormals(); }
  const head = new THREE.Mesh(headG, skinM); head.position.set(0, 13.4, 0); body.add(head);
  for (const sx of [-1, 1]) {
    const arm = new THREE.CatmullRomCurve3([new THREE.Vector3(sx * 2.45, 10.25, 0), new THREE.Vector3(sx * 2.9, 8.6, 0.05), new THREE.Vector3(sx * 3.05, 6.9, 0.2), new THREE.Vector3(sx * 3.15, 5.0, 0.45), new THREE.Vector3(sx * 3.2, 3.6, 0.6)]);
    const ag = varTube(arm, (u) => 0.5 - 0.18 * u + 0.07 * Math.sin(u * Math.PI * 2), 80, 32);
    body.add(new THREE.Mesh(ag, rimM));
  }
  // faint jaw/nose hint so the head reads as a head from 3/4
  

  {   // the cut face: fat rim and muscle, traced from the real silhouette at the plane
    const DEPTH = 0.68, HY = 13.4, HR = 1.25, HS = [0.86, 1.12, 1.02];
    const lathe = (y) => { for (let i = 1; i < prof.length; i++) if (y <= prof[i].y) { const a = prof[i - 1], b = prof[i]; return a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y); } return 0; };
    const halfW = (y) => { let w = 0;
      if (y >= prof[0].y && y <= prof[prof.length - 1].y) { const r = lathe(y), q = 1 - (CUTZ / (r * DEPTH)) ** 2; if (q > 0) w = r * Math.sqrt(q); }
      const dy = (y - HY) / (HR * HS[1]), q2 = 1 - dy * dy - (CUTZ / (HR * HS[2])) ** 2;
      if (q2 > 0) w = Math.max(w, HR * HS[0] * Math.sqrt(q2));
      return w; };
    const ys = []; for (let y = -0.2; y <= 14.7; y += 0.035) ys.push(y);
    const out = ys.map((y) => [halfW(y), y]).filter(([w]) => w > 0.02);
    // the cut is a wall, not a slab: an outer silhouette with the body cavity opened out of it
    const band = (off, inner, ymax = 99) => {
      const o = out.filter(([, y]) => y <= ymax).map(([w, y]) => [Math.max(0.02, w - off), y]);
      const pts = o.map(([w, y]) => new THREE.Vector2(w, y)).concat(o.slice().reverse().map(([w, y]) => new THREE.Vector2(-w, y)));
      const sh = new THREE.Shape(pts);
      const hv = out.filter(([, y]) => y > 1.15 && y < Math.min(14.3, ymax - 0.1)).map(([w, y]) => [w - inner, y]).filter(([w]) => w > 0.06);
      if (hv.length > 4) sh.holes.push(new THREE.Path(hv.map(([w, y]) => new THREE.Vector2(w, y)).concat(hv.slice().reverse().map(([w, y]) => new THREE.Vector2(-w, y)))));
      return new THREE.ShapeGeometry(sh, 1);
    };
    const fatTx = (() => { const rnd = R(205), c = cv(1024, 1024), g = c.getContext('2d'); g.fillStyle = '#e8cf9a'; g.fillRect(0, 0, 1024, 1024);
      for (let i = 0; i < 4000; i++) { const x = rnd() * 1024, y = rnd() * 1024, r = 3 + rnd() * 9; g.fillStyle = 'rgba(255,248,222,0.5)'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
        g.strokeStyle = 'rgba(190,150,96,0.45)'; g.lineWidth = 1.2; g.stroke(); }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.3, 0.3); return t; })();
    const muscleTx = (() => { const rnd = R(206), c = cv(1024, 1024), g = c.getContext('2d'); g.fillStyle = '#8e2c33'; g.fillRect(0, 0, 1024, 1024);
      for (let i = 0; i < 900; i++) { g.strokeStyle = rnd() < 0.5 ? 'rgba(206,150,130,0.30)' : 'rgba(58,10,18,0.35)'; g.lineWidth = 1.5 + rnd() * 4;
        let x = rnd() * 1024, y = rnd() * 1024; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (rnd() - 0.5) * 50; y += (rnd() - 0.4) * 120; g.lineTo(x, y); } g.stroke(); }
      for (let i = 0; i < 30000; i++) { g.fillStyle = rnd() < 0.5 ? 'rgba(255,220,210,0.05)' : 'rgba(40,0,10,0.06)'; g.fillRect(rnd() * 1024, rnd() * 1024, 1.6, 1.6); }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.45, 0.45); return t; })();
    const fat = new THREE.Mesh(band(0.0, 0.11), new THREE.MeshPhysicalMaterial({ map: fatTx, roughness: 0.45, clearcoat: 0.6, clearcoatRoughness: 0.3, side: THREE.DoubleSide }));
    fat.position.z = CUTZ - 0.004; fat.userData.noclip = 1; body.add(fat);
    const mus = new THREE.Mesh(band(0.09, 0.40, 12.4), new THREE.MeshPhysicalMaterial({ map: muscleTx, roughness: 0.4, clearcoat: 0.7, clearcoatRoughness: 0.25, side: THREE.DoubleSide }));
    mus.position.z = CUTZ - 0.002; mus.userData.noclip = 1; body.add(mus);
  }

  // ---- skeleton & chest, faint, behind the gut ----
  const boneM = new THREE.MeshPhysicalMaterial({ color: 0xeee6d2, roughness: 0.6, clearcoat: 0.15 });
  const cartM = new THREE.MeshPhysicalMaterial({ color: 0xd7e6f2, roughness: 0.35, clearcoat: 0.5 });
  for (let i = 0; i < 12; i++) {
    const y0 = 10.55 - i * 0.36, w = 1.25 + 0.85 * Math.sin(Math.min(1, (i + 1) / 7) * Math.PI / 2) - (i > 8 ? (i - 8) * 0.25 : 0), drop = 1.35 + i * 0.06;
    const front = i < 7 ? 1 : i < 10 ? 0.75 : 0.45;       // true, false and floating ribs
    for (const sx of [-1, 1]) {
      const pts = [];
      for (let k = 0; k <= 16; k++) { const a = k / 16 * Math.PI * front, x = sx * (0.25 + w * Math.sin(a)), z = -1.0 + (1.0 + 0.95) * (1 - Math.cos(a)) / 2;
        pts.push(new THREE.Vector3(x * (0.8 + 0.2 * Math.sin(a)), y0 + 0.18 * Math.sin(a * 1.6) - drop * Math.pow(k / 16, 1.35) * front, z * 0.95)); }
      const rib = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 64, 0.05, 10), boneM); body.add(rib);
      if (i < 7) { const end = pts[16], st = new THREE.Vector3(sx * 0.12, end.y + 0.15, 0.92);   // costal cartilage, bluish-white
        body.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([end, end.clone().lerp(st, 0.5).add(new THREE.Vector3(0, 0.1, 0.03)), st]), 16, 0.04, 8), cartM)); }
    }
  }
  { const sg = new THREE.BoxGeometry(0.32, 2.6, 0.12, 4, 12, 2); const st = new THREE.Mesh(sg, boneM); st.position.set(0, 9.55, 0.93); body.add(st); }
  for (const sx of [-1, 1]) body.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(sx * 0.2, 10.95, 0.8), new THREE.Vector3(sx * 1.1, 11.05, 0.55), new THREE.Vector3(sx * 2.25, 10.85, -0.15)]), 32, 0.045, 10), boneM));
  for (let i = 0; i < 24; i++) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.19, 0.3, 16), boneM); v.position.set(0, 11.2 - i * 0.44, -0.95); body.add(v); }
  const lungM = new THREE.MeshPhysicalMaterial({ color: 0xc9707f, roughness: 0.75, sheen: 1, sheenColor: new THREE.Color(0xffc2d0), side: THREE.DoubleSide });
  for (const sx of [-1, 1]) { const lg = new THREE.Mesh(new THREE.SphereGeometry(1.0, 32, 24), lungM); lg.scale.set(0.85, 1.6, 0.75); lg.position.set(sx * 1.15, 9.6, -0.2); body.add(lg); }
  const heart = new THREE.Mesh((() => { const g = new THREE.SphereGeometry(0.45, 64, 48), p = g.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = (0.45 - v.y) / 0.9; v.x *= 1 - 0.45 * k * k; v.z *= 1 - 0.35 * k * k; v.y -= 0.18 * k * k; v.x += 0.05 * Math.sin(v.y * 9); p.setXYZ(i, v.x, v.y, v.z); }
    g.computeVertexNormals(); return g; })(), new THREE.MeshPhysicalMaterial({ color: 0xc0203a, emissive: 0x80001a, emissiveIntensity: 0.4, roughness: 0.45, clearcoat: 0.4 }));
  heart.scale.set(1, 1.1, 0.85); heart.position.set(0.25, 9.35, 0.3); heart.rotation.z = 0.55; body.add(heart);
  body.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(0.05, 9.75, 0.25), new THREE.Vector3(0.0, 10.25, 0.05), new THREE.Vector3(0.2, 10.3, -0.4), new THREE.Vector3(0.22, 9.6, -0.58)]), 40, 0.1, 12), new THREE.MeshPhysicalMaterial({ color: 0xb8203a, roughness: 0.4, clearcoat: 0.4 })));

  // ---- organs ----
  const M = {};
  M.wall = new THREE.MeshPhysicalMaterial({ map: tissueTex(3, '#c2405a', 'rgba(90,0,25,0.35)'), bumpMap: bumpTex(4), bumpScale: 1.2,
    roughness: 0.32, clearcoat: 0.8, clearcoatRoughness: 0.25, sheen: 0.6, sheenColor: new THREE.Color(0xff9db0),
    side: THREE.DoubleSide });
  M.eso = new THREE.MeshPhysicalMaterial({ map: tissueTex(5, '#e07f92', 'rgba(150,20,50,0.18)'), bumpMap: bumpTex(6), bumpScale: 0.8,
    roughness: 0.42, clearcoat: 0.6, side: THREE.DoubleSide });
  M.gut = new THREE.MeshPhysicalMaterial({ map: tissueTex(7, '#d98a8a', 'rgba(120,30,40,0.3)'), bumpMap: bumpTex(8), bumpScale: 0.8,
    roughness: 0.45, clearcoat: 0.5, sheen: 0.4, sheenColor: new THREE.Color(0xffc0c0), side: THREE.DoubleSide });
  M.colon = new THREE.MeshPhysicalMaterial({ map: tissueTex(9, '#b9737a', 'rgba(80,20,30,0.3)'), bumpMap: bumpTex(10), bumpScale: 1.0,
    roughness: 0.5, clearcoat: 0.45, side: THREE.DoubleSide });

  const esoR = (u) => 0.115 + 0.018 * Math.sin(u * 9) + 0.006 * Math.sin(u * 70);
  const eso = new THREE.Mesh(varTube(ESO, esoR, 200, 32, null, 14), M.eso); scene.add(eso);
  const esoIn = new THREE.Mesh(varTube(ESO, (u) => esoR(u) * 0.80, 240, 96, (u, v) => 1 - 0.14 * (0.5 + 0.5 * Math.cos(v * 8 + Math.sin(u * 9) * 0.5)), 16),
    new THREE.MeshPhysicalMaterial({ map: tissueTex(51, '#c9596b', 'rgba(110,10,35,0.3)'), bumpMap: bumpTex(52), bumpScale: 1.3, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1, side: THREE.DoubleSide }));
  scene.add(esoIn);
  { const trG = new THREE.Group(); scene.add(trG); scene.userData.trachea = trG;
    const tr = new THREE.CatmullRomCurve3([new THREE.Vector3(0.02, 12.5, 0.30), new THREE.Vector3(0.04, 11.4, 0.28), new THREE.Vector3(0.06, 10.2, 0.24), new THREE.Vector3(0.08, 9.3, 0.18)]);
    trG.add(new THREE.Mesh(varTube(tr, () => 0.2, 60, 28), new THREE.MeshPhysicalMaterial({ color: 0xdfe8ef, roughness: 0.5, side: THREE.DoubleSide })));
    for (let i = 0; i <= 14; i++) { const u = i / 14, P = tr.getPointAt(u), rg = new THREE.Mesh(new THREE.TorusGeometry(0.205, 0.028, 8, 36), new THREE.MeshPhysicalMaterial({ color: 0xcddbe6, roughness: 0.45, clearcoat: 0.4 }));
      rg.position.copy(P); rg.lookAt(P.clone().add(tr.getTangentAt(u))); trG.add(rg); } }
  eso.userData.update = (ug) => {   // ug = where the wad is along the esophagus (0..1), or -1
    const g = varTube(ESO, (u) => { let r = esoR(u); if (ug >= 0) { const d = u - ug; r += 0.09 * Math.exp(-(d * d) / 0.0012) - 0.04 * Math.exp(-((d + 0.07) ** 2) / 0.0015); } return r; }, 200, 32, null, 14);
    eso.geometry.dispose(); eso.geometry = g; };
  const stomach = new THREE.Mesh(varTube(STOM, stomR, 200, 48), M.wall); scene.add(stomach);
  // stomach folds (rugae): thin ridges on the inner curvature
  const rugae = new THREE.Group(); scene.add(rugae);
  for (let i = 0; i < 0; i++) {
    const u = 0.18 + i * 0.075, P = STOM.getPointAt(u), r = stomR(u) * 0.86;
    const tor = new THREE.Mesh(new THREE.TorusGeometry(r, 0.035, 8, 48), new THREE.MeshStandardMaterial({ color: 0x8e2340, roughness: 0.4, transparent: true, opacity: 0.55, depthWrite: false }));
    tor.position.copy(P); tor.lookAt(P.clone().add(STOM.getTangentAt(u))); rugae.add(tor);
  }
  // small intestine: a long coiled tube packed under the stomach
  {
    const rnd = R(21), pts = [];
    let x = -1.15, y = 4.85;
    for (let row = 0; row < 7; row++) {
      for (let k = 0; k < 9; k++) {
        const dir = row % 2 ? -1 : 1;
        x += dir * 0.27; pts.push(new THREE.Vector3(x + (rnd() - 0.5) * 0.12, y + Math.sin(k * 1.7) * 0.16, 0.2 + (rnd() - 0.5) * 0.5));
      }
      y -= 0.40;
    }
    const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p.x - 0.05, p.y, p.z)));
    scene.add(new THREE.Mesh(new THREE.TubeGeometry(c, 900, 0.15, 20, false), M.gut));
  }
  // large intestine: the frame (ascending, transverse, descending)
  {
    const c = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-1.4, 2.0, 0.2), new THREE.Vector3(-1.55, 3.6, 0.25), new THREE.Vector3(-1.45, 5.15, 0.35),
      new THREE.Vector3(-0.5, 5.35, 0.62), new THREE.Vector3(0.8, 5.3, 0.62), new THREE.Vector3(1.5, 5.1, 0.35),
      new THREE.Vector3(1.6, 3.5, 0.25), new THREE.Vector3(1.35, 2.05, 0.2), new THREE.Vector3(0.5, 1.6, 0.2), new THREE.Vector3(0.1, 0.9, 0.1),
    ]);
    // haustra: radius ripples
    scene.add(new THREE.Mesh(varTube(c, (u) => 0.27 + 0.045 * Math.abs(Math.sin(u * 70)), 500, 28), M.colon));
  }

  // liver: big, on the body's right, tucked under the diaphragm and partly over the stomach
  const organ = (col, _op, seed) => new THREE.MeshPhysicalMaterial({ map: tissueTex(seed, col, 'rgba(40,0,10,0.35)'), bumpMap: bumpTex(seed + 1), bumpScale: 0.8,
    roughness: 0.4, clearcoat: 0.55, clearcoatRoughness: 0.35, side: THREE.DoubleSide });
  const blob = (r, sx, sy, sz, warp, seed) => { const g = new THREE.SphereGeometry(r, 96, 64), p = g.attributes.position, v = new THREE.Vector3(), rnd = R(seed), ph = rnd() * 6;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = v.clone().normalize(); v.multiplyScalar(1 + warp(n, ph)); p.setXYZ(i, v.x * sx, v.y * sy, v.z * sz); }
    g.computeVertexNormals(); return g; };
  const liver = new THREE.Mesh(blob(1, 1.55, 0.62, 0.95, (n) => -0.35 * Math.max(0, -n.y) * (0.6 + 0.4 * n.x) + 0.25 * Math.max(0, -n.x) * Math.max(0, n.y) + 0.04 * Math.sin(n.x * 9 + n.z * 7), 3), organ('#7a2226', 0.42, 61));
  liver.position.set(-0.75, 8.05, 0.05); liver.rotation.z = -0.18; scene.add(liver);
  const gall = new THREE.Mesh(blob(0.2, 0.7, 1.3, 0.7, () => 0, 4), organ('#6f8f3c', 0.35, 63)); gall.position.set(-0.7, 7.62, 0.42); gall.rotation.z = 0.7; gall.scale.setScalar(0.8); scene.add(gall);
  const spleen = new THREE.Mesh(blob(0.42, 0.8, 1.35, 0.6, (n) => 0.06 * Math.sin(n.y * 8), 5), organ('#5a2140', 0.32, 65)); spleen.position.set(1.65, 7.4, -0.45); spleen.rotation.z = -0.35; scene.add(spleen);
  for (const sx of [-1, 1]) { const k = new THREE.Mesh(blob(0.42, 0.75, 1.25, 0.6, (n) => -0.25 * Math.max(0, -n.x * sx), 6 + sx), organ('#7a2a2a', 0.28, 67 + sx)); k.position.set(sx * 1.05, 5.6 + (sx < 0 ? -0.2 : 0), -0.75); scene.add(k); }
  // duodenum: the C-loop that leaves the pylorus and hands over to the small intestine
  const pyl = STOM.getPointAt(1);
  const duo = new THREE.CatmullRomCurve3([pyl, new THREE.Vector3(pyl.x - 0.35, pyl.y - 0.05, pyl.z - 0.05), new THREE.Vector3(pyl.x - 0.5, pyl.y - 0.55, pyl.z - 0.15),
    new THREE.Vector3(pyl.x - 0.25, pyl.y - 1.0, pyl.z - 0.1), new THREE.Vector3(pyl.x + 0.35, pyl.y - 1.05, pyl.z), new THREE.Vector3(-1.0, 4.95, 0.2)]);
  scene.add(new THREE.Mesh(varTube(duo, (u) => 0.17 + 0.02 * Math.sin(u * 30), 160, 24), M.gut));
  // pancreas: lies in the duodenal C, runs behind the stomach toward the spleen
  const panc = new THREE.CatmullRomCurve3([new THREE.Vector3(pyl.x - 0.3, pyl.y - 0.6, -0.25), new THREE.Vector3(0.0, 6.0, -0.35), new THREE.Vector3(0.9, 6.45, -0.4), new THREE.Vector3(1.45, 6.9, -0.42)]);
  scene.add(new THREE.Mesh(varTube(panc, (u) => 0.2 * (1 - 0.5 * u) + 0.02 * Math.sin(u * 60), 120, 24, (u, v) => 1 + 0.08 * Math.sin(v * 7 + u * 40)), organ('#d9a774', 0.32, 69)));
  // great vessels down the front of the spine
  const vessel = (x, col, r) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(x, 10.6, -0.55), new THREE.Vector3(x * 1.1, 7.0, -0.6), new THREE.Vector3(x, 1.2, -0.55)]), 80, r, 16), new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.35, clearcoat: 0.8 }));
  scene.add(vessel(0.22, 0xb31b2b, 0.13)); scene.add(vessel(-0.22, 0x2f4fa0, 0.14));
  // the stomach's own arteries along its curvatures, branching onto the wall
  {
    const arts = new THREE.Group(); scene.add(arts); scene.userData.arts = arts;
    const vm = new THREE.MeshPhysicalMaterial({ color: 0xc81a33, roughness: 0.3, clearcoat: 1 });
    const rnd = R(73);
    for (const side of [1, -1]) {
      const pts = []; for (let i = 0; i <= 30; i++) { const u = 0.08 + i / 30 * 0.85, P = STOM.getPointAt(u), T = STOM.getTangentAt(u);
        const N = new THREE.Vector3(-T.y, T.x, 0).normalize().multiplyScalar(side * stomR(u) * 1.02); pts.push(P.clone().add(N.multiplyScalar(0.97)).add(new THREE.Vector3(0, 0, 0.1))); }
      const c = new THREE.CatmullRomCurve3(pts); arts.add(new THREE.Mesh(new THREE.TubeGeometry(c, 120, 0.022, 8), vm));
      for (let b = 0; b < 12; b++) { const u0 = 0.05 + b / 12 * 0.9, A = c.getPointAt(u0), P = STOM.getPointAt(0.08 + u0 * 0.85);
        const B = A.clone().lerp(P, 0.55).add(new THREE.Vector3(0, 0, stomR(0.08 + u0 * 0.85) * 0.75 + rnd() * 0.05));
        arts.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([A, A.clone().lerp(B, 0.5).add(new THREE.Vector3(0, 0, 0.08)), B]), 16, 0.009, 6), vm)); }
    }
  }
  // diaphragm: a thin dome the stomach and liver sit under
  { const g = new THREE.SphereGeometry(2.05, 64, 24, 0, Math.PI * 2, 0, Math.PI * 0.42); g.scale(1, 0.38, 0.58);
    const d = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: 0xbe6474, roughness: 0.6, side: THREE.DoubleSide }));
    d.position.set(0, 8.25, -0.05); scene.add(d); }

  { const br = new THREE.Mesh(blob(0.88, 1.0, 0.85, 0.95, (n) => 0.05 * Math.sin(n.x * 14) * Math.sin(n.y * 12) + 0.04 * Math.sin(n.z * 15 + n.y * 9) - 0.07 * Math.max(0, -n.y), 12),
      new THREE.MeshPhysicalMaterial({ color: 0xcfa79c, roughness: 0.6, clearcoat: 0.5, clearcoatRoughness: 0.4, side: THREE.DoubleSide }));
    br.position.set(0, 13.75, -0.05); body.add(br); }
  { const tg = new THREE.Mesh(blob(0.52, 1.0, 0.55, 1.5, (n) => 0.12 * Math.max(0, n.z) - 0.1 * Math.max(0, -n.y), 9),
      new THREE.MeshPhysicalMaterial({ map: tissueTex(55, '#c2566a', 'rgba(120,20,40,0.3)'), bumpMap: bumpTex(56), bumpScale: 2.2, roughness: 0.35, clearcoat: 0.8, side: THREE.DoubleSide }));
    tg.position.set(0, 12.92, 0.18); tg.rotation.x = -0.12; body.add(tg);
    const pal = new THREE.Mesh(new THREE.SphereGeometry(0.42, 32, 16, 0, 6.28, 0, 1.3), new THREE.MeshPhysicalMaterial({ color: 0xd98a92, roughness: 0.4, clearcoat: 0.7, side: THREE.DoubleSide }));
    pal.rotation.x = Math.PI; pal.position.set(0, 13.35, 0.12); body.add(pal); }

  // ---- the gum ball ----
  const gumM = new THREE.MeshPhysicalMaterial({ color: 0xe8a7b4, roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.45,
    sheen: 0.5, sheenColor: new THREE.Color(0xf2d6dc), emissive: new THREE.Color(0x000000), emissiveIntensity: 0, bumpMap: (() => { const rnd = R(31), c = cv(1024, 1024), g = c.getContext('2d'); g.fillStyle = '#808080'; g.fillRect(0, 0, 1024, 1024);
      for (let i = 0; i < 20000; i++) { g.fillStyle = rnd() < 0.5 ? 'rgba(255,255,255,0.10)' : 'rgba(0,0,0,0.10)'; const r = 0.6 + rnd() * 2.2; g.beginPath(); g.arc(rnd() * 1024, rnd() * 1024, r, 0, 7); g.fill(); }
      const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t; })(), bumpScale: 0.25 });
  let gumG = new THREE.IcosahedronGeometry(0.2, 7); gumG.deleteAttribute('normal'); gumG.deleteAttribute('uv'); gumG = mergeVertices(gumG);
  { // a chewed wad, not a ball: lumpy, flattened, with tooth dents and a fold seam
    const p = gumG.attributes.position, v = new THREE.Vector3(), rnd = R(77);
    const dents = Array.from({ length: 9 }, () => new THREE.Vector3(rnd() - 0.5, (rnd() - 0.5) * 0.6, rnd() - 0.5).normalize());
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i); const n = v.clone().normalize();
      let k = 1 + 0.10 * Math.sin(n.x * 7 + n.y * 3) * Math.cos(n.z * 6) + 0.04 * Math.sin(n.y * 17 + n.x * 11) + 0.012 * Math.sin(n.x * 41 + n.z * 37) * Math.sin(n.y * 33);
      for (const d of dents) { const dd = n.distanceTo(d); if (dd < 0.32) k -= 0.13 * Math.cos(dd / 0.32 * Math.PI / 2) ** 2; }
      k -= 0.05 * Math.exp(-((n.y - 0.1) ** 2) * 120);           // the fold where it was pressed together
      v.copy(n).multiplyScalar(0.2 * k); v.y *= 0.78; v.x *= 1.12; p.setXYZ(i, v.x, v.y, v.z);
    }
    gumG.computeVertexNormals();
  }
  const gum = new THREE.Mesh(gumG, gumM); scene.add(gum);
  const sugar = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.0065, 0), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.25, transmission: 0, clearcoat: 0.6, emissive: 0x000000, emissiveIntensity: 0 }), 140);
  { const rnd = R(101), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), pa = gumG.attributes.position, v = new THREE.Vector3();
    sugar.userData.base = [];
    for (let i = 0; i < 140; i++) { v.fromBufferAttribute(pa, Math.floor(rnd() * pa.count)); q.setFromEuler(e.set(rnd() * 6, rnd() * 6, rnd() * 6)); const k = 0.5 + rnd();
      sugar.userData.base.push([v.clone().multiplyScalar(1.01), q.clone(), k]); sc.setScalar(k); m.compose(v, q, sc); sugar.setMatrixAt(i, m); } }
  gum.add(sugar);
  { const sm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0, clearcoat: 1, transparent: true, opacity: 0.35, depthWrite: false }), rnd = R(121), pa = gumG.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < 26; i++) { v.fromBufferAttribute(pa, Math.floor(rnd() * pa.count)); const b = new THREE.Mesh(new THREE.SphereGeometry(0.004 + rnd() * 0.01, 16, 12), sm); b.position.copy(v.multiplyScalar(1.02)); gum.add(b); } }   // saliva bubbles clinging to the wad
  // sugar and flavour leaving the wad: pink wisps that drift off and fade into the gastric fluid
  const dye = (() => {
    const n = 1400, p = new Float32Array(n * 3), seeds = new Float32Array(n * 4), rnd = R(55);
    for (let i = 0; i < n; i++) { seeds[i * 4] = rnd(); seeds[i * 4 + 1] = rnd(); seeds[i * 4 + 2] = rnd(); seeds[i * 4 + 3] = rnd(); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    const c = cv(64, 64), x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,90,170,0.35)'); gr.addColorStop(1, 'rgba(255,120,190,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const m = new THREE.PointsMaterial({ size: 0.035, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });
    const pts = new THREE.Points(g, m); pts.userData.seeds = seeds; scene.add(pts); return pts;
  })();
  // inside of the stomach: opaque, ridged mucosa (rugae run lengthwise), glistening
  const pits = (() => { const rnd = R(43), c = cv(1024, 1024), g = c.getContext('2d'); g.fillStyle = '#909090'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 26000; i++) { const x = rnd() * 1024, y = rnd() * 1024; g.fillStyle = 'rgba(0,0,0,0.35)'; g.beginPath(); g.arc(x, y, 1.2 + rnd() * 1.4, 0, 7); g.fill(); }   // gastric pits
    for (let i = 0; i < 600; i++) { const gr = g.createRadialGradient(0, 0, 0, 0, 0, 1); const x = rnd() * 1024, y = rnd() * 1024, r = 10 + rnd() * 30; const h = g.createRadialGradient(x, y, 0, x, y, r); h.addColorStop(0, 'rgba(255,255,255,0.25)'); h.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = h; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t; })();
  const innerM = new THREE.MeshPhysicalMaterial({ map: tissueTex(41, '#b3354f', 'rgba(70,0,20,0.45)'), bumpMap: pits, bumpScale: 1.6,
    roughness: 0.38, clearcoat: 0.55, clearcoatRoughness: 0.35, sheen: 0.5, sheenColor: new THREE.Color(0xffa0b4), side: THREE.BackSide });
  const inner = new THREE.Mesh(varTube(STOM, (u) => stomR(u) * 0.96, 260, 140, (u, v) => 1 - 0.055 * (0.5 + 0.5 * Math.sin(v * 11 + Math.sin(u * 14) * 1.4 + Math.sin(v * 3 + u * 9) * 0.6))), innerM);
  inner.visible = false; scene.add(inner);
  // gastric fluid pooled low in the stomach, with a moving surface
  const fluidA = (() => { const c = cv(256, 256), x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 30, 128, 128, 128); g.addColorStop(0, '#fff'); g.addColorStop(0.75, '#bbb'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); })();
  const ripple = (() => { const c = cv(512, 512), x = c.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, 512, 512);
    for (let r = 8; r < 360; r += 11) { x.strokeStyle = r % 22 ? 'rgba(255,255,255,0.18)' : 'rgba(0,0,0,0.18)'; x.lineWidth = 5; x.beginPath(); x.arc(256, 256, r, 0, 7); x.stroke(); }
    const t = new THREE.CanvasTexture(c); return t; })();
  const fluidM = new THREE.MeshPhysicalMaterial({ color: 0x7d7e2a, roughness: 0.07, transparent: true, opacity: 0.78, alphaMap: fluidA, bumpMap: ripple, bumpScale: 0.6, clearcoat: 1, clearcoatRoughness: 0.02, side: THREE.DoubleSide, depthWrite: false });
  const fluid = new THREE.Mesh(new THREE.CircleGeometry(stomR(0.5) * 0.8, 96), fluidM); fluid.rotation.x = -Math.PI / 2;
  fluid.position.set(STOM_C.x, STOM_C.y - 0.05, STOM_C.z); fluid.visible = false; scene.add(fluid);
  const bubbles = new THREE.Group(); scene.add(bubbles); bubbles.visible = false;
  const rings = [0, 1, 2].map(() => { const r = new THREE.Mesh(new THREE.RingGeometry(0.94, 1.0, 128), new THREE.MeshBasicMaterial({ color: 0xf4f0b0, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide })); r.rotation.x = -Math.PI / 2; r.visible = false; scene.add(r); return r; });
  const drops = (() => { const rnd = R(131), dm = new THREE.MeshPhysicalMaterial({ color: 0xd9e07a, roughness: 0, clearcoat: 1, transparent: true, opacity: 0.8 }); return Array.from({ length: 22 }, () => {
    const d = new THREE.Mesh(new THREE.SphereGeometry(0.006 + rnd() * 0.01, 12, 8), dm); const a = rnd() * 6.28, sp = 0.2 + rnd() * 0.35; d.userData = { vx: Math.cos(a) * sp, vz: Math.sin(a) * sp, vy: 0.5 + rnd() * 0.7 }; d.visible = false; scene.add(d); return d; }); })();
  { const rnd = R(111), mm = new THREE.MeshPhysicalMaterial({ color: 0xfff0e6, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.16, depthWrite: false });
    for (let i = 0; i < 9; i++) { const a = rnd() * 6.28, b = a + 1.2 + rnd() * 1.6, u = 0.62 + rnd() * 0.3, P = STOM.getPointAt(u), r = stomR(u) * 0.9;
      const A = P.clone().add(new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r * 0.8, Math.sin(a) * r * 0.6)), B = P.clone().add(new THREE.Vector3(Math.cos(b) * r, Math.sin(b) * r * 0.8, Math.sin(b) * r * 0.6));
      const M2 = A.clone().lerp(B, 0.5).add(new THREE.Vector3(0, -0.12 - rnd() * 0.1, 0));   // sags under its own weight
      const c = new THREE.QuadraticBezierCurve3(A, M2, B); const strand = new THREE.Mesh(varTube(new THREE.CatmullRomCurve3(c.getPoints(24)), (s) => 0.0016 + 0.004 * Math.pow(Math.abs(s - 0.5) * 2, 3), 48, 8), mm);
      strand.userData.strand = 1; bubbles.add(strand); } }
  { const rnd = R(97), dm = [0xd8b070, 0x9a7a44, 0xe9d7b0, 0xb98a5a];
    for (let i = 0; i < 60; i++) { const g = new THREE.IcosahedronGeometry(0.003 + rnd() * 0.006, 3); g.scale(1, 0.35 + rnd() * 0.5, 1 + rnd() * 1.5);
      const m = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: dm[i % 4], roughness: 0.6, transparent: true, opacity: 0.75, clearcoat: 0.5 }));
      m.userData = { x: (rnd() - 0.5) * 0.75, z: (rnd() - 0.5) * 0.55, y: (rnd() - 0.6) * 0.1, ph: rnd() * 6, deb: 1 }; bubbles.add(m); } }
  { const rnd = R(91); for (let i = 0; i < 70; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.004 + rnd() * 0.008, 12, 8), new THREE.MeshPhysicalMaterial({ color: 0xfff3d8, roughness: 0, transparent: true, opacity: 0.16, clearcoat: 1, depthWrite: false }));
      b.userData = { x: (rnd() - 0.5) * 0.5, z: (rnd() - 0.5) * 0.4, sp: 0.1 + rnd() * 0.25, ph: rnd() }; bubbles.add(b); } }
  const gumLight = new THREE.PointLight(0xff4fa0, 2.5, 2.2, 2); scene.add(gumLight);
  const scope = new THREE.PointLight(0xfff1e8, 0, 3, 2); scene.add(scope);   // endoscope light riding with the camera inside

  // lights
  const key = new THREE.DirectionalLight(0xffe2cc, 2.4); key.position.set(-6, 14, 9); scene.add(key);
  const bounce = new THREE.PointLight(0xff5c8a, 9, 6, 2); bounce.position.set(0.6, 5.2, 2.2); scene.add(bounce);
  const inWarm = new THREE.PointLight(0xffb36b, 0, 0.9, 2), inCool = new THREE.PointLight(0x7fb0ff, 0, 2.2, 2); scene.add(inWarm); scene.add(inCool);
  const rim = new THREE.DirectionalLight(0x6fb4ff, 3.0); rim.position.set(7, 9, -8); scene.add(rim);
  scene.add(new THREE.HemisphereLight(0xffd6e2, 0x12060e, 0.5));

  // QA: every organ vertex must sit inside the glass torso (ellipse of the lathe profile at that height)
  {
    const rAt = (y) => { for (let i = 1; i < prof.length; i++) if (y <= prof[i].y) { const a = prof[i - 1], b = prof[i]; return a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y); } return 0; };
    const bad = []; const v = new THREE.Vector3();
    scene.updateMatrixWorld(true);
    scene.traverse((o) => { if (!o.isMesh || o.parent === body || o === gum || o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius > 100) return;
      const p = o.geometry.attributes.position; let worst = 0, wv = null;
      for (let i = 0; i < p.count; i += 7) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); if (v.y > 12.3) continue;
        const r = rAt(v.y) - 0.08, e = (v.x / r) ** 2 + (v.z / (r * 0.68)) ** 2; if (e > worst) { worst = e; wv = v.clone(); } }
      if (worst > 1) bad.push(o.geometry.type + '@' + o.position.x.toFixed(2) + ',' + o.position.y.toFixed(2) + ' e=' + worst.toFixed(2) + ' at ' + wv.x.toFixed(2) + ',' + wv.y.toFixed(2) + ',' + wv.z.toFixed(2)); });
    console.log('INSIDE-CHECK ' + (bad.length ? bad.join(' | ') : 'all organs inside'));
  }

  scene.traverse((o) => { if (!o.isMesh || o.userData.noclip) return;
    const ms = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of ms) { if (m.isMeshBasicMaterial && m.side === THREE.BackSide) continue; m.clippingPlanes = [CUT]; m.clipShadows = true; m.needsUpdate = true; } });

  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, cam));
  const ao = new GTAOPass(scene, cam, W, H); ao.updateGtaoMaterial({ radius: 0.3, samples: 12 }); composer.addPass(ao);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.32, 0.5, 0.82); composer.addPass(bloom);
  const bokeh = new BokehPass(scene, cam, { focus: 8, aperture: 0.0001, maxblur: 0.006 }); composer.addPass(bokeh);
  composer.addPass(new OutputPass());
  composer.addPass(new SMAAPass(W, H));
  return { renderer, scene, cam, composer, bokeh, gum, gumM, gumLight, stomach, rugae, motes, M, inner, eso, fluid, bubbles, dye, heart, body, scope, bloom, sugar, inWarm, inCool, bounce, rings, drops, esoIn, CUT, THREE };
}

export function apply(S, t) {
  const s = globalThis.SCORE.st(t);
  // gum path: mouth -> down the esophagus -> into the stomach -> rests low in it
  let P;
  if (s.fall < 0.12) P = MOUTH.clone().lerp(ESO.getPointAt(0), s.fall / 0.12);
  else if (s.fall < 0.82) P = ESO.getPointAt((s.fall - 0.12) / 0.70);
  else P = ESO.getPointAt(1).lerp(STOM_C, (s.fall - 0.82) / 0.18);
  const ug = s.fall > 0.1 && s.fall < 0.84 ? clamp((s.fall - 0.12) / 0.70) : -1;
  if (S.eso.userData.last !== ug) { S.eso.userData.update(ug); S.eso.userData.last = ug; }
  S.gum.position.copy(P); S.gumLight.position.copy(P);
  S.gum.rotation.set(t * 1.3, t * 0.9, 0);
  // the stomach tightens around the gum (a slow peristaltic squeeze)
  const sq = 1 - 0.13 * s.squeeze + 0.025 * Math.sin(t * 3.0) * s.squeeze;
  S.stomach.scale.set(sq, 1 - 0.06 * s.squeeze, sq); S.stomach.position.set(STOM_C.x * (1 - sq), STOM_C.y * 0.06 * s.squeeze, STOM_C.z * (1 - sq));
  S.rugae.scale.copy(S.stomach.scale); S.rugae.position.copy(S.stomach.position);
  S.motes.rotation.y = t * 0.02;
  S.heart.scale.setScalar(1 + 0.06 * Math.pow(Math.max(0, Math.sin(t * 7.5)), 6));
  const inside = !!s.inside, inEso = t > globalThis.SCORE.ev.b2 && t < globalThis.SCORE.ev.b3;
  S.inner.visible = true; S.fluid.visible = true; S.bubbles.visible = true;
  S.body.visible = !(inEso || inside); S.scene.userData.trachea.visible = !inEso;
  // the sweet part leaves: the wad shrinks and its pink drains to the grey of the gum base
  const d = s.drain || 0;
  S.gumM.color.setRGB(0.91 + (0.52 - 0.91) * d, 0.655 + (0.51 - 0.655) * d, 0.706 + (0.49 - 0.706) * d);
  S.gumM.sheen = 0.5 - 0.35 * d; S.gumM.roughness = 0.5 + 0.25 * d;
  S.gum.scale.setScalar(0.48 * (1 - 0.24 * d));
  { const m = new THREE.Matrix4(), sc = new THREE.Vector3(), b = S.sugar.userData.base;
    for (let i = 0; i < b.length; i++) { const k = b[i][2] * clamp(1 - d * 1.6 + (i % 7) * 0.04); sc.setScalar(Math.max(1e-4, k)); m.compose(b[i][0], b[i][1], sc); S.sugar.setMatrixAt(i, m); }
    S.sugar.instanceMatrix.needsUpdate = true; }
  S.gumLight.intensity = 0;
  S.scene.environmentIntensity = inEso ? 0.22 : inside ? 0.3 : 0.5; S.bloom.strength = 0.045; S.scope.intensity = inEso ? 0.5 : inside ? 0.55 : 0.25; S.inWarm.intensity = inside ? 0.5 : 0; S.inCool.intensity = inside ? 0.5 : 0; S.bounce.intensity = 0;
  S.inWarm.position.set(STOM_C.x - 0.35, STOM_C.y + 0.05, STOM_C.z + 0.25); S.inCool.position.set(STOM_C.x + 0.2, STOM_C.y + 0.55, STOM_C.z - 0.2);
  const surf = STOM_C.y - 0.05;
  if (inside && s.splash >= 0) {   // in the acid: plunge, bob back up, then sink to half-submerged
    const k = s.splash, bob = Math.exp(-k * 3.2) * Math.sin(k * 11) * 0.05;
    P.copy(STOM_C); P.y = surf + 0.02 - 0.09 * s.sink - 0.06 * Math.exp(-k * 6) + bob; P.x += 0.01 * Math.sin(t * 0.9); S.gum.position.copy(P);
    S.gum.rotation.set(0.4 + 0.1 * Math.sin(t * 0.8), t * 0.15, 0.2);
  }
  // splash: expanding rings on the surface and droplets thrown up
  for (let i = 0; i < S.rings.length; i++) { const r = S.rings[i], k = s.splash - i * 0.18;
    r.visible = inside && k > 0 && k < 1.6; if (!r.visible) continue; const e = 1 - Math.exp(-k * 2.2);
    r.position.set(STOM_C.x, surf + 0.003, STOM_C.z); r.scale.setScalar(0.08 + e * 0.5); r.material.opacity = 0.22 * (1 - k / 1.6); }
  for (const d of S.drops) { const u = d.userData, k = s.splash; d.visible = inside && k > 0 && k < 0.9;
    if (!d.visible) continue; d.position.set(STOM_C.x + u.vx * k, surf + u.vy * k - 2.2 * k * k, STOM_C.z + u.vz * k); if (d.position.y < surf) d.visible = false; }
  S.M.eso.opacity = t > globalThis.SCORE.ev.b2 && t < globalThis.SCORE.ev.b3 ? 0.92 : 0.5;
  S.fluid.position.y = surf + 0.004 * Math.sin(t * 2.2); S.fluid.rotation.z = t * 0.05;
  for (const b of S.bubbles.children) { const u = b.userData; if (u.strand) continue; if (u.deb) { b.position.set(STOM_C.x + u.x + 0.01 * Math.sin(t + u.ph), STOM_C.y - 0.04 + u.y + 0.006 * Math.sin(t * 1.7 + u.ph), STOM_C.z + u.z); b.rotation.set(t * 0.3 + u.ph, u.ph, 0); continue; } const k = ((t * u.sp + u.ph) % 1);
    b.position.set(STOM_C.x + u.x, STOM_C.y - 0.12 + k * 0.12, STOM_C.z + u.z); b.material.opacity = 0.16 * Math.sin(k * Math.PI); }
  { const g = S.dye.geometry.attributes.position, sd = S.dye.userData.seeds, a = s.dyeT || 0;
    for (let i = 0; i < g.count; i++) { const k = clamp(a * 1.4 - sd[i * 4 + 3] * 0.4), th = sd[i * 4] * 6.283, ph = sd[i * 4 + 1] * 3.14;
      const r = 0.06 + k * (0.16 + sd[i * 4 + 2] * 0.22);
      const st = Math.floor(sd[i * 4] * 9) / 9 * 6.283, sw = 0.03 * Math.sin(k * 9 + sd[i * 4 + 1] * 6);
      g.setXYZ(i, P.x + r * Math.cos(st + k * 2.2) + sw, P.y + 0.03 + k * (0.12 + sd[i * 4 + 2] * 0.1) + 0.02 * Math.sin(ph * 3 + k * 7), P.z + r * Math.sin(st + k * 2.2) + sw); }
    g.needsUpdate = true; S.dye.material.opacity = 0.9 * Math.sin(clamp(a) * Math.PI); }
  return s;
}

export function shot(S, pos, tgt, fov, dof) {
  S.cam.position.set(pos[0], pos[1], pos[2]);
  if (fov && Math.abs(fov - S.cam.fov) > 1e-6) { S.cam.fov = fov; S.cam.updateProjectionMatrix(); }
  S.cam.lookAt(tgt[0], tgt[1], tgt[2]);
  S.scope.position.set(pos[0], pos[1] + 0.05, pos[2]);
  const d = Math.hypot(pos[0] - tgt[0], pos[1] - tgt[1], pos[2] - tgt[2]);
  S.bokeh.uniforms.focus.value = d;
  S.bokeh.uniforms.maxblur.value = dof ?? 0.006;
  S.composer.render();
  return S.renderer.domElement;
}

window.GUM = { build, apply, shot, MOUTH, STOM_C, ESO, THREE };
