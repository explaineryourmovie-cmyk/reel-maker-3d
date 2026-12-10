import * as THREE from 'three';
import { mergeVertices, mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const Q = new URLSearchParams(location.search); const qn = (k, d) => (Q.has(k) ? +Q.get(k) : d);
const W = window.RW || 1080, H = window.RH || 1920;
// ---------------------------------------------------------------- helpers
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const ramp = (t, a, b) => sm((t - a) / (b - a));
const backOut = (x, s = 1.4) => { x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1; };
const act = (t, a, b, ant = 0.12) => (t < a - 0.14 ? 0 : t < a ? -ant * Math.sin(Math.PI * (t - (a - 0.14)) / 0.14) : backOut((t - a) / (b - a)));
function keys(t, arr) { if (t <= arr[0][0]) return arr[0][1]; for (let i = 1; i < arr.length; i++) if (t <= arr[i][0]) { const k = sm((t - arr[i - 1][0]) / (arr[i][0] - arr[i - 1][0])); return lerp(arr[i - 1][1], arr[i][1], k); } return arr[arr.length - 1][1]; }
function rng(s) { return () => { s |= 0; s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const hash2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
function tex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); } return t; }
function blinkAt(t, ts) { let b = 0; for (const s of ts) { const x = (t - s) / 0.14; if (x > 0 && x < 1) b = Math.max(b, Math.sin(x * Math.PI)); } return b; }
function mono(xs, ys) { const n = xs.length, d = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (3 * (d[i - 1] + d[i])) / ((2 * d[i] + d[i - 1]) / d[i - 1] + (d[i] + 2 * d[i - 1]) / d[i]);
  return (x) => { if (x <= xs[0]) return ys[0] + m[0] * (x - xs[0]); if (x >= xs[n - 1]) return ys[n - 1] + m[n - 1] * (x - xs[n - 1]); let i = 0; while (x > xs[i + 1]) i++; const h = xs[i + 1] - xs[i], s = (x - xs[i]) / h;
    return (2 * s ** 3 - 3 * s * s + 1) * ys[i] + (s ** 3 - 2 * s * s + s) * h * m[i] + (-2 * s ** 3 + 3 * s * s) * ys[i + 1] + (s ** 3 - s * s) * h * m[i + 1]; }; }
// value noise (for terrain)
const vn = (x, z) => { const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi, u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  const a = hash2(xi, zi), b = hash2(xi + 1, zi), c = hash2(xi, zi + 1), d = hash2(xi + 1, zi + 1); return lerp(lerp(a, b, u), lerp(c, d, u), v); };
const fbm = (x, z) => vn(x, z) * 0.5 + vn(x * 2.1, z * 2.1) * 0.3 + vn(x * 4.3, z * 4.3) * 0.2;

try { BOOT('p10_render'); } catch (e) {}
// ---------------------------------------------------------------- renderer / scene / camera
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
THREE.Cache.enabled = true; const TEXSHARE = new Map(); const shareTex = (t) => { if (!t || !t.image) return t; const s = TEXSHARE.get(t.image); if (s) return s; TEXSHARE.set(t.image, t); return t; };   // 2026-12-09 phone crash fix: every glTF load decoded + uploaded its own copy of the same 1024 textures (~400 MB); now one copy per image
try { BOOT("3D renderer made"); } catch (e) {}
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(); const FOGC = new THREE.Color(0xc3ced6); scene.fog = new THREE.FogExp2(FOGC, 0.0065);
const camera = new THREE.PerspectiveCamera(50, W / H, 0.03, 1200);
const ORANGE = 0xff6a1a;

// ---------------------------------------------------------------- ink (constant-pixel inverted hull)
const inkMats = {};
function inkMat(px) { if (inkMats[px]) return inkMats[px]; const m = new THREE.MeshBasicMaterial({ color: 0x24150e, side: THREE.BackSide });
  m.onBeforeCompile = (s) => { s.uniforms.uPx = { value: px }; s.vertexShader = 'uniform float uPx;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      vec4 cn = projectionMatrix * vec4(normalize(mat3(modelViewMatrix) * normal), 0.0);
      vec3 op = position * 1.0; float wob = 0.8 + 0.2 * sin(op.x * 21.0 + op.y * 13.0 + 1.3) + 0.1 * sin(op.y * 17.0 - op.z * 15.0);   // smooth brush swell, no jitter   // pencil: width varies along the line
      vec3 wn = normalize(mat3(modelMatrix) * normal); float heavy = (1.0 + 1.05 * pow(clamp(-wn.y, 0.0, 1.0), 0.8) + 0.25 * clamp(-wn.x, 0.0, 1.0)) * (1.0 - 0.38 * clamp(wn.y, 0.0, 1.0));   // drawn weight: thin on top, heavy under the jaw / shadow side   // heavier on the underside / shadow side, like a drawn line
      float amt = max(uPx * 0.001 * max(0.35, wob) * heavy * projectionMatrix[1][1], 2.4 * 2.0 / 1920.0 * gl_Position.w);   // uPx = line width in mm of world (scales with the character, like a drawn line), never under ~2.4 px
      gl_Position.xy += normalize(cn.xy * vec2(1080.0 / 1920.0, 1.0) + 1e-6) * amt * vec2(projectionMatrix[0][0] / projectionMatrix[1][1], 1.0);`); };
  return (inkMats[px] = m); }
const smoothCache = new WeakMap();
function smoothGeo(g) { if (smoothCache.has(g)) return smoothCache.get(g); let c = new THREE.BufferGeometry(); c.setAttribute('position', g.attributes.position.clone()); if (g.index) c.setIndex(g.index.clone()); c = mergeVertices(c, 1e-4); c.computeVertexNormals(); smoothCache.set(g, c); return c; }
function ink(m, px = 2.2) { const h = new THREE.Mesh(smoothGeo(m.geometry), inkMat(px)); h.castShadow = false; h.receiveShadow = false; h.userData.hull = true; m.add(h); return m; }

// ---------------------------------------------------------------- sky (overcast, soft sun patch) -> background + environment reflections
const R0 = rng(11);
const skyCanvasDraw = (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#8fa6bb'); gr.addColorStop(0.3, '#b3c3d1'); gr.addColorStop(0.48, '#dbe3e8'); gr.addColorStop(0.5, '#e4e9ea'); gr.addColorStop(0.53, '#9aa79f'); gr.addColorStop(1, '#4d5a50'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  const sx = w * 0.62, sy = h * 0.22; const sg = g.createRadialGradient(sx, sy, 0, sx, sy, w * 0.16); sg.addColorStop(0, 'rgba(255,250,235,0.9)'); sg.addColorStop(0.3, 'rgba(255,248,230,0.35)'); sg.addColorStop(1, 'rgba(255,248,230,0)'); g.fillStyle = sg; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) { const cx = R0() * w, cy = h * (0.08 + R0() * 0.38), s = 40 + R0() * 140, sh = R0(); for (let k = 0; k < 7; k++) { const x = cx + (k - 3) * s * 0.55, y = cy + Math.sin(k * 1.9) * s * 0.12; const cg = g.createRadialGradient(x, y - s * 0.1, 0, x, y, s * 0.6); const top = sh > 0.5 ? '250,251,252' : '226,232,238'; cg.addColorStop(0, `rgba(${top},0.55)`); cg.addColorStop(0.6, `rgba(${top},0.25)`); cg.addColorStop(1, `rgba(${top},0)`); g.fillStyle = cg; g.beginPath(); g.ellipse(x, y, s * 0.6, s * 0.28, 0, 0, 7); g.fill();
      g.fillStyle = 'rgba(120,135,150,0.10)'; g.beginPath(); g.ellipse(x, y + s * 0.12, s * 0.5, s * 0.1, 0, 0, 7); g.fill(); } } };
const skyT = tex(2048, 1024, skyCanvasDraw); skyT.mapping = THREE.EquirectangularReflectionMapping;
const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 64, 32), new THREE.MeshBasicMaterial({ map: skyT, side: THREE.BackSide, fog: false, depthWrite: false })); sky.rotation.y = -Math.PI / 2; scene.add(sky);
const SUN_DIR = V3(-0.42, 0.72, 0.55).normalize();

// ---------------------------------------------------------------- lights (overcast: big soft sky fill + a hazy sun for soft shadows)
scene.add(new THREE.HemisphereLight(0xe9eff5, 0x5c6650, 1.55));
const SUN = new THREE.DirectionalLight(0xfff1dc, 1.9); SUN.castShadow = true; SUN.shadow.mapSize.set(window.SHM || 4096, window.SHM || 4096); SUN.shadow.bias = -0.0004; SUN.shadow.normalBias = 0.025; scene.add(SUN, SUN.target);

// ---------------------------------------------------------------- materials
const gradT = (a) => { const t = new THREE.DataTexture(new Uint8Array(a), a.length, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; };
const GR = gradT([120, 175, 220, 255]), GRC = gradT([150, 210, 255]);
const toon = (color, map, em = 0.06, extra = {}) => new THREE.MeshToonMaterial(Object.assign({ color, map: map || null, gradientMap: GR, emissive: new THREE.Color(color).multiplyScalar(em) }, extra));
const ctoon = (color, map, em = 0.16) => new THREE.MeshToonMaterial({ color, map: map || null, gradientMap: GRC, emissive: new THREE.Color(color).multiplyScalar(em), emissiveMap: map || null });
const BLACK = new THREE.MeshBasicMaterial({ color: 0x1b1714 });
let DEF = scene; function mesh(geo, mat, x = 0, y = 0, z = 0, parent = DEF, shadow = true) { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m; }
function rbox(w, h, d, r, seg = 5) { r = Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3); const g = new THREE.BoxGeometry(w, h, d, seg, seg, seg); const p = g.attributes.position, v = V3(), inner = V3(w / 2 - r, h / 2 - r, d / 2 - r);
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const c = v.clone().clamp(inner.clone().negate(), inner); const n = v.clone().sub(c); if (n.lengthSq() > 0) n.normalize().multiplyScalar(r); v.copy(c).add(n); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g; }
function quad(a, b, c, d) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([...a, ...b, ...c, ...a, ...c, ...d], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], 2)); g.computeVertexNormals(); return g; }
const UNIT_CYL = new THREE.CylinderGeometry(1, 1, 1, 10, 1); const _up = V3(0, 1, 0), _d = V3();
function bar(a, b, r, mat, parent, px = 2) { const m = mesh(UNIT_CYL, mat, 0, 0, 0, parent); if (px) ink(m, px); const A = V3(...a), B = V3(...b); _d.subVectors(B, A); m.position.copy(A).addScaledVector(_d, 0.5); m.quaternion.setFromUnitVectors(_up, _d.clone().normalize()); m.scale.set(r, _d.length(), r); return m; }
const RADIAL = tex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });

try { BOOT('p15_kit'); } catch (e) {}
// ---------------- kit helpers copied from sinking-car p20_world.js
function noiseTex(w, h, base, specks, rep) { return tex(w, h, (g) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const r = rng(w + h); for (const [n, c, s0, s1] of specks) for (let i = 0; i < n; i++) { g.fillStyle = c; const s = s0 + r() * (s1 - s0); g.beginPath(); g.ellipse(r() * w, r() * h, s, s * (0.5 + r() * 0.5), r() * 3, 0, 7); g.fill(); } }, rep); }
const leafT = tex(512, 512, (g, w, h) => { g.clearRect(0, 0, w, h); const r = rng(41); for (let i = 0; i < 420; i++) { const x = 30 + r() * (w - 60), y = 30 + r() * (h - 60), L = 14 + r() * 16, a = r() * 6.28; g.save(); g.translate(x, y); g.rotate(a);
  const v = 150 + r() * 105; g.fillStyle = `rgb(${v},${v},${v})`; g.beginPath(); g.moveTo(0, -L); g.quadraticCurveTo(L * 0.55, 0, 0, L); g.quadraticCurveTo(-L * 0.55, 0, 0, -L); g.fill(); g.strokeStyle = 'rgba(40,40,40,0.35)'; g.lineWidth = 1; g.beginPath(); g.moveTo(0, -L); g.lineTo(0, L); g.stroke(); g.restore(); } });
leafT.colorSpace = THREE.SRGBColorSpace;
const barkT = noiseTex(128, 256, '#ffffff', [[300, 'rgba(40,30,20,0.25)', 1, 3], [120, 'rgba(255,240,220,0.15)', 1, 2]], [1, 3]);
function taperTube(pts, r0, r1, radial = 7, tub = 8) { const c = new THREE.CatmullRomCurve3(pts); const g = new THREE.TubeGeometry(c, tub, 1, radial, false); const p = g.attributes.position;
  for (let i = 0; i <= tub; i++) { const ctr = c.getPointAt(i / tub), rr = lerp(r0, r1, i / tub); for (let j = 0; j <= radial; j++) { const k = i * (radial + 1) + j; const v = V3(p.getX(k), p.getY(k), p.getZ(k)).sub(ctr).multiplyScalar(rr).add(ctr); p.setXYZ(k, v.x, v.y, v.z); } }
  g.computeVertexNormals(); g.deleteAttribute('uv'); return g; }
function cardsGeo(list) {   // list of {c:center, n:normal-from, s:size, q:quaternion, col:[r,g,b]} -> one geometry
  const pos = [], nor = [], uv = [], col = [], idx = []; const corners = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
  for (const k of list) { const b = pos.length / 3; for (const [u, v] of corners) { const p = V3(u * k.s, v * k.s * (k.ar || 1), 0).applyQuaternion(k.q).add(k.c); pos.push(p.x, p.y, p.z); const n = p.clone().sub(k.n).normalize(); nor.push(n.x, n.y, n.z); uv.push(u + 0.5, v + 0.5); col.push(...k.col); }
    idx.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); return g; }
const randQ = (r) => new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 6.28, r() * 6.28, r() * 6.28));
function rockGeo(s, r, flat = 0.6) { const g = new THREE.IcosahedronGeometry(1, 3); const p = g.attributes.position, o = [r() * 50, r() * 50]; for (let i = 0; i < p.count; i++) { const v = V3(p.getX(i), p.getY(i), p.getZ(i)); const n = 0.75 + 0.45 * fbm(v.x * 1.6 + o[0], v.z * 1.6 + v.y * 1.3 + o[1]); v.multiplyScalar(n * s); v.y *= flat; p.setXYZ(i, v.x, v.y, v.z); }
  g.deleteAttribute('uv'); const ng = mergeVertices(g); ng.computeVertexNormals(); return ng; }
try { BOOT('p20_world'); } catch (e) {}
// ================================================================ WORLD BLOCKS (2026-12-08): one painted Ghibli-style world built from a config the plan picks.
// cfg = {ground: grass|sand|snow|beach, time: day|cloudy|warmday|morning|golden|dusk|night|storm, trees 0-3, rocks 0-3, houses 0-3, water: none|pond|river|sea, flowers 0-3, mountains, path, fence}
// Painted clouds = desert v4 cloudTex (tone layers lit by position in the mass; no outlines). Distance gets painted further by the Kuwahara pass in p70.
// ---------------- painted cumulus (low, warm-bottomed, on the horizon)
// v4 (2026-12-07): painted cumulus with VOLUME. Layers: (1) crisp bumpy silhouette = union of many small cauliflower puffs,
// filled blue-grey shade (#a8b6d0 family, lighter higher up); (2) soft inner shade lobes; (3) sunlit cauliflower tops (sun upper right),
// white -> cream, clipped to the silhouette; (4) brush dabs; (5) flat shaded base + warm horizon haze. No outline strokes (Ghibli clouds have none).
const CLOUDPAL = { sh: ['#b7c5e2', '#97aad0', '#7d90bb'], lobe: 'rgba(120,134,175,0.35)', tones: ['#d3dcee', '#fbfaf6', '#ffffff'], mid2: 'rgba(250,247,240,0.95)', base: 'rgba(150,160,195,0.8)', haze: 'rgba(240,228,214,0.55)' };
function cloudTex(seed, tall = 0.8, wide = 0.84, pal = CLOUDPAL) { return tex(1024, 1024, (g, w, h) => { const r = rng(seed); g.clearRect(0, 0, w, h); const base = h * 0.92, H = h * tall; const puffs = [];
  const env = (t) => Math.pow(Math.max(0, Math.sin(Math.PI * t)), 0.9) * (0.72 + 0.28 * Math.sin(t * 6.3 + seed)) * (0.85 + 0.15 * Math.sin(t * 17 + seed * 2));
  const lobes = 3 + Math.floor(r() * 3);
  for (let i = 0; i < 700; i++) { const u = r(), t = 0.5 - wide / 2 + u * wide; const top = env(u) * H * (0.85 + 0.15 * Math.sin(u * lobes * 6.28 + seed)); const y = base - Math.pow(r(), 0.55) * top;
    const kk = (base - y) / Math.max(top, 1); const rr = w * (0.008 + 0.022 * r()) * (1.25 - 0.5 * kk) * (0.6 + env(u)); puffs.push([w * t, Math.min(y, base - rr * 0.2), rr, clamp((base - y) / H)]); }
  const C2 = document.createElement('canvas'); C2.width = w; C2.height = h; const q = C2.getContext('2d');
  // (1) silhouette in shade colour, vertical gradient
  const sg = q.createLinearGradient(0, base - H, 0, base); sg.addColorStop(0, pal.sh[0]); sg.addColorStop(0.55, pal.sh[1]); sg.addColorStop(1, pal.sh[2]); q.fillStyle = sg;
  for (const [x, y, rr] of puffs) { q.beginPath(); q.arc(x, y, rr * 1.15, 0, 7); q.fill(); }
  q.globalCompositeOperation = 'source-atop';
  // (2) inner shade lobes (cooler, darker) in the lower-left of each mass, away from the sun
  q.filter = 'blur(10px)'; for (let i = 0; i < 26; i++) { const [x, y, rr] = puffs[Math.floor(r() * puffs.length)]; q.fillStyle = pal.lobe; q.beginPath(); q.ellipse(x - rr * 1.5, y + rr * 2.2, rr * 3, rr * 1.4, 0.2, 0, 7); q.fill(); }
  // (3) sunlit tops as painted TONE LAYERS (not shaded spheres): a puff is lit by where it sits in the whole mass (high + sun side = lit);
  // mid tone then light tone, each layer = flat colour circles nudged toward the sun, softened 1.5 px (painted edge, not CG gradient)
  let mx0 = 1e9, mx1 = -1e9; for (const p of puffs) { mx0 = Math.min(mx0, p[0]); mx1 = Math.max(mx1, p[0]); }
  const litOf = ([x, y, rr, k]) => 0.62 * k + 0.38 * (x - mx0) / Math.max(1, mx1 - mx0) + 0.05 * (r() - 0.5);
  q.filter = 'blur(0.6px)';
  for (const [thr, col, off, sc] of [[0.38, pal.tones[0], 0.16, 0.95], [0.52, pal.tones[1], 0.3, 0.85], [0.68, pal.tones[2], 0.42, 0.65]]) {
    q.fillStyle = col; for (const P of puffs) { if (litOf(P) < thr) continue; const [x, y, rr] = P; q.beginPath(); q.arc(x + rr * off * 0.8, y - rr * off, rr * sc * 1.1, 0, 7); q.fill(); } }
  // (4) brush dabs
  q.filter = 'none'; for (let i = 0; i < 0; i++) { const [x, y, rr, k] = puffs[Math.floor(r() * puffs.length)]; const a = (r() - 0.5) * 1.2; q.fillStyle = k > 0.4 && r() > 0.4 ? 'rgba(255,255,250,0.22)' : 'rgba(175,188,220,0.10)'; q.beginPath(); q.ellipse(x + (r() - 0.5) * rr * 2, y + (r() - 0.5) * rr * 2, rr * (0.25 + r() * 0.4), rr * 0.1, a, 0, 7); q.fill(); }
  // (5) flat shaded base + warm haze at the bottom
  const bg = q.createLinearGradient(0, base - h * 0.16, 0, base); bg.addColorStop(0, 'rgba(140,152,190,0)'); bg.addColorStop(1, pal.base); q.fillStyle = bg; q.fillRect(0, 0, w, h);
  const hz = q.createLinearGradient(0, base - h * 0.08, 0, base); hz.addColorStop(0, 'rgba(240,228,214,0)'); hz.addColorStop(1, pal.haze); q.fillStyle = hz; q.fillRect(0, 0, w, h);
  g.drawImage(C2, 0, 0); g.clearRect(0, base, w, h - base); }); }
const PAL = {
  sky: { day: [[0.16, 0.42, 0.78], [0.42, 0.68, 0.92], [0.80, 0.90, 0.95]], golden: [[0.20, 0.42, 0.76], [0.56, 0.70, 0.86], [0.98, 0.88, 0.72]], dusk: [[0.16, 0.17, 0.42], [0.55, 0.42, 0.62], [0.98, 0.62, 0.48]], storm: [[0.28, 0.31, 0.38], [0.45, 0.48, 0.55], [0.66, 0.68, 0.70]] },
  sun: { day: [0xfff0d2, 2.7, [-0.62, 0.55, 0.42]], golden: [0xffdcae, 2.4, [-0.75, 0.35, 0.35]], dusk: [0xff9f7a, 1.8, [-0.8, 0.18, 0.3]], storm: [0xc8d0dc, 1.3, [-0.5, 0.7, 0.4]] },
  hemi: { day: [0xcfe6ff, 1.05], golden: [0xffe2c0, 1.0], dusk: [0xc9b0d8, 0.95], storm: [0xb7c2cf, 1.2] },
  fog: { day: [0xc9e0ee, 0.0042], golden: [0xf2d8b8, 0.005], dusk: [0xd8a8a0, 0.006], storm: [0x9aa4ae, 0.008] },
  cloud: { day: CLOUDPAL, golden: Object.assign({}, CLOUDPAL, { sh: ['#c9b2c4', '#a996b4', '#8c7fa4'], tones: ['#f6dcc0', '#ffeedd', '#fff8ee'] }), dusk: Object.assign({}, CLOUDPAL, { sh: ['#8d7fa8', '#76689a', '#5e5486'], tones: ['#e8a8a0', '#f7c4a8', '#ffe0c4'], haze: 'rgba(250,180,150,0.5)' }), storm: Object.assign({}, CLOUDPAL, { sh: ['#7a8190', '#646b7a', '#525866'], tones: ['#9aa1ad', '#b3b9c3', '#c8cdd4'], lobe: 'rgba(60,64,78,0.45)', base: 'rgba(70,76,90,0.85)', haze: 'rgba(150,156,166,0.5)' }) },
  ground: { grass: [0x4f9234, 0x8fbf48, 0x356f2a, 0xcdb98a], sand: [0xe6c690, 0xf2dcae, 0xcfa878, 0xdcbc8c], snow: [0xe9eef5, 0xffffff, 0xb9c8dc, 0xcfd6e0], beach: [0xe9cf98, 0xf3e0b0, 0xcfae78, 0xdcc08a] },
  hills: { grass: [0x86b0a6, 0x6ea067], sand: [0xd9b48a, 0xcfa070], snow: [0xa9bfd8, 0xd6e2ee], beach: [0x86b0a6, 0x7aa86c] },
};
const eink = (m) => m;   /* 2026-12-08 kit v2: NO ink lines on the environment (Ghibli BGs have none; ink = characters only) */
let WCFG = null, WG = null; const CLOUDS = [];
const pathX = (z) => Math.sin(z * 0.045) * 5 + z * -0.05;
let groundH = (x, z) => 0;
const WATER_Y = -0.35;
function carve(cfg) {   // terrain = gentle rolls near the lead, hills far away, minus water basins
  const hill = cfg.ground === 'sand' ? 12 : cfg.ground === 'snow' ? 11 : 9;
  return (x, z) => { const far = sm((-z - 12) / 60) + sm((Math.abs(x) - 18) / 40) * 0.6; let h = 0.25 * (vn(x * 0.09, z * 0.09) - 0.5) + far * (hill * (fbm(x * 0.012 + 3, z * 0.012) - 0.35));
    if (cfg.ground === 'sand') h += far * 3 * Math.pow(1 - Math.abs(2 * vn(x * 0.03, z * 0.02) - 1), 2);
    if (cfg.water === 'sea' || cfg.ground === 'beach') h = Math.min(h, lerp(h, -2.5, sm((-z - 16 - 3 * vn(x * 0.05, 3) + 0.15 * x) / 10)));   // shore behind the lead: the sea fills the background (camera mostly looks -z)
    if (cfg.water === 'pond') h = Math.min(h, lerp(h, -1.2, 1 - sm((Math.hypot((x + 7) / 1.6, z + 13) - 3) / 2.5)));
    if (cfg.water === 'river') { const d = Math.abs(z + 16 + 4 * Math.sin(x * 0.08)); h = Math.min(h, lerp(h, -1.0, 1 - sm((d - 1.8) / 2))); }
    return h; }; }
function dabTex(base, specks, rep, flowers) { return tex(1024, 1024, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const r = rng(9);
  for (const [n, cols, L0, L1, kind] of specks) for (let i = 0; i < n; i++) { const x = r() * w, y = r() * h, L = L0 + r() * (L1 - L0); g.strokeStyle = g.fillStyle = cols[(r() * cols.length) | 0];
    if (kind === 'blade') { g.lineWidth = 2 + r() * 2; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 3, y - L * 0.6, x + (r() - 0.5) * 8, y - L); g.stroke(); }
    else { g.beginPath(); g.ellipse(x, y, L, L * (0.25 + r() * 0.2), (r() - 0.5) * 0.5, 0, 7); g.fill(); } }
  if (flowers) { const FL = ['#ffffff', '#fff6a8', '#ffb0c8', '#e7b0ff', '#ffd27a', '#ff8fa0']; for (let c = 0; c < 14 * flowers; c++) { const cx = r() * w, cy = r() * h, rad = 30 + r() * 70, col = FL[(r() * FL.length) | 0];   /* flower PATCHES (Ghibli fields), not scattered dots */
    for (let i = 0; i < 60; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * rad; g.fillStyle = r() > 0.2 ? col : FL[(r() * FL.length) | 0]; g.beginPath(); g.ellipse(cx + Math.cos(a) * d, cy + Math.sin(a) * d * 0.7, 3 + r() * 3, 2.5 + r() * 2, 0, 0, 7); g.fill(); } } } }, rep); }
const GTEX = {};
function groundTex(kind, flowers) { const key = kind + flowers; if (GTEX[key]) return GTEX[key];
  const T = { grass: ['#ffffff', [[1800, ['rgba(20,70,20,0.22)', 'rgba(40,100,30,0.18)'], 10, 30, 'blade'], [3200, ['rgba(230,255,160,0.30)', 'rgba(190,235,120,0.26)', 'rgba(120,190,70,0.22)'], 6, 18, 'blade']], flowers], sand: ['#ffffff', [[1400, ['rgba(150,90,40,0.10)', 'rgba(255,245,220,0.22)'], 14, 40, 'dab']], 0], snow: ['#ffffff', [[1200, ['rgba(120,150,200,0.10)', 'rgba(255,255,255,0.5)'], 14, 40, 'dab']], 0], beach: ['#ffffff', [[1400, ['rgba(150,100,50,0.10)', 'rgba(255,250,230,0.25)'], 12, 34, 'dab']], 0] }[kind];
  return (GTEX[key] = dabTex(T[0], T[1], [70, 70], T[2])); }
function ridge(D, x0, x1, amp, base, color, seed, snow) { const s = new THREE.Shape(); s.moveTo(x0, base - 60); const N = 90;
  for (let i = 0; i <= N; i++) { const x = lerp(x0, x1, i / N); const y = base + amp * (0.55 * vn(x * 0.004 + seed, 1) + 0.45 * vn(x * 0.012 + seed, 3)) * (snow ? Math.pow(vn(x * 0.006 + seed, 5), 1.3) * 1.6 : 1); s.lineTo(x, y); }
  s.lineTo(x1, base - 60); const g = new THREE.ShapeGeometry(s, 4); const pos = g.attributes.position, cl = [], top = new THREE.Color(color), lo = new THREE.Color(color).lerp(scene.fog.color, 0.4), cc = new THREE.Color();
  for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); cc.copy(lo).lerp(top, sm((y - base + 20) / (amp + 20))); if (snow && y > base + amp * 0.62) cc.set(0xf3f6fb); cl.push(cc.r, cc.g, cc.b); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(cl, 3)); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, fog: false })); m.position.z = -D; WG.add(m); return m; }
const leafMap = tex(512, 512, (g, w, h) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); const r = rng(4);   /* painted leaf bunches: dark gaps, mid clumps, sunlit leaf dabs */
  for (let i = 0; i < 260; i++) { const x = r() * w, y = r() * h, s = 14 + r() * 22; g.fillStyle = 'rgba(10,45,20,0.30)'; g.beginPath(); g.ellipse(x, y, s, s * 0.55, r() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 1400; i++) { const x = r() * w, y = r() * h, s = 3 + r() * 7; g.fillStyle = r() > 0.4 ? 'rgba(235,255,170,0.42)' : 'rgba(150,210,90,0.35)'; g.beginPath(); g.ellipse(x, y, s, s * 0.5, -0.6 + r() * 0.4, 0, 7); g.fill(); } }, [2, 2]);
function clumpGeo(s, r) { const g = new THREE.SphereGeometry(1, 22, 16), p = g.attributes.position, o = r() * 50;   /* leaf clump: lumpy sphere WITH uvs (painted leaf texture shows) */
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), n = 0.82 + 0.3 * fbm(x * 1.7 + o, z * 1.7 + y * 1.4); p.setXYZ(i, x * n * s, y * n * s * 0.78, z * n * s); } g.computeVertexNormals(); return g; }
// ---------------- NATURE PACK (2026-12-08): Quaternius Stylized Nature MegaKit (CC0) in vendor/nature, re-shaded with our toon ramp
// so it matches the painted world (flat lit/shade bands, saturated Ghibli greens). Loaded once before the first world is built.
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
const NAT = {}; const NATTINT = { Leaves_NormalTree: 0xb8e890, Leaves_Pine: 0xa8d8a0, Leaves_TwistedTree: 0xc8f0a0, Leaves: 0xc0ec90, Grass: 0xc8f090, Flowers: 0xffffff, Bark_NormalTree: 0xd8c0a8, Rocks: 0xf0ece4 };
let NATP = null; const loadNat = () => NATP || (NATP = (async () => { const L = new GLTFLoader(), names = 'CommonTree_1 CommonTree_2 CommonTree_3 CommonTree_4 CommonTree_5 Pine_1 Pine_2 Pine_3 TwistedTree_1 DeadTree_1 DeadTree_2 Bush_Common Bush_Common_Flowers Flower_3_Group Flower_4_Group Grass_Common_Tall Grass_Common_Short Grass_Wispy_Tall Fern_1 Plant_1 Plant_7 Clover_1 Rock_Medium_1 Rock_Medium_2 Rock_Medium_3 Pebble_Round_1 Pebble_Round_2 Pebble_Round_3'.split(' ');
  const MATS = {}; const conv = (m) => { if (MATS[m.name]) return MATS[m.name]; const cut = /Leaves|Leaf|Grass|Flowers/.test(m.name) || m.transparent || m.alphaTest > 0;
    const t = new THREE.MeshToonMaterial({ map: shareTex(m.map), gradientMap: GR, color: NATTINT[m.name] || 0xffffff, alphaTest: cut ? 0.45 : 0, side: cut ? THREE.DoubleSide : THREE.FrontSide }); if (t.map) t.map.colorSpace = THREE.SRGBColorSpace;
    if (/Leaves|Leaf|Bush/.test(m.name)) t.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\n float upL = 0.5 + 0.5 * normal.y; gl_FragColor.rgb *= mix(0.55, 1.15, smoothstep(0.15, 0.95, upL)); float rimL = pow(1.0 - abs(normal.z), 2.5); gl_FragColor.rgb += rimL * vec3(0.10, 0.12, 0.03);'); };   /* v9 painted clumps: dark underside, bright sunlit top + rim */
    return (MATS[m.name] = t); };
  await Promise.all(names.map((n) => L.loadAsync('vendor/nature/' + n + '.gltf').then((g) => { g.scene.traverse((o) => { if (o.isMesh) { o.material = conv(o.material); o.castShadow = true; o.receiveShadow = true; if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); } }); g.scene.updateMatrixWorld(true); NAT[n] = g.scene; }).catch((e) => console.warn('nature', n, e.message)))); })());   // lazy (2026-12-09 phone crash fix): loaded only when an outdoor set is built
try { BOOT("trees + sky"); } catch (e) {}
const SKY03 = await new THREE.TextureLoader().loadAsync('vendor/sky/sky_03_2k.png').catch(() => null);
const SKYN = { day: qn('daysky', 19), cloudy: 14, warmday: 120, morning: 119, night: 98, dusk: 129, storm: 125 }, SKYCUBE = {}, SKYP = {};   const loadSky = (t) => !SKYN[t] ? Promise.resolve(null) : SKYP[t] || (SKYP[t] = new THREE.CubeTextureLoader().setPath('vendor/sky/sky_' + SKYN[t] + '/').loadAsync(['px.png', 'nx.png', 'py.png', 'ny.png', 'pz.png', 'nz.png']).then((c) => { c.colorSpace = THREE.SRGBColorSpace; return (SKYCUBE[t] = c); }).catch(() => null));   // lazy: only the sky a story uses (was all 7 at startup = phone crash) /* freestylized painted cubemaps: day 19 (big white cumulus, reads best), cloudy 14 (its clouds sit low, hidden by mountains at our camera), warmday 120, morning 119 (sun rays), night 98 (stars), dusk 129 sunset, storm 125 */
function nat(name, x, z, s, yaw) { const src = NAT[name]; if (!src) return null; const o = src.clone(); o.position.set(x, groundH(x, z) - 0.05 * s, z); o.scale.setScalar(s); o.rotation.y = yaw; WG.add(o); return o; }
function natField(names, N, place) {   // many small plants as InstancedMeshes (one per primitive), placed by place(i) -> [x, z, s, yaw] or null
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = [];
  for (let i = 0; i < N; i++) { const q = place(i); if (q) P.push(q); } const per = names.map(() => []); P.forEach((q, i) => per[i % names.length].push(q));
  names.forEach((n, k) => { const src = NAT[n]; if (!src || !per[k].length) return; src.traverse((o) => { if (!o.isMesh) return; const im = new THREE.InstancedMesh(o.geometry, o.material, per[k].length);
      per[k].forEach(([x, z, sc, yaw], j) => { E.set(0, yaw, 0); Q.setFromEuler(E); M.compose(V3(x, groundH(x, z) - 0.03, z), Q, V3(sc, sc, sc)); M.multiply(o.matrixWorld); im.setMatrixAt(j, M); });
      im.receiveShadow = true; im.castShadow = false; WG.add(im); }); }); }
const leafM = (c) => toon(c, leafMap, 0.05); const LM = [leafM(0x3f8a34), leafM(0x55a03c), leafM(0x2f7430)], LMS = [leafM(0x2f6a4a), leafM(0x3b7a56), leafM(0x255a40)];
const barkM = toon(0x6b4a2e, barkT, 0.05), SNOWM = toon(0xf4f8ff, null, 0.12);
function tree(x, z, s, seed, kind) { const r = rng(seed), y = groundH(x, z);
  { const nm = kind === 'pine' ? 'Pine_' + (1 + (seed % 3)) : kind === 'round' || !kind ? 'CommonTree_' + (1 + (seed % 5)) : WCFG.ground === 'sand' && kind === 'palm' && r() > 0.5 ? 'DeadTree_' + (1 + (seed % 2)) : null;
    if (nm && NAT[nm]) { nat(nm, x, z, s * 0.9, r() * 6.28); return; } }
  if (kind === 'pine') { eink(mesh(new THREE.CylinderGeometry(0.1 * s, 0.16 * s, 1.2 * s, 8), barkM, x, y + 0.5 * s, z), 2.5);
    for (let i = 0; i < 4; i++) { const c = mesh(new THREE.ConeGeometry((1.3 - i * 0.26) * s, 1.4 * s, 14), LMS[i % 3], x, y + (1.2 + i * 0.75) * s, z); eink(c, 3); if (WCFG.ground === 'snow') { const sc = mesh(new THREE.ConeGeometry((0.9 - i * 0.2) * s, 0.6 * s, 14), SNOWM, x, y + (1.55 + i * 0.75) * s, z); } } return; }
  if (kind === 'palm') { const tr = mesh(taperTube([V3(x, y - 0.2, z), V3(x + 0.4 * s, y + 2 * s, z), V3(x + 1.0 * s, y + 3.8 * s, z)], 0.16 * s, 0.1 * s), barkM); eink(tr, 3);
    for (let i = 0; i < 7; i++) { const a = (i / 7) * 6.28, f = mesh(new THREE.SphereGeometry(1, 10, 6), LM[i % 3], x + 1.0 * s + Math.cos(a) * 0.9 * s, y + 3.7 * s, z + Math.sin(a) * 0.9 * s); f.scale.set(1.0 * s, 0.12 * s, 0.35 * s); f.rotation.y = -a; f.rotation.z = -0.35; eink(f, 2); } return; }
  const tr = mesh(taperTube([V3(x, y - 0.2, z), V3(x + 0.1 * s, y + 1.6 * s, z), V3(x - 0.05 * s, y + 3.0 * s, z + 0.05)], 0.28 * s, 0.14 * s), barkM); eink(tr, 3);
  for (let i = 0; i < 13; i++) { const a = r() * 6.28, rr = r(), cr = mesh(clumpGeo((0.55 + r() * 0.4) * s, r), LM[i % 3], x + Math.cos(a) * rr * 1.2 * s, y + (2.7 + r() * 1.8) * s, z + Math.sin(a) * rr * 1.0 * s); } }
function bush(x, z, s, seed) { const r = rng(seed), y = groundH(x, z); if (NAT.Bush_Common) { nat(WCFG.flowers && seed % 2 ? 'Bush_Common_Flowers' : 'Bush_Common', x, z, s * 1.1, seed); return; } for (let i = 0; i < 4; i++) { const sp = mesh(clumpGeo((0.35 + r() * 0.25) * s, r), LM[(i + 1) % 3], x + (r() - 0.5) * s, y + 0.25 * s, z + (r() - 0.5) * s * 0.6); sp.scale.y = 0.8; eink(sp, 2.5); } }
const ROCKM = toon(0x9b9184, barkT, 0.05);
function rock(x, z, s, seed) { if (NAT.Rock_Medium_1) { nat('Rock_Medium_' + (1 + (seed % 3)), x, z, s * 0.75, seed); return; } const m = mesh(rockGeo(s, rng(seed), 0.7), ROCKM, x, groundH(x, z) + s * 0.25, z); m.rotation.y = seed; eink(m, 3); }
const roofT = tex(256, 256, (g, w, h) => { g.fillStyle = '#c4503a'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 22) for (let x = (y / 22) % 2 ? 0 : 14; x < w; x += 28) { g.fillStyle = 'rgba(90,20,10,0.35)'; g.fillRect(x, y + 16, 26, 5); g.fillStyle = 'rgba(255,200,170,0.25)'; g.fillRect(x + 3, y + 2, 18, 4); } }, [3, 2]);
const wallT = noiseTex(256, 256, '#f2e6cf', [[400, 'rgba(150,120,80,0.12)', 2, 6]], [2, 2]);
// ---- village houses (Quaternius Medieval Village MegaKit, CC0, vendor/village): modular 2 m wall cells, 3.12 m floors, toon re-shaded
const VIL = {}; let VILP = null; const loadVil = () => VILP || (VILP = (async () => { const L = new GLTFLoader(), names = 'Wall_UnevenBrick_Straight Wall_UnevenBrick_Door_Round Wall_UnevenBrick_Window_Wide_Round Wall_UnevenBrick_Window_Thin_Round Wall_Plaster_Straight Wall_Plaster_WoodGrid Wall_Plaster_Window_Wide_Round Wall_Plaster_Window_Thin_Round Wall_Plaster_Door_Round Corner_Exterior_Wood Corner_Exterior_Brick Roof_RoundTiles_4x4 Roof_RoundTiles_4x6 Roof_RoundTiles_4x8 Roof_Front_Brick4 Window_Wide_Round1 Window_Thin_Round1 Door_1_Round Door_2_Round WindowShutters_Wide_Round_Open Prop_Chimney Prop_Vine1 Prop_Vine2 Prop_Vine4 Floor_WoodDark Wall_BottomCover'.split(' ');
  const TINT = { MI_Plaster: 0xfff4e0, MI_RoundTiles: 0xffe8e0, MI_UnevenBrick: 0xf4f0ea, MI_WoodTrim: 0xf0dcc8, MI_Vine: 0xd8f0b0 }, MATS = {};
  const conv = (m) => MATS[m.name] || (MATS[m.name] = Object.assign(new THREE.MeshToonMaterial({ map: shareTex(m.map), gradientMap: GR, color: TINT[m.name] || 0xffffff, alphaTest: /Vine/.test(m.name) ? 0.45 : 0, side: /Vine/.test(m.name) ? THREE.DoubleSide : THREE.FrontSide, transparent: /Glass/.test(m.name), opacity: /Glass/.test(m.name) ? 0.85 : 1 }), {}));
  await Promise.all(names.map((n) => L.loadAsync('vendor/village/' + n + '.gltf').then((g) => { g.scene.traverse((o) => { if (o.isMesh) { o.material = conv(o.material); if (o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; o.castShadow = true; o.receiveShadow = true; if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); } }); VIL[n] = g.scene; }).catch((e) => console.warn('village', n, e.message)))); })());   // lazy: loaded only when a set has houses
function vput(G, n, x, y, z, ry = 0) { if (!VIL[n]) return; const o = VIL[n].clone(); o.position.set(x, y, z); o.rotation.y = ry; G.add(o); return o; }
function vhouse(x, z, s, yaw, seed) { const r = rng(seed * 7 + 3), y = groundH(x, z) - 0.15, G = new THREE.Group(); G.position.set(x, y, z); G.rotation.y = yaw; G.scale.setScalar(s * qn('vhs', 0.62)); WG.add(G);
  const L = [4, 6, 8][(r() * 3) | 0], FL = L >= 6 && r() < 0.6 ? 2 : 1, H = 3.12 * FL, nz = L / 2;   /* width 4 m (2 cells) x length L, ridge along z; front door on the +z gable end */
  for (let f = 0; f < FL; f++) { const y0 = f * 3.12, ground = f === 0, kind = ground ? 'Wall_UnevenBrick_' : 'Wall_Plaster_';
    const pick = (door) => door ? kind + 'Door_Round' : r() < 0.55 ? kind + (r() < 0.5 ? 'Window_Wide_Round' : 'Window_Thin_Round') : (ground ? kind + 'Straight' : r() < 0.5 ? 'Wall_Plaster_WoodGrid' : 'Wall_Plaster_Straight');
    const seg = (n, px, pz, ry) => { vput(G, n, px, y0, pz, ry); if (/Window_Wide/.test(n)) { vput(G, 'Window_Wide_Round1', px, y0, pz, ry); if (r() < 0.5) vput(G, 'WindowShutters_Wide_Round_Open', px, y0, pz, ry); } else if (/Window_Thin/.test(n)) vput(G, 'Window_Thin_Round1', px, y0, pz, ry);
      else if (/Door/.test(n)) { const c = Math.cos(ry), sn = Math.sin(ry); vput(G, r() < 0.5 ? 'Door_1_Round' : 'Door_2_Round', px - 0.53 * c, y0, pz + 0.53 * sn, ry); } };
    [-1, 1].forEach((px, i) => { seg(pick(ground && i === 0), px, nz, 0); seg(pick(false), px, -nz, Math.PI); });
    for (let k = 0; k < L / 2; k++) { const pz = -nz + 1 + 2 * k; seg(pick(false), 2, pz, Math.PI / 2); seg(pick(false), -2, pz, -Math.PI / 2); }
    for (const [cx, cz] of [[2, nz], [-2, nz], [2, -nz], [-2, -nz]]) vput(G, ground ? 'Corner_Exterior_Brick' : 'Corner_Exterior_Wood', cx, y0, cz, Math.atan2(cx, cz) - Math.PI / 4); }
  vput(G, 'Roof_RoundTiles_4x' + L, 0, H, 0); vput(G, 'Roof_Front_Brick4', 0, H, nz, 0); vput(G, 'Roof_Front_Brick4', 0, H, -nz, Math.PI);
  vput(G, 'Prop_Chimney', 1.1, H - 0.4, -nz / 2);
  for (let k = 0; k < 2; k++) if (r() < 0.7) { const side = r() < 0.5 ? 1 : -1, pz = -nz + 1 + 2 * ((r() * L / 2) | 0); vput(G, ['Prop_Vine1', 'Prop_Vine2', 'Prop_Vine4'][(r() * 3) | 0], side * 2.12, H - 0.1, pz, side * Math.PI / 2); }
  return G; }
function house(x, z, s, yaw) { if (VIL.Roof_RoundTiles_4x6 && !qn('oldhouse', 0)) return vhouse(x, z, s, yaw, Math.round(x * 13 + z * 7)); const y = groundH(x, z), G = new THREE.Group(); G.position.set(x, y, z); G.rotation.y = yaw; G.scale.setScalar(s); WG.add(G);
  eink(mesh(new THREE.BoxGeometry(3, 2.2, 2.4), toon(0xffffff, wallT, 0.06), 0, 1.1, 0, G), 3);
  const roof = new THREE.CylinderGeometry(1.75, 1.75, 3.5, 3, 1); roof.rotateZ(Math.PI / 2); roof.rotateX(Math.PI / 6); const rm = mesh(roof, toon(0xffffff, roofT, 0.05), 0, 2.95, 0, G); rm.scale.set(1, 0.75, 0.82); eink(rm, 3);
  eink(mesh(new THREE.BoxGeometry(0.45, 1.1, 0.45), toon(0xb6a58e, wallT, 0.05), 0.9, 3.5, -0.3, G), 2.5);
  for (const wx of [-0.8, 0.8]) eink(mesh(new THREE.BoxGeometry(0.6, 0.6, 0.06), toon(0x4a7fae, null, 0.2), wx, 1.35, 1.22, G), 2);
  eink(mesh(new THREE.BoxGeometry(0.6, 1.1, 0.06), toon(0x7a4a2a, barkT, 0.05), 0, 0.55, 1.22, G), 2); }
// ---------------- water: painted plane (deep -> shallow by distance to shore is faked by noise), white glints
let WATERU = null;
function water() { WATERU = { uT: { value: 0 } }; const m = new THREE.ShaderMaterial({ uniforms: Object.assign({}, WATERU, THREE.UniformsLib.fog), fog: true, transparent: true,
    vertexShader: 'varying vec3 vW;\n' + THREE.ShaderChunk.fog_pars_vertex + '\nvoid main(){ vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;\n' + THREE.ShaderChunk.fog_vertex + '\n}',
    fragmentShader: 'uniform float uT; varying vec3 vW;\n' + THREE.ShaderChunk.fog_pars_fragment + `\n float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5); }
      void main(){ vec2 p = vW.xz; float n = sin(p.x*0.7 + uT*0.6 + sin(p.y*0.9)) * sin(p.y*1.3 - uT*0.4);
        vec3 deep = vec3(0.03,0.20,0.52), shal = vec3(0.09,0.36,0.66); vec3 c = mix(shal, deep, smoothstep(-5.0, -40.0, p.y) * 0.6 + 0.3 + 0.1*n);
        float glint = step(0.93, sin(p.x*3.1 + uT*1.5 + sin(p.y*2.3)*2.0) * sin(p.y*4.7 - uT)); c = mix(c, vec3(0.95,0.98,1.0), glint * 0.8);
        gl_FragColor = vec4(c, 0.96);\n` + THREE.ShaderChunk.fog_fragment + '\n}' });
  const w = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), m); w.rotation.x = -Math.PI / 2; w.position.y = WATER_Y; WG.add(w); }
// ---------------- painted BACKDROP (kit v2, 2026-12-08): one hand-painted horizon band on a cylinder (like a Ghibli BG painting):
// far mountains (blue-violet, lit slopes + snow), mid hills with painted tree lines, near hills with tree clumps, haze at the base.
// Everything is flat-colour shapes + brush dabs (no gradients on forms, no lines). Ground kind picks the palette.
const BDPAL = {
  grass: { mt: ['#7f93c6', '#a9b9e0', '#d9e2f4'], snow: ['#ffffff', '#c9d5ee'], h1: ['#7fa7a6', '#9cc0b4', '#5f8a8c'], h2: ['#4f8f4a', '#79b454', '#2f6a3c'], h3: ['#3f8a38', '#8ccf4e', '#235c2c'], haze: 'rgba(214,232,238,' },
  sand:  { mt: ['#c79f8f', '#e2c0a4', '#f3dcc4'], snow: null, h1: ['#d7b08c', '#ecd0aa', '#bf9070'], h2: ['#e0b880', '#f3d6a2', '#c79a68'], h3: ['#ddb27a', '#f6dca8', '#c08f5e'], haze: 'rgba(244,226,204,' },
  snow:  { mt: ['#8fa3cf', '#c3d0ec', '#eef3fb'], snow: ['#ffffff', '#c9d5ee'], h1: ['#b8c8e2', '#e6edf8', '#93a8cc'], h2: ['#4f7a6a', '#dfe8f4', '#2f5a4c'], h3: ['#3f6f5a', '#f2f6fb', '#244a3e'], haze: 'rgba(226,234,246,' },
  beach: { mt: ['#7f93c6', '#a9b9e0', '#d9e2f4'], snow: null, h1: ['#7fa7a6', '#9cc0b4', '#5f8a8c'], h2: ['#4f8f4a', '#79b454', '#2f6a3c'], h3: ['#3f8a38', '#8ccf4e', '#235c2c'], haze: 'rgba(214,232,238,' } };
const BD_R = 640, BD_TOP = 260, BD_BOT = -70;
function backdrop(cfg) { const P = BDPAL[cfg.ground] || BDPAL.grass, T = cfg.time;
  const tint = { day: null, golden: 'rgba(255,190,120,0.16)', dusk: 'rgba(170,90,140,0.30)', storm: 'rgba(70,80,100,0.40)' }[T];
  const map = tex(4096, 1024, (g, w, h) => { const r = rng(1234), hy = h * BD_TOP / (BD_TOP - BD_BOT), py = (m) => hy - m * h / (BD_TOP - BD_BOT);   /* metres -> pixel row */
    g.clearRect(0, 0, w, h);
    const line = (amp, base, f1, f2, seed, jag) => { const pts = []; for (let x = 0; x <= w; x += 8) { const u = x / w * 6.2832; let m = base + amp * (0.5 * Math.sin(u * f1 + seed) + 0.3 * Math.sin(u * f2 + seed * 2) + 0.2 * Math.sin(u * f2 * 2.3 + seed * 3));
        if (jag) m += jag * Math.abs(Math.sin(u * 37 + seed)) * (0.6 + 0.4 * Math.sin(u * 5 + seed)); pts.push([x, py(Math.max(m, base - amp * 0.2))]); } return pts; };
    const fillLine = (pts, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(0, h); for (const [x, y] of pts) g.lineTo(x, y); g.lineTo(w, h); g.fill(); };
    const clipLine = (pts) => { g.save(); g.beginPath(); g.moveTo(0, h); for (const [x, y] of pts) g.lineTo(x, y); g.lineTo(w, h); g.clip(); };
    const dab = (x, y, rx, ry, a, col) => { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, rx, ry, a, 0, 7); g.fill(); };
    // 1 far mountains: flat body, sunlit faces as long diagonal strokes (sun upper-left), snow caps with blue shade side
    if (cfg.mountains !== false) { const M = line(qn('mamp', 95), qn('mbase', 52), 4, 13, 1.7, 45);   /* v9: big range across the horizon (Ghibli ref row 2) */ fillLine(M, P.mt[0]); clipLine(M);
      for (let i = 0; i < 1300; i++) { const [x, y] = M[(r() * M.length) | 0]; const d = r() * 260; dab(x - d * 0.55 + (r() - 0.5) * 20, y + d, 4 + r() * 14, 1.5 + r() * 3, -0.9, r() > 0.45 ? P.mt[1] : 'rgba(110,120,175,0.35)'); }
      if (P.snow) for (let i = 0; i < 1800; i++) { const [x, y] = M[(r() * M.length) | 0]; if (y > py(qn('mbase', 52) + qn('mamp', 95) * 0.42)) continue; const d = r() * 26; dab(x + (r() - 0.6) * d * 0.9, y + d * r(), 3 + r() * 9, 1.5 + r() * 2.5, -0.7, r() > 0.35 ? P.snow[0] : P.snow[1]); }
      { const pk = []; for (let i = 2; i < M.length - 2; i++) if (M[i][1] < M[i - 1][1] && M[i][1] <= M[i + 1][1] && M[i][1] < M[i - 2][1] && M[i][1] <= M[i + 2][1]) pk.push(i);   /* v12 3D: every peak gets a shade side (sun upper-left) + gullies */
        const sh = P.mtShade || 'rgba(70,82,150,0.42)';
        for (const i of pk) { let j = i; while (j < M.length - 1 && M[j + 1][1] >= M[j][1]) j++; const [px, py0] = M[i], [vx, vy] = M[j]; g.fillStyle = sh; g.beginPath(); g.moveTo(px, py0); for (let k = i; k <= j; k++) g.lineTo(M[k][0], M[k][1]); g.lineTo(vx, h); g.lineTo(px + (vx - px) * 0.15, h); g.closePath(); g.fill();
          const n = 6 + ((vx - px) / 40) | 0; for (let k = 0; k < n; k++) { const t = r(), x0 = px + (vx - px) * t * 0.9, y0 = py0 + (vy - py0) * t * 0.9 + 4; g.strokeStyle = r() > 0.5 ? 'rgba(60,70,140,0.22)' : 'rgba(230,236,255,0.16)'; g.lineWidth = 1.5 + r() * 2.5; g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(x0 - 6 - r() * 10, y0 + 30 + r() * 40, x0 - 14 - r() * 20, y0 + 70 + r() * 90); g.stroke(); }
          let jl = i; while (jl > 0 && M[jl - 1][1] >= M[jl][1]) jl--; for (let k = 0; k < n; k++) { const t = r(), x0 = px + (M[jl][0] - px) * t * 0.9, y0 = py0 + (M[jl][1] - py0) * t * 0.9 + 4; g.strokeStyle = 'rgba(255,250,240,0.16)'; g.lineWidth = 1.5 + r() * 2; g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(x0 + 4 + r() * 8, y0 + 30 + r() * 40, x0 + 10 + r() * 16, y0 + 60 + r() * 80); g.stroke(); } } }
      for (let i = 0; i < 900; i++) dab(r() * w, py(4 + r() * 14), 6 + r() * 20, 2 + r() * 3, 0, P.mt[2] + '');   /* lit haze where clouds sit on the range */
      g.restore(); }
    // 2 far hills (cool blue-green), soft painted tree line
    { const L = line(22, 14, 5, 13, 4.1, 0); fillLine(L, P.h1[0]); clipLine(L); for (let i = 0; i < 2200; i++) { const [x, y] = L[(r() * L.length) | 0]; const d = r() * 50; dab(x + (r() - 0.5) * 16, y + d, 3 + r() * 9, 2 + r() * 4, 0, r() > 0.5 ? P.h1[1] : P.h1[2]); } g.restore(); }
    // 3 mid hills: richer, tree clumps as stacked dabs (dark body, light sun-side tops)
    { const L = line(10, -2, 7, 17, 8.3, 0); fillLine(L, P.h2[0]); clipLine(L);
      for (let i = 0; i < 2600; i++) { const x = r() * w, y = py(-2) - r() * 90; dab(x, y, 4 + r() * 10, 3 + r() * 5, 0, r() > 0.55 ? P.h2[1] : P.h2[2]); } g.restore();
      if (cfg.ground !== 'sand') for (let k = 0; k < 140; k++) { const x = r() * w, j = (x / 8) | 0, y = L[Math.min(j, L.length - 1)][1] + 2 + r() * 6, s = 6 + r() * 16;
        for (let i = 0; i < 9; i++) dab(x + (r() - 0.5) * s * 1.4, y - r() * s * 1.6, s * (0.35 + r() * 0.3), s * (0.3 + r() * 0.25), 0, P.h2[2]);
        for (let i = 0; i < 6; i++) dab(x + s * 0.2 + (r() - 0.3) * s, y - s * (0.6 + r() * 0.9), s * (0.18 + r() * 0.2), s * (0.14 + r() * 0.15), 0, P.h2[1]); } }
    // 4 near hills band (meets the 3D ground in the fog)
    { const L = line(6, -9, 9, 23, 2.9, 0); fillLine(L, P.h3[0]); clipLine(L); for (let i = 0; i < 4200; i++) { const x = r() * w, y = py(-9) - r() * 70 + 30; dab(x, y, 5 + r() * 14, 2 + r() * 5, 0, r() > 0.5 ? P.h3[1] : P.h3[2]); } g.restore(); }
    // 5 aerial haze: every layer lighter + bluer toward the horizon (painted, banded)
    const hz = g.createLinearGradient(0, py(40), 0, py(-30)); hz.addColorStop(0, P.haze + '0)'); hz.addColorStop(0.55, P.haze + '0.42)'); hz.addColorStop(1, P.haze + '0.05)'); g.globalCompositeOperation = 'source-atop'; g.fillStyle = hz; g.fillRect(0, 0, w, h);
    if (tint) { g.fillStyle = tint; g.fillRect(0, 0, w, h); } g.globalCompositeOperation = 'source-over'; });
  map.wrapS = THREE.RepeatWrapping;
  const cyl = new THREE.Mesh(new THREE.CylinderGeometry(BD_R, BD_R, BD_TOP - BD_BOT, 96, 1, true), new THREE.MeshBasicMaterial({ map, transparent: true, side: THREE.BackSide, fog: false, depthWrite: false, toneMapped: false }));
  cyl.position.y = (BD_TOP + BD_BOT) / 2; cyl.renderOrder = -2; WG.add(cyl); return cyl; }
// ---------------- build / rebuild
function buildWorld(cfg) {
  cfg = Object.assign({ ground: 'grass', time: 'day', trees: 2, rocks: 1, houses: 0, water: 'none', flowers: 2, mountains: true, path: true, fence: false }, cfg || {});
  if (WCFG && JSON.stringify(cfg) === JSON.stringify(WCFG)) return; WCFG = cfg;
  if (WG) { scene.remove(WG); WG.traverse((o) => { if (o.geometry) o.geometry.dispose(); }); } WG = new THREE.Group(); scene.add(WG); DEF = WG; CLOUDS.length = 0;
  groundH = carve(cfg); const T = cfg.time, GP = PAL.ground[cfg.ground] || PAL.ground.grass;
  // sky + light
  { const S = PAL.sky[T] || PAL.sky.day, m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { t: { value: new THREE.Vector3(...S[0]) }, mi: { value: new THREE.Vector3(...S[1]) }, ho: { value: new THREE.Vector3(...S[2]) } },
      vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: 'uniform vec3 t, mi, ho; varying vec3 vP; void main(){ float y = clamp(vP.y, -0.1, 1.0); vec3 c = mix(ho, mi, smoothstep(0.0, 0.18, y)); c = mix(c, t, smoothstep(0.18, 0.75, y)); gl_FragColor = vec4(pow(c, vec3(2.2)), 1.0); }' });
    if (T === 'golden' && SKY03) { const st = SKY03; st.colorSpace = THREE.SRGBColorSpace; st.mapping = THREE.EquirectangularReflectionMapping;   /* painted golden-hour sky (freestylized.com sky_03) */
      WG.add(new THREE.Mesh(new THREE.SphereGeometry(950, 48, 24), new THREE.MeshBasicMaterial({ map: st, side: THREE.BackSide, fog: false, depthWrite: false, toneMapped: false }))); WG.children[WG.children.length - 1].rotation.y = qn('skyrot', Math.PI); }
    else if (SKYCUBE[T] && !qn('nocube', 0)) { scene.background = SKYCUBE[T]; if (scene.backgroundRotation) scene.backgroundRotation.set(qn('skytilt', 0), qn('skyrot', 0), 0); }   /* tilt lifts the painted cumulus band above the mountains */
    else WG.add(new THREE.Mesh(new THREE.SphereGeometry(950, 48, 24), m));
    if (!SKYCUBE[T] || T === 'golden' || qn('nocube', 0)) scene.background = null; }
  const LT = { cloudy: 'day', warmday: 'day', morning: 'golden', night: 'night' }[T] || T, SU = (T === 'night' ? [0x9fb4ff, 0.9, [-0.4, 0.6, 0.5]] : PAL.sun[LT]) || PAL.sun.day; SUN_DIR.set(...SU[2]).normalize(); SUN.color.set(SU[0]); SUN.intensity = SU[1]; SUN.shadow.bias = -0.0003; SUN.shadow.normalBias = 0.03;
  const HM = (T === 'night' ? [0x6070a8, 0.75] : PAL.hemi[LT]) || PAL.hemi.day; scene.traverse((o) => { if (o.isHemisphereLight) { o.color.set(HM[0]); o.groundColor.set(GP[0]); o.intensity = HM[1]; } });
  const FG = (T === 'night' ? [0x2a3868, 0.006] : PAL.fog[LT]) || PAL.fog.day; scene.fog = new THREE.FogExp2(new THREE.Color(FG[0]), FG[1]); if (typeof sky !== 'undefined') sky.visible = false;
  // painted cumulus (desert v4), palette by time of day
  { const pal = PAL.cloud[T] || CLOUDPAL, CT = [cloudTex(5, 0.85, 0.7, pal), cloudTex(19, 0.55, 0.9, pal), cloudTex(33, 0.4, 0.8, pal), cloudTex(47, 0.95, 0.6, pal)], r = rng(808);
    const set = [[-260, 10, -620, T === 'storm' ? 900 : 760, 3, 1], [240, 0, -560, 520, 0, 1]]; for (let i = 0; i < 12; i++) { const a = -Math.PI + (i / 12) * 2 * Math.PI + r() * 0.25, d = 700 + r() * 150; set.push([Math.sin(a) * d, r() * 15, -Math.cos(a) * d, 320 + r() * 360, Math.floor(r() * 3), 0.85 + r() * 0.15]); }
    for (const [x, y, z, s, k, op] of ((T === 'golden' && SKY03) || (SKYCUBE[T] && !qn('nocube', 0)) ? [] : set)) { const m = new THREE.Mesh(new THREE.PlaneGeometry(s, s), new THREE.MeshBasicMaterial({ map: CT[k], transparent: true, depthWrite: false, fog: false, opacity: op })); m.position.set(x, y + s * 0.42, z); m.renderOrder = -1; WG.add(m); CLOUDS.push(m); } }
  // terrain (vertex colour patches + painted dab texture), path
  { const g = new THREE.PlaneGeometry(800, 800, 240, 240); g.rotateX(-Math.PI / 2); const p = g.attributes.position, col = [];
    const cA = new THREE.Color(GP[0]), cB = new THREE.Color(GP[1]), cD = new THREE.Color(GP[2]), cP = new THREE.Color(GP[3]), wet = new THREE.Color(0xc9b07a), c = new THREE.Color();
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = groundH(x, z); p.setY(i, y);
      c.copy(cA).lerp(cB, sm(fbm(x * 0.05, z * 0.05) * 1.6 - 0.4)).lerp(cD, 0.55 * sm((0.5 - fbm(x * 0.13 + 7, z * 0.13)) * 3));
      if (cfg.path && z > -90) c.lerp(cP, 0.85 * (1 - sm((Math.abs(x - pathX(z)) - qn('pathw', 0.42)) / 0.35)) * (0.75 + 0.25 * vn(x * 0.9, z * 0.9))); if (cfg.water !== 'none' || cfg.ground === 'beach') c.lerp(cfg.ground === 'beach' || cfg.water === 'sea' ? new THREE.Color(0xeedcab) : wet, sm((WATER_Y + 0.22 - y) / 0.22));
      col.push(c.r, c.g, c.b); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
    const gm = mesh(g, toon(0xffffff, groundTex(cfg.ground, cfg.ground === 'grass' && !NAT.Flower_3_Group ? cfg.flowers : 0), 0.04, { vertexColors: true })); gm.castShadow = false; }
  if (cfg.water !== 'none' || cfg.ground === 'beach') water();
  // far layers (aerial perspective: lighter + bluer with distance)
  backdrop(cfg);
  // props of the place, kept off the lead's spot (x ~ pathX(0), z ~ 0) and out of the water
  const R = rng(31), dry = (x, z) => groundH(x, z) > WATER_Y + 0.15, free = (x, z) => Math.hypot(x - pathX(0), z) > 3.2 && Math.abs(x - pathX(z)) > 1.6 && dry(x, z);
  const spots = (n, x0, x1, z0, z1) => { const o = []; let k = 0; while (o.length < n && k++ < 400) { const x = lerp(x0, x1, R()), z = lerp(z0, z1, R()); if (free(x, z)) o.push([x, z]); } return o; };
  const tk = cfg.ground === 'snow' ? 'pine' : cfg.ground === 'beach' ? 'palm' : cfg.ground === 'sand' ? 'palm' : null;
  const nT = [0, 3, 7, 14][cfg.trees] || 0; spots(nT, -30, 30, -90, -4).forEach(([x, z], i) => tree(x, z, 1.1 + R() * 0.5, 3 + i * 7, tk || (R() > 0.75 ? 'pine' : 'round')));
  if (cfg.trees) tree(-5.2, -7, 1.35, 3, tk);   // one hero tree near the lead (landmark)
  spots([0, 3, 7, 12][cfg.rocks] || 0, -14, 14, -40, 6).forEach(([x, z], i) => rock(x, z, 0.4 + R() * 0.9, 11 + i));
  if (cfg.ground === 'grass' || cfg.ground === 'beach') spots([0, 4, 7, 10][cfg.trees] || 0, -9, 9, -30, 3).forEach(([x, z], i) => bush(x, z, 0.9 + R() * 0.6, 50 + i));
  spots([0, 1, 3, 6][cfg.houses] || 0, -24, 24, -60, -9).forEach(([x, z], i) => house(x, z, 0.9 + R() * 0.3, Math.atan2(pathX(0) - x, -z) + (R() - 0.5) * 0.6));
  if (cfg.fence && cfg.path) { const wood = toon(0x9a7550, barkT, 0.06); let prev = null; for (let z = 4; z > -60; z -= 2.6) { const x = pathX(z) + 2.1, y = groundH(x, z); if (!dry(x, z) || z > -7) { prev = null; continue; }   /* never between the lens and the lead */ bar([x, y - 0.1, z], [x, y + 0.95, z], 0.05, wood, WG, 0);
      if (prev) { bar([prev.x, prev.y + 0.75, prev.z], [x, y + 0.75, z], 0.03, wood, WG, 0); bar([prev.x, prev.y + 0.42, prev.z], [x, y + 0.42, z], 0.03, wood, WG, 0); } prev = V3(x, y, z); } }
  // pack meadow: flower groups + short grass + clover in patches (Ghibli flower fields), only near the camera area
  if (cfg.ground === 'grass' && NAT.Grass_Common_Short) { const r = rng(91), CL = []; for (let i = 0; i < 160; i++) CL.push([(r() - 0.5) * 44, 8 - r() * 60, 0.8 + r() * 2.2, r() < 0.6]);
    const spot = (fl) => () => { for (let t = 0; t < 6; t++) { const c = CL[(r() * CL.length) | 0]; if (fl && !c[3]) continue; const a = r() * 6.28, d = Math.sqrt(r()) * c[2], x = c[0] + Math.cos(a) * d, z = c[1] + Math.sin(a) * d; if (Math.abs(x - pathX(z)) < 1.1 || !dry(x, z) || Math.hypot(x - pathX(0), z) < 0.9) continue; return [x, z, (fl ? 0.22 : 0.3) + r() * (fl ? 0.2 : 0.3), r() * 6.28]; } return null; };
    natField(['Grass_Common_Short', 'Grass_Wispy_Tall', 'Clover_1', 'Grass_Common_Tall'], window.LITE ? 1600 : 2600, spot(false));
    if (cfg.flowers) natField(['Flower_3_Group', 'Flower_4_Group'], [0, 500, 1200, 2200][cfg.flowers] * (window.LITE ? 0.6 : 1), spot(true));
    natField(['Fern_1', 'Plant_1', 'Plant_7'], 60, spot(false));
    natField(['Grass_Common_Short', 'Clover_1', 'Grass_Common_Short'], window.LITE ? 1800 : 3200, () => { for (let t = 0; t < 6; t++) { const x = pathX(0) + (r() - 0.5) * 18, z = 6 - r() * 16; if (Math.abs(x - pathX(z)) < 0.55 || !dry(x, z) || Math.hypot(x - pathX(0), z) < 0.7) continue; return [x, z, 0.22 + r() * 0.25, r() * 6.28]; } return null; });   /* v12: near-camera carpet so the ground never reads as a smooth plane */
    if (cfg.flowers) { const dotT = tex(128, 128, (g, w, h) => { g.clearRect(0, 0, w, h); const q = rng(5), FL = ['#ffffff', '#fff4f8', '#ffc4d8', '#ff9fbf', '#f3d6ff', '#ffffff'];   /* v9: tiny white/pink blossoms on short stems = Ghibli flower meadow speckle */
        for (let i = 0; i < 5; i++) { const x = w * (0.15 + q() * 0.7), y = h * (0.15 + q() * 0.45); g.strokeStyle = '#3f7f2e'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (q() - 0.5) * 8, h); g.stroke(); g.fillStyle = FL[(q() * FL.length) | 0]; for (let j = 0; j < 5; j++) { g.beginPath(); g.arc(x + Math.cos(j * 1.26) * 5, y + Math.sin(j * 1.26) * 5, 4.6, 0, 7); g.fill(); } g.fillStyle = '#ffd84a'; g.beginPath(); g.arc(x, y, 2, 0, 7); g.fill(); } });
      const dm = new THREE.MeshToonMaterial({ map: dotT, alphaTest: 0.5, side: THREE.DoubleSide, gradientMap: GR, color: 0xffffff }), g0 = new THREE.PlaneGeometry(0.42, 0.36); g0.translate(0, 0.16, 0); const dg = mergeGeometries([g0, g0.clone().rotateY(Math.PI / 2)]);
      const N = [0, 1500, 3200, 5200][cfg.flowers] * (window.LITE ? 0.6 : 1), im = new THREE.InstancedMesh(dg, dm, N), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), f = spot(false); let k = 0;
      for (let i = 0; i < N * 2 && k < N; i++) { const o = f(); if (!o) continue; const sc = 0.7 + r() * 0.6; e.set(0, o[3], 0); q.setFromEuler(e); M.compose(V3(o[0], groundH(o[0], o[1]) - 0.02, o[1]), q, V3(sc, sc, sc)); im.setMatrixAt(k++, M); }
      im.count = k; im.receiveShadow = true; WG.add(im); } }
  if (cfg.ground !== 'snow' && !(cfg.ground === 'grass' && NAT.Grass_Common_Short)) { const cols = cfg.ground === 'grass' ? ['#4e9a32', '#8cc84a'] : ['#8a9a4a', '#b8b870'];
    const bladeT = tex(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); const r = rng(2); const C3 = cfg.ground === 'grass' ? ['#2f6e2a', '#4e9a32', '#7fbf45', '#b5dc6a'] : ['#6f7a3a', '#8a9a4a', '#b8b870', '#d4cc90'];
      for (let i = 0; i < 34; i++) { const x = w * (0.15 + r() * 0.7), L = h * (0.35 + r() * 0.55), k = Math.min(3, (r() * 4) | 0); g.strokeStyle = C3[k]; g.lineWidth = 3 + r() * 4; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, h); g.quadraticCurveTo(x + (r() - 0.5) * 30, h - L * 0.6, x + (r() - 0.5) * 60, h - L); g.stroke(); }
      if (cfg.ground === 'grass' && cfg.flowers) { const FL = ['#ffffff', '#ffd6e4', '#ff8fb0', '#fff3a0', '#e7b8ff']; for (let i = 0; i < 4 * cfg.flowers; i++) { const x = w * (0.2 + r() * 0.6), y = h * (0.1 + r() * 0.4); g.fillStyle = FL[(r() * FL.length) | 0]; for (let j = 0; j < 5; j++) { g.beginPath(); g.arc(x + Math.cos(j * 1.26) * 6, y + Math.sin(j * 1.26) * 6, 5.5, 0, 7); g.fill(); } g.fillStyle = '#ffcf40'; g.beginPath(); g.arc(x, y, 3.5, 0, 7); g.fill(); } } });
    const m = new THREE.MeshToonMaterial({ map: bladeT, alphaTest: 0.5, side: THREE.DoubleSide, gradientMap: GR, color: 0xffffff });
    const g0 = new THREE.PlaneGeometry(0.5, 0.42); g0.translate(0, 0.2, 0); const geo = mergeGeometries([g0, g0.clone().rotateY(Math.PI / 2)]);
    const N = cfg.ground === 'grass' ? (window.LITE ? 2200 : 3600) : 500, im = new THREE.InstancedMesh(geo, m, N), r = rng(77), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(); let k = 0, tries = 0;
    const CL = []; for (let i = 0; i < 70; i++) CL.push([(r() - 0.5) * 34, 6 - r() * 44, 0.8 + r() * 2.2]);
    while (k < N && tries++ < N * 8) { const c0 = CL[(r() * CL.length) | 0], a = r() * 6.28, d = Math.sqrt(r()) * c0[2], x = c0[0] + Math.cos(a) * d, z = c0[1] + Math.sin(a) * d; if (Math.abs(x - pathX(z)) < 1.0 || !dry(x, z)) continue; const s = 0.7 + r() * 0.8; e.set(0, r() * 6.28, 0); q.setFromEuler(e); M.compose(V3(x, groundH(x, z) - 0.02, z), q, V3(s, s, s)); im.setMatrixAt(k++, M); }
    im.count = k; im.receiveShadow = true; WG.add(im); }
  DEF = scene; }
buildWorld(window.WORLD0 || {});
try { BOOT('p60_char'); } catch (e) {}
// ================================================================ NEW LEAD "small-body" build (2026-12-05)
// Ref proportions (Rick's Clips): big round head ~1/3 of height, tiny bean torso, stick-thin limbs, tiny feet, small
// clustered face that changes a lot. OUR look kept: warm skin, short dark curls, orange zip jacket, navy jeans, white shoes,
// small nose + freckles (refs have none). Units: total height ~1.0, character faces +z.
const SKIN = '#f6f4ef', HAND = '#f6f4ef', INKC = '#16110d';
const GR2 = gradT([168, 255]);
const UL = { value: new THREE.Vector3(0, 1, 0) };
const CL = { lit: { value: new THREE.Vector3(1, 1, 1) }, sh: { value: new THREE.Vector3(1, 1, 1) }, key: { value: 0 } };   // v15: scene light tints + key light strength (0 = ignore cast shadows)   // sun direction in view space (set every frame)
function cel(color, map, shadow = [0.93, 0.78, 0.68], rim = 0.55, edge = 0) { const m = new THREE.MeshToonMaterial({ color, map: map || null, gradientMap: GR2 });
  m.onBeforeCompile = (sh) => { sh.uniforms.uL = UL; sh.uniforms.uSh = { value: new THREE.Vector3(...shadow) }; sh.uniforms.uRim = { value: rim }; sh.uniforms.uEdge = { value: edge }; sh.uniforms.uLitT = CL.lit; sh.uniforms.uShT = CL.sh; sh.uniforms.uKey = CL.key;
    sh.fragmentShader = 'uniform vec3 uL; uniform vec3 uSh; uniform float uRim; uniform float uEdge; uniform vec3 uLitT; uniform vec3 uShT; uniform float uKey;\n' + sh.fragmentShader.replace('#include <opaque_fragment>', `
      { vec3 Nn = normalize(normal); float d = dot(Nn, normalize(uL)); float lit = smoothstep(-0.45, 0.5, d); if (uKey > 0.0) { float dd = dot(reflectedLight.directDiffuse, vec3(0.333)) / max(dot(diffuseColor.rgb, vec3(0.333)) * uKey, 1e-4); lit *= smoothstep(0.22, 0.55, dd); }
        vec3 col = diffuseColor.rgb; outgoingLight = mix(col * uSh * uShT, col * 1.03 * uLitT, lit);
        float fr = 1.0 - max(dot(Nn, normalize(vViewPosition)), 0.0); outgoingLight *= 1.0 - uEdge * smoothstep(0.3, 0.88, fr); outgoingLight += vec3(1.0, 0.98, 0.92) * smoothstep(0.8, 0.85, fr) * (1.0 - smoothstep(0.9, 0.95, fr)) * smoothstep(0.1, 0.5, d) * uRim * 1.3; outgoingLight += col * 0.09 * smoothstep(0.55, 0.95, d); }   // soft sheen on the lit side   // thin painted highlight line inside the lit edge
      #include <opaque_fragment>`); };
  return m; }
const P = { hip: 0.39, legR: 0.0145, armR: 0.0135, shY: 0.62, shX: 0.108, headY: 0.775, hr: 0.15 };
function seg(r, mat) { const m = new THREE.Mesh(UNIT_CYL, mat); m.castShadow = true; m.userData.r = r; scene.add(m); return m; }
function place(m, a, b) { _d.subVectors(b, a); const L = _d.length(); m.position.copy(a).addScaledVector(_d, 0.5); m.quaternion.setFromUnitVectors(_up, _d.normalize()); m.scale.set(m.userData.r, L, m.userData.r); }
function ik(S, Tg, a, b, pole) { const d = V3().subVectors(Tg, S); let L = d.length(); const dir = d.clone().normalize(); L = clamp(L, Math.abs(a - b) + 1e-3, a + b - 1e-3); const x = (a * a - b * b + L * L) / (2 * L), h = Math.sqrt(Math.max(0, a * a - x * x)); const p = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize(); return { mid: S.clone().addScaledVector(dir, x).addScaledVector(p, h), end: S.clone().addScaledVector(dir, L) }; }

// ---------------------------------------------------------------- face (drawn on the head texture; front = lon 0)
function drawFace(c, p) { const g = c.getContext('2d'), w = c.width, h = c.height, D = w / 360; const X = (lon) => (0.25 + lon / 360) * w, Y = (lat) => h / 2 - lat * D;
  g.fillStyle = SKIN; g.fillRect(0, 0, w, h);
  const rr = rng(77); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${rr() > 0.5 ? '255,250,235' : '150,120,90'},0.03)`; g.beginPath(); g.arc(rr() * w, rr() * h, 1 + rr() * 4, 0, 7); g.fill(); }   // paper grain
  { const hl = HAIRLINE;
    for (const sh of [-w, 0, w]) { g.save(); g.translate(sh, 0); g.beginPath(); g.moveTo(X(-180), Y(90)); for (let a = -180; a <= 180; a += 2) g.lineTo(X(a), Y(hl(a))); g.lineTo(X(180), Y(90)); g.closePath();
      g.fillStyle = '#5a3620'; g.fill(); g.save(); g.clip(); { const hg = g.createLinearGradient(0, Y(88), 0, Y(0)); hg.addColorStop(0, 'rgba(255,215,160,0.10)'); hg.addColorStop(0.45, 'rgba(255,215,160,0.22)'); hg.addColorStop(0.75, 'rgba(40,20,10,0.0)'); hg.addColorStop(1, 'rgba(30,14,6,0.45)'); g.fillStyle = hg; g.fillRect(0, Y(90), w, Y(0) - Y(90)); }   // v15 hair: sheen band on top, darker toward the hairline g.strokeStyle = 'rgba(215,155,95,0.55)'; g.lineWidth = 3.4 * D; for (let a = -170; a < 180; a += 26) { g.beginPath(); g.moveTo(X(a), Y(88)); g.quadraticCurveTo(X(a + 10), Y(60), X(a - 4), Y(hl(a - 4) + 6)); g.stroke(); } g.restore();
      g.save(); g.beginPath(); g.moveTo(X(-180), Y(90)); for (let a = -180; a <= 180; a += 2) g.lineTo(X(a), Y(hl(a))); g.lineTo(X(180), Y(90)); g.closePath(); g.clip();
      g.strokeStyle = 'rgba(40,22,12,0.85)'; g.lineWidth = 1.6 * D; g.beginPath(); g.moveTo(X(24), Y(hl(24) - 1)); g.quadraticCurveTo(X(19), Y(60), X(8), Y(86)); g.stroke();   // hair part
      g.strokeStyle = 'rgba(235,180,120,0.45)'; g.lineWidth = 2.4 * D; g.beginPath(); g.moveTo(X(30), Y(hl(30) + 2)); g.quadraticCurveTo(X(27), Y(58), X(18), Y(84)); g.stroke(); g.restore();
      g.strokeStyle = 'rgba(150,85,55,0.17)'; g.lineWidth = 8 * D; g.beginPath(); for (let a = -180; a <= 180; a += 2) { const x = X(a), y = Y(hl(a) - 4.5); a === -180 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();   // soft shadow the hair casts on the forehead
      g.strokeStyle = INKC; g.lineWidth = 2.6 * D; g.lineJoin = 'round'; g.beginPath(); for (let a = -180; a <= 180; a += 2) { const x = X(a), y = Y(hl(a)); a === -180 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); g.restore(); } }
  { const gr = g.createLinearGradient(0, Y(-15), 0, Y(-75)); gr.addColorStop(0, 'rgba(240,160,130,0)'); gr.addColorStop(1, 'rgba(200,190,200,0.16)'); g.fillStyle = gr; g.fillRect(0, Y(-15), w, Y(-90) - Y(-15)); }   // warm lower face (refs)
  if (p.blush) { g.fillStyle = `rgba(235,120,110,${0.35 * p.blush})`; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(X(s * 27), Y(-8), 7 * D, 3.5 * D, 0, 0, 7); g.fill(); } }
  g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = INKC; const LW = 2.3 * D;
  if (g._st) g.stroke = g._st;
  const FEAT = '#3a2b24';   // features: dark warm brown (refs), not pure black
  // brush stroke: filled tapered shape along a cubic (thick middle, thin ends) = drawn, not vector
  const brush = (x0, y0, c1x, c1y, c2x, c2y, x1, y1, W, endK = 0.18, bias = 0) => { const N = 28, Lp = [], Rp = [];
    for (let i = 0; i <= N; i++) { const t = i / N, u = 1 - t; const x = u * u * u * x0 + 3 * u * u * t * c1x + 3 * u * t * t * c2x + t * t * t * x1, y = u * u * u * y0 + 3 * u * u * t * c1y + 3 * u * t * t * c2y + t * t * t * y1;
      const dx = 3 * u * u * (c1x - x0) + 6 * u * t * (c2x - c1x) + 3 * t * t * (x1 - c2x), dy = 3 * u * u * (c1y - y0) + 6 * u * t * (c2y - c1y) + 3 * t * t * (y1 - c2y), l = Math.hypot(dx, dy) || 1;
      const tt = clamp(t + bias * (0.5 - Math.abs(t - 0.5))), wv = (W / 2) * (endK + (1 - endK) * Math.pow(Math.sin(Math.PI * tt), 0.55)); Lp.push([x - (dy / l) * wv, y + (dx / l) * wv]); Rp.push([x + (dy / l) * wv, y - (dx / l) * wv]); }
    g.beginPath(); Lp.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); for (let i = Rp.length - 1; i >= 0; i--) g.lineTo(Rp[i][0], Rp[i][1]); g.closePath(); g.fill(); };
  const bq = (x0, y0, cx, cy, x1, y1, W, k, b) => brush(x0, y0, x0 + (2 / 3) * (cx - x0), y0 + (2 / 3) * (cy - y0), x1 + (2 / 3) * (cx - x1), y1 + (2 / 3) * (cy - y1), x1, y1, W, k, b);
  const EX = p.ex ?? 20.5, EY = 1 + (p.eyY || 0), es = p.es || 1;   // v16: wider-set eyes (Rick ~±0.27 head width)
  for (const s of [-1, 1]) { const cx = X(s * EX + (p.lx || 0) * 0.3), cy = Y(EY), lid = clamp((p.lid ?? 0.3) + (s < 0 ? p.lidR || 0 : p.lidL || 0)); g.fillStyle = FEAT;
    if (p.eye === 'arc') { bq(cx - 5.8 * D, cy + 1.5 * D, cx, cy - 6.5 * D, cx + 5.8 * D, cy + 1.5 * D, 2.6 * D, 0.25); continue; }
    if (p.eye === 'shut') { bq(cx - s * 5.5 * D, cy - 3.8 * D, cx + s * 1 * D, cy - 1 * D, cx + s * 4 * D, cy, 2.4 * D, 0.3); bq(cx + s * 4 * D, cy, cx + s * 1 * D, cy + 1 * D, cx - s * 5.5 * D, cy + 3.8 * D, 2.4 * D, 0.3); continue; }
    if (p.eye === 'round') { const r = 7.6 * D * es; g.fillStyle = '#fbf8f0'; g.beginPath(); g.ellipse(cx, cy, r * 0.88, r, 0, 0, 7); g.fill(); g.strokeStyle = FEAT; g.lineWidth = 1.9 * D; g.stroke();
      g.fillStyle = FEAT; g.beginPath(); g.ellipse(cx + (p.lx || 0) * D, cy - (p.ly || 0) * D, 2.3 * D * (p.pup || 1), 2.7 * D * (p.pup || 1), 0, 0, 7); g.fill(); continue; }
    // default (refs): solid tall oval, NO outline, NO catchlight; a flat lid stroke wider than the eye cuts its top
    const rx = 5.3 * D * es, ry = 7.0 * D * es, ox = (p.lx || 0) * 0.5 * D, oy = -(p.ly || 0) * 0.5 * D, tl = s * (p.lidTilt || 0) * D;
    const ly = cy + oy - ry + 2 * ry * lid;
    g.save(); g.beginPath(); g.moveTo(cx - rx * 3, ly - tl - 0.3 * D); g.lineTo(cx + rx * 3, ly + tl - 0.3 * D); g.lineTo(cx + rx * 3, cy + ry * 3); g.lineTo(cx - rx * 3, cy + ry * 3); g.closePath(); g.clip();
    { const eg = g.createLinearGradient(0, cy + oy - ry, 0, cy + oy + ry); eg.addColorStop(0, '#2c2626'); eg.addColorStop(1, '#6a6468'); g.fillStyle = eg; } g.beginPath(); g.ellipse(cx + ox, cy + oy, rx, ry, 0, 0, 7); g.fill(); g.fillStyle = FEAT; g.restore();   // v15: bigger, soft grey-gradient pupils (refs)
    if (lid > 0.02) bq(cx - rx * 2.0, ly - tl * 1.6 + 0.3 * D, cx, ly - 0.7 * D, cx + rx * 1.9, ly + tl * 1.6 - 0.1 * D, 4.4 * D, 0.4); }
  // brows: tapered brush strokes, thick in the middle, gentle arch, slightly uneven by default
  g.fillStyle = FEAT;
  for (const s of [-1, 1]) { const add = (s < 0 ? p.bR || 0 : p.bL || 0) + (s > 0 ? 1.4 : 0); const by = EY + 12.5 + (p.bY || 0) + add; const iy = by + (p.bIn || 0), oy = by + (p.bOut || 0);
    bq(X(s * 7.5), Y(iy), X(s * 15.5), Y((iy + oy) / 2 + 1.8), X(s * 25.5), Y(oy - 0.6), 4.6 * D, 0.25, s * 0.15); }
  // mouth (small, slightly off-centre)
  const mx = X(1.5 + (p.mX || 0)), my = Y(-14.5 + (p.mY || 0)), mw = (p.mw || 4.5) * D * 1.1, sm = p.smile || 0; g.lineWidth = LW; const m = p.mouth || 'line'; const mo = (p.mo || 5) * 1.3;
  if (m === 'line') { g.fillStyle = FEAT; bq(mx - mw, my - sm * 2 * D, mx, my + sm * 3.5 * D - 0.4 * D, mx + mw, my - sm * 2 * D, 2.9 * D, 0.2); }
  else if (m === 'smirk') { g.fillStyle = FEAT; bq(mx - mw * 1.0, my + 0.2 * D, mx + mw * 0.2, my + 3.6 * D, mx + mw * 1.05, my - 2.6 * D, 2.7 * D, 0.15, -0.35); g.beginPath(); g.ellipse(mx + mw * 1.1, my - 2.4 * D, 1.4 * D, 1.1 * D, 0.5, 0, 7); g.fill(); }
  else if (m === 'grin' || m === 'O' || m === 'shout' || m === 'scream') {   // open mouth = ONE closed shape: dark inside, teeth + tongue clipped inside, then its outline
    const M = new Path2D(), W = m === 'O' ? mw * 0.75 : mw * 1.7, H = (m === 'O' ? 1.15 : 1) * mo * D;
    if (m === 'grin') { M.moveTo(mx - W, my - 1 * D); M.quadraticCurveTo(mx, my + 0.6 * D, mx + W, my - 1 * D); M.bezierCurveTo(mx + W * 0.9, my + H * 0.9, mx + W * 0.35, my + H * 1.15, mx, my + H * 1.15); M.bezierCurveTo(mx - W * 0.35, my + H * 1.15, mx - W * 0.9, my + H * 0.9, mx - W, my - 1 * D); }
    else if (m === 'O') M.ellipse(mx, my + H * 0.45, W, H, 0, 0, 7);
    else if (m === 'scream') { const w = W * 0.62, H2 = H * 1.15; M.moveTo(mx - w, my + H2 * 0.3); M.bezierCurveTo(mx - w * 0.75, my - H2 * 0.3, mx + w * 0.75, my - H2 * 0.3, mx + w, my + H2 * 0.3); M.bezierCurveTo(mx + w * 1.12, my + H2 * 1.35, mx - w * 1.12, my + H2 * 1.35, mx - w, my + H2 * 0.3); }   // scared yell: tall rounded O, corners pulled down
    else { M.moveTo(mx - W, my); M.quadraticCurveTo(mx, my - 2.5 * D, mx + W, my); M.bezierCurveTo(mx + W * 0.9, my + H, mx + W * 0.4, my + H * 1.2, mx, my + H * 1.2); M.bezierCurveTo(mx - W * 0.4, my + H * 1.2, mx - W * 0.9, my + H, mx - W, my); }
    M.closePath(); g.fillStyle = '#3a1210'; g.fill(M); g.save(); g.clip(M);
    if (m !== 'O' && m !== 'scream') { g.fillStyle = '#f7f2e8'; g.fillRect(mx - W * 1.2, my - 4 * D, W * 2.4, 4 * D + H * 0.32); g.strokeStyle = INKC; g.lineWidth = LW * 0.55; g.beginPath(); g.moveTo(mx - W, my + H * 0.32); g.lineTo(mx + W, my + H * 0.32); g.stroke(); }
    g.fillStyle = '#d9666e'; g.beginPath(); g.ellipse(mx, my + H * (m === 'O' ? 1.3 : 1.2), W * 0.62, H * 0.42, 0, 0, 7); g.fill(); g.restore();
    g.strokeStyle = INKC; g.lineWidth = LW; g.stroke(M); }
  else if (m === 'teeth') { const tw = mw * 1.4, th = 4.6 * D, ty = my - th / 2; g.fillStyle = '#f6f1e6'; g.beginPath(); g.roundRect(mx - tw, ty, tw * 2, th * 1.3, 1.5 * D); g.fill(); g.lineWidth = LW * 0.9; g.stroke();
    g.lineWidth = LW * 0.5; g.beginPath(); g.moveTo(mx - tw, ty + th * 0.65); g.lineTo(mx + tw, ty + th * 0.65); for (let k = -2; k <= 2; k++) { g.moveTo(mx + k * tw * 0.36, ty); g.lineTo(mx + k * tw * 0.36, ty + th * 1.3); } g.stroke(); }
  else if (m === 'wob') { g.fillStyle = FEAT; const pts = []; for (let k = 0; k <= 6; k++) pts.push([mx - mw + (2 * mw * k) / 6, my + (k % 2 ? -1.3 : 1.3) * D + 1 * D]); for (let k = 0; k < 6; k++) bq(pts[k][0], pts[k][1], (pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2, pts[k + 1][0], pts[k + 1][1], 2.0 * D, 0.55); }
  else if (m === 'frown') { g.fillStyle = FEAT; bq(mx - mw * 0.9, my + 2.5 * D, mx, my - 3.2 * D, mx + mw * 0.9, my + 2.5 * D, 2.8 * D, 0.2); }
  else if (m === 'squig') { g.fillStyle = FEAT; brush(mx - mw * 0.85, my, mx - mw * 0.3, my - 3.2 * D, mx + mw * 0.2, my + 3.2 * D, mx + mw * 0.85, my - 0.8 * D, 2.6 * D, 0.2); }
  if (p.sweat) { g.fillStyle = '#bfe6ff'; g.lineWidth = LW * 0.6; for (const [lx, ly, k] of [[-36, 22, 1], [36, 16, 0.75]]) { const sx = X(lx), sy = Y(ly); g.beginPath(); g.moveTo(sx, sy - 7 * D * k); g.quadraticCurveTo(sx + 4.5 * D * k, sy, sx, sy + 4 * D * k); g.quadraticCurveTo(sx - 4.5 * D * k, sy, sx, sy - 7 * D * k); g.fill(); g.stroke(); } }
  if (p.vein) { g.strokeStyle = '#b8323a'; g.lineWidth = 1.8 * D; const vx = X(-30), vy = Y(30); for (const a of [0, 1.57, 3.14, 4.71]) { g.beginPath(); g.arc(vx + Math.cos(a + 0.78) * 3.4 * D, vy + Math.sin(a + 0.78) * 3.4 * D, 2.3 * D, a + 2.2, a + 4.1); g.stroke(); } } }

// ---------------------------------------------------------------- head shape: tall-ish oval, fuller on top, slightly lopsided (hand-drawn feel)
const HAIRLINE = (() => { const T = [[0, 34], [30, 32], [60, 24], [90, 10], [125, -18], [180, -26]]; const base = (a) => { a = Math.abs(a); let i = 0; while (i < T.length - 2 && a > T[i + 1][0]) i++; let k = clamp((a - T[i][0]) / (T[i + 1][0] - T[i][0])); k = k * k * (3 - 2 * k); return lerp(T[i][1], T[i + 1][1], k); };
  return (a) => base(a) - 6 * Math.exp(-(((a + 30) / 28) ** 2)) + 3 * Math.exp(-(((a - 22) / 10) ** 2)); })();   // smooth bowl, part on his left   // side-swept fringe dips on his right (shared: texture + hair volume)
function headGeo(r) {   // refs: round dome on top, near-straight sides, broad flat-ish jaw with rounded corners; a bit wider than tall; slightly lopsided
  const g = new THREE.SphereGeometry(r, 72, 48), p = g.attributes.position, v = V3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i);
    { const lat = Math.asin(clamp(v.y / r, -1, 1)) * 180 / Math.PI; let lon = (Math.atan2(v.z, -v.x) / (2 * Math.PI) - 0.25) * 360; lon = ((lon + 540) % 360) - 180; const hk = clamp((lat - HAIRLINE(lon)) / 7); v.multiplyScalar(1 + 0.2 * hk * hk * (3 - 2 * hk)); }   // hair volume: the hair stands proud of the skull, one silhouette
    { const lat = Math.asin(clamp(v.y / v.length(), -1, 1)) * 180 / Math.PI; let w = lat > 0 ? lerp(1.0, 0.9, clamp(lat / 70)) : lerp(1.0, 1.1, clamp(-lat / 38)); v.x *= w; v.z *= 1 + (w - 1) * 0.6; }   // pear/apple face: narrower skull, wide cheeks + jaw low (refs)
    const rho = Math.hypot(v.x, v.z), y = v.y;
    if (y < 0) { const n = 2.3, c = rho / r, s2 = -y / r, f = 1 / Math.pow(Math.pow(c, n) + Math.pow(s2, n), 1 / n); const k = 1 + (f - 1) * 0.9; v.x *= k; v.z *= k; v.y *= k * 0.97; }   // squared-off lower half
    else { const c = rho / r, s2 = y / r, f = 1 / Math.pow(Math.pow(c, 2.0) + Math.pow(s2, 2.0), 1 / 2.0); v.x *= f; v.z *= f; v.y *= f; }      // fuller dome
    v.x *= 1.07 * (v.x > 0 ? 1.02 : 0.99); v.z *= 0.94; v.y *= 0.97; v.x += 0.02 * r * (v.y / r); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g; }
const hairT = tex(256, 256, (g, w, h) => { g.fillStyle = '#3a2517'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(150,100,60,0.55)'; g.lineWidth = 5; for (let k = 0; k < 7; k++) { g.beginPath(); g.moveTo(k * 38 + 8, 0); g.bezierCurveTo(k * 38 + 30, h * 0.3, k * 38 - 10, h * 0.6, k * 38 + 14, h); g.stroke(); } });
// ---------------------------------------------------------------- textures
const jacketT = tex(512, 512, (g, w, h) => { g.fillStyle = '#f2651c'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#23345a'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, h * 0.3); g.bezierCurveTo(w * 0.75, h * 0.36, w * 0.25, h * 0.36, 0, h * 0.3); g.closePath(); g.fill();   // navy yoke
  g.strokeStyle = '#16110d'; g.lineWidth = 7; g.beginPath(); g.moveTo(0, h * 0.3); g.bezierCurveTo(w * 0.25, h * 0.36, w * 0.75, h * 0.36, w, h * 0.3); g.stroke();                               // yoke seam
  g.fillStyle = '#f4f1ea'; g.fillRect(0, h * 0.84, w, h * 0.05);
  { const cs = g.createRadialGradient(w * 0.5, 0, 0, w * 0.5, 0, w * 0.2); cs.addColorStop(0, 'rgba(10,12,25,0.45)'); cs.addColorStop(1, 'rgba(10,12,25,0)'); g.fillStyle = cs; g.fillRect(0, 0, w, h * 0.3); }   // contact shadow under the chin                                                                                                                             // white hem band
  { const q = rng(8); for (let i = 0; i < 5000; i++) { g.fillStyle = q() > 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(60,20,0,0.06)'; g.fillRect(q() * w, q() * h, 2 + q() * 3, 1.5); } }   // v15 fabric weave
  g.strokeStyle = 'rgba(90,30,10,0.28)'; g.lineWidth = 5; g.lineCap = 'round'; for (const [x0, y0, x1, y1] of [[0.3, 0.62, 0.36, 0.8], [0.68, 0.6, 0.63, 0.79], [0.18, 0.45, 0.22, 0.6], [0.83, 0.47, 0.79, 0.62], [0.42, 0.7, 0.45, 0.82]]) { g.beginPath(); g.moveTo(x0 * w, y0 * h); g.quadraticCurveTo((x0 + x1) / 2 * w + 8, (y0 + y1) / 2 * h, x1 * w, y1 * h); g.stroke(); }   // soft cloth folds
  g.fillStyle = '#f4f1ea'; g.beginPath(); g.roundRect(w * 0.56, h * 0.42, w * 0.11, h * 0.06, 6); g.fill(); g.strokeStyle = '#16110d'; g.lineWidth = 4; g.stroke(); g.fillStyle = '#23345a'; g.fillRect(w * 0.575, h * 0.44, w * 0.075, h * 0.02);   // chest patch (ours)
  g.strokeStyle = '#16110d'; g.lineWidth = 5; g.beginPath(); g.moveTo(w * 0.5, h * 0.06); g.lineTo(w * 0.5, h * 0.95); g.stroke(); });                                                       // zip: one line
const curlT = tex(256, 256, (g, w, h) => { g.fillStyle = '#2a1c14'; g.fillRect(0, 0, w, h); const q = rng(3); g.strokeStyle = 'rgba(130,90,55,0.5)'; g.lineWidth = 3; for (let i = 0; i < 60; i++) { g.beginPath(); g.arc(q() * w, q() * h, 6 + q() * 8, q() * 3, q() * 3 + 2.5); g.stroke(); } });

// ---------------------------------------------------------------- build
function makeChar() { const C = { root: new THREE.Group(), body: new THREE.Group(), head: new THREE.Group() }; scene.add(C.root); C.root.add(C.body); C.body.add(C.head);
  // tiny bean torso (hip 0.36 -> shoulders 0.57)
  const prof = [[0.001, -0.005], [0.045, -0.003], [0.075, 0.01], [0.093, 0.035], [0.1, 0.075], [0.1, 0.12], [0.097, 0.17], [0.092, 0.215], [0.084, 0.25], [0.07, 0.278], [0.048, 0.297], [0.001, 0.31]].map(([r, y]) => new THREE.Vector2(r * 1.3, y * 1.13));
  C.jacketM = cel(0xffffff, window.TORSO_T || jacketT, [0.64, 0.56, 0.72], 0.45, 0.5) /* v16: deeper cel shadow = rounder body */; C.torso = ink(mesh(new THREE.LatheGeometry(prof, 48, Math.PI, Math.PI * 2), C.jacketM, 0, P.hip - 0.045, 0, C.body), 20); C.torso.scale.z = 0.7;
  { const col = ink(mesh(new THREE.TorusGeometry(0.068, 0.017, 12, 40), cel(0xffffff, window.TORSO_T || jacketT, [0.76, 0.7, 0.84], 0.4, 0.3), 0, P.hip - 0.045 + 0.335, 0.004, C.body), 6); col.rotation.x = Math.PI / 2 - 0.12; col.scale.set(1, 0.72, 1.25); }   // v15 collar ring under the head
  { const fm = cel(0x23345a, null, [0.7, 0.7, 0.85], 0.4, 0.2); for (const sd of [-1, 1]) { const f = ink(mesh(new THREE.BoxGeometry(0.06, 0.008, 0.045), fm, sd * 0.032, P.hip - 0.045 + 0.262, 0.078, C.body), 4); f.rotation.set(0.95, sd * 0.25, sd * 0.5); } }   // v15b polo-style collar flaps C.torso.rotation.z = 0.0;
  // no collar ring: the head sits straight on the body, overlapping its top (refs)
  // head: wide round, small neck
  C.fc = document.createElement('canvas'); C.fc.width = (window.FACE_RES||2048); C.fc.height = (window.FACE_RES||2048)/2; C.ft = new THREE.CanvasTexture(C.fc); C.ft.colorSpace = THREE.SRGBColorSpace; C.ft.anisotropy = 8;
  const skinM = cel(new THREE.Color(SKIN).getHex());
  C.head.position.set(0, P.headY, 0.018); const hr = P.hr;
  C.skull = ink(mesh(headGeo(hr), cel(0xffffff, C.ft, window.SKSH || [0.64, 0.62, 0.7], 0.5, window.SKED ?? 0.58) /* v16: Rick-like soft grey head turn (was 0.84 flat white) */, 0, 0, 0, C.head), 24);
  // no ears (refs have none)
  // short curls: a low cap of curls on top/back, clear forehead
  const hg = new THREE.Group(); hg.scale.set(0.97, 1.04, 0.95); C.head.add(hg); const hm = cel(0xffffff, hairT, [0.7, 0.62, 0.6], 0.3);
  { const t = new THREE.Mesh(new THREE.TorusGeometry(hr * 0.24, hr * 0.07, 12, 32, Math.PI * 1.55), hm); t.position.set(hr * 0.1, hr * 1.2, -hr * 0.05); t.rotation.set(0, 0.3, 0.4); hg.add(t); ink(t, 3.5); }   // one curl on top (ours)
  // stick limbs: orange sleeves, navy jeans; mitten hands; small white shoes
  const sleeveM = BLACK, jeansM = BLACK;
  C.seg = { uaL: seg(P.armR, sleeveM), faL: seg(P.armR, sleeveM), uaR: seg(P.armR, sleeveM), faR: seg(P.armR, sleeveM), thL: seg(P.legR, jeansM), shL: seg(P.legR, jeansM), thR: seg(P.legR, jeansM), shR: seg(P.legR, jeansM) };
  C.jt = {}; for (const k of ['shL', 'shR', 'elL', 'elR', 'knL', 'knR']) { const r = k[0] === 'k' ? P.legR : P.armR; C.jt[k] = mesh(new THREE.SphereGeometry(r * (k[0] === 's' && k[1] === 'h' ? 1.3 : 1), 10, 8), k[0] === 'k' ? jeansM : sleeveM, 0, 0, 0, scene); }
  C.hand = {}; C.shoe = {};
  for (const sd of ['L', 'R']) { const h = C.hand[sd] = new THREE.Group(); scene.add(h); mesh(new THREE.SphereGeometry(0.0175, 14, 10), BLACK, 0, 0, 0, h).scale.set(1, 1.2, 0.9);
    C.shoe[sd] = ink(mesh(new THREE.SphereGeometry(0.021, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), cel(0x2a2420, null, [0.6, 0.6, 0.66], 0.6)), 3); C.shoe[sd].scale.set(0.95, 0.85, 1.85); }
  C.nd = {}; C.last = ''; return C; }

// pose: { x,z,yaw, lean, roll, hp,hy,hrl, handL/handR (body-local targets), elbL/elbR (pole), bob }
function applyPose(C, Pz) { for (const k in C.seg) C.seg[k].visible = false; for (const k in C.jt) C.jt[k].visible = false; C.root.position.set(Pz.x || 0, Pz.y || 0, Pz.z || 0); C.root.scale.setScalar(Pz.s || 1); C.root.rotation.set(0, Pz.yaw || 0, 0); C.body.position.set(Pz.hipX ?? -0.012, Pz.bob || 0, 0); C.body.rotation.set(Pz.lean || 0, Pz.twist || 0, Pz.roll ?? 0.03, 'YXZ');
  C.body.updateMatrixWorld(true); // pivot body around hip: shift so lean rotates about hip height
  C.body.position.y += 0; C.head.rotation.set(Pz.hp || 0, Pz.hy || 0, Pz.hrl || 0, 'YXZ'); C.root.updateMatrixWorld(true);
  const K = Pz.s || 1; const toW = (v, o = C.body) => v.clone().applyMatrix4(o.matrixWorld); const rq = C.root.quaternion;
  for (const s of [-1, 1]) { const sd = s > 0 ? 'L' : 'R';
    const S = toW(V3(s * P.shX, P.shY, 0)); const tg = Pz['hand' + sd] ? V3(...Pz['hand' + sd]) : V3(s * 0.14, 0.36, 0.06); const Tg = toW(tg);
    const pole = V3(...(Pz['elb' + sd] || [s * 0.45, -0.5, -1.0])).applyQuaternion(rq).normalize(); const J = ik(S, Tg, 0.17 * K, 0.17 * K, pole);
    C.jt['sh' + sd].position.copy(S); C.jt['el' + sd].position.copy(J.mid); noodle(C, 'arm' + sd, S, J.mid, J.end, P.armR * K); place(C.seg['ua' + sd], S, J.mid); place(C.seg['fa' + sd], J.mid, J.end); const d2 = J.end.clone().sub(J.mid).normalize();
    C.hand[sd].position.copy(J.end).addScaledVector(d2, 0.012 * K); C.hand[sd].scale.setScalar(K); C.hand[sd].quaternion.setFromUnitVectors(_up, d2.clone().negate()).premultiply(new THREE.Quaternion()); C.hand[sd].lookAt(C.hand[sd].position.clone().add(d2)); C.hand[sd].rotateX(Math.PI / 2);
    const Hp = toW(V3(s * 0.035, P.hip + 0.01, 0)); const FO = Pz.feet || { L: [0.055, 0.03], R: [-0.03, -0.01] }; const F = V3(FO[sd][0] * K, (0.012 + ((Pz.footLift && Pz.footLift[sd]) || 0)) * K, FO[sd][1] * K).applyQuaternion(rq).add(C.root.position); if (Pz.fy !== undefined) F.y = Pz.fy + 0.012 * K;
    const LJ = ik(Hp, F, 0.193 * K, 0.193 * K, V3(0, 0.3, 1).applyQuaternion(rq).normalize()); C.jt['kn' + sd].position.copy(LJ.mid); noodle(C, 'leg' + sd, Hp, LJ.mid, LJ.end, P.legR * K); place(C.seg['th' + sd], Hp, LJ.mid); place(C.seg['sh' + sd], LJ.mid, LJ.end);
    C.shoe[sd].position.copy(LJ.end).add(V3(s * 0.006, -0.012, 0.018).multiplyScalar(K).applyQuaternion(rq)); C.shoe[sd].scale.set(0.95 * K, 0.85 * K, 1.85 * K); C.shoe[sd].quaternion.copy(rq).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, s * 0.42, 0))); } }
// noodle limbs: one smooth tube root -> softened joint -> tip (the refs' bendy line arms/legs)
function noodle(C, key, a, mid, b, r) { const st = a.clone().lerp(b, 0.5).lerp(mid, 0.75); const curve = new THREE.CatmullRomCurve3([a, st, b]); let m = C.nd[key];
  if (!m) { m = C.nd[key] = new THREE.Mesh(new THREE.BufferGeometry(), BLACK); m.castShadow = true; scene.add(m); }
  m.geometry.dispose(); const G = new THREE.TubeGeometry(curve, 24, r, 8, false), pa = G.attributes.position, v = V3();
  for (let j = 0; j <= 24; j++) { const u = j / 24, c = curve.getPointAt(u), k = 1.12 - 0.3 * u + 0.14 * Math.sin(u * 11 + key.length) + 0.08 * Math.sin(u * 27);   // pencil: uneven, tapering line
    for (let i = 0; i <= 8; i++) { const ix = j * 9 + i; v.fromBufferAttribute(pa, ix).sub(c).multiplyScalar(k).add(c); pa.setXYZ(ix, v.x, v.y, v.z); } }
  G.computeVertexNormals(); m.geometry = G; m.visible = C.root.visible; }
function setFace(C, f) { const key = JSON.stringify(f); if (key === C.last) return; C.last = key; drawFace(C.fc, f); C.ft.needsUpdate = true; }
try { BOOT('p70_post'); } catch (e) {}
// ---------------------------------------------------------------- post: depth ink edges + DOF + soft bloom + gentle grade
let NBF = null, comp, dof, HSAT, UNDERFX, INKU, PAINTU = null;
let FXN = qn('fx', 99), FXI = 0; const addP = (p) => { FXI++; try { BOOT('effect ' + FXI); } catch (e) {} if (FXI === 1 || FXI - 1 <= FXN) comp.addPass(p); };   // ?fx=N keeps only the first N effect passes (phone crash finder)
async function post() { const P = await import('postprocessing'); const { EffectComposer, RenderPass, EffectPass, BloomEffect, DepthOfFieldEffect, SMAAEffect, SMAAPreset, ToneMappingEffect, ToneMappingMode, BrightnessContrastEffect, HueSaturationEffect, VignetteEffect } = P;
  comp = new EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType }); addP(new RenderPass(scene, camera));
  dof = new DepthOfFieldEffect(camera, { worldFocusDistance: 10, worldFocusRange: 6, bokehScale: 1.2, resolutionScale: 0.5 });
  const frag = `uniform vec2 px; uniform float w; uniform vec2 nf;
    float lz(float d) { return (nf.x * nf.y) / ((nf.y - nf.x) * d - nf.y); }
    void mainImage(const in vec4 inputColor, const in vec2 uv, const in float depth, out vec4 outputColor) {
      float d0 = readDepth(uv); float z0 = abs(lz(d0)); float e = 0.0;
      for (int i = 0; i < 4; i++) { float a = float(i) * 0.785398; vec2 o = vec2(cos(a), sin(a)) * px * w; float da = readDepth(uv + o), db = readDepth(uv - o);
        float dd = abs(da + db - 2.0 * d0) * (nf.y - nf.x) / (nf.x * nf.y) * z0 * z0; e = max(e, smoothstep(0.006 * z0, 0.016 * z0, dd)); }
      if (d0 > 0.9999) e = 0.0; e *= 1.0 - smoothstep(14.0, 34.0, z0);
      outputColor = vec4(mix(inputColor.rgb, vec3(0.1, 0.085, 0.07), e * 0.92), inputColor.a); }`;
  INKU = new THREE.Uniform(qn('inkw', 4.5)); const INKFX = new P.Effect('InkEdge', frag, { attributes: P.EffectAttribute.DEPTH, uniforms: new Map([['px', new THREE.Uniform(new THREE.Vector2(1 / W, 1 / H))], ['w', INKU], ['nf', new THREE.Uniform(new THREE.Vector2(camera.near, camera.far))]]) });
  const ufrag = `uniform float uU, uT; void mainUv(inout vec2 uv) { uv += vec2(sin(uv.y * 38.0 + uT * 3.1), cos(uv.x * 26.0 + uT * 2.4)) * 0.0028 * uU; }
    void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) { vec3 c = inputColor.rgb; vec3 w = c * vec3(0.62, 0.9, 0.84) + vec3(0.01, 0.045, 0.04);
      float shafts = pow(max(0.0, sin((uv.x + uv.y * 0.35) * 22.0 + uT * 0.7) * sin((uv.x - uv.y * 0.2) * 9.0 - uT * 0.4)), 3.0) * smoothstep(0.35, 1.0, uv.y) * 0.12;
      w += vec3(0.75, 0.95, 0.9) * shafts; w *= mix(0.72, 1.12, smoothstep(0.0, 1.0, uv.y)); outputColor = vec4(mix(c, w, uU), inputColor.a); }`;
  UNDERFX = new P.Effect('Under', ufrag, { uniforms: new Map([['uU', new THREE.Uniform(0)], ['uT', new THREE.Uniform(0)]]) });
  addP(new EffectPass(camera, INKFX, dof));
  // PAINT pass (2026-12-08): Kuwahara filter = flat brush patches with crisp edges (painted, not CG). Depth-weighted: the character near the focus stays crisp (Rick look),
  // everything behind it turns into paint (Ghibli environment). Strength grows with distance; sky/clouds get it too.
  { const kf = `uniform vec2 px; uniform float fd; uniform float sp; uniform vec2 nf;
      float lz(float d) { return (nf.x * nf.y) / ((nf.y - nf.x) * d - nf.y); }
      void mainImage(const in vec4 inputColor, const in vec2 uv, const in float depth, out vec4 outputColor) {
        float z = depth > 0.9999 ? 1e4 : abs(lz(depth));
        float k = max(smoothstep(fd + 0.6, fd + 3.0, z), 1.0 - smoothstep(fd - 1.6, fd - 0.8, z)); if (k < 0.02) { outputColor = inputColor; return; }
        float s = sp * mix(0.6, 1.0, smoothstep(fd + 4.0, fd + 30.0, z)); vec3 m0 = vec3(0.), m1 = vec3(0.), m2 = vec3(0.), m3 = vec3(0.), s0 = vec3(0.), s1 = vec3(0.), s2 = vec3(0.), s3 = vec3(0.);
        for (int j = 0; j <= 3; j++) for (int i = 0; i <= 3; i++) { vec2 o = vec2(float(i), float(j)) * px * s;
          vec3 a = texture2D(inputBuffer, uv + vec2(-o.x, -o.y)).rgb, b = texture2D(inputBuffer, uv + vec2(o.x, -o.y)).rgb, c = texture2D(inputBuffer, uv + vec2(-o.x, o.y)).rgb, d = texture2D(inputBuffer, uv + o).rgb;
          m0 += a; s0 += a * a; m1 += b; s1 += b * b; m2 += c; s2 += c * c; m3 += d; s3 += d * d; }
        m0 /= 16.; m1 /= 16.; m2 /= 16.; m3 /= 16.; float v0 = dot(s0 / 16. - m0 * m0, vec3(1.)), v1 = dot(s1 / 16. - m1 * m1, vec3(1.)), v2 = dot(s2 / 16. - m2 * m2, vec3(1.)), v3 = dot(s3 / 16. - m3 * m3, vec3(1.));
        vec3 r = m0; float v = v0; if (v1 < v) { v = v1; r = m1; } if (v2 < v) { v = v2; r = m2; } if (v3 < v) { v = v3; r = m3; }
        outputColor = vec4(mix(inputColor.rgb, r, k), inputColor.a); }`;
    PAINTU = { fd: new THREE.Uniform(6), sp: new THREE.Uniform(qn('paint', 2.4) * W / 1080) };
    const PFX = new P.Effect('Paint', kf, { attributes: P.EffectAttribute.DEPTH | P.EffectAttribute.CONVOLUTION, uniforms: new Map([['px', new THREE.Uniform(new THREE.Vector2(1 / W, 1 / H))], ['fd', PAINTU.fd], ['sp', PAINTU.sp], ['nf', new THREE.Uniform(new THREE.Vector2(camera.near, camera.far))]]) });
    addP(new EffectPass(camera, PFX)); }
  // polish 2026-12-08: Rick-style soft FOREGROUND in its own pass (the DOF effect in the ink pass did not blur here)
  { const nf = `uniform vec2 px; uniform float fd; uniform float nbk; uniform vec2 nf;
      float lz(float d) { return (nf.x * nf.y) / ((nf.y - nf.x) * d - nf.y); }
      void mainImage(const in vec4 inputColor, const in vec2 uv, const in float depth, out vec4 outputColor) { float z = depth > 0.9999 ? 1e4 : abs(lz(depth));
        float nb = nbk > 50.0 ? 1.0 : (1.0 - smoothstep(fd * 0.6, fd * 0.88, z)) * nbk; if (nb < 0.02) { outputColor = inputColor; return; }
        vec3 acc = inputColor.rgb; float R = nb * 11.0; for (int i = 0; i < 12; i++) { float a = float(i) * 0.5236; vec2 d = vec2(cos(a), sin(a)) * px * R; acc += texture2D(inputBuffer, uv + d).rgb + texture2D(inputBuffer, uv + d * 0.5).rgb; }
        outputColor = vec4(nbk > 50.0 ? vec3(1.0, 0.0, 0.0) : acc / 25.0, inputColor.a); }`;
    const NB = new P.Effect('NearBlur', nf, { attributes: P.EffectAttribute.DEPTH | P.EffectAttribute.CONVOLUTION, uniforms: new Map([['px', new THREE.Uniform(new THREE.Vector2(1 / W * W / 540, 1 / H * H / 960))], ['fd', (NBF = new THREE.Uniform(6))], ['nbk', new THREE.Uniform(qn('nearblur', 1))], ['nf', new THREE.Uniform(new THREE.Vector2(camera.near, camera.far))]]) });
    addP(new EffectPass(camera, NB)); }
  // ---- camera extras (gate thread 2026-12-08), each its OWN EffectPass (effects merged into the ink pass never showed):
  // BGBlur = Rick's soft background: things behind the focus distance blur with depth; focus distance follows the subject the line names (baked camera = smooth focus pull).
  // MoBlur = light camera motion blur: reprojects every pixel with last frame's camera, smears along that path (half shutter, capped), only while the camera moves.
  // Night = moonlight grade: darks/mids go deep blue and less saturated, warm lamps/windows keep their colour (night that reads as night, not dusk).
  { const bf = `uniform vec2 px; uniform float fd; uniform float bk; uniform vec2 nf;
      float lz(float d) { return (nf.x * nf.y) / ((nf.y - nf.x) * d - nf.y); }
      void mainImage(const in vec4 inputColor, const in vec2 uv, const in float depth, out vec4 outputColor) { float z = depth > 0.9999 ? 1e4 : abs(lz(depth));
        float b = smoothstep(fd * 1.18, fd * 2.6, z) * bk; if (b < 0.03) { outputColor = inputColor; return; }
        vec3 acc = inputColor.rgb; float wsum = 1.0; float R = b * 9.0;
        for (int i = 0; i < 16; i++) { float a = float(i) * 2.39996; float r = sqrt(float(i) + 0.5) / 4.0; vec2 o = vec2(cos(a), sin(a)) * r * px * R; float dz = readDepth(uv + o); float zz = dz > 0.9999 ? 1e4 : abs(lz(dz));
          float w = smoothstep(fd * 1.05, fd * 1.4, zz); acc += texture2D(inputBuffer, uv + o).rgb * w; wsum += w; }
        outputColor = vec4(acc / wsum, inputColor.a); }`;
    const BG = new P.Effect('BGBlur', bf, { attributes: P.EffectAttribute.DEPTH | P.EffectAttribute.CONVOLUTION, uniforms: new Map([['px', new THREE.Uniform(new THREE.Vector2(1 / 540, 1 / 960))], ['fd', new THREE.Uniform(6)], ['bk', new THREE.Uniform(qn('bgblur', 1))], ['nf', new THREE.Uniform(new THREE.Vector2(camera.near, camera.far))]]) });
    const mf = `uniform mat4 ipm; uniform mat4 cw; uniform mat4 pvp; uniform float mk;
      void mainImage(const in vec4 inputColor, const in vec2 uv, const in float depth, out vec4 outputColor) { if (mk < 0.01) { outputColor = inputColor; return; }
        float d = min(depth, 0.99995); vec4 v = ipm * vec4(uv * 2.0 - 1.0, d * 2.0 - 1.0, 1.0); v /= v.w; vec4 w = cw * v; vec4 q = pvp * w; vec2 puv = q.xy / q.w * 0.5 + 0.5;
        vec2 vel = (uv - puv) * mk; float L = length(vel); if (L < 0.0008) { outputColor = inputColor; return; } if (L > 0.025) vel *= 0.025 / L;
        vec3 acc = vec3(0.0); for (int i = 0; i < 9; i++) { float k = float(i) / 8.0 - 0.5; acc += texture2D(inputBuffer, uv + vel * k).rgb; } outputColor = vec4(acc / 9.0, inputColor.a); }`;
    const MB = new P.Effect('MoBlur', mf, { attributes: P.EffectAttribute.DEPTH | P.EffectAttribute.CONVOLUTION, uniforms: new Map([['ipm', new THREE.Uniform(new THREE.Matrix4())], ['cw', new THREE.Uniform(new THREE.Matrix4())], ['pvp', new THREE.Uniform(new THREE.Matrix4())], ['mk', new THREE.Uniform(0)]]) });
    const ng = `uniform float nk; void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) { vec3 c = inputColor.rgb; if (nk < 0.01) { outputColor = inputColor; return; }
        float l = dot(c, vec3(0.299, 0.587, 0.114)); float warm = smoothstep(0.05, 0.3, c.r - c.b) * smoothstep(0.35, 0.75, l);
        vec3 moon = vec3(0.26, 0.38, 0.80) * pow(l, 1.9) * 0.85 * mix(1.0, 0.55, smoothstep(0.55, 1.0, uv.y)) * mix(0.6, 1.0, smoothstep(0.0, 0.25, uv.y)) + vec3(0.002, 0.005, 0.02); vec3 lamp = c * vec3(1.08, 0.95, 0.75);
        float sat = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b)); float face = smoothstep(0.93, 0.99, l) * (1.0 - smoothstep(0.08, 0.2, sat));
        vec3 r = mix(mix(moon, c * vec3(0.84, 0.9, 1.04), face), lamp, warm);   /* faces stay near-white (Rick), lamps/windows stay warm */ outputColor = vec4(mix(c, r, nk), inputColor.a); }`;
    const NG = new P.Effect('Night', ng, { uniforms: new Map([['nk', new THREE.Uniform(0)]]) });
    addP(new EffectPass(camera, BG)); addP(new EffectPass(camera, MB));
    window.CAMFX = { BG: BG.uniforms, MB: MB.uniforms, NG: NG.uniforms, NGFX: NG }; }
  if (!window.LITE) { const { N8AOPostPass } = await import('n8ao'); const ao = new N8AOPostPass(scene, camera, W, H); Object.assign(ao.configuration, { aoRadius: 0.5, distanceFalloff: 0.8, intensity: 2.4, color: new THREE.Color('#4a3524'), halfRes: true, aoSamples: 16, denoiseSamples: 8 }); addP(ao); }
  addP(new EffectPass(camera, new BloomEffect({ mipmapBlur: true, intensity: 0.35, luminanceThreshold: 0.92, luminanceSmoothing: 0.2, radius: 0.55 }), new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }), (HSAT = new HueSaturationEffect({ saturation: qn("sat",0.3) })), new BrightnessContrastEffect({ brightness: qn("bri",0.0), contrast: qn("con",0.3) }), new VignetteEffect({ offset: 0.5, darkness: 0.3 })));
  addP(new EffectPass(camera, window.CAMFX.NGFX));
  addP(new EffectPass(camera, new SMAAEffect({ preset: SMAAPreset.HIGH }))); }
try { BOOT('p92_app'); } catch (e) {}
// ================================================================ REEL APP driver (2026-12-08): plan (beats) -> placed people/props -> CAMKIT.auto camera -> frames
// World = ghibli meadow (p20) + v15 lead (p60). People are pre-placed (no walks); the CAMERA travels (camkit). Faces change only per beat (on-screen cause).
const APP = (window.APP = window.APP || {});
const LX = pathX(0) + 0.15, LZ = 0, S = 1.65; let LY = groundH(LX, LZ);
const LEAD = makeChar();
let FRIEND = null; const FX = LX + 1.25, FZ = LZ - 0.55;
const FACES = {   // v16 (Rick match): SOLID dark eyes with a flat lid by default (refs), bigger features; 'round' white eyes only for shock
  calm: { es: 1.2, lx: -1.5, ly: 0.5, lid: 0.38, bIn: 0.5, bOut: 0.8, bY: 0.4, mouth: 'line', smile: 0.25, mw: 4.6 },
  curious: { es: 1.25, lx: -2.2, ly: 1.2, lid: 0.12, bIn: 2.5, bOut: 0.5, bY: 1.2, mouth: 'line', smile: 0.15, mw: 4.0 },
  tension: { es: 1.15, lx: -2.6, ly: 0.4, lid: 0.32, lidTilt: 1.2, bIn: -2.0, bOut: 1.5, bY: 0.1, mouth: 'line', smile: -0.45, mw: 4.8 },
  shock: { eye: 'round', es: 1.35, pup: 0.75, lx: 0, ly: 0.5, lid: 0.0, bIn: 3.5, bOut: 3.0, bY: 2.5, mouth: 'scream', smile: -0.4, mw: 5.2, mo: 6.5 },
  relief: { eye: 'arc', bY: 1.2, mouth: 'grin', smile: 0.75, mw: 7.0, mo: 3.6 },
  sad: { es: 1.15, lx: -1, ly: -1.5, lid: 0.52, lidTilt: -1.4, bIn: 3.0, bOut: -1.0, bY: 0.6, mouth: 'line', smile: -0.6, mw: 3.8 },
};
const POSE0 = { x: LX, y: LY, z: LZ, yaw: 0.55, s: S, hy: -0.2, hp: -0.04, handL: [0.12, 0.42, 0.02], handR: [-0.13, 0.4, 0.03] };
const POSES = {   // simple held poses (no walks): which hand holds the prop, where the head points
  idle: { handL: [0.13, 0.38, 0.03], handR: [-0.13, 0.38, 0.03] },
  hold: { handR: [-0.06, 0.46, 0.16], elbR: [-1, -0.6, 0], hp: 0.12, hy: 0.05 },
  look: { hy: -0.45, hp: -0.12 },
  shock: { handL: [0.16, 0.56, 0.1], handR: [-0.16, 0.56, 0.1], lean: -0.06, hp: -0.1 },
  sad: { hp: 0.16, lean: 0.05, handL: [0.1, 0.34, 0.06], handR: [-0.1, 0.34, 0.06] },
};
// ---------------- props (generic small library; story keyword -> prop). Held props ride the right hand.
const PROPS = {};
function makeProp(kind) { const g = new THREE.Group(); scene.add(g); let held = true, h = 0.12;
  const add = (geo, col, px = 2.2, x = 0, y = 0, z = 0) => { const m = mesh(geo, toon(col, null, 0.06), x, y, z, g); ink(m, px); return m; };
  switch (kind) {
    case 'bottle': add(new THREE.CylinderGeometry(0.045, 0.05, 0.2, 20), 0x6fb7c9); add(new THREE.CylinderGeometry(0.018, 0.03, 0.07, 16), 0x6fb7c9, 2, 0, 0.13); h = 0.27; break;
    case 'phone': add(rbox(0.08, 0.15, 0.012, 0.01), 0x26303a); add(rbox(0.07, 0.13, 0.002, 0.006), 0x7fd0ff, 0, 0, 0, 0.007); h = 0.15; break;
    case 'paper': { const m = add(new THREE.PlaneGeometry(0.16, 0.21), 0xf4ecd8, 1.5); m.material.side = THREE.DoubleSide; h = 0.21; break; }
    case 'key': add(new THREE.TorusGeometry(0.03, 0.009, 8, 20), 0xe6b84a); add(rbox(0.012, 0.08, 0.008, 0.003), 0xe6b84a, 1.5, 0, -0.06); h = 0.12; break;
    case 'coin': { const m = add(new THREE.CylinderGeometry(0.04, 0.04, 0.008, 28), 0xf0c040); m.rotation.x = Math.PI / 2; h = 0.08; break; }
    case 'rock': add(rockGeo(0.3, rng(5)), 0x9b9184, 3); held = false; h = 0.45; break;
    case 'bag': add(rbox(0.42, 0.38, 0.22, 0.08), 0x8a5a36, 3, 0, 0.19); held = false; h = 0.45; break;
    case 'lamp': add(new THREE.CylinderGeometry(0.09, 0.11, 0.26, 20), 0xf7d35a, 2.5, 0, 0.13); add(new THREE.CylinderGeometry(0.11, 0.11, 0.03, 20), 0x3a2a1c, 2, 0, 0.28); held = false; h = 0.32; break;
    case 'ball': add(new THREE.SphereGeometry(0.16, 28, 18), 0xe8473d, 3, 0, 0.16); held = false; h = 0.32; break;
    default: add(rbox(0.5, 0.36, 0.38, 0.04), 0xb07c48, 3, 0, 0.18); held = false; h = 0.36; kind = 'box';   // box / chest / crate
  }
  g.userData = { kind, held, h }; if (!held) { const px = LX + 0.55, pz = LZ + 0.75; g.position.set(px, groundH(px, pz), pz); g.rotation.y = 0.4; } return g; }
// ---------------- threat: dark storm wall on the hills (weather words) or the big tree landmark
let STORM = null;
function makeStorm() { const t = tex(512, 512, (g, w, h) => { const r = rng(3); g.clearRect(0, 0, w, h); for (let i = 0; i < 70; i++) { const x = w * (0.1 + r() * 0.8), y = h * (0.35 + r() * 0.45), s = 40 + r() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, 'rgba(70,64,78,0.9)'); gr.addColorStop(1, 'rgba(70,64,78,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); } });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(220, 140), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, fog: false })); m.position.set(-30, 40, -160); scene.add(m); return m; }
// ---------------- subjects for camkit: {p centre, h height (m), face [fx,fz]}
const fwd = (yaw) => [Math.sin(yaw), Math.cos(yaw)];
function SUBJ(focus, beat) { const P = APP.prop, f = fwd(POSE0.yaw);
  switch (focus) {
    case 'face': return { p: [LX, LY + 1.32, LZ], h: 0.42, face: f };
    case 'prop': { const w = P.getWorldPosition(V3()); if (P.userData.held) return { p: [w.x, w.y + 0.12, w.z], h: 0.62, face: f };   /* held: frame hand + prop + chin (Rick insert), camera stays in front of the body */
      return { p: [w.x, w.y + P.userData.h / 2, w.z], h: Math.max(0.3, P.userData.h * 1.3), face: f }; }
    case 'friend': return FRIEND ? { p: [FX, groundH(FX, FZ) + 1.3, FZ], h: 0.45, face: fwd(-2.2) } : SUBJ('face');
    case 'two': return { p: [(LX + FX) / 2, LY + 1.0, (LZ + FZ) / 2], h: 1.2, face: f };
    case 'place': return { p: [LX - 2, LY + 2.5, LZ - 6], h: 7, face: f };
    case 'threat': return STORM ? { p: [LX - 9, LY + 7, LZ - 30], h: 12, face: [0.3, 1] } :   /* proxy point in front of the storm wall: keeps the lens inside the sky dome */
       { p: [-5.2, groundH(-5.2, -7) + 3, -7], h: 6, face: [0.4, 1] };
    default: return { p: [LX, LY + 0.82, LZ], h: S, face: f };
  } }
// ---------------- life layer: breathing, blinks, eye darts, one reaction pop per beat (only on reaction/shock/impact beats)
function blinkV(t) { const ph = (t * 0.31) % 1, k = (ph * 3.4) % 1; return k < 0.05 ? Math.sin((k / 0.05) * Math.PI) : 0; }
function popAt(k) { if (k < 0 || k > 1.0) return 0; if (k < 0.1) return Math.sin((k / 0.1) * Math.PI / 2); const u = k - 0.1; return Math.exp(-u / 0.17) * Math.cos(u * 2 * Math.PI / 0.55); }
function poseFor(beat) { if (!beat) return 'idle'; if (beat.mood === 'shock' || beat.type === 'impact') return 'shock'; if (beat.mood === 'sad') return 'sad'; if (APP.prop && APP.prop.userData.held && (beat.focus === 'prop' || beat.type === 'insert' || beat.type === 'cause')) return 'hold'; if (beat.type === 'threat' || beat.type === 'reveal') return 'look'; return 'idle'; }
const mixPose = (a, b, k) => { const o = Object.assign({}, a); for (const key in b) { const v = b[key], u = a[key]; o[key] = Array.isArray(v) ? v.map((x, i) => lerp(u ? u[i] : x, x, k)) : typeof v === 'number' ? lerp(u ?? 0, v, k) : v; } return o; };
function animate(t) { const B = APP.beats || [], i = Math.max(0, B.findIndex((b) => t >= b.t0 && t < b.t1)), b = B[i] || B[B.length - 1], pb = B[i - 1];
  const k = b ? sm((t - b.t0) / 0.35) : 1; const prevPose = Object.assign({}, POSE0, POSES.idle, POSES[poseFor(pb)]);
  const Pz = mixPose(prevPose, Object.assign({}, POSE0, POSES.idle, POSES[poseFor(b)]), k);
  const pop = b && (b.type === 'reaction' || b.type === 'impact' || b.mood === 'shock') ? popAt(t - b.t0 - 0.05) : 0;
  Pz.hp = (Pz.hp || 0) - pop * 0.07 + Math.sin(t * 0.9) * 0.012; Pz.hy = (Pz.hy || 0) + Math.sin(t * 0.37 + 1) * 0.03; Pz.bob = Math.sin(t * 1.3) * 0.004 + pop * 0.012;
  applyPose(LEAD, Pz); if (LEAD.torso) { const br = 1 + 0.012 * Math.sin(t * 1.57); LEAD.torso.scale.y = br; }
  const face = Object.assign({}, FACES[(b && b.mood) || 'calm'] || FACES.calm); const dart = Math.floor(t / 2.6); face.lx = (face.lx || 0) + (hash2(dart, 3) - 0.5) * 1.2; face.ly = (face.ly || 0) + (hash2(dart, 7) - 0.5) * 0.6;
  face.lid = Math.max(face.lid ?? 0.3, blinkV(t)); if (face.lid > 0.9) face.eye = 'shut'; setFace(LEAD, face);
  if (FRIEND) { applyPose(FRIEND, { x: FX, y: groundH(FX, FZ), z: FZ, yaw: -2.2, s: S * 0.97, hy: 0.15 + Math.sin(t * 0.3) * 0.03, hp: Math.sin(t * 0.8) * 0.01, bob: Math.sin(t * 1.2 + 2) * 0.004 }); setFace(FRIEND, Object.assign({}, FACES[b && b.focus === 'friend' ? b.mood || 'calm' : 'calm'], { lid: Math.max(0.2, blinkV(t + 1.3)) })); }
  const P = APP.prop; if (P && P.userData.held) { const pose = poseFor(b); P.visible = true; if (pose === 'hold') { P.position.copy(LEAD.hand.R.position).add(V3(0, 0.05, 0.03)); P.rotation.set(-0.3, 0.55, 0); } else { P.position.copy(LEAD.hand.R.position).add(V3(0, -0.02, 0.03)); P.rotation.set(0.2, 0.55, 0.3); } }
  if (STORM) STORM.position.x = -30 + t * 0.8; if (WATERU) WATERU.uT.value = t; }
function focusP(c) { const B = APP.beats || []; const b = B.find((x) => APP.t >= x.t0 && APP.t < x.t1) || B[B.length - 1]; const sb = b ? SUBJ(b.focus === 'place' || b.focus === 'threat' ? 'lead' : b.focus) : null; return sb ? V3(...sb.p) : V3(...c.look); }
// ---------------- frame(t): camera from camkit + sun/shadow/DOF follow
function shoot(t) { const c = APP.cam.at(t); { const dx = c.pos[0] - LX, dy = c.pos[1] - LY, dz = c.pos[2] - LZ, d = Math.hypot(dx, dy, dz); if (d > 120) c.pos = [LX + dx * 120 / d, LY + dy * 120 / d, LZ + dz * 120 / d]; }
  { /* never inside a person: push the lens out of a 0.5 m cylinder round the lead (and friend) */ for (const [px, pz] of [[LX, LZ]].concat(FRIEND ? [[FX, FZ]] : [])) { const dx = c.pos[0] - px, dz = c.pos[2] - pz, d = Math.hypot(dx, dz); if (d < 0.5 && c.pos[1] < LY + S * 1.05) { const k = 0.5 / Math.max(d, 1e-3); c.pos = [px + dx * k, c.pos[1], pz + dz * k]; } } } camera.position.set(...c.pos); camera.fov = c.fov; camera.updateProjectionMatrix(); camera.lookAt(V3(...c.look)); camera.updateMatrixWorld(true);
  camera.matrixWorldInverse.copy(camera.matrixWorld).invert(); UL.value.copy(SUN_DIR).transformDirection(camera.matrixWorldInverse); for (const cl of CLOUDS) cl.quaternion.copy(camera.quaternion);
  const L = V3(...c.look), fc = L.clone().lerp(camera.position, 0.5); SUN.position.copy(fc).addScaledVector(SUN_DIR, 80); SUN.target.position.copy(fc); SUN.target.updateMatrixWorld();
  const sc = SUN.shadow.camera, R = clamp(camera.position.distanceTo(L) * 1.2, 6, 40); sc.left = -R; sc.right = R; sc.top = R; sc.bottom = -R; sc.near = 1; sc.far = 260; sc.updateProjectionMatrix();
  const fd = camera.position.distanceTo(L); if (dof) { dof.cocMaterial.worldFocusDistance = fd; dof.cocMaterial.worldFocusRange = Math.max(window.DOFK ? 0.6 : 1.5, fd * (window.DOFK || 1.2)); dof.bokehScale = window.NODOF ? 0 : (window.DOFK ? qn('bokeh', 3.6) : 1.0)   /* polish (Rick FG/BG clearly soft) 2026-12-08: DOF on in every quality (the pass ran anyway; Rick always has it) */; }
  if (PAINTU) PAINTU.fd.value = camera.position.distanceTo(focusP(c));
  if (INKU) INKU.value = qn('ink', 1.5); }
APP.render = (t) => { APP.t = t; animate(t); shoot(t); comp ? comp.render() : renderer.render(scene, camera); };
// ---------------- load a plan: [{text,type,focus,mood,prop,t0,t1}] -> camera. Returns check() result.
APP.load = (plan, opt = {}) => {
  buildWorld(plan.world || {}); LY = groundH(LX, LZ); POSE0.y = LY;
  if (!APP.prop || APP.prop.userData.kind !== (plan.prop || 'box')) { if (APP.prop) scene.remove(APP.prop); APP.prop = makeProp(plan.prop || 'box'); }
  if (plan.friend && plan.beats.some((b) => b.focus === 'two' || b.focus === 'friend' || b.type === 'dialogue') && !FRIEND) { window.TORSO_T = tex(512, 512, (g, w, h) => { g.fillStyle = '#2f8f9d'; g.fillRect(0, 0, w, h); }); FRIEND = makeChar(); delete window.TORSO_T; }
  if (plan.storm && !STORM) STORM = makeStorm(); if (STORM) STORM.visible = !!plan.storm;
  if (!APP.prop.userData.held) { const px = LX + 0.55, pz = LZ + 0.75; APP.prop.position.y = groundH(px, pz); }
  APP.beats = plan.beats; animate(0);
  const kplan = plan.beats.map((b) => ({ t0: b.t0, t1: b.t1, type: b.type, mood: ['calm', 'curious', 'tension', 'shock', 'relief'].includes(b.mood) ? b.mood : undefined, recipe: b.recipe, subject: SUBJ(b.focus, b), word: b.text }));
  const A = CAMKIT.auto(kplan, { scores: opt.scores || {}, seed: opt.seed || 7, ground: (x, z) => groundH(x, z) });
  APP.cam = A.cam; plan.beats.forEach((b) => { const cb = A.cam.beats.find((x) => Math.abs(x.t0 - b.t0) < 1e-3); b.recipeUsed = cb ? cb.rec.id : b.recipe; }); APP.dur = plan.beats[plan.beats.length - 1].t1; return A.res; };
try { BOOT("picture effects"); } catch (e) {}
APP.ready = post().then(() => { try { BOOT("characters + kits"); } catch (e) {} window.__appReady = true; window.dispatchEvent(new Event('app-ready')); });
// ---------------- world-kit still hook (2026-12-08): APP.still(world cfg, cam pos, look, fov, lead visible) -> one frame. Used by kit scoring stills.
APP.prep = (cfg = {}) => Promise.all([loadNat(), loadSky(cfg.time || 'day'), cfg.houses ? loadVil() : null]);   // call before any outdoor APP.still/APP.load (assets are lazy since 2026-12-09)
APP.still = (cfg, pos, look, fov = 40, lead = true) => { buildWorld(cfg); LY = groundH(LX, LZ); POSE0.y = LY; APP.beats = [{ t0: 0, t1: 9, type: 'place', focus: 'lead', mood: 'calm' }];
  APP.dbg = { scene, camera, WG, renderer }; if (STORM) STORM.visible = !!cfg.storm; if (FRIEND) FRIEND.root.visible = false; LEAD.root.visible = lead; APP.cam = { at: () => ({ pos: pos.slice(), look: look.slice(), fov }) }; APP.render(0.5); };
// ---- TEST (2026-12-08, person asked for a side-by-side): our head on the CC0 Quaternius mannequin body (UAL1), ?body=man
if (qn('body', 0)) { const g = await new GLTFLoader().loadAsync('vendor/anim/UAL1_Standard.glb'); const man = g.scene; let neck = null, headB = null, skin = null;
  man.traverse((o) => { if (o.isBone && o.name === 'neck_01') neck = o; if (o.isBone && o.name === 'Head') headB = o; if (o.isSkinnedMesh) { skin = o; o.castShadow = true; o.receiveShadow = true; } });
  const mat = new THREE.MeshToonMaterial({ gradientMap: GR, color: 0xffffff }); mat.onBeforeCompile = (sh) => { sh.vertexShader = 'varying vec3 vOP;\n' + sh.vertexShader.replace('#include <project_vertex>', 'vOP = transformed;\n#include <project_vertex>');
    sh.fragmentShader = 'varying vec3 vOP;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n vec3 jk = vec3(0.95,0.42,0.16), jn = vec3(0.16,0.22,0.42), sk = vec3(0.96,0.94,0.90), sh2 = vec3(0.95,0.95,0.97); vec3 cc = vOP.y > 0.93 ? jk : (vOP.y > 0.09 ? jn : sh2); if (abs(vOP.x) > 0.68) cc = sk; if (vOP.y > 1.5 && abs(vOP.x) < 0.2) cc = jk; diffuseColor.rgb *= cc;'); };
  man.traverse((o) => { if (o.isMesh) o.material = mat; });
  const mix = new THREE.AnimationMixer(man), clip = g.animations.find((a) => a.name === 'Idle_Loop') || g.animations[0]; mix.clipAction(clip).play(); mix.setTime(qn('ct', 0.6));
  if (headB) headB.scale.setScalar(0.001); const hd = LEAD.head.clone(true); neck.add(hd); hd.position.set(0, qn('hoy', 0.17), qn('hoz', 0.01)); hd.rotation.set(0, 0, 0); hd.scale.setScalar(qn('hsc', 0.75));
  man.scale.setScalar(qn('msc', 0.92)); scene.add(man); APP.MAN = man;
  const st = APP.still; APP.still = (cfg, pos, look, fov = 40, lead = true) => { man.position.set(LX, groundH(LX, LZ), LZ); man.rotation.y = POSE0.yaw; man.visible = lead; mix.setTime(qn('ct', 0.6)); man.updateMatrixWorld(true); st(cfg, pos, look, fov, false); }; }
// ---- CHARACTER still hook (2026-12-08, lead vs Rick): APP.charStill(cfg, mood, pose, d, h, side°, lookDy, fov, t) -> camera placed relative to the lead's face
APP.charStill = (cfg, mood = 'calm', pose = 'idle', d = 1.1, h = 0, side = 20, ldy = -0.05, fov = 40, t = 0.5) => { APP.still(cfg, [0, 2, 5], [0, 1, 0], fov, true);
  const yaw = POSE0.yaw + side * Math.PI / 180, hy = LY + S * 0.8; const types = { shock: 'reaction' };
  APP.beats = [{ t0: 0, t1: 9, type: types[mood] || 'place', focus: 'lead', mood, pose }]; const pos = [LX + Math.sin(yaw) * d, hy + h, LZ + Math.cos(yaw) * d], look = [LX, hy + ldy, LZ];
  APP.cam = { at: () => ({ pos: pos.slice(), look: look.slice(), fov }) }; APP.render(t); };
// ---- STAGE test (2026-12-08, staging kit): lead INSIDE a set (market stall counter cuts the body), friend customer, job item, framed by STAGE.frame
try { BOOT("market props"); } catch (e) {}
let STAGESET = null; const loadStageSet = async () => STAGESET || (STAGESET = await (async () => { const L = new GLTFLoader(), out = {};
  const conv = (m) => Object.assign(new THREE.MeshToonMaterial({ map: shareTex(m.map), gradientMap: GR, color: 0xffffff }), {});
  for (const n of ['Stall_Empty', 'Crate_Wooden', 'Barrel_Apples', 'FarmCrate_Apple']) { try { const g = await L.loadAsync('vendor/props/fantasy/' + n + '.gltf'); g.scene.traverse((o) => { if (o.isMesh) { o.material = conv(o.material); if (o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; o.castShadow = o.receiveShadow = true; if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); } }); out[n] = g.scene; } catch (e) { console.log('miss', n); } }
  return out; })());   // lazy since 2026-12-09 (phone crash at startup)
function jobCap(C, col = 0x3c6e8f) { const g = new THREE.Group(); C.head.add(g); const m = cel(col, null, [0.6, 0.55, 0.7], 0.4, 0.4);
  const crown = ink(mesh(new THREE.SphereGeometry(0.152, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), m, 0, 0.045, 0, g), 10); crown.scale.set(1.04, 0.9, 1.04);
  const brim = ink(mesh(new THREE.CylinderGeometry(0.11, 0.12, 0.012, 32, 1, false, -1.2, 2.4), m, 0, 0.07, 0.06, g), 8); brim.scale.set(1.15, 1, 1.4); g.position.y = 0.06; return g; }
APP.stageStill = async (cfg, sh) => { await loadStageSet(); APP.still(cfg, [0, 2, 5], [0, 1, 0], 40, true); const yaw = POSE0.yaw;
  if (!APP._set) { APP._set = new THREE.Group(); scene.add(APP._set); const st = STAGESET.Stall_Empty.clone(); const bb = new THREE.Box3().setFromObject(st), sz = bb.getSize(V3());
    const k = qn('stallh', 2.4) / sz.y; st.scale.setScalar(k); st.position.y = -bb.min.y * k; const wrap = new THREE.Group(); wrap.add(st); { const pm = cel(0x9a6438, null, [0.62, 0.55, 0.62], 0.3, 0.3); const pz = sz.z * k * qn('panz', 0.32), pw = sz.x * k * 0.92, ph = qn('panh', 0.95); const pn = ink(mesh(new THREE.BoxGeometry(pw, ph, 0.04), pm, 0, ph / 2, pz, wrap), 4); for (let i = 1; i < 4; i++) { const ln = mesh(new THREE.BoxGeometry(pw * 0.98, 0.008, 0.045), cel(0x5a3a22), 0, ph * i / 4, pz, wrap); } }   /* solid front panel: the counter hides legs like Rick's counters */ APP._set.add(wrap); APP._stall = { wrap, sz: sz.clone().multiplyScalar(k) };
    for (const [n, x, z, r] of [['Barrel_Apples', 1.5, 0.4, 0.3], ['FarmCrate_Apple', -1.3, 0.6, -0.4], ['Crate_Wooden', -1.6, -0.3, 0.2]]) { const o = STAGESET[n] && STAGESET[n].clone(); if (!o) continue; const b2 = new THREE.Box3().setFromObject(o); o.scale.setScalar(0.7 / b2.getSize(V3()).y); APP._set.add(o); o.userData.p = [x, z, r]; }
    APP._cap = jobCap(LEAD); window.TORSO_T = tex(512, 512, (g, w, h) => { g.fillStyle = '#2f8f9d'; g.fillRect(0, 0, w, h); }); FRIEND = makeChar(); delete window.TORSO_T; }
  // stall: counter between lead and friend, front facing the friend; lead stands just behind it
  const fw = [Math.sin(yaw), Math.cos(yaw)]; const W2 = APP._stall.wrap; W2.position.set(LX + fw[0] * qn('stallz', 0.35), LY, LZ + fw[1] * qn('stallz', 0.35)); W2.rotation.y = yaw + qn('stallr', 0) ;
  APP._set.children.forEach((o) => { if (o.userData.p) { const [x, z, r] = o.userData.p; const c = Math.cos(yaw), s = Math.sin(yaw); const wx = LX + x * c + z * s, wz = LZ - x * s + z * c; o.position.set(wx, groundH(wx, wz), wz); o.rotation.y = yaw + r; } });
  const fd = 1.45, fx = LX + fw[0] * fd + Math.cos(yaw) * qn("flat", -0.5), fz = LZ + fw[1] * fd - Math.sin(yaw) * qn("flat", -0.5); FRIEND.root.visible = sh.friend !== false;
  APP.beats = [{ t0: 0, t1: 9, type: sh.mood === 'shock' ? 'reaction' : 'place', focus: 'lead', mood: sh.mood || 'calm', pose: sh.pose }];
  APP.render(sh.t || 0.5); applyPose(FRIEND, { x: fx, y: groundH(fx, fz), z: fz, yaw: yaw + Math.PI - 0.3, s: S * 0.97, hy: 0.05 }); setFace(FRIEND, Object.assign({}, FACES[sh.fmood || 'calm']));
  if (APP.prop) APP.prop.visible = false;
  scene.updateMatrixWorld(true); const hb = new THREE.Box3().setFromObject(LEAD.skull), H = hb.getCenter(V3()), hh = hb.max.y - hb.min.y;
  const f = STAGE.frame({ H: [H.x, H.y, H.z], hh, bearing: yaw + (sh.bear || 20) * Math.PI / 180, elev: sh.elev ?? 0.05, size: sh.size, x: sh.x, y: sh.y, fov: sh.fov || 40, aspect: renderer.domElement.width / renderer.domElement.height });
  APP.cam = { at: () => ({ pos: f.pos, look: f.look, fov: f.fov }) }; LEAD.root.visible = true; APP.render(sh.t || 0.5); applyPose(FRIEND, { x: fx, y: groundH(fx, fz), z: fz, yaw: yaw + Math.PI - 0.3, s: S * 0.97, hy: 0.05 }); setFace(FRIEND, Object.assign({}, FACES[sh.fmood || 'calm'])); (comp ? comp.render() : renderer.render(scene, camera)); return f; };
// ---- INTERIOR set (2026-12-08, "Rick frame in one go"): enclosed general-store room, warm practical lights, cluttered shelves, counter cuts the body
try { BOOT("shop props"); } catch (e) {}
const ROOMP = {}; let ROOMPP = null; const loadRoomP = () => ROOMPP || (ROOMPP = (async () => { const L = new GLTFLoader(), out = ROOMP; const conv = (m) => new THREE.MeshToonMaterial({ map: shareTex(m.map), gradientMap: GR, color: qn('ptint', 0xcccccc) });
  await Promise.all(['Bookcase_2', 'Shelf_Small_Bottles', 'Shelf_Simple', 'Cabinet', 'Workbench_Drawers', 'Lantern_Wall', 'Chandelier', 'Coin_Pile', 'Mug', 'CandleStick_Triple', 'Scroll_1', 'Peg_Rack', 'Rope_1', 'Barrel', 'Crate_Wooden', 'Pot_1', 'Vase_2', 'Book_Stack_1', 'Bag', 'Banner_1'].map((n) => L.loadAsync('vendor/props/fantasy/' + n + '.gltf').then((g) => { g.scene.traverse((o) => { if (o.isMesh) { o.material = conv(o.material); if (o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; o.castShadow = o.receiveShadow = true; if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); } }); out[n] = g.scene; }).catch(() => console.log('miss', n))));
  return out; })());   // lazy since 2026-12-09
function buildRoom() { const R = new THREE.Group(); scene.add(R); const yaw = POSE0.yaw, f = [Math.sin(yaw), Math.cos(yaw)], r = [Math.cos(yaw), -Math.sin(yaw)];
  const W = (x, z) => [LX + r[0] * x + f[0] * z, LZ + r[1] * x + f[1] * z]; const y0 = LY;
  const put = (n, x, z, h, ry = 0, y = 0, byW) => { const s0 = ROOMP[n]; if (!s0) return null; const o = s0.clone(), bb = new THREE.Box3().setFromObject(o), sz = bb.getSize(V3()); const k = byW ? byW / sz.x : h / sz.y; o.scale.setScalar(k); const g = new THREE.Group(); o.position.set(-(bb.min.x + sz.x / 2) * k, -bb.min.y * k, -(bb.min.z + sz.z / 2) * k); g.add(o); const [wx, wz] = W(x, z); g.position.set(wx, y0 + y, wz); g.rotation.y = yaw + ry; R.add(g); return g; };
  const plank = tex(512, 512, (g, w, h) => { g.fillStyle = '#7a4e2e'; g.fillRect(0, 0, w, h); const q = rng(5); for (let i = 0; i < 8; i++) { g.fillStyle = `hsl(${28 + q() * 8},${26 + q() * 10}%,${40 + q() * 10}%)`; g.fillRect(0, i * h / 8, w, h / 8 - 3); g.fillStyle = 'rgba(30,15,8,0.8)'; g.fillRect(0, (i + 1) * h / 8 - 3, w, 3); for (let k = 0; k < 30; k++) { g.strokeStyle = 'rgba(40,20,10,0.18)'; g.lineWidth = 1 + q() * 2; g.beginPath(); const yy = i * h / 8 + q() * h / 8; g.moveTo(q() * w, yy); g.lineTo(q() * w, yy + (q() - 0.5) * 4); g.stroke(); } } }, [3, 3]);
  const wallT = tex(512, 512, (g, w, h) => { g.fillStyle = window.WALLC || '#b9cda4'; g.fillRect(0, 0, w, h); const q = rng(9); for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${q() > 0.5 ? '255,250,225' : '60,70,50'},0.03)`; g.beginPath(); g.ellipse(q() * w, q() * h, 10 + q() * 40, 4 + q() * 14, q() * 3, 0, 7); g.fill(); }
    g.fillStyle = '#6b4126'; g.fillRect(0, h * 0.62, w, h * 0.38); for (let i = 0; i < 10; i++) { g.fillStyle = 'rgba(25,12,6,0.7)'; g.fillRect(i * w / 10, h * 0.62, 3, h * 0.38); } g.fillStyle = '#4a2a17'; g.fillRect(0, h * 0.6, w, h * 0.04); }, [2, 1]);
  const fl = mesh(new THREE.PlaneGeometry(9, 9), cel(0xffffff, plank, [0.7, 0.62, 0.66], 0, 0), 0, 0, 0, R); fl.rotation.x = -Math.PI / 2; { const [x, z] = W(0, 1.5); fl.position.set(x, y0 + 0.005, z); }
  const wall = (x, z, w, ry) => { const m = mesh(new THREE.PlaneGeometry(w, 3.2), cel(0xffffff, wallT, [0.72, 0.64, 0.66], 0, 0), 0, 0, 0, R); const [wx, wz] = W(x, z); m.position.set(wx, y0 + 1.6, wz); m.rotation.y = yaw + ry; return m; };
  wall(0, -1.35, 7, 0); wall(-3.0, 1.5, 7, Math.PI / 2); wall(3.0, 1.5, 7, -Math.PI / 2);
  for (const x of [-2.4, -0.8, 0.8, 2.4]) { const b = ink(mesh(new THREE.BoxGeometry(0.16, 0.2, 7), cel(0x7a5232), 0, 0, 0, R), 3); const [wx, wz] = W(x, 1.5); b.position.set(wx, y0 + 3.1, wz); b.rotation.y = yaw; }
  { const c = mesh(new THREE.PlaneGeometry(7, 7), cel(0xd9c7a6), 0, 0, 0, R); c.rotation.x = Math.PI / 2; const [wx, wz] = W(0, 1.5); c.position.set(wx, y0 + 3.2, wz); }
  // back wall clutter (behind the lead = soft blurred story texture), counter in front (cuts the body at the belly)
  put('Bookcase_2', -1.55, -1.1, 2.1); put('Shelf_Small_Bottles', 0.35, -1.2, 0, 0, 1.25, 1.3); put('Shelf_Simple', 0.35, -1.2, 0, 0, 0.55, 1.3); put('Cabinet', 1.75, -1.05, 1.25);
  put('Peg_Rack', -2.75, 0.9, 0, Math.PI / 2, 1.5, 0.9); put('Banner_1', -2.9, 0.4, 1.6, Math.PI / 2, 1.2); put('Barrel', 2.4, 0.0, 0.85); put('Crate_Wooden', -2.3, 0.3, 0.6); put('Crate_Wooden', -2.35, 0.25, 0.45, 0.4, 0.6); put('Bag', 2.0, 0.35, 0.5, 0.6);
  for (const [x, ry] of [[0.35, 0.03], [-1.5, 0.12], [1.75, -0.1]]) put('Pot_1', x, -1.15, 0.22, ry, 1.0); put('Vase_2', 1.75, -1.05, 0.35, 0, 1.25); put('Book_Stack_1', 0.0, -1.15, 0.2, 0, 0.55);
  const ctr = put('Workbench_Drawers', 0.05, 0.42, 0, Math.PI, 0, 2.3); if (ctr) ctr.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); o.material.color.set(qn('ctint', 0xb9b4b8)); } }); if (ctr) { const bb = new THREE.Box3().setFromObject(ctr); const k = qn('ctrh', 1.02) / (bb.max.y - bb.min.y); ctr.scale.y = k; }
  const top = y0 + qn('ctrh', 1.02); put('Coin_Pile', -0.55, 0.45, 0.1, 0, top - y0); put('Mug', 0.6, 0.4, 0.13, 0.5, top - y0); put('CandleStick_Triple', 0.95, 0.5, 0.32, 0, top - y0); put('Scroll_1', -0.15, 0.55, 0.06, 0.4, top - y0);
  // practical lights: wall lanterns + chandelier glow (warm), the window light = the SUN (cool-warm key from the side)
  const lamp = (x, z, y, i) => { const p = new THREE.PointLight(0xffa04a, i, 5.5, 1.6); const [wx, wz] = W(x, z); p.position.set(wx, y0 + y, wz); R.add(p); }; put('Lantern_Wall', -0.6, -1.3, 0.45, 0, 1.95); put('Lantern_Wall', 2.85, 0.9, 0.45, -Math.PI / 2, 1.95);
  lamp(-0.6, -1.0, 2.0, qn('lampi', 7)); lamp(2.6, 0.9, 2.0, qn('lampi', 7) * 0.8); put('Chandelier', 0.2, 1.4, 0.7, 0, 2.45); lamp(0.2, 1.4, 2.4, qn('lampi', 7) * 0.9);
  // story texture on the walls: framed posters (Rick: posters, signs, notices behind every character)
  const poster = (x, z, y, w, h, ry, draw) => { const t = tex(256, Math.round(256 * h / w), draw); const fr = ink(mesh(new THREE.BoxGeometry(w + 0.06, h + 0.06, 0.03), cel(0x4a2c18), 0, 0, 0, R), 3); const pic = mesh(new THREE.PlaneGeometry(w, h), cel(0xffffff, t, [0.8, 0.75, 0.8], 0, 0), 0, 0, 0.017, fr); const [wx, wz] = W(x, z); fr.position.set(wx, y0 + y, wz); fr.rotation.y = yaw + ry; };
  poster(-0.35, -1.33, 2.15, 0.5, 0.62, 0, (g, w, h) => { g.fillStyle = '#f1e3c2'; g.fillRect(0, 0, w, h); g.fillStyle = '#c0392b'; g.font = 'bold 54px Montserrat, sans-serif'; g.textAlign = 'center'; g.fillText('SALE', w / 2, 70); g.fillStyle = '#e1a63a'; g.beginPath(); g.arc(w / 2, h * 0.58, 70, 0, 7); g.fill(); g.fillStyle = '#3a2b24'; g.font = 'bold 30px sans-serif'; g.fillText('2 FOR 1', w / 2, h * 0.6); });
  poster(2.98, 1.3, 1.95, 0.6, 0.45, -Math.PI / 2, (g, w, h) => { g.fillStyle = '#e8eef0'; g.fillRect(0, 0, w, h); g.fillStyle = '#6fa8c9'; g.fillRect(0, 0, w, h * 0.55); g.fillStyle = '#4e8a3e'; g.beginPath(); g.moveTo(0, h * 0.55); g.lineTo(w * 0.35, h * 0.2); g.lineTo(w * 0.7, h * 0.55); g.fill(); g.fillStyle = '#3a2b24'; g.font = 'bold 26px sans-serif'; g.textAlign = 'center'; g.fillText('VISIT THE HILLS', w / 2, h * 0.82); });
  poster(1.1, -1.33, 2.3, 0.34, 0.26, 0, (g, w, h) => { g.fillStyle = '#fff6dc'; g.fillRect(0, 0, w, h); g.fillStyle = '#3a2b24'; g.font = 'bold 40px sans-serif'; g.textAlign = 'center'; g.fillText('OPEN', w / 2, h * 0.62); });
  { const wt = tex(512, 384, (g, w, h) => { const sk = g.createLinearGradient(0, 0, 0, h); sk.addColorStop(0, '#5fa8e8'); sk.addColorStop(1, '#bfe2f5'); g.fillStyle = sk; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; for (const [x, y, r] of [[90, 70, 34], [130, 60, 44], [170, 75, 30], [360, 100, 30], [395, 90, 38]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
      const q = rng(4); for (let i = 0; i < 6; i++) { const x = i * 90 - 10, hh = 120 + q() * 80; g.fillStyle = ['#e8b04a', '#c4584a', '#e9e2cf', '#7aa86a', '#d98c5f', '#8fb0d6'][i]; g.fillRect(x, h - hh, 82, hh); g.fillStyle = '#7a3a2a'; g.beginPath(); g.moveTo(x - 6, h - hh); g.lineTo(x + 41, h - hh - 40); g.lineTo(x + 88, h - hh); g.fill(); g.fillStyle = '#3a4a5a'; g.fillRect(x + 20, h - hh + 30, 18, 24); g.fillRect(x + 48, h - hh + 30, 18, 24); }
      g.fillStyle = '#8a8070'; g.fillRect(0, h - 30, w, 30); });
    const fr = ink(mesh(new THREE.BoxGeometry(1.5, 1.15, 0.08), cel(0xf2ead8), 0, 0, 0, R), 4); const gl = mesh(new THREE.PlaneGeometry(1.36, 1.01), new THREE.MeshBasicMaterial({ map: wt, fog: false }), 0, 0, 0.045, fr); gl.castShadow = false;
    for (const [w2, h2, x2, y2] of [[0.05, 1.01, 0, 0], [1.36, 0.05, 0, 0]]) mesh(new THREE.BoxGeometry(w2, h2, 0.06), cel(0xf2ead8), x2, y2, 0.05, fr);
    const [wx, wz] = W(2.25, -1.3); fr.position.set(wx, y0 + 1.95, wz); fr.rotation.y = yaw; }
  { const rt = tex(512, 320, (g, w, h) => { g.fillStyle = '#56688e'; g.fillRect(0, 0, w, h); { const q = rng(3); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${q() > 0.5 ? '255,240,220' : '20,20,40'},0.08)`; g.fillRect(q() * w, q() * h, 2, 6); } } g.strokeStyle = '#d8b866'; g.lineWidth = 14; g.strokeRect(24, 24, w - 48, h - 48); g.fillStyle = '#a65a4e'; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(80 + i * 88, h / 2); g.lineTo(124 + i * 88, h / 2 - 50); g.lineTo(168 + i * 88, h / 2); g.lineTo(124 + i * 88, h / 2 + 50); g.fill(); } });
    const rug = mesh(new THREE.PlaneGeometry(2.6, 1.6), cel(0xffffff, rt, [0.75, 0.7, 0.8], 0, 0), 0, 0, 0, R); rug.rotation.x = -Math.PI / 2; const [wx, wz] = W(-0.2, 1.7); rug.position.set(wx, y0 + 0.012, wz); rug.rotation.z = yaw; }
  return R; }
APP.roomStill = async (sh) => { await loadRoomP(); if (!APP._room) { APP.still({ ground: 'grass', time: 'golden', trees: 0, rocks: 0, houses: 0, water: 'none', flowers: 0 }, [0, 2, 5], [0, 1, 0], 40, true); APP._room = buildRoom(); }
  if (WG) WG.visible = false; scene.background = new THREE.Color(0x1a110b); scene.fog = new THREE.FogExp2(0x2a1a10, qn('rfog', 0.03)); if (APP._set) APP._set.visible = false;
  scene.traverse((o) => { if (o.isHemisphereLight) { o.color.set(0xfff6ea); o.groundColor.set(0x8a7a66); o.intensity = qn('hemi', 2.1); } }); SUN.intensity = qn('suni', 2.0); SUN.color.set(0xffe6c4);
  if (HSAT) HSAT.saturation = qn('rsat', -0.05);
  const yaw = POSE0.yaw; APP.beats = [{ t0: 0, t1: 9, type: sh.mood === 'shock' ? 'reaction' : 'place', focus: 'lead', mood: sh.mood || 'calm', pose: sh.pose }];
  if (!APP._cap) APP._cap = jobCap(LEAD, 0x7a2e26); if (!FRIEND) { window.TORSO_T = tex(512, 512, (g, w, h) => { g.fillStyle = '#2f8f9d'; g.fillRect(0, 0, w, h); }); FRIEND = makeChar(); delete window.TORSO_T; }
  const fw = [Math.sin(yaw), Math.cos(yaw)], rt = [Math.cos(yaw), -Math.sin(yaw)], fl = qn('flat', -0.55), fd = 1.5; const fx = LX + fw[0] * fd + rt[0] * fl, fz = LZ + fw[1] * fd + rt[1] * fl;
  const pf = () => { FRIEND.root.visible = sh.friend !== false; applyPose(FRIEND, { x: fx, y: LY, z: fz, yaw: yaw + Math.PI - 0.35, s: S * 0.97, hy: 0.05 }); setFace(FRIEND, Object.assign({}, FACES[sh.fmood || 'calm'])); };
  APP.render(sh.t || 0.5); pf(); scene.updateMatrixWorld(true); const hb = new THREE.Box3().setFromObject(LEAD.skull), H = hb.getCenter(V3()), hh = hb.max.y - hb.min.y;
  const fr = STAGE.frame({ H: [H.x, H.y, H.z], hh, bearing: yaw + (sh.bear || 20) * Math.PI / 180, elev: sh.elev ?? 0.05, size: sh.size, x: sh.x, y: sh.y, fov: sh.fov || 40, aspect: renderer.domElement.width / renderer.domElement.height });
  APP.cam = { at: () => ({ pos: fr.pos, look: fr.look, fov: fr.fov }) }; window.DOFK = qn('dofk', 0.35); APP.render(sh.t || 0.5); pf(); if (APP.prop) APP.prop.visible = !!sh.prop; (comp ? comp.render() : renderer.render(scene, camera)); return fr; };
// ---- 2D CARD characters (2026-12-08): Rick-style flat canvas cutouts (vendor/rickkit/rick.js, MIT) standing in our 3D set; unlit pure-white faces
const RK = await import('./vendor/rickkit/rick.js');
const CARD = { W: 640, H: 1024, OX: 320, OY: 1000, PX: 1.4, MPU: qn('mpu', 0.002675) };   // canvas px per rick unit, metres per rick unit (head centre ~1.45 m)
function makeCard(outfit) { const c = document.createElement('canvas'); c.width = CARD.W; c.height = CARD.H; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const wpp = CARD.MPU / CARD.PX, m = new THREE.Mesh(new THREE.PlaneGeometry(CARD.W * wpp, CARD.H * wpp), new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide, fog: false }));
  m.geometry.translate(0, (CARD.OY - CARD.H / 2) * wpp, 0);   /* feet (canvas OY) at local y = 0 */
  m.castShadow = true; m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.4 }); scene.add(m);
  m.userData = { c, t, outfit, draw(opts) { const g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); g.save(); g.translate(CARD.OX, CARD.OY); g.scale(CARD.PX, CARD.PX); RK.rick(g, outfit, opts); g.restore(); t.needsUpdate = true; } };
  return m; }
APP.cardStill = async (sh) => { await APP.roomStill(Object.assign({}, sh, { friend: false })); LEAD.root.visible = false; if (FRIEND) FRIEND.root.visible = false; if (APP._cap) APP._cap.visible = false;
  if (!APP._cards) { APP._cards = { lead: makeCard(window.LEAD_O || { outfit: 'hoodie', top: '#f0662a', pants: '#2c3a5a', shoes: '#2a2230', hairStyle: 'curly', hair: '#5a3620', hat: 'cap', hatCol: '#7a2e26' }),
    cust: makeCard(window.CUST_O || { outfit: 'trench', top: '#2f8f9d', pants: '#4a4a52', shoes: '#2a2230', hairStyle: 'spiky', hair: '#1e1a18', glasses: true }) }; }
  const yaw = POSE0.yaw, fw = [Math.sin(yaw), Math.cos(yaw)], rt = [Math.cos(yaw), -Math.sin(yaw)], fl = qn('cflat', -0.95), fd = qn('cfd', 1.7); const C = APP._cards;
  C.lead.position.set(LX, LY, LZ); C.cust.position.set(LX + fw[0] * fd + rt[0] * fl, LY, LZ + fw[1] * fd + rt[1] * fl); C.cust.visible = sh.friend !== false;
  C.lead.userData.draw(Object.assign({ expr: 'neutral', look: 0.3, L: 'hang', R: 'hang' }, sh.lead || {})); C.cust.userData.draw(Object.assign({ expr: 'neutral', look: -0.4 }, sh.cust || {}));
  const hc = 542 * CARD.MPU, hh = 200 * CARD.MPU, H = [LX, LY + hc, LZ];
  const fr = STAGE.frame({ H, hh, bearing: yaw + (sh.bear || 20) * Math.PI / 180, elev: sh.elev ?? 0.05, size: sh.size, headH: sh.headH, x: sh.x, y: sh.y, fov: sh.fov || 40, aspect: renderer.domElement.width / renderer.domElement.height });
  for (const k in C) { const m = C[k]; m.rotation.set(0, Math.atan2(fr.pos[0] - m.position.x, fr.pos[2] - m.position.z), 0); }
  APP.cam = { at: () => ({ pos: fr.pos, look: fr.look, fov: fr.fov }) }; APP.render(sh.t || 0.5); LEAD.root.visible = false; if (APP.prop) APP.prop.visible = false; (comp ? comp.render() : renderer.render(scene, camera)); return fr; };
// ---- OUR card face (2026-12-08): Rick-like flat face drawn in 2D (head r = 100 units): solid dark ovals with a flat lid (deadpan default), white ring eyes for shock,
// small mouth, talk flaps, sweat drop. F = { lid 0..1, eye 'solid'|'ring', lx, ly (-1..1 gaze), mouth 'line'|'talk'|'O', open 0..1, smile -1..1, bY (brow lift), bT (brow tilt), sweat 0..1 }
function ourFace(g, cx, cy, F, O = {}) { const INK = '#2a201c'; g.save(); g.translate(cx, cy); const EX = 34, EY = 6, gx = (F.lx || 0) * 7, gy = (F.ly || 0) * 6;
  if (F.blush) { g.globalAlpha = 0.35 * F.blush; g.fillStyle = '#e8786a'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * (EX + 10), EY + 26, 13, 7, 0, 0, 7); g.fill(); } g.globalAlpha = 1; }   /* polish 2026-12-08: more expression shapes */
  for (const s of [-1, 1]) { const x = s * EX + gx * 0.4, y = EY + gy * 0.3;
    if (F.eye === 'arc' && !(F.lid > 0.92)) { g.strokeStyle = INK; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 12, y + 4); g.quadraticCurveTo(x, y - 14, x + 12, y + 4); g.stroke(); continue; }   /* happy closed eyes */
    if (F.eye === 'wink' && s === 1) { g.strokeStyle = INK; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 12, y); g.quadraticCurveTo(x, y + 6, x + 12, y); g.stroke(); continue; }
    if (F.eye === 'ring') { g.fillStyle = '#fbf8f2'; g.beginPath(); g.ellipse(x, y, 17, 19, 0, 0, 7); g.fill(); g.lineWidth = 4.5; g.strokeStyle = INK; g.stroke(); g.fillStyle = INK; g.beginPath(); g.ellipse(x + gx * 0.6, y + gy * 0.6, 4.2, 4.8, 0, 0, 7); g.fill(); continue; }
    const rx = 10.5, ry = 13.5, lid = Math.min(1, F.lid ?? 0.4), ly = y - ry + 2 * ry * lid;
    g.save(); g.beginPath(); g.rect(x - 40, ly, 80, 60); g.clip(); const gr = g.createLinearGradient(0, y - ry, 0, y + ry); gr.addColorStop(0, '#3a3434'); gr.addColorStop(1, '#77717a'); g.fillStyle = gr;
    g.beginPath(); g.ellipse(x + gx * 0.3, y, rx, ry, 0, 0, 7); g.fill(); g.restore();
    if (lid > 0.04) { g.strokeStyle = INK; g.lineWidth = lid > 0.92 ? 5 : 4.5; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - rx * 1.55, ly + (F.lidT || 0) * s); g.quadraticCurveTo(x, ly - 2.5, x + rx * 1.5, ly - (F.lidT || 0) * s); g.stroke(); } }
  if (F.bY !== undefined) { g.strokeStyle = INK; g.lineWidth = 5; g.lineCap = 'round'; for (const s of [-1, 1]) { const by = EY - 34 - (F.bY || 0) * 6; g.beginPath(); g.moveTo(s * (EX - 15), by + (F.bT || 0) * 5); g.quadraticCurveTo(s * EX, by - 4, s * (EX + 15), by - (F.bT || 0) * 3); g.stroke(); } }
  const my = 50, mw = 15 + (F.mw || 0); g.strokeStyle = INK; g.lineCap = 'round'; g.lineWidth = 4.5;
  if (F.mouth === 'grin') { const w = 26 + (F.mw || 0), h = 15; g.fillStyle = '#fbf8f2'; g.beginPath(); g.roundRect(4 - w, my - h / 2, 2 * w, h, 7); g.fill(); g.lineWidth = 4; g.stroke(); g.lineWidth = 2.2; g.beginPath(); g.moveTo(4 - w + 2, my); g.lineTo(4 + w - 2, my); for (let k = -2; k <= 2; k++) { g.moveTo(4 + k * w / 3, my - h / 2); g.lineTo(4 + k * w / 3, my + h / 2); } g.stroke(); }   /* ACT 2026-12-08: Rick toothy grin */
  else if (F.mouth === 'talk' || F.mouth === 'O') { const op = F.mouth === 'O' ? 1 : (F.open || 0); const h = 3 + op * 13, w = F.mouth === 'O' ? 8 : mw * 0.8; g.fillStyle = '#3a1d1a'; g.beginPath(); g.ellipse(4, my, w, h, 0, 0, 7); g.fill(); g.lineWidth = 3.5; g.stroke();
    if (op > 0.35 && F.mouth === 'talk') { g.fillStyle = '#d0706a'; g.beginPath(); g.ellipse(4, my + h * 0.45, w * 0.55, h * 0.35, 0, 0, 7); g.fill(); } }
  else if (F.mouth === 'grit') { const w = 22 + (F.mw || 0), h = 12; g.fillStyle = '#fbf8f2'; g.beginPath(); g.moveTo(4 - w, my + 3); g.quadraticCurveTo(4, my - h, 4 + w, my + 3); g.quadraticCurveTo(4, my + h * 0.2, 4 - w, my + 3); g.fill(); g.lineWidth = 4; g.stroke(); g.lineWidth = 2; g.beginPath(); g.moveTo(4 - w + 4, my - 1); g.lineTo(4 + w - 4, my - 1); g.stroke(); }   /* clenched teeth: angry / determined */
  else if (F.mouth === 'wavy') { g.beginPath(); for (let k = 0; k <= 12; k++) { const x = 4 - mw - 2 + k * (2 * mw + 4) / 12, y = my + Math.sin(k * 1.6) * 3; k ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }   /* nervous / confused */
  else if (F.mouth === 'smirk') { g.beginPath(); g.moveTo(4 - mw, my + 2); g.quadraticCurveTo(4 + mw * 0.3, my + 4, 4 + mw + 2, my - 7); g.stroke(); }
  else if (F.mouth === 'sadO') { const w = mw * 0.75, h = 9; g.fillStyle = '#3a1d1a'; g.beginPath(); g.moveTo(4 - w, my + h * 0.6); g.quadraticCurveTo(4, my - h * 1.2, 4 + w, my + h * 0.6); g.closePath(); g.fill(); g.lineWidth = 3.5; g.stroke(); }   /* crying-ish open frown */
  else { const sm = F.smile || 0; g.beginPath(); g.moveTo(4 - mw, my - sm * 3); g.quadraticCurveTo(4, my + sm * 9, 4 + mw, my - sm * 3); g.stroke(); }
  if (F.tear) { g.fillStyle = '#9fd4f2'; g.strokeStyle = INK; g.lineWidth = 2.5; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * EX + s * 4, EY + 22 + (F.tear % 1) * 8, 4, 6, 0, 0, 7); g.fill(); g.stroke(); } }
  // moustache / glasses drawn on OUR face (CASTGEN sets them; rick.js only drew them on its own face) - polish 2026-12-08
  if (O.moustache) { g.fillStyle = typeof O.moustache === 'string' ? O.moustache : '#4a2e1e'; g.strokeStyle = INK; g.lineWidth = 3; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(4, my - 13); g.quadraticCurveTo(4 + s * 18, my - 22, 4 + s * 34, my - 6); g.quadraticCurveTo(4 + s * 20, my - 8, 4, my - 5); g.closePath(); g.fill(); g.stroke(); } }
  if (O.goatee) { g.fillStyle = '#4a2e1e'; g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.moveTo(-8, my + 12); g.quadraticCurveTo(4, my + 34, 16, my + 12); g.closePath(); g.fill(); g.stroke(); }
  if (O.glasses) { g.strokeStyle = O.glasses === 'dark' ? '#1e1a1c' : INK; g.lineWidth = 4.5; for (const s of [-1, 1]) { g.fillStyle = O.glasses === 'dark' ? 'rgba(30,26,30,0.85)' : 'rgba(255,255,255,0.18)'; g.beginPath(); O.glasses === 'square' ? g.roundRect(s * EX - 19, EY - 15, 38, 30, 6) : g.ellipse(s * EX, EY, 19, 17, 0, 0, 7); g.fill(); g.stroke(); } g.beginPath(); g.moveTo(-EX + 19, EY - 3); g.quadraticCurveTo(0, EY - 9, EX - 19, EY - 3); g.stroke(); g.lineWidth = 4; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * (EX + 19), EY - 2); g.lineTo(s * (EX + 40), EY - 6); g.stroke(); } }
  if (F.sweat) { g.globalAlpha = Math.min(1, F.sweat); g.fillStyle = '#9fd4f2'; g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.moveTo(62, -52); g.quadraticCurveTo(76, -26, 64, -18); g.quadraticCurveTo(50, -24, 62, -52); g.fill(); g.stroke(); g.globalAlpha = 1; }
  g.restore(); }
RK.setHeadShade && RK.setHeadShade(qn('hsh', 0) ? '#' + String(qn('hsh', 0)) : '#c6c0c2');
// ---- RICK-OPENING test (cashier-style beats, our cast, our shop; 0-5.6 s): faces/arms/camera keyed per beat
const OPEN = { dur: 5.6, beats: [
  { t: 0.0, F: { lid: 0.42, lx: 0.6, mouth: 'line', smile: 0.0 }, R: 'hang', L: 'hang', cam: { size: 'MS', headH: 0.075, x: 0.55, y: 0.5, bear: 6, elev: 0.5, fov: 50 } },
  { t: 1.3, F: { lid: 0.48, lx: -0.2, ly: -1, mouth: 'line', smile: -0.1 }, R: 'hold', cam: { size: 'MS', headH: 0.12, x: 0.55, y: 0.46, bear: 12, elev: 0.25, fov: 48 } },
  { t: 2.1, F: { eye: 'ring', lx: 0, ly: -0.6, mouth: 'O', bY: 2.5, sweat: 1 }, R: 'hold', pop: 1, cam: { size: 'MCU', headH: 0.2, x: 0.5, y: 0.42, bear: 10, elev: 0.05, fov: 45 } },
  { t: 3.0, F: { lid: 0.45, lx: 0.7, mouth: 'line', smile: 0 }, R: 'hold', cam: { size: 'MCU', headH: 0.19, x: 0.53, y: 0.43, bear: 14, elev: 0.05, fov: 45 } },
  { t: 3.6, F: { lid: 0.45, lx: 0.8, mouth: 'talk', bY: 0.4 }, talk: 1, R: 'holdUp', cam: { size: 'MCU', headH: 0.17, x: 0.55, y: 0.43, bear: 18, elev: 0.05, fov: 45 } },
  { t: 4.7, F: { lid: 0.5, lx: 0.6, mouth: 'line', smile: -0.15, bY: 0.2, bT: -1 }, R: 'mouth', cam: { size: 'MCU', headH: 0.17, x: 0.56, y: 0.43, bear: 20, elev: 0.05, fov: 45 } } ] };
const ease = (k) => k < 0 ? 0 : k > 1 ? 1 : k * k * (3 - 2 * k);
APP.openFrame = async (t) => { if (!APP._room) await APP.cardStill({ size: 'MS', x: 0.6, y: 0.45, bear: 20 }); LEAD.root.visible = false; if (FRIEND) FRIEND.root.visible = false; if (APP._cap) APP._cap.visible = false;
  const B = OPEN.beats; let i = 0; while (i < B.length - 1 && t >= B[i + 1].t) i++; const b = B[i], nb = B[Math.min(i + 1, B.length - 1)];
  // camera: fast eased move (0.45 s) into each beat's framing, then a slow drift (Rick: snap-in then settle)
  const prev = B[Math.max(0, i - 1)], kk = ease((t - b.t) / 0.45), lerp = (a, c) => a + (c - a) * kk;
  const ca = i ? prev.cam : b.cam, cb = b.cam, drift = (t - b.t) * 0.05;
  const cam = { size: cb.size, headH: lerp(ca.headH, cb.headH) * (1 + drift * qn('dk', 2.4)), x: lerp(ca.x, cb.x) + Math.sin(t * 0.8) * 0.015, y: lerp(ca.y, cb.y), bear: lerp(ca.bear, cb.bear) + (t - b.t) * qn('orb', 5), elev: lerp(ca.elev, cb.elev), fov: lerp(ca.fov, cb.fov) };
  // face: switch on the beat (brows lead 2 frames), eye darts every ~0.7 s, blinks, talk flaps 9 Hz-ish from a word pattern
  const F = Object.assign({}, b.F); const dart = Math.floor(t / 0.7); F.lx = (F.lx || 0) + (Math.sin(dart * 12.9898) * 0.5) * 0.35; F.ly = (F.ly || 0) + Math.sin(dart * 7.1) * 0.12;
  const bl = (t % 2.3); if (F.eye !== 'ring' && bl > 2.18) F.lid = 1; if (b.talk) F.open = Math.max(0, Math.sin(t * 17) * 0.5 + Math.sin(t * 7.3) * 0.5); if (F.sweat) F.sweat = ease((t - b.t) / 0.25);
  const pop = b.pop ? Math.exp(-((t - b.t) / 0.12)) * Math.sin((t - b.t) * 30) * 0.06 : 0, breath = Math.sin(t * 2.1) * 0.006;
  const C = APP._cards; const lo = { weight: qn('cw', 1.2), expr: 'neutral', L: b.L || 'hang', R: b.R || 'hang', propR: b.R === 'hold' || b.R === 'holdUp' ? 'phone' : null, headTilt: (b.R === 'mouth' ? -6 : 0) + Math.sin(t * 0.9) * 3 + Math.sin(t * 2.3) * 1.2, squash: pop + breath, faceFn: (g, cx, cy) => ourFace(g, cx, cy, F) };
  C.lead.userData.draw(lo); C.cust.userData.draw({ weight: qn('cw', 1.2), expr: 'neutral', look: -0.4, headTilt: Math.sin(t * 1.1 + 2) * 3 + (b.pop ? 8 * Math.exp(-(t - b.t) / 0.5) : 0), R: t > 3.6 && t < 4.7 ? 'chin' : 'hang', squash: Math.sin(t * 1.7 + 1) * 0.008, faceFn: (g, cx, cy) => ourFace(g, cx, cy, { lid: 0.3, lx: -0.8, mouth: 'line', smile: b.pop ? -0.3 : 0.1, eye: t > 2.25 && t < 3.0 ? 'ring' : undefined }) });
  const yaw = POSE0.yaw, hc = 542 * CARD.MPU, hh = 200 * CARD.MPU;
  const fr = STAGE.frame({ H: [LX, LY + hc, LZ], hh, bearing: yaw + cam.bear * Math.PI / 180, elev: cam.elev, size: cam.size, headH: cam.headH, x: cam.x, y: cam.y, fov: cam.fov, aspect: renderer.domElement.width / renderer.domElement.height });
  for (const k in C) { const m = C[k]; m.rotation.set(0, Math.atan2(fr.pos[0] - m.position.x, fr.pos[2] - m.position.z), 0); }
  APP.cam = { at: () => ({ pos: fr.pos, look: fr.look, fov: fr.fov }) }; APP.render(t); LEAD.root.visible = false; if (APP.prop) APP.prop.visible = false; (comp ? comp.render() : renderer.render(scene, camera)); };
try { BOOT('p93_setgen'); } catch (e) {}
// ==== SET GENERATOR (2026-12-08): the app builds ANY room or outdoor place by itself, offline, from the packs + kits.
// SETGEN.fromText('a tiny dentist office at night') -> spec   (keyword table, no AI needed; Gemini may fill spec directly)
// SETGEN.build(spec) -> { group, anchors }   spec = { kind:'interior'|'exterior', room|place, time, mood, signs:[text], props:[words], seed, palette }
// SETGEN.still(spec, shot) -> renders a frame with the two cards (lead + friend) framed by STAGE.frame (test/sheet hook).
// Rooms are built in LEAD-LOCAL space: x = right, z = toward the camera side, back wall at z = -1.35 behind the lead; side walls x = +-3.2.
// Look rules baked in (person-approved): toned colours (Rick measured range), deep darks + ink on every solid, practical lights, story signs on walls,
// cluttered but readable back wall behind the lead, front piece (counter/desk/table) cuts the body ~50 %, window to the outside, NO crowds.
const SETGEN = (() => {
  const SG = { cache: {}, gl: {} };
  const MAT = {}; const cm = (c, map, sh) => { const k = c + (map ? map.uuid : '') + (sh || ''); if (!MAT[k]) MAT[k] = cel(c, map || null, sh || [0.66, 0.58, 0.68], 0.15, 0); return MAT[k]; };
  const FONT = 'Montserrat, sans-serif';
  // ---------- small builders (everything solid gets ink) ----------
  function box(P, w, h, d, c, x, y, z, ik = 3, map) { const m = mesh(new THREE.BoxGeometry(w, h, d), cm(c, map), x, y + h / 2, z, P); if (ik) ink(m, ik); return m; }
  function cyl(P, r, h, c, x, y, z, ik = 2.5, seg = 14, r2) { const m = mesh(new THREE.CylinderGeometry(r2 ?? r, r, h, seg), cm(c), x, y + h / 2, z, P); if (ik) ink(m, ik); return m; }
  function ball(P, r, c, x, y, z, ik = 2.5) { const m = mesh(new THREE.SphereGeometry(r, 14, 10), cm(c), x, y, z, P); if (ik) ink(m, ik); return m; }
  function plane(P, w, h, map, x, y, z, ry = 0, lit = true) { const m = mesh(new THREE.PlaneGeometry(w, h), lit ? cel(0xffffff, map, [0.78, 0.72, 0.78], 0, 0) : new THREE.MeshBasicMaterial({ map, fog: false }), x, y, z, P); m.rotation.y = ry; return m; }
  const grp = (P, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; P.add(g); return g; };
  const pick = (r, a) => a[Math.floor(r() * a.length) % a.length];
  const shade = (hex, k) => { const c = new THREE.Color(hex); c.multiplyScalar(k); return c.getHex(); };
  const css = (hex) => '#' + new THREE.Color(hex).getHexString();
  // ---------- painted textures ----------
  function grain(g, w, h, q, n = 240, a = 0.035) { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${q() > 0.5 ? '255,250,230' : '40,30,30'},${a})`; g.beginPath(); g.ellipse(q() * w, q() * h, 8 + q() * 40, 3 + q() * 14, q() * 3, 0, 7); g.fill(); } }
  function wallTex(W, q) { return tex(512, 512, (g, w, h) => { g.fillStyle = W.c; g.fillRect(0, 0, w, h); const lo = W.low ? 0.62 : 1;
    if (W.pat === 'block') { g.strokeStyle = 'rgba(30,40,30,0.35)'; g.lineWidth = 3; for (let r = 0; r < 12; r++) { const y = r * h / 12; g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); for (let k = 0; k < 4; k++) { const x = (k + (r % 2) * 0.5) * w / 4; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + h / 12); g.stroke(); } } }
    if (W.pat === 'tile') { g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 3; for (let i = 0; i <= 16; i++) { g.beginPath(); g.moveTo(i * w / 16, 0); g.lineTo(i * w / 16, h * lo); g.stroke(); g.beginPath(); g.moveTo(0, i * h / 16); g.lineTo(w, i * h / 16); g.stroke(); } }
    if (W.pat === 'stripe') { for (let i = 0; i < 16; i += 2) { g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(i * w / 16, 0, w / 16, h); } }
    if (W.pat === 'paper') { g.fillStyle = 'rgba(255,255,255,0.14)'; for (let i = 0; i < 8; i++) for (let k = 0; k < 8; k++) { g.beginPath(); g.arc((i + (k % 2) * 0.5) * w / 8, k * h / 8 + 20, 7, 0, 7); g.fill(); } }
    if (W.pat === 'brick') { for (let r = 0; r < 20; r++) for (let k = 0; k < 6; k++) { g.fillStyle = `hsl(${12 + q() * 10},${30 + q() * 15}%,${36 + q() * 10}%)`; g.fillRect((k + (r % 2) * 0.5) * w / 6 - w / 12 + 3, r * h / 20 + 3, w / 6 - 6, h / 20 - 6); } }
    if (W.pat === 'logs') { for (let r = 0; r < 10; r++) { g.fillStyle = `hsl(${26 + q() * 6},${34 + q() * 10}%,${34 + q() * 10}%)`; g.fillRect(0, r * h / 10, w, h / 10 - 4); g.fillStyle = 'rgba(20,10,5,0.7)'; g.fillRect(0, (r + 1) * h / 10 - 4, w, 4); } }
    if (W.pat === 'concrete') { for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${q() > 0.5 ? '255,255,255' : '0,0,0'},0.05)`; g.fillRect(q() * w, q() * h, 3, 3); } g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 2; for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(0, i * h / 4); g.lineTo(w, i * h / 4); g.stroke(); } }
    grain(g, w, h, q);
    if (W.low) { g.fillStyle = W.low; g.fillRect(0, h * 0.62, w, h * 0.38); if (W.lowPat !== 'flat') for (let i = 0; i < 10; i++) { g.fillStyle = 'rgba(25,12,6,0.55)'; g.fillRect(i * w / 10, h * 0.62, 3, h * 0.38); } g.fillStyle = css(shade(new THREE.Color(W.low).getHex(), 0.6)); g.fillRect(0, h * 0.6, w, h * 0.035); }
    g.fillStyle = 'rgba(20,12,8,0.55)'; g.fillRect(0, h - 10, w, 10); }, [2, 1]); }
  function floorTex(F, q) { return tex(512, 512, (g, w, h) => { g.fillStyle = F.c; g.fillRect(0, 0, w, h); const c2 = F.c2 || css(shade(new THREE.Color(F.c).getHex(), 0.8));
    if (F.k === 'plank') for (let i = 0; i < 8; i++) { g.fillStyle = `hsl(${28 + q() * 8},${22 + q() * 10}%,${F.l || 40 + q() * 8}%)`; if (F.c2) g.fillStyle = q() > 0.5 ? F.c : F.c2; g.fillRect(0, i * h / 8, w, h / 8 - 3); g.fillStyle = 'rgba(30,15,8,0.75)'; g.fillRect(0, (i + 1) * h / 8 - 3, w, 3); for (let k = 0; k < 3; k++) g.fillRect(q() * w, i * h / 8, 3, h / 8); }
    if (F.k === 'checker' || F.k === 'tile') { const n = F.k === 'checker' ? 8 : 6; for (let i = 0; i < n; i++) for (let k = 0; k < n; k++) { g.fillStyle = (F.k === 'checker' && (i + k) % 2) ? c2 : F.c; g.fillRect(i * w / n, k * h / n, w / n, h / n); } g.strokeStyle = 'rgba(30,30,30,0.35)'; g.lineWidth = 2; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * w / n, 0); g.lineTo(i * w / n, h); g.stroke(); g.beginPath(); g.moveTo(0, i * h / n); g.lineTo(w, i * h / n); g.stroke(); } }
    if (F.k === 'carpet') for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(${q() > 0.5 ? '255,255,255' : '0,0,0'},0.05)`; g.fillRect(q() * w, q() * h, 2, 2); }
    if (F.k === 'stone') for (let r = 0; r < 6; r++) for (let k = 0; k < 5; k++) { g.fillStyle = `hsl(${30 + q() * 10},${8 + q() * 8}%,${40 + q() * 12}%)`; g.beginPath(); g.roundRect((k + (r % 2) * 0.5) * w / 5 - 40 + 4, r * h / 6 + 4, w / 5 - 8, h / 6 - 8, 12); g.fill(); }
    if (F.k === 'concrete' || F.k === 'lino') for (let i = 0; i < 1200; i++) { g.fillStyle = `rgba(${q() > 0.5 ? '255,255,255' : '0,0,0'},0.05)`; g.fillRect(q() * w, q() * h, 4, 4); }
    grain(g, w, h, q, 120, 0.04); }, [3, 3]); }
  // signs: story text on a painted card (auto font size, 1-3 lines)
  function signTex(text, bg, fg, w = 512, h = 256, icon) { return tex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = fg; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28);
    const words = String(text).toUpperCase().split(/\s+/), lines = []; let cur = ''; const maxC = Math.max(6, Math.round(w / 42)); for (const wd of words) { if ((cur + ' ' + wd).trim().length > maxC && cur) { lines.push(cur); cur = wd; } else cur = (cur + ' ' + wd).trim(); } if (cur) lines.push(cur);
    const L = lines.slice(0, 3); let fs = Math.min((h - 60) / (L.length * 1.15), 2000); g.font = `900 ${fs}px ${FONT}`; const mw = Math.max(...L.map((l) => g.measureText(l).width)); if (mw > w - 70) fs *= (w - 70) / mw; g.font = `900 ${fs}px ${FONT}`;
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; const y0 = h / 2 - (L.length - 1) * fs * 0.575; L.forEach((l, i) => g.fillText(l, w / 2, y0 + i * fs * 1.15)); if (icon) icon(g, w, h); }); }
  function poster(P, text, x, y, z, w, h, ry, col, q) { const C = col || pick(q, [['#f1e3c2', '#b0392b'], ['#e8eef0', '#2f5d7c'], ['#fff6dc', '#3a2b24'], ['#f3d36b', '#3a2b24'], ['#d8e7d0', '#2f6a3a']]);
    const fr = box(P, w + 0.05, h + 0.05, 0.03, 0x4a2c18, 0, 0, 0, 3); fr.position.set(x, y, z); fr.rotation.y = ry; const t = signTex(text, C[0], C[1], 256, Math.round(256 * h / w)); plane(fr, w, h, t, 0, 0, 0.017); return fr; }
  // ---------- painted window views (lead looks out to the world of the story) ----------
  function viewTex(v, q) { return tex(512, 384, (g, w, h) => { const night = v === 'night' || v === 'citynight', sky = g.createLinearGradient(0, 0, 0, h);
    sky.addColorStop(0, night ? '#070b1f' : v === 'desert' ? '#e2a65a' : '#5fa8e8'); sky.addColorStop(1, night ? '#1a2246' : v === 'desert' ? '#f6d9a0' : '#bfe2f5'); g.fillStyle = sky; g.fillRect(0, 0, w, h);
    if (night) { g.fillStyle = '#fff'; for (let i = 0; i < 40; i++) g.fillRect(q() * w, q() * h * 0.5, 2, 2); g.fillStyle = '#f5ecc8'; g.beginPath(); g.arc(w * 0.78, h * 0.2, 22, 0, 7); g.fill(); }
    else for (const [x, y, r] of [[90, 70, 34], [130, 60, 44], [170, 75, 30], [360, 100, 30], [395, 90, 38]]) { g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
    if (v === 'street' || v === 'city' || v === 'citynight') for (let i = 0; i < 6; i++) { const x = i * 90 - 10, hh = (v === 'street' ? 120 : 200) + q() * 80; g.fillStyle = night ? ['#3a3550', '#4a3a48', '#2f3a52'][i % 3] : ['#e8b04a', '#c4584a', '#e9e2cf', '#7aa86a', '#d98c5f', '#8fb0d6'][i]; g.fillRect(x, h - hh, 82, hh);
      if (v === 'street') { g.fillStyle = '#7a3a2a'; g.beginPath(); g.moveTo(x - 6, h - hh); g.lineTo(x + 41, h - hh - 40); g.lineTo(x + 88, h - hh); g.fill(); }
      for (let r = 0; r < 6; r++) for (let k = 0; k < 2; k++) { g.fillStyle = night ? (q() > 0.5 ? '#f3d27a' : '#22263a') : '#3a4a5a'; g.fillRect(x + 16 + k * 30, h - hh + 24 + r * 34, 18, 22); } }
    if (v === 'fields' || v === 'farm') { g.fillStyle = '#7fae5a'; g.beginPath(); g.moveTo(0, h * 0.62); g.quadraticCurveTo(w * 0.3, h * 0.5, w * 0.6, h * 0.62); g.quadraticCurveTo(w * 0.8, h * 0.7, w, h * 0.58); g.lineTo(w, h); g.lineTo(0, h); g.fill(); g.fillStyle = '#5d8f45'; g.fillRect(0, h * 0.8, w, h * 0.2); for (let i = 0; i < 5; i++) { g.fillStyle = '#3f6e3a'; g.beginPath(); g.arc(40 + i * 110, h * 0.6, 26, 0, 7); g.fill(); } }
    if (v === 'sea') { g.fillStyle = '#2f7fb6'; g.fillRect(0, h * 0.6, w, h * 0.4); g.fillStyle = 'rgba(255,255,255,0.6)'; for (let i = 0; i < 12; i++) g.fillRect(q() * w, h * (0.65 + q() * 0.3), 30, 3); }
    if (v === 'desert') { g.fillStyle = '#e0b070'; g.beginPath(); g.moveTo(0, h * 0.7); g.quadraticCurveTo(w * 0.4, h * 0.5, w, h * 0.68); g.lineTo(w, h); g.lineTo(0, h); g.fill(); }
    if (v === 'snow') { g.fillStyle = '#eef4fa'; g.fillRect(0, h * 0.65, w, h * 0.35); g.fillStyle = '#3d6a5a'; for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(30 + i * 75, h * 0.7); g.lineTo(55 + i * 75, h * 0.38); g.lineTo(80 + i * 75, h * 0.7); g.fill(); } }
    if (v !== 'fields' && v !== 'sea' && v !== 'desert' && v !== 'snow' && v !== 'farm') { g.fillStyle = '#8a8070'; g.fillRect(0, h - 30, w, 30); } }); }
  function windowOn(P, view, x, y, z, w, h, ry, q, bars) { const fr = box(P, w + 0.14, h + 0.14, 0.08, 0xf2ead8, 0, 0, 0, 4); fr.position.set(x, y, z); fr.rotation.y = ry;
    const gl = plane(fr, w, h, viewTex(view, q), 0, 0, 0.045, 0, false); gl.castShadow = false; box(fr, 0.05, h, 0.06, 0xf2ead8, 0, -h / 2, 0.05, 0); box(fr, w, 0.05, 0.06, 0xf2ead8, 0, -0.025, 0.05, 0);
    if (bars) for (let i = -2; i <= 2; i++) cyl(fr, 0.018, h, 0x3a3a40, i * w / 5, -h / 2, 0.08, 0, 6); return fr; }
  // ---------- procedural furniture (modern + any era): toned colours, ink on everything ----------
  const BOOKC = [0x8e3b32, 0x2f5d7c, 0x3f6e46, 0xc39b3d, 0x6b4a7a, 0xd9cfb8, 0x2b2b33, 0xb5653a];
  function shelfItems(P, w, y, d, kind, q) { let x = -w / 2 + 0.04; while (x < w / 2 - 0.08) { const k = kind === 'mix' ? pick(q, ['book', 'book', 'jar', 'box', 'bottle']) : kind;
      if (k === 'book') { const bw = 0.035 + q() * 0.03, bh = 0.18 + q() * 0.1; box(P, bw, bh, d * 0.75, pick(q, BOOKC), x + bw / 2, y, 0, 1.6); x += bw + 0.004; if (q() < 0.08) x += 0.12; }
      else if (k === 'jar') { cyl(P, 0.045, 0.13, pick(q, [0xd7c9a8, 0x9fb7a0, 0xc79a6a]), x + 0.05, y, 0, 1.6, 10); cyl(P, 0.047, 0.025, 0x6b4a3a, x + 0.05, y + 0.13, 0, 0, 10); x += 0.12; }
      else if (k === 'bottle') { const c = pick(q, [0x3f6e46, 0x8e5a32, 0x6b8fa8, 0xa8423a, 0xd8c070]); cyl(P, 0.035, 0.18, c, x + 0.04, y, 0, 1.6, 10); cyl(P, 0.012, 0.07, c, x + 0.04, y + 0.18, 0, 0, 8); x += 0.09; }
      else if (k === 'can') { cyl(P, 0.04, 0.11, pick(q, [0xc0392b, 0xe1a63a, 0x2f8f6a, 0x3a6ea8]), x + 0.045, y, 0, 1.6, 10); x += 0.1; }
      else if (k === 'binder') { const c = pick(q, [0x2f5d7c, 0x8e3b32, 0x3f6e46, 0xd9cfb8]); box(P, 0.06, 0.28, d * 0.8, c, x + 0.03, y, 0, 1.6); x += 0.065; }
      else if (k === 'folded') { box(P, 0.22, 0.06, d * 0.7, pick(q, [0xd8c8b0, 0x6e8fa8, 0xb86a5a, 0x5f7a5a]), x + 0.11, y, 0, 1.6); box(P, 0.22, 0.06, d * 0.7, pick(q, [0xe8dccb, 0x8fa8b8, 0x9a5a4a]), x + 0.11, y + 0.06, 0, 1.6); x += 0.25; }
      else { const bw = 0.12 + q() * 0.1; box(P, bw, 0.1 + q() * 0.12, d * 0.8, pick(q, [0xc7a77a, 0xb9a98a, 0x9a7a5a, 0xd0c0a0]), x + bw / 2, y, 0, 1.6); x += bw + 0.02; } } }
  const F = {
    shelf(P, w = 1.4, h = 2.0, c = 0x6b4a32, items = 'mix', q) { const d = 0.36; box(P, w, h, 0.04, shade(c, 0.7), 0, 0, -d / 2, 2); for (const s of [-1, 1]) box(P, 0.05, h, d, c, s * (w / 2 - 0.025), 0, 0, 3); const n = Math.round(h / 0.42); for (let i = 0; i <= n; i++) { const y = i * (h - 0.04) / n; box(P, w - 0.1, 0.04, d, c, 0, y, 0, 2); if (i < n && items) shelfItems(P, w - 0.12, y + 0.04, d, items, q); } },
    counter(P, w = 2.4, h = 1.0, c = 0x8a5a3a, top = 0xd9c7a6) { box(P, w, h - 0.05, 0.6, c, 0, 0, 0, 4); box(P, w + 0.08, 0.05, 0.7, top, 0, h - 0.05, 0, 3); for (let i = -1; i <= 1; i++) box(P, w / 3 - 0.12, h * 0.6, 0.02, shade(c, 0.82), i * w / 3, h * 0.15, 0.31, 1.6); },
    desk(P, w = 1.6, c = 0x7a5a3e) { box(P, w, 0.05, 0.75, c, 0, 0.72, 0, 3); box(P, 0.45, 0.72, 0.7, shade(c, 0.85), w / 2 - 0.25, 0, 0, 3); for (const s of [-1, 1]) box(P, 0.05, 0.72, 0.7, shade(c, 0.85), s === -1 ? -w / 2 + 0.03 : 0, 0, 0, 0); box(P, w - 0.1, 0.55, 0.03, shade(c, 0.75), 0, 0.15, 0.34, 2); },
    table(P, w = 1.2, d = 0.8, c = 0x8a6040, h = 0.75) { box(P, w, 0.05, d, c, 0, h - 0.05, 0, 3); for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(P, 0.06, h - 0.05, 0.06, shade(c, 0.8), sx * (w / 2 - 0.06), 0, sz * (d / 2 - 0.06), 2); },
    chair(P, c = 0x6e4a32) { box(P, 0.44, 0.05, 0.44, c, 0, 0.45, 0, 2.5); box(P, 0.44, 0.5, 0.05, c, 0, 0.5, -0.2, 2.5); for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(P, 0.04, 0.45, 0.04, shade(c, 0.8), sx * 0.19, 0, sz * 0.19, 0); },
    stool(P, c = 0x8e3b32) { cyl(P, 0.2, 0.08, c, 0, 0.72, 0); cyl(P, 0.03, 0.72, 0x5a5a60, 0, 0, 0, 2, 8); cyl(P, 0.2, 0.03, 0x5a5a60, 0, 0, 0, 2, 10); },
    filing(P, c = 0x8a9298) { box(P, 0.5, 1.3, 0.6, c, 0, 0, 0, 3); for (let i = 0; i < 4; i++) { box(P, 0.44, 0.28, 0.02, shade(c, 1.08), 0, 0.05 + i * 0.31, 0.3, 1.5); box(P, 0.12, 0.025, 0.03, 0x3a3a40, 0, 0.22 + i * 0.31, 0.32, 0); } },
    locker(P, n = 4, c = 0x5f7f9a) { for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * 0.42; box(P, 0.4, 1.85, 0.45, c, x, 0, 0, 3); for (let k = 0; k < 3; k++) box(P, 0.2, 0.012, 0.02, shade(c, 0.6), x, 1.55 + k * 0.05, 0.23, 0); box(P, 0.03, 0.12, 0.03, 0x2a2a30, x + 0.13, 0.95, 0.24, 0); } },
    fridge(P, c = 0xe8e4da) { box(P, 0.75, 1.8, 0.7, c, 0, 0, 0, 4); box(P, 0.73, 0.02, 0.02, 0x9a9690, 0, 1.15, 0.36, 0); box(P, 0.04, 0.4, 0.05, 0x9a9690, 0.3, 1.25, 0.37, 0); box(P, 0.04, 0.3, 0.05, 0x9a9690, 0.3, 0.75, 0.37, 0); },
    kitchen(P, w = 2.4, c = 0x6e8f9a, top = 0xe8e0cf, q) { box(P, w, 0.86, 0.6, c, 0, 0, 0, 4); box(P, w + 0.04, 0.05, 0.64, top, 0, 0.86, 0, 3); for (let i = 0; i < Math.round(w / 0.6); i++) { const x = -w / 2 + 0.3 + i * 0.6; box(P, 0.54, 0.7, 0.02, shade(c, 1.1), x, 0.08, 0.31, 1.5); box(P, 0.12, 0.025, 0.03, 0x3a3a40, x, 0.7, 0.33, 0); }
      box(P, 0.6, 0.04, 0.45, 0x9aa0a6, w / 2 - 0.5, 0.88, 0, 2); cyl(P, 0.015, 0.28, 0xb0b4b8, w / 2 - 0.5, 0.9, -0.2, 0, 8); for (const x of [-w / 2 + 0.35, -w / 2 + 0.75]) { cyl(P, 0.1, 0.12, pick(q, [0x8e3b32, 0x3a3a40, 0xc39b3d]), x, 0.91, 0); }
      const up = grp(P, 0, 1.45, -0.12); box(up, w, 0.7, 0.35, c, 0, 0, 0, 4); for (let i = 0; i < Math.round(w / 0.6); i++) box(up, 0.54, 0.62, 0.02, shade(c, 1.1), -w / 2 + 0.3 + i * 0.6, 0.04, 0.18, 1.5); },
    stove(P) { box(P, 0.7, 0.88, 0.62, 0xe2ddd2, 0, 0, 0, 4); box(P, 0.6, 0.4, 0.02, 0x2a2a30, 0, 0.25, 0.32, 0); for (const [x, z] of [[-0.16, -0.12], [0.16, -0.12], [-0.16, 0.14], [0.16, 0.14]]) cyl(P, 0.1, 0.015, 0x2a2a30, x, 0.88, z, 0, 12); cyl(P, 0.14, 0.16, 0x8a8f96, -0.16, 0.9, 0.14, 2); },
    bed(P, w = 1.4, c = 0x6b4a32, q) { box(P, w, 0.35, 2.0, c, 0, 0, 0, 3); box(P, w + 0.1, 1.0, 0.08, c, 0, 0, -1.0, 3); const qt = tex(256, 256, (g, ww, hh) => { const cs = ['#b0392b', '#e1a63a', '#2f5d7c', '#3f6e46', '#c96a8a', '#e8dcc0']; for (let i = 0; i < 6; i++) for (let k = 0; k < 6; k++) { g.fillStyle = cs[Math.floor(q() * 6)]; g.fillRect(i * 43, k * 43, 43, 43); } });
      const bl = mesh(new THREE.BoxGeometry(w + 0.04, 0.18, 1.6), cel(0xffffff, qt, [0.66, 0.58, 0.68], 0.1, 0), 0, 0.44, 0.15, P); ink(bl, 3); box(P, w * 0.7, 0.14, 0.35, 0xf2ead8, 0, 0.36, -0.75, 2.5); },
    nightstand(P, c = 0x6b4a32, q) { box(P, 0.45, 0.55, 0.4, c, 0, 0, 0, 3); box(P, 0.38, 0.18, 0.02, shade(c, 1.1), 0, 0.3, 0.2, 1.5); cyl(P, 0.07, 0.25, 0xc39b3d, 0, 0.55, 0, 2); cyl(P, 0.13, 0.17, 0xf0e0b8, 0, 0.8, 0, 2, 12, 0.08); },
    sofa(P, w = 1.9, c = 0x6e8a6a) { box(P, w, 0.42, 0.85, c, 0, 0, 0, 4); box(P, w, 0.5, 0.22, shade(c, 0.9), 0, 0.42, -0.32, 4); for (const s of [-1, 1]) box(P, 0.18, 0.62, 0.85, shade(c, 0.9), s * (w / 2 - 0.09), 0, 0, 3); for (let i = 0; i < 2; i++) box(P, w / 2 - 0.2, 0.12, 0.6, shade(c, 1.08), (i - 0.5) * (w / 2 - 0.15), 0.42, 0.08, 2); },
    tv(P) { box(P, 1.1, 0.5, 0.45, 0x5a3e2a, 0, 0, 0, 3); box(P, 1.0, 0.6, 0.06, 0x1f1f24, 0, 0.55, 0, 3); plane(P, 0.92, 0.52, tex(64, 36, (g) => { const gr = g.createLinearGradient(0, 0, 64, 36); gr.addColorStop(0, '#3a6a9a'); gr.addColorStop(1, '#1b2a3a'); g.fillStyle = gr; g.fillRect(0, 0, 64, 36); }), 0, 0.85, 0.035, 0, false); },
    monitor(P) { box(P, 0.5, 0.32, 0.03, 0x2a2a30, 0, 0.12, 0, 2.5); plane(P, 0.45, 0.27, tex(64, 40, (g) => { g.fillStyle = '#cfe3f2'; g.fillRect(0, 0, 64, 40); g.fillStyle = '#4a7aa8'; g.fillRect(0, 0, 64, 7); g.fillStyle = '#9ab'; for (let i = 0; i < 4; i++) g.fillRect(6, 12 + i * 6, 30 + i * 5, 3); }), 0, 0.28, 0.017, 0, false); box(P, 0.06, 0.12, 0.06, 0x2a2a30, 0, 0, -0.02, 0); box(P, 0.45, 0.02, 0.15, 0x3a3a40, 0, 0, 0.25, 1.5); },
    register(P) { box(P, 0.4, 0.18, 0.35, 0x3a3a40, 0, 0, 0, 2.5); box(P, 0.3, 0.12, 0.2, 0x4a4a52, 0, 0.18, -0.03, 2.5); box(P, 0.2, 0.1, 0.03, 0x9fd4a0, 0, 0.27, -0.12, 0); },
    plant(P, s = 1, q) { cyl(P, 0.16 * s, 0.32 * s, pick(q, [0xb5653a, 0xd9cfb8, 0x2f5d7c]), 0, 0, 0, 2.5, 12, 0.2 * s); for (let i = 0; i < 6; i++) ball(P, (0.13 + q() * 0.08) * s, pick(q, [0x3f7a46, 0x4f8a4a, 0x2f6a3e]), (q() - 0.5) * 0.3 * s, (0.45 + q() * 0.45) * s, (q() - 0.5) * 0.25 * s, 2); },
    clock(P) { cyl(P, 0.18, 0.04, 0xf2ead8, 0, 0, 0, 3, 24).rotation.x = Math.PI / 2; box(P, 0.015, 0.12, 0.01, 0x2a2a30, 0, -0.01, 0.045, 0).rotation.z = 0.6; box(P, 0.015, 0.09, 0.01, 0x2a2a30, 0, -0.01, 0.046, 0).rotation.z = -1.2; },
    board(P, text, chalk, w = 2.2, h = 1.1) { box(P, w + 0.1, h + 0.1, 0.05, chalk ? 0x7a5232 : 0x9aa0a6, 0, 0, 0, 3); const t = tex(512, Math.round(512 * h / w), (g, ww, hh) => { g.fillStyle = chalk ? '#2f4f3e' : '#f4f6f4'; g.fillRect(0, 0, ww, hh); for (let i = 0; i < 600; i++) { g.fillStyle = chalk ? 'rgba(255,255,255,0.03)' : 'rgba(0,0,0,0.015)'; g.fillRect(Math.random() * ww, Math.random() * hh, 8, 2); }
        g.fillStyle = chalk ? '#eef0e8' : '#2a4a8a'; g.font = `700 ${Math.round(hh / 5)}px ${FONT}`; g.textAlign = 'center'; const L = String(text || '').split('|'); L.forEach((l, i) => g.fillText(l, ww / 2, hh * (0.32 + i * 0.26))); }); plane(P, w, h, t, 0, h / 2 + 0.05, 0.03); },
    door(P, c = 0x7a5232, glass = true) { box(P, 1.0, 2.15, 0.08, 0xe8dcc8, 0, 0, 0, 3); box(P, 0.88, 2.05, 0.06, c, 0, 0, 0.03, 3); if (glass) plane(P, 0.5, 0.6, tex(32, 32, (g) => { g.fillStyle = '#bfe2f5'; g.fillRect(0, 0, 32, 32); g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillRect(4, 4, 6, 24); }), 0, 1.55, 0.065, 0, false); ball(P, 0.035, 0xc9a24a, 0.34, 1.0, 0.08, 0); },
    bars(P, w = 3, h = 2.6) { for (let i = 0; i <= Math.round(w / 0.16); i++) cyl(P, 0.022, h, 0x4a4a52, -w / 2 + i * 0.16, 0, 0, 1.8, 6); for (const y of [0.05, 1.2, h - 0.08]) box(P, w, 0.06, 0.06, 0x4a4a52, 0, y, 0, 2); },
    hbed(P) { box(P, 0.95, 0.55, 2.0, 0xe8ecef, 0, 0, 0, 3); for (const z of [-1, 1]) box(P, 0.95, 0.5, 0.05, 0x9aa8b4, 0, 0.55, z, 2.5); box(P, 0.9, 0.08, 1.5, 0xbcd6e6, 0, 0.55, 0.2, 2); box(P, 0.6, 0.12, 0.3, 0xffffff, 0, 0.55, -0.75, 2); },
    curtain(P, w = 1.4, c = 0x9ec3d0) { const t = tex(128, 128, (g) => { g.fillStyle = css(c); g.fillRect(0, 0, 128, 128); for (let i = 0; i < 8; i++) { g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(i * 16, 0, 6, 128); } }); const m = plane(P, w, 1.9, t, 0, 1.15, 0); m.material.side = THREE.DoubleSide; box(P, w, 0.03, 0.03, 0x9a9a9a, 0, 2.1, 0, 0); },
    bench(P, w = 2.4, c = 0x6a8290) { box(P, w, 0.9, 0.5, c, 0, 0, 0, 4); box(P, w + 0.05, 0.04, 0.6, 0x4a5258, 0, 0.9, 0, 2); },
    flasks(P, q) { for (let i = 0; i < 5; i++) { const c = pick(q, [0x7fd0a0, 0xe07a5a, 0x7ab0e0, 0xe0d070]); const x = -0.5 + i * 0.25; cyl(P, 0.06, 0.1, c, x, 0, 0, 2, 12, 0.02); cyl(P, 0.018, 0.1, 0xd8e6ee, x, 0.1, 0, 0, 8); } },
    lamp(P, cool) { if (cool) { box(P, 1.2, 0.05, 0.3, 0xf6f4ea, 0, 0, 0, 2); } else { cyl(P, 0.008, 0.5, 0x2a2a30, 0, 0, 0, 0, 6); cyl(P, 0.22, 0.18, P.userData.shade || 0x3a5a4a, 0, -0.18, 0, 2.5, 14, 0.06); } },
    rug(P, w, d, q) { const c1 = pick(q, ['#4e5a72', '#6e3a34', '#465e48', '#7a6440']), c2 = pick(q, ['#b8a070', '#c8bca4', '#a8746a']); const t = tex(512, 320, (g, ww, hh) => { g.fillStyle = c1; g.fillRect(0, 0, ww, hh); g.strokeStyle = c2; g.lineWidth = 14; g.strokeRect(24, 24, ww - 48, hh - 48); g.fillStyle = c2; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(80 + i * 88, hh / 2); g.lineTo(124 + i * 88, hh / 2 - 50); g.lineTo(168 + i * 88, hh / 2); g.lineTo(124 + i * 88, hh / 2 + 50); g.fill(); } });
      const m = mesh(new THREE.PlaneGeometry(w, d), cel(0xffffff, t, [0.75, 0.7, 0.8], 0, 0), 0, 0.012, 0, P); m.rotation.x = -Math.PI / 2; },
    boxes(P, q) { box(P, 0.55, 0.4, 0.45, 0xc7a77a, 0, 0, 0, 3); box(P, 0.45, 0.35, 0.4, 0xb9986a, 0.05, 0.4, 0.02, 3); box(P, 0.4, 0.3, 0.35, 0xd0b48a, 0.55, 0, 0.1, 3); },
    bin(P) { cyl(P, 0.17, 0.4, 0x6a7a6a, 0, 0, 0, 2.5, 12, 0.19); },
    coat(P) { cyl(P, 0.02, 1.75, 0x4a2c18, 0, 0, 0, 2, 8); cyl(P, 0.18, 0.03, 0x4a2c18, 0, 0, 0, 2, 10); box(P, 0.35, 0.7, 0.12, 0x8e6a3a, 0.08, 0.95, 0.06, 2.5); },
    frame(P, q) { const t = tex(128, 100, (g) => { g.fillStyle = pick(q, ['#9ec3d0', '#e8cf9a', '#c9d8b0']); g.fillRect(0, 0, 128, 100); g.fillStyle = pick(q, ['#4e8a3e', '#b0392b', '#2f5d7c']); g.beginPath(); g.moveTo(0, 100); g.lineTo(50, 40); g.lineTo(90, 100); g.fill(); g.fillStyle = '#f4d35e'; g.beginPath(); g.arc(98, 26, 12, 0, 7); g.fill(); }); box(P, 0.46, 0.36, 0.03, 0x3a2414, 0, -0.18, 0, 2.5); plane(P, 0.4, 0.3, t, 0, 0, 0.017); },
  };
  // fantasy GLTF props (Quaternius CC0) on demand, toon re-shaded like p92 ROOMP
  async function need(names) { const L = new GLTFLoader(); await Promise.all(names.filter((n) => !ROOMP[n]).map((n) => L.loadAsync('vendor/props/fantasy/' + n + '.gltf').then((g) => { g.scene.traverse((o) => { if (o.isMesh) { o.material = new THREE.MeshToonMaterial({ map: o.material.map, gradientMap: GR, color: qn('ptint', 0xcccccc) }); if (o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; o.castShadow = o.receiveShadow = true; if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); } }); ROOMP[n] = g.scene; }).catch(() => { ROOMP[n] = null; }))); }
  function gl(P, n, x, z, h, ry = 0, y = 0, byW) { const s0 = ROOMP[n]; if (!s0) return null; const o = s0.clone(), bb = new THREE.Box3().setFromObject(o), sz = bb.getSize(V3()); const k = byW ? byW / sz.x : h / sz.y; o.scale.setScalar(k); const g = grp(P, x, y, z, ry); o.position.set(-(bb.min.x + sz.x / 2) * k, -bb.min.y * k, -(bb.min.z + sz.z / 2) * k); g.add(o); return g; }
  // ---------- ROOM recipes: palette sets (seed picks one), floor, wall pattern, back wall layout, front piece, signs, light ----------
  // back: list of [item, x] along the back wall (lead stands at x 0, so items flank the head: Rick = story clutter behind the head, soft in DOF)
  const ROOMS = {
    shop: { walls: [['#b9cda4', '#6b4126'], ['#e8d8b0', '#5a6e7a'], ['#c9d8e0', '#7a5232']], wpat: ['plain', 'stripe'], floor: [{ k: 'plank' }, { k: 'checker', c: '#e8e0cf', c2: '#8a3a32' }], front: 'counter', top: ['register', 'jars'], back: [['shelf', -1.6, 'can'], ['shelf', 0, 'jar'], ['shelf', 1.6, 'mix']], side: ['boxes', 'plant'], signs: ['SALE|2 FOR 1', 'OPEN'], light: 'warm', view: 'street', win: 'right' },
    store: 'shop', market: 'shop', pawn: 'shop', grocery: 'shop', bakery: { base: 'shop', top: ['register', 'bread'], back: [['shelf', -1.6, 'box'], ['shelf', 0, 'jar'], ['shelf', 1.6, 'box']], signs: ['FRESH BREAD', 'OPEN'] },
    office: { walls: [['#d8dcd0', '#8a9298'], ['#c9d8e0', '#5a6e7a'], ['#e6dcc8', '#7a6a5a']], wpat: ['plain', 'stripe'], floor: [{ k: 'carpet', c: '#6e7f8e' }, { k: 'carpet', c: '#8a7a6a' }, { k: 'tile', c: '#cfcac0' }], front: 'desk', top: ['monitor', 'papers', 'mug'], back: [['filing', -1.9], ['shelf', -0.9, 'binder', 0.9, 1.6], ['board', 1.4, 'Q3 GOALS|SELL MORE', false, 1.4], ['plant', 2.5]], side: ['coat', 'filing'], signs: ['EMPLOYEE OF THE MONTH'], light: 'cool', view: 'city', win: 'right' },
    bank: { base: 'office', front: 'counter', top: ['papers', 'register'], back: [['filing', -1.9], ['shelf', -0.9, 'binder', 0.9, 1.6], ['vault', 1.0], ['plant', 2.4]], signs: ['NEXT WINDOW PLEASE', 'BANK'] },
    police: { base: 'office', walls: [['#c9d4dc', '#3a4a6a']], back: [['board', -1.4, 'WANTED|$500', false, 1.3], ['filing', 1.0], ['filing', 1.6], ['locker', -2.4, 2]], signs: ['POLICE'], top: ['monitor', 'papers', 'mug'] },
    classroom: { walls: [['#e6dcbc', '#6b8a6a'], ['#d0e0d8', '#8a6a4a']], wpat: ['plain'], floor: [{ k: 'tile', c: '#d8cfba' }, { k: 'plank' }], front: 'desk', top: ['books', 'apple', 'papers'], back: [['board', 1.35, 'A + B = C|HOMEWORK', true, 1.8], ['clock', -0.9], ['shelf', -2.2, 'book', 0.9, 1.4]], side: ['locker', 'plant'], signs: ['READ EVERY DAY'], light: 'cool', view: 'fields', win: 'right' },
    school: 'classroom',
    kitchen: { walls: [['#e8e0c8', '#6e8f9a'], ['#f0e4d0', '#8e3b32'], ['#d8e6d8', '#6b8a6a']], wpat: ['tile'], floor: [{ k: 'checker', c: '#e2dccc', c2: '#6a7480' }, { k: 'tile', c: '#d8c8a8' }], front: 'table', top: ['plate', 'mug', 'bread'], back: [['kitchen', -0.4], ['fridge', 1.55], ['stove', -2.05]], side: ['plant', 'bin'], signs: ['HOME SWEET HOME'], light: 'warm', view: 'fields', win: 'back' },
    diner: { base: 'kitchen', walls: [['#e8e0c8', '#b0392b']], front: 'counter', top: ['plate', 'mug', 'stoolsF'], back: [['kitchen', -0.6], ['shelf', 1.6, 'can', 1.2, 1.0]], signs: ['TODAY: PIE', 'DINER'], view: 'street' },
    restaurant: 'diner', cafe: 'diner',
    bedroom: { walls: [['#c9d4e8', '#f0e8dc'], ['#e8cfc0', '#8a6a5a'], ['#d8e6d0', '#7a5a3a']], wpat: ['paper', 'plain'], floor: [{ k: 'plank' }, { k: 'carpet', c: '#9a8a7a' }], front: 'none', top: [], back: [['bed', 0.5], ['nightstand', -0.55], ['frame', 0.5, 1.75]], side: ['shelf', 'plant'], signs: ['DREAM BIG'], light: 'warm', view: 'night', win: 'right', lead: [-0.9, 0.9] },
    living: { walls: [['#e6dcc8', '#7a5a3a'], ['#c9d8c8', '#7a5232']], wpat: ['paper', 'plain'], floor: [{ k: 'plank' }], front: 'none', top: [], back: [['sofa', 0.3], ['frame', -0.3, 1.6], ['frame', 0.9, 1.7], ['plant', -1.4], ['shelf', 2.2, 'book', 0.8, 1.8]], side: ['tv', 'plant'], signs: [], light: 'warm', view: 'street', win: 'right', lead: [-0.9, 1.0] },
    home: 'living', house: 'living', apartment: 'living',
    bar: { walls: [['#8a6a52', '#4a2c1c'], ['#6a7a62', '#4a2c1c']], wpat: ['plain', 'brick'], floor: [{ k: 'plank', l: 30 }], front: 'counter', top: ['mug', 'bottle', 'mug'], back: [['shelf', -1.2, 'bottle', 1.6, 1.8], ['shelf', 1.2, 'bottle', 1.6, 1.8], ['mirror', 0]], side: ['stool', 'barrel'], signs: ['COLD BEER', 'NO TABS'], light: 'dim', view: 'citynight', win: 'right' },
    pub: 'bar', saloon: 'bar', tavern: { base: 'bar', back: [['g:Shelf_Small_Bottles', -1.2, 1.3], ['g:Barrel', 0.9], ['g:Barrel', 1.6], ['g:Bookcase_2', -2.3]], top: ['g:Mug', 'g:Mug', 'g:CandleStick_Triple'] },
    lab: { walls: [['#bcd0d4', '#6a7a88'], ['#c8d4cc', '#5a7a8a']], wpat: ['tile'], floor: [{ k: 'tile', c: '#d0d8d8' }], front: 'bench', top: ['flasks', 'monitor'], back: [['shelf', -1.6, 'bottle'], ['board', 1.2, 'E = MC2|TEST 47', false, 1.4], ['fridge', 2.4]], side: ['filing', 'plant'], signs: ['DANGER', 'NO FOOD'], light: 'cool', view: 'city', win: 'right' },
    hospital: { walls: [['#b8d0cc', '#6a9a9a'], ['#c8d4e0', '#7a94b0']], wpat: ['plain'], floor: [{ k: 'lino', c: '#c8d8d4' }], front: 'none', top: [], back: [['hbed', -0.9], ['curtain', 0.9], ['monitorStand', -2.0]], side: ['plant', 'bin'], signs: ['WASH YOUR HANDS'], light: 'cool', view: 'city', win: 'right', lead: [0.6, 0.9] },
    clinic: 'hospital', doctor: 'hospital', dentist: 'hospital',
    jail: { walls: [['#9aa0a0', '#6a6e6e']], wpat: ['concrete'], floor: [{ k: 'concrete', c: '#7a7e80' }], front: 'bars', top: [], back: [['cot', -1.2], ['toilet', 1.6], ['tally', 0.4]], side: [], signs: [], light: 'dim', view: 'fields', win: 'bars' },
    prison: 'jail', cell: 'jail',
    tomb: { walls: [['#6e675c', '#332e28']], wpat: ['brick'], floor: [{ k: 'stone', c: '#4e4840' }], front: 'none', top: [], back: [['g:Chest_Wood', -1.7], ['g:Barrel', 1.9]], side: ['g:Barrel'], signs: [], light: 'dim', view: 'night', win: 'back', lead: [-0.9, 0.9] },   /* 2026-12-15: tomb/cave/shelter = dark enclosed stone space (dim light), never a brick store interior */
    library: { walls: [['#c9b48a', '#5a3a22']], wpat: ['plain'], floor: [{ k: 'plank' }, { k: 'carpet', c: '#7a3a32' }], front: 'desk', top: ['books', 'lampD'], back: [['shelf', -2.0, 'book', 1.4, 2.4], ['shelf', -0.6, 'book', 1.4, 2.4], ['shelf', 0.8, 'book', 1.4, 2.4], ['shelf', 2.2, 'book', 1.4, 2.4]], side: ['plant', 'shelf'], signs: ['QUIET PLEASE'], light: 'warm', view: 'fields', win: 'right' },
    workshop: { walls: [['#b8a888', '#5a4a3a']], wpat: ['logs', 'plain'], floor: [{ k: 'plank', l: 34 }, { k: 'concrete', c: '#8a8478' }], front: 'g:Workbench', top: ['g:Pot_1', 'g:Bucket_Metal'], back: [['g:Peg_Rack', -0.4, 1.0, 1.4], ['g:Anvil', 1.4], ['g:Barrel', -1.9], ['g:Crate_Wooden', 2.3]], side: ['boxes', 'barrel'], signs: ['NO REFUNDS'], light: 'warm', view: 'fields', win: 'right' },
    garage: 'workshop', farmhouse: { base: 'workshop', back: [['g:Barrel_Apples', -1.6], ['g:FarmCrate_Apple', 0.3], ['g:FarmCrate_Carrot', 1.1], ['g:Pickaxe_Bronze', 2.2]], signs: ['FARM FRESH'], view: 'farm' },
    cabin: { base: 'workshop', front: 'table', top: ['g:Mug', 'g:CandleStick'], back: [['g:Bookcase_2', -1.6], ['g:Cabinet', 0.5], ['g:Shelf_Simple', 1.8, 1.0, 1.3]], signs: [], view: 'snow' },
    castle: { walls: [['#a89a88', '#6a5a4a']], wpat: ['brick'], floor: [{ k: 'stone' }], front: 'g:Table_Large', top: ['g:Chalice', 'g:CandleStick_Triple', 'g:Scroll_1'], back: [['g:Banner_1', -1.2, 2.4, 0, 0.6], ['g:WeaponStand', 0.6], ['g:Shield_Wooden', 1.8, 0.8, 1.4], ['g:Chest_Wood', -2.2]], side: ['g:Barrel'], signs: [], light: 'dim', view: 'fields', win: 'right' },
  };
  // OUTDOOR places: p20 buildWorld cfg + story set dressing (signs on posts, stalls, facades)
  const PLACES = {
    meadow: { cfg: { ground: 'grass', trees: 2, rocks: 1, flowers: 3, water: 'none', path: true }, dress: ['signpost', 'fence'] },
    field: 'meadow', park: { cfg: { ground: 'grass', trees: 2, flowers: 2, path: true }, dress: ['bench', 'signpost', 'lamp'] }, garden: 'meadow',
    village: { cfg: { ground: 'grass', trees: 1, houses: 3, flowers: 2, path: true }, dress: ['stall', 'signpost', 'cart'] },
    farm: { cfg: { ground: 'grass', trees: 1, houses: 1, flowers: 1, fence: true, path: true }, dress: ['fence', 'crates', 'signpost'] },
    forest: { cfg: { ground: 'grass', trees: 3, rocks: 2, flowers: 1, path: true }, dress: ['signpost'] }, woods: 'forest', jungle: 'forest',
    desert: { cfg: { ground: 'sand', trees: 0, rocks: 2, flowers: 0, path: false }, dress: ['signpost', 'bones'] },
    beach: { cfg: { ground: 'beach', water: 'sea', trees: 1, rocks: 1, flowers: 0, path: false }, dress: ['umbrella', 'signpost'] }, sea: 'beach', island: 'beach',
    lake: { cfg: { ground: 'grass', water: 'pond', trees: 2, flowers: 2 }, dress: ['signpost', 'dock'] }, river: { cfg: { ground: 'grass', water: 'river', trees: 2, flowers: 1 }, dress: ['signpost'] },
    snow: { cfg: { ground: 'snow', trees: 2, rocks: 1, flowers: 0, path: true }, dress: ['signpost'] }, mountain: 'snow', winter: 'snow',
    street: { cfg: { ground: 'grass', trees: 0, rocks: 0, houses: 0, flowers: 0, mountains: false, path: false }, dress: ['street'] }, town: 'street', city: 'street', road: 'street', sidewalk: 'street',
  };
  const res = (T, k) => { let r = T[k]; let guard = 0; while (typeof r === 'string' && guard++ < 4) r = T[r]; if (r && r.base) { const b = res(T, r.base); r = Object.assign({}, b, r); delete r.base; } return r; };
  // ---------- text -> spec (offline; the free AI may give the spec directly) ----------
  const KEY = [
    [/dentist|doctor|clinic|hospital|nurse|surgery|patient|\bward\b/, 'interior', 'hospital'], [/jail|prison|\bcell\b|inmate|locked up/, 'interior', 'jail'], [/tomb|cave|shelter|crypt|burial/, 'interior', 'tomb'], [/police|sheriff|station|detective|\bcops?\b/, 'interior', 'police'],
    [/bank|teller|loan|vault/, 'interior', 'bank'], [/class|school|teacher|lesson|student|exam/, 'interior', 'classroom'], [/office|boss|cubicle|meeting|desk|company|interview|ceo/, 'interior', 'office'],
    [/kitchen|cook|fridge|breakfast|dinner at home/, 'interior', 'kitchen'], [/diner|restaurant|cafe|coffee shop|waiter|waitress/, 'interior', 'diner'], [/bakery|baker|bread/, 'interior', 'bakery'],
    [/bedroom|\bbed\b|sleep|woke|wake up|night stand/, 'interior', 'bedroom'], [/living room|sofa|couch|\btv\b|television|apartment|at home|\bhome\b/, 'interior', 'living'], [/tavern|\binn\b|medieval|knight|\bking\b|castle|throne/, 'interior', /castle|king|throne|knight/],
    [/\bbar\b|pub|saloon|bartender|beer|drink/, 'interior', 'bar'], [/\blab\b|laboratory|scientist|experiment|chemist|invent/, 'interior', 'lab'], [/library|librarian|books?\b/, 'interior', 'library'],
    [/workshop|garage|mechanic|carpenter|blacksmith|tools/, 'interior', 'workshop'], [/\bbarn\b|farmhouse/, 'interior', 'farmhouse'], [/cabin|hut|lodge/, 'interior', 'cabin'],
    [/shop|store\b|cashier|lottery|ticket|pawn|grocery|market stall|counter/, 'interior', 'shop'],
    [/desert|sahara|dune|camel/, 'exterior', 'desert'], [/beach|\bsea\b|ocean|shore|island|tsunami|\bwaves?\b/, 'exterior', 'beach'], [/lake|pond|fishing/, 'exterior', 'lake'], [/river|stream|bridge/, 'exterior', 'river'],
    [/snow|mountain|\bski|winter|\bice\b|arctic/, 'exterior', 'snow'], [/forest|woods|jungle|\btrees?\b/, 'exterior', 'forest'], [/farm|field|crop|cow|sheep/, 'exterior', 'farm'], [/village|town square/, 'exterior', 'village'],
    [/street|city|\broad\b|\bcars?\b|taxi|\bbus\b|sidewalk|downtown|traffic/, 'exterior', 'street'], [/park|bench/, 'exterior', 'park'], [/meadow|hill|grass|outside|picnic/, 'exterior', 'meadow'],
  ];
  SG.fromText = (text, extra = {}) => { const t = ' ' + String(text || '').toLowerCase() + ' '; let kind = 'interior', name = 'shop';
    // 2026-12-08 (cast thread): a place after "in/at/inside/outside the" beats people words ("chef ... in the restaurant while the boss watches" = diner, not office)
    // polish 2026-12-08: the FIRST place named wins (not table order), and "outside the <room>" means the street in front of it
    let hit = null, best = 1e9, outside = false; for (const K of KEY) { const m = t.match(new RegExp('\\b(in|at|inside|outside|on|into|to) (the |a |an |his |her |their |our )?[a-z ]{0,14}?(' + K[0].source + ')')); if (m && m.index < best) { best = m.index; hit = K; outside = m[1] === 'outside'; } }
    hit = hit || KEY.find(([re]) => re.test(t));
    SG.lastHit = !!hit;   /* plan helper: did fromText find a place in THIS text (studio offline plan reads it) */
    if (hit) { const [re, k, n] = hit; kind = k; name = n instanceof RegExp ? (/castle|\bking\b|throne|knight/.test(t) ? 'castle' : 'tavern') : n; if (outside && kind === 'interior' && /shop|store|bank|diner|restaurant|bar|pub|police|library|school|hospital|clinic|garage/.test(name)) { kind = 'exterior'; name = 'street'; } }
    const time = /\b(night|midnight|dark|late at night|late evening)\b/.test(t) && !/\bday \w+\b/.test(t.replace(/day (one|two|three|four|five|six|seven|eight|nine|ten)/, '')) || /\bat night\b|\bmidnight\b/.test(t) ? 'night' : /sunset|dusk|evening/.test(t) ? 'dusk' : /sunrise|dawn|morning/.test(t) ? 'morning' : /storm|rain|thunder/.test(t) ? 'storm' : /golden|afternoon/.test(t) ? 'golden' : 'day';
    const signs = (String(text || '').match(/"([^"]{1,40})"/g) || []).map((s) => s.replace(/"/g, ''));
    let seed = 0; for (const ch of t) seed = (seed * 31 + ch.charCodeAt(0)) | 0;
    return Object.assign(kind === 'interior' ? { kind, room: name } : { kind, place: name }, { time, signs, seed: Math.abs(seed) % 1000 }, extra); };
  SG.ROOMS = Object.keys(ROOMS); SG.PLACES = Object.keys(PLACES);
  // ---------- INTERIOR builder ----------

  // ---------- polish 2026-12-08 (gaps vs Rick): USED surfaces, UPPER-WALL clutter, FOREGROUND pieces (ACT hides any that would cover a face) ----------
  function grimeTex(q, w, h, floor) { return tex(512, 512 * h / w | 0 || 256, (g, W, H) => { g.clearRect(0, 0, W, H);
      if (!floor) { const b = g.createLinearGradient(0, H, 0, H * 0.72); b.addColorStop(0, 'rgba(40,26,16,0.6)'); b.addColorStop(1, 'rgba(40,26,16,0)'); g.fillStyle = b; g.fillRect(0, H * 0.72, W, H * 0.28);   /* dirty skirting band */
        const t = g.createLinearGradient(0, 0, 0, H * 0.2); t.addColorStop(0, 'rgba(30,20,14,0.5)'); t.addColorStop(1, 'rgba(30,20,14,0)'); g.fillStyle = t; g.fillRect(0, 0, W, H * 0.2);   /* smoke-dark ceiling line */
        for (const e of [0, 1]) { const c = g.createLinearGradient(e ? W : 0, 0, e ? W * 0.9 : W * 0.1, 0); c.addColorStop(0, 'rgba(30,20,14,0.5)'); c.addColorStop(1, 'rgba(30,20,14,0)'); g.fillStyle = c; g.fillRect(e ? W * 0.9 : 0, 0, W * 0.1, H); }
        for (let i = 0; i < 5; i++) { const x = q() * W, l = H * (0.15 + q() * 0.35), d = g.createLinearGradient(0, 0, 0, l); d.addColorStop(0, 'rgba(70,50,30,0.4)'); d.addColorStop(1, 'rgba(70,50,30,0)'); g.fillStyle = d; g.fillRect(x, H * 0.05, 3 + q() * 6, l); }   /* drips */
        g.strokeStyle = 'rgba(40,30,25,0.45)'; g.lineWidth = 2; for (let i = 0; i < 14; i++) { const x = q() * W, y = H * (0.75 + q() * 0.2); g.beginPath(); g.moveTo(x, y); g.lineTo(x + 8 + q() * 20, y + (q() - 0.5) * 4); g.stroke(); } }   /* shoe scuffs */
      else { const e = g.createRadialGradient(W / 2, H * 0.45, W * 0.2, W / 2, H * 0.45, W * 0.75); e.addColorStop(0, 'rgba(30,20,12,0)'); e.addColorStop(1, 'rgba(30,20,12,0.6)'); g.fillStyle = e; g.fillRect(0, 0, W, H);   /* dark corners, worn centre */
        const p = g.createLinearGradient(0, 0, 0, H); p.addColorStop(0, 'rgba(255,240,210,0)'); p.addColorStop(0.5, 'rgba(255,240,210,0.08)'); p.addColorStop(1, 'rgba(255,240,210,0)'); g.fillStyle = p; g.fillRect(W * 0.38, 0, W * 0.24, H);   /* walked path */
        for (let i = 0; i < 16; i++) { const x = q() * W, y = q() * H, r = 8 + q() * 40, s2 = g.createRadialGradient(x, y, 0, x, y, r); s2.addColorStop(0, `rgba(${q() > 0.5 ? '50,32,18' : '20,20,20'},${0.22 + q() * 0.2})`); s2.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = s2; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
        g.strokeStyle = 'rgba(20,14,10,0.4)'; g.lineWidth = 2.5; for (let i = 0; i < 24; i++) { const x = q() * W, y = q() * H; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 10, y + (q() - 0.5) * 8, x + 14 + q() * 26, y + (q() - 0.5) * 10); g.stroke(); } } }); }
  let _pool = null; const POOL = () => _pool || (_pool = tex(128, 128, (g, W) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,190,110,0.55)'); r.addColorStop(0.5, 'rgba(255,170,90,0.22)'); r.addColorStop(1, 'rgba(255,160,80,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); }));
  function decal(P, w, h, map, x, y, z, rx, ry) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), Object.assign(cel(0xffffff, map, [0.78, 0.72, 0.78], 0, 0), { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.position.set(x, y, z); m.rotation.set(rx || 0, ry || 0, 0); m.castShadow = m.receiveShadow = false; m.userData.decal = true; P.add(m); return m; }
  function wear(R, WW, DD, q, D, pal) { if (SG.WEAR === false) return;
    // dirt is BAKED into each wall/floor texture (transparent decal planes did not show through the post chain)
    R.children.filter((m) => m.isMesh && m.material && m.material.map && m.geometry.type === 'PlaneGeometry' && Math.abs(m.geometry.parameters.height - 3.2) < 0.01 && m.material.map === SG._wt).forEach((m) => { const w = m.geometry.parameters.width, G2 = grimeTex(q, w, 3.2);
      const t = tex(1024, 512, (g, W, H) => { g.drawImage(SG._wt.image, 0, 0, W, H); g.drawImage(G2.image, 0, 0, W, H); }); m.material = m.material.clone(); m.material.map = t; });
    { const fl = R.children.find((m) => m.isMesh && m.material && m.material.map === SG._ft); if (fl) { const ft = SG._ft, rx = ft.repeat.x, ry = ft.repeat.y, G2 = grimeTex(q, WW, DD, true);
      const t = tex(1024, 1024, (g, W, H) => { for (let i = 0; i < rx; i++) for (let j = 0; j < ry; j++) g.drawImage(ft.image, i * W / rx, j * H / ry, W / rx, H / ry); g.drawImage(G2.image, 0, 0, W, H); }); fl.material = fl.material.clone(); fl.material.map = t; } }
    // upper wall: pipe run + brackets, corner drop, vent, high shelf with boxes/cans, notes, sagging cable (Rick's rooms are busy up high)
    const pc = pick(q, [0x8a8f94, 0xb0a48a, 0x6e7a6a]); { const p = cyl(R, 0.045, WW - 0.3, pc, 0, 0, 0, 2, 10); p.rotation.z = Math.PI / 2; p.position.set(0, 2.93, -1.27); for (let x = -2.6; x <= 2.6; x += 1.3) box(R, 0.06, 0.12, 0.08, 0x4a4a4e, x, 2.86, -1.3, 1.5); }
    cyl(R, 0.045, 3.2, pc, WW / 2 - 0.25, 0, -1.27, 2, 10); box(R, 0.16, 0.16, 0.12, 0x4a4a4e, WW / 2 - 0.25, 0.85, -1.27, 1.5);
    { const v = grp(R, 2.0, 2.62, -1.33); box(v, 0.56, 0.32, 0.05, 0xb8b4aa, 0, 0, 0, 2.5); for (let i = 0; i < 4; i++) box(v, 0.48, 0.025, 0.03, 0x4a4a4e, 0, 0.05 + i * 0.065, 0.03, 0); }
    { const P = grp(R, -WW / 2 + 0.17, 2.38, 3.1, Math.PI / 2); box(P, 1.3, 0.04, 0.3, 0x6b4a32, 0, 0, 0, 2.5); for (const s2 of [-0.5, 0.5]) box(P, 0.04, 0.18, 0.26, 0x4a3424, s2, -0.18, 0, 1.5);
      let x = -0.58; while (x < 0.55) { const k = q(); if (k < 0.45) { const w = 0.2 + q() * 0.16, h = 0.14 + q() * 0.14; box(P, w, h, 0.22, pick(q, [0xb89a6a, 0xa8865a, 0xcab48a, 0x8e6e4a]), x + w / 2, 0.02, 0, 2); x += w + 0.03; } else if (k < 0.75) { cyl(P, 0.05, 0.13, pick(q, [0xb0392b, 0x2f5d7c, 0xc9a24a, 0x7a8a6a]), x + 0.05, 0.02, 0, 1.8, 10); x += 0.12; } else { box(P, 0.05, 0.22, 0.16, pick(q, BOOKC), x, 0.02, 0, 1.5).rotation.z = 0.2; x += 0.09; } } }
    for (let i = 0; i < 3; i++) plane(R, 0.13, 0.13, tex(32, 32, (g) => { g.fillStyle = pick(q, ['#f4e27a', '#f2b8c6', '#bfe3f2', '#f4f0e6']); g.fillRect(0, 0, 32, 32); g.fillStyle = 'rgba(40,30,30,0.5)'; for (let k = 0; k < 3; k++) g.fillRect(5, 8 + k * 7, 14 + (k % 2) * 7, 2); }), WW / 2 - 0.012, 1.55 + (i % 2) * 0.16, 2.95 + i * 0.17, -Math.PI / 2 + (q() - 0.5) * 0.3, true);
    { const c = new THREE.CatmullRomCurve3([V3(-1.2, 3.05, 0.2), V3(-0.4, 2.8, 0.5), V3(0.4, 2.85, 0.7), V3(1.2, 3.05, 0.2)]); mesh(new THREE.TubeGeometry(c, 24, 0.012, 5), cm(0x2a2a2e), 0, 0, 0, R, false); }
    // foreground (between camera and people, low, lower corners; DOF blurs them). userData.fg -> ACT.fgCheck hides any that would cover a face.
    const fgs = []; const mk = (x, z, ry) => { const P = grp(R, x, 0, z, ry); P.userData.fg = true; fgs.push(P); return P; };
    { const P = mk(1.25, 2.45, -0.3); F.plant(P, 1.0 + q() * 0.3, q); }
    { const P = mk(1.6, 2.6, 0.2); const kk = q(); if (kk < 0.5) F.boxes(P, q); else { cyl(P, 0.32, 0.9, 0x7a5232, 0, 0, 0, 3, 16, 0.28); for (const y of [0.15, 0.72]) cyl(P, 0.33, 0.04, 0x3a3a40, 0, y, 0, 0, 16); } }
    { const P = mk(-1.85, 3.1, 0.4); if (q() < 0.5) F.chair(P, pick(q, [0x8a5a3a, 0xb0392b, 0x3f6e46])); else F.stool(P, pick(q, [0xb0392b, 0x2f5d7c])); }
    return fgs; }
  async function interior(spec, R, q) { await loadRoomP(); const D = res(ROOMS, spec.room) || res(ROOMS, 'shop'); const pal = spec.palette != null ? D.walls[spec.palette % D.walls.length] : pick(q, D.walls);
    const night = spec.time === 'night'; const gls = [].concat(D.back || [], (D.top || []).map((t) => [t]), [[D.front]], (D.side || []).map((t) => [t])).map((a) => a[0]).filter((n) => n && n.startsWith('g:')).map((n) => n.slice(2)); await need(gls);
    const wp = pick(q, D.wpat || ['plain']), wt = wallTex({ c: pal[0], low: wp === 'tile' || wp === 'concrete' || wp === 'brick' || wp === 'logs' ? null : pal[1], pat: wp }, q), fl = pick(q, D.floor), ft = floorTex(Object.assign({ c: '#7a4e2e' }, fl), q);
    SG._wt = wt; SG._ft = ft; const WW = 6.4, DD = 7; const floor = mesh(new THREE.PlaneGeometry(WW + 0.4, DD), cel(0xffffff, ft, [0.7, 0.62, 0.66], 0, 0), 0, 0.005, 2.1, R); floor.rotation.x = -Math.PI / 2;
    const wall = (x, z, w, ry) => { const m = plane(R, w, 3.2, wt, x, 1.6, z, ry); return m; }; wall(0, -1.35, WW, 0); wall(-WW / 2, 2.1, DD, Math.PI / 2); wall(WW / 2, 2.1, DD, -Math.PI / 2);
    { /* gate 2026-12-08: the room continues 6 m past its open front (side walls, floor, far wall), so a camera turning sideways never sees the black void */ const f2 = mesh(new THREE.PlaneGeometry(WW + 0.4, 6), floor.material, 0, 0.004, DD / 2 + 2.1 + 3, R); f2.rotation.x = -Math.PI / 2; wall(-WW / 2, DD / 2 + 2.1 + 3, 6, Math.PI / 2); wall(WW / 2, DD / 2 + 2.1 + 3, 6, -Math.PI / 2); wall(0, DD / 2 + 2.1 + 6, WW, Math.PI); }
    { const c = mesh(new THREE.PlaneGeometry(WW + 6, DD + 16), cel(shade(new THREE.Color(pal[0]).getHex(), 0.55)), 0, 3.2, 2.1, R); c.rotation.x = Math.PI / 2; }
    if (D.light !== 'cool') for (const x of [-2.2, -0.7, 0.8, 2.3]) box(R, 0.16, 0.2, DD, 0x7a5232, x, 3.0, 2.1, 3);
    // skirting + wall trim (ink lines at wall/floor joins = Rick's drawn edges)
    box(R, WW, 0.1, 0.03, 0x3a2414, 0, 0, -1.33, 2); for (const s of [-1, 1]) { const b = box(R, 0.03, 0.1, DD, 0x3a2414, s * (WW / 2 - 0.02), 0, 2.1, 2); }
    // back wall layout
    const A = { lead: [0, 0, 0], friend: [-0.95, 0, 1.7], door: null, window: null, seat: null, top: null }; if (D.lead) { A.lead = [D.lead[0], 0, D.lead[1]]; A.friend = [D.lead[0] - 0.95, 0, D.lead[1] + 1.7]; }
    for (const it of D.back || []) { const [n, x, a, b, c] = it; const P = grp(R, x, 0, -1.1);
      if (n.startsWith('g:')) { const g = gl(R, n.slice(2), x, -1.05, a || 1.0, 0, b || 0); continue; }
      if (n === 'shelf') { P.position.z = -1.12; F.shelf(P, b || 1.4, c || 2.0, pick(q, [0x6b4a32, 0x7a5a3e, 0x8a6a4a, 0x5a6a7a]), a || 'mix', q); }
      else if (n === 'board') { P.position.y = 0.95; P.position.z = -1.3; F.board(P, spec.signs && spec.signs[1] ? spec.signs[1] : a, b, c || 2.0, 1.0); }
      else if (n === 'clock') { P.position.set(x, 2.55, -1.3); F.clock(P); }
      else if (n === 'frame') { P.position.set(x, a || 1.8, -1.32); F.frame(P, q); }
      else if (n === 'mirror') { P.position.set(x, 1.55, -1.3); box(P, 1.1, 0.8, 0.04, 0x5a3a22, 0, 0, 0, 3); plane(P, 1.0, 0.7, tex(64, 48, (g) => { const gr = g.createLinearGradient(0, 0, 64, 48); gr.addColorStop(0, '#9ab0b8'); gr.addColorStop(1, '#4a5a68'); g.fillStyle = gr; g.fillRect(0, 0, 64, 48); }), 0, 0.4, 0.025, 0, false); }
      else if (n === 'vault') { P.position.z = -1.3; box(P, 1.3, 1.9, 0.12, 0x8a9298, 0, 0, 0, 4); cyl(P, 0.45, 0.1, 0x6a7278, 0, 0.5, 0.1, 3, 24).rotation.x = Math.PI / 2; for (let i = 0; i < 3; i++) box(P, 0.5, 0.05, 0.05, 0x3a3a40, 0, 1.0, 0.18, 0).rotation.z = i * 1.05; }
      else if (n === 'tally') { P.position.set(x, 1.3, -1.33); plane(P, 0.7, 0.4, tex(128, 72, (g) => { g.strokeStyle = '#2a2a2a'; g.lineWidth = 3; for (let i = 0; i < 17; i++) { const gx = 8 + i * 7 + Math.floor(i / 5) * 6; if (i % 5 === 4) { g.beginPath(); g.moveTo(gx - 30, 50); g.lineTo(gx + 2, 20); g.stroke(); } else { g.beginPath(); g.moveTo(gx, 18); g.lineTo(gx, 54); g.stroke(); } } }), 0, 0, 0, 0); }
      else if (n === 'cot') { P.position.z = -0.8; box(P, 1.8, 0.4, 0.8, 0x6a6e70, 0, 0, 0, 3); box(P, 1.7, 0.1, 0.75, 0x8a7a6a, 0, 0.4, 0, 2); }
      else if (n === 'toilet') { P.position.z = -1.0; cyl(P, 0.2, 0.4, 0xd8dcdc, 0, 0, 0, 3, 14); box(P, 0.4, 0.4, 0.18, 0xd8dcdc, 0, 0.3, -0.2, 3); }
      else if (n === 'monitorStand') { cyl(P, 0.03, 1.4, 0x9a9a9a, 0, 0, 0, 2, 8); box(P, 0.4, 0.3, 0.15, 0x3a3a40, 0, 1.4, 0, 2.5); plane(P, 0.34, 0.22, tex(64, 40, (g) => { g.fillStyle = '#0f2a1f'; g.fillRect(0, 0, 64, 40); g.strokeStyle = '#5ef08a'; g.lineWidth = 2; g.beginPath(); for (let i = 0; i < 64; i++) g.lineTo(i, 20 + (i % 16 === 8 ? -14 : i % 16 === 9 ? 10 : 0)); g.stroke(); }), 0, 1.55, 0.08, 0, false); }
      else if (n === 'bed') { P.position.z = -0.1; F.bed(P, 1.4, pick(q, [0x6b4a32, 0x8a6a4a, 0x5a6e7a]), q); }
      else if (n === 'kitchen') { P.position.z = -1.0; F.kitchen(P, 2.4, new THREE.Color(pal[1]).getHex(), 0xe8e0cf, q); }
      else if (n === 'locker') F.locker(P, a || 3); else if (n === 'plant') F.plant(P, 1, q); else if (n === 'nightstand') F.nightstand(P, 0x6b4a32, q);
      else if (n === 'sofa') { P.position.z = -0.75; F.sofa(P, 1.9, pick(q, [0x6e8a6a, 0x8e5a4a, 0x5a6e8e])); } else if (n === 'curtain') F.curtain(P);
      else if (F[n]) { if (n === 'hbed') P.position.z = -0.1; F[n](P); } }
    // side walls: story texture + window + door (door on the left wall near camera, window opposite)
    const view = spec.view || (night ? (D.view === 'city' || D.view === 'street' ? 'citynight' : 'night') : D.view);
    if (D.win === 'back') A.window = windowOn(R, view, -0.4, 2.15, -1.3, 1.6, 0.75, 0, q).position.toArray();
    else if (D.win === 'bars') A.window = windowOn(R, view, 0.4, 2.3, -1.3, 0.7, 0.45, 0, q, true).position.toArray();
    else { A.window = windowOn(R, view, WW / 2 - 0.05, 1.75, 0.9, 1.5, 1.15, -Math.PI / 2, q).position.toArray(); }
    { const P = grp(R, -WW / 2 + 0.06, 0, 1.2, Math.PI / 2); F.door(P, pick(q, [0x7a5232, 0x5a6e7a, 0x8e3b32])); A.door = [-WW / 2 + 0.3, 0, 1.2]; }
    const sides = D.side || []; sides.forEach((n, i) => { const sx = i === 0 ? -WW / 2 + 0.45 : WW / 2 - 0.45, sz = i === 0 ? 0.0 : -0.6, P = grp(R, sx, 0, sz, i === 0 ? Math.PI / 2 : -Math.PI / 2);
      if (n.startsWith('g:')) { gl(R, n.slice(2), sx, sz, 0.9); return; } if (n === 'barrel') { cyl(P, 0.3, 0.85, 0x7a5232, 0, 0, 0, 3, 16, 0.26); for (const y of [0.15, 0.7]) cyl(P, 0.31, 0.04, 0x3a3a40, 0, y, 0, 0, 16); return; }
      if (n === 'shelf') { F.shelf(P, 1.2, 1.8, 0x6b4a32, 'mix', q); return; } if (n === 'locker') { F.locker(P, 3); return; } if (n === 'tv') { F.tv(P); return; } if (n === 'stool') { for (let k = 0; k < 2; k++) { const s = grp(R, -0.6 + k * 1.2, 0, 1.0); F.stool(s); } return; } if (F[n]) F[n](P, undefined, q); });
    // front piece (between the lead and the camera: cuts the body at the belly, Rick measured ~50 %)
    const fz = 0.45, ctrH = qn('ctrh', 0.95); const fp = D.front;
    if (fp === 'counter') { const P = grp(R, 0.05, 0, fz); F.counter(P, 2.4, ctrH, pick(q, [0x8a5a3a, 0x6e7f8e, 0x8e3b32, 0x5a6e5a]), 0xd9c7a6); A.top = [0, ctrH, fz]; }
    else if (fp === 'desk') { const P = grp(R, 0.05, 0, fz, Math.PI); F.desk(P, 1.7, pick(q, [0x7a5a3e, 0x8a6a4a, 0x6a6e74])); A.top = [0, 0.77, fz]; const ch = grp(R, 0.2, 0, -0.35, 0); F.chair(ch, 0x3a3a44); A.seat = [0.2, 0.47, -0.35]; }
    else if (fp === 'table') { const P = grp(R, 0.1, 0, fz + 0.1); F.table(P, 1.3, 0.8, pick(q, [0x8a6040, 0xc9b48a, 0x6e5a4a])); A.top = [0.1, 0.75, fz + 0.1]; for (const s of [-1, 1]) { const c = grp(R, 0.1 + s * 0.85, 0, fz + 0.1, -s * Math.PI / 2); F.chair(c, 0x6e4a32); } }
    else if (fp === 'bench') { const P = grp(R, 0.05, 0, fz); F.bench(P, 2.4); A.top = [0, 0.94, fz]; }
    else if (fp === 'bars') { const P = grp(R, 0, 0, 1.15); F.bars(P, WW, 3.1); A.friend = [-0.8, 0, 2.0]; }
    else if (fp && fp.startsWith('g:')) { const g = gl(R, fp.slice(2), 0.05, fz, 0, Math.PI, 0, 2.2); if (g) { const bb = new THREE.Box3().setFromObject(g); g.scale.y *= ctrH / (bb.max.y - bb.min.y); } A.top = [0, ctrH, fz]; }
    // things on top of the front piece (job items: Rick ~80 % frames have one)
    if (A.top) (D.top || []).forEach((n, i) => { const x = [-0.65, 0.55, 0.95, -0.2][i % 4], y = A.top[1], z = A.top[2] - 0.02 + (i % 2) * 0.08; if (n.startsWith('g:')) { gl(R, n.slice(2), x, z, n === 'g:CandleStick_Triple' ? 0.32 : 0.16, 0.4, y); return; } const P = grp(R, x, y, z, Math.PI + 0.2);
      if (n === 'register') F.register(P); else if (n === 'monitor') F.monitor(P); else if (n === 'mug') { cyl(P, 0.05, 0.11, pick(q, [0xe8e0cf, 0x8e3b32, 0x2f5d7c]), 0, 0, 0, 2, 10); } else if (n === 'papers') { box(P, 0.3, 0.03, 0.22, 0xf4f0e6, 0, 0, 0, 1.5); box(P, 0.28, 0.03, 0.2, 0xe8e2d4, 0.02, 0.03, 0.01, 1.5).rotation.y = 0.2; }
      else if (n === 'plate') { cyl(P, 0.14, 0.02, 0xf2eee6, 0, 0, 0, 1.5, 18); ball(P, 0.06, 0xc8803a, 0, 0.05, 0, 1.5); } else if (n === 'bread') { for (let k = 0; k < 3; k++) ball(P, 0.08, 0xc8903a, k * 0.12 - 0.12, 0.05, 0, 1.6).scale.set(1.4, 0.7, 0.9); } else if (n === 'books') { for (let k = 0; k < 3; k++) box(P, 0.24, 0.05, 0.17, pick(q, BOOKC), 0, k * 0.05, 0, 1.5).rotation.y = (q() - 0.5) * 0.4; }
      else if (n === 'apple') ball(P, 0.05, 0xc0392b, 0, 0.05, 0, 1.6); else if (n === 'bottle') { cyl(P, 0.04, 0.22, 0x3f6e46, 0, 0, 0, 1.8, 10); cyl(P, 0.014, 0.08, 0x3f6e46, 0, 0.22, 0, 0, 8); } else if (n === 'jars') { for (let k = 0; k < 3; k++) { cyl(P, 0.06, 0.16, 0xd7c9a8, k * 0.14, 0, 0, 2, 10); cyl(P, 0.062, 0.03, 0xb0392b, k * 0.14, 0.16, 0, 0, 10); } }
      else if (n === 'flasks') F.flasks(P, q); else if (n === 'lampD') { cyl(P, 0.08, 0.03, 0x3a5a4a, 0, 0, 0, 2); cyl(P, 0.012, 0.35, 0xc9a24a, 0, 0, 0, 0, 6); cyl(P, 0.12, 0.12, 0x3a6a4a, 0, 0.34, 0, 2, 12, 0.05); } else if (n === 'stoolsF') { for (let k = -1; k <= 1; k++) { const s = grp(R, k * 0.8, 0, fz + 0.65); F.stool(s, 0xb0392b); } } });
    // rug for WS shots (empty floor read as cheap in v2) when there's no front piece clutter
    if ((fl.k === 'plank' || fl.k === 'stone') && q() < 0.6) { const P = grp(R, -0.6, 0, 2.3); F.rug(P, 1.9, 1.2, q); }
    // lights: practical lamps (warm) or ceiling panels (cool) + their point lights
    SG._shade = pick(q, [0x3a5a4a, 0x8e3b32, 0xc9a24a, 0x2f4a6a, 0xe8e0cf]); const li = qn('lampi', 3), warm = D.light !== 'cool', col = warm ? 0xffa04a : 0xf4f6ff;
    for (const [x, z] of [[-1.2, 0.2], [1.2, 0.2], [0, 2.4]]) { const P = grp(R, x, warm ? 3.0 : 3.17, z); P.userData.shade = SG._shade; F.lamp(P, !warm); const p = new THREE.PointLight(col, li * (D.light === 'dim' ? 1.3 : 1) * (night ? 1.1 : 1), 6, 1.6); p.position.set(x, 2.5, z); R.add(p); }
    // story signs: first sign = big poster behind the head (readable), the rest = smaller notices
    const signs = (spec.signs && spec.signs.length ? spec.signs : (D.signs || [])).slice(0, 4); const slots = [[-0.95, 2.15, -1.31, 0.8, 0.6, 0], [1.1, 2.3, -1.31, 0.55, 0.4, 0], [WW / 2 - 0.03, 2.0, 2.4, 0.6, 0.45, -Math.PI / 2], [-WW / 2 + 0.03, 1.9, -0.3, 0.55, 0.42, Math.PI / 2]];
    signs.forEach((s, i) => { if (i === 1 && (D.back || []).some((b) => b[0] === 'board')) return; const [x, y, z, w, h, ry] = slots[i]; poster(R, s.replace(/\|/g, ' '), x, y, z, w, h, ry, null, q); });
    A.fg = wear(R, WW, DD, q, D, pal);
    A.night = night; A.light = D.light; return A; }
  // ---------- EXTERIOR dressing (on top of p20 world) ----------
  let CARS = null; async function cars() { if (CARS) return CARS; CARS = {}; const L = new GLTFLoader(); await Promise.all(['car', 'police_car', 'pickup_truck'].map((n) => L.loadAsync('vendor/vehicles/' + n + '.glb').then((g) => { g.scene.traverse((o) => { if (o.isMesh) { o.material = new THREE.MeshToonMaterial({ map: o.material.map, color: o.material.color, gradientMap: GR }); if (o.material.map) o.material.map.colorSpace = THREE.SRGBColorSpace; o.castShadow = o.receiveShadow = true; } }); CARS[n] = g.scene; }).catch(() => {}))); return CARS; }
  function signpost(P, text, q) { cyl(P, 0.05, 1.7, 0x6b4a32, 0, 0, 0, 3, 8); const b = box(P, 1.0, 0.45, 0.05, 0xd9c08a, 0, 1.3, 0.06, 3); plane(b, 0.92, 0.38, signTex(text, '#e8d4a0', '#3a2414', 256, 106), 0, 0, 0.03); }
  function facade(P, w, h, col, q, sign, nightLit) { const b = box(P, w, h, 0.6, col, 0, 0, 0, 4); const wt = shade(col, 0.55);
    const rows = Math.max(1, Math.floor((h - 2.8) / 1.3)); for (let r = 0; r < rows; r++) for (let k = 0; k < Math.max(1, Math.floor(w / 1.3)); k++) { const x = -w / 2 + 0.65 + k * 1.3; const wy = 3.2 + r * 1.3; const m = box(P, 0.6, 0.8, 0.05, nightLit && q() > 0.4 ? 0xf3d27a : 0x3a4a5a, x, wy, 0.31, 2); box(P, 0.72, 0.06, 0.1, 0xe8e0cf, x, wy - 0.06, 0.32, 1.5); }
    box(P, w - 0.4, 2.0, 0.05, nightLit ? 0xf0c070 : 0x9ec3d0, 0, 0.35, 0.31, 3);   /* night: shop windows glow warm */ box(P, 0.9, 2.2, 0.06, shade(col, 0.6), w / 2 - 0.8, 0, 0.32, 3); const aw = box(P, w - 0.2, 0.08, 0.9, pick(q, [0xb0392b, 0x2f5d7c, 0x3f6e46, 0xe1a63a]), 0, 2.55, 0.7, 3); aw.rotation.x = 0.25;
    if (sign) { const s = box(P, Math.min(w - 0.6, 3.2), 0.55, 0.08, 0xf1e3c2, 0, 2.75, 0.36, 3); plane(s, Math.min(w - 0.6, 3.2) - 0.08, 0.47, signTex(sign, '#f1e3c2', pick(q, ['#b0392b', '#2f5d7c', '#3a2414']), 512, 80), 0, 0.275, 0.045); }
    box(P, w + 0.1, 0.25, 0.7, shade(col, 0.8), 0, h, 0.05, 3); }
  async function exterior(spec, R, q) { const D = res(PLACES, spec.place) || res(PLACES, 'meadow'); const A = { lead: [0, 0, 0], friend: [-0.95, 0, 1.7], door: null, window: null, seat: null, top: null }; const signs = spec.signs || [];
    const night = spec.time === 'night';
    for (const d of D.dress || []) {
      if (d === 'signpost') { if (!signs[0]) continue; const P = grp(R, 1.3, 0, -1.4, -0.25); signpost(P, signs[0], q); }   /* gate: no random WELCOME sign; a sign only when the story names one */
      else if (d === 'fence') for (let i = -4; i <= 4; i++) { const P = grp(R, i * 1.1, 0, -2.6); box(P, 0.08, 0.9, 0.08, 0x8a6a4a, 0, 0, 0, 2); box(P, 1.1, 0.07, 0.04, 0x9a7a5a, 0.55, 0.55, 0, 2); box(P, 1.1, 0.07, 0.04, 0x9a7a5a, 0.55, 0.25, 0, 2); }
      else if (d === 'stall') { await need(['Stall_Empty', 'FarmCrate_Apple', 'Barrel_Apples']); gl(R, 'Stall_Empty', -1.9, -1.5, 2.6, 0.3); gl(R, 'FarmCrate_Apple', -1.4, -0.9, 0.45, 0.3); gl(R, 'Barrel_Apples', -2.6, -0.7, 0.85); }
      else if (d === 'cart') { await need(['Stall_Cart_Empty']); gl(R, 'Stall_Cart_Empty', 2.6, -2.2, 1.6, -0.6); }
      else if (d === 'crates') { await need(['FarmCrate_Apple', 'FarmCrate_Carrot']); gl(R, 'FarmCrate_Apple', -1.6, -1.2, 0.45); gl(R, 'FarmCrate_Carrot', -1.1, -1.5, 0.45, 0.4); }
      else if (d === 'bench') { const P = grp(R, -1.8, 0, -1.4, 0.2); box(P, 1.6, 0.06, 0.45, 0x8a5a3a, 0, 0.45, 0, 2.5); box(P, 1.6, 0.35, 0.05, 0x8a5a3a, 0, 0.55, -0.22, 2.5); for (const s of [-1, 1]) box(P, 0.06, 0.45, 0.4, 0x3a3a40, s * 0.7, 0, 0, 2); A.seat = [-1.8, 0.48, -1.4]; }
      else if (d === 'lamp') { const P = grp(R, 2.2, 0, -1.8); cyl(P, 0.06, 3.2, 0x2f3a3a, 0, 0, 0, 2.5, 8); box(P, 0.3, 0.35, 0.3, 0x2f3a3a, 0, 3.2, 0, 2.5); }
      else if (d === 'bones') { const P = grp(R, -1.6, 0, -1.8); for (let i = 0; i < 4; i++) box(P, 0.5, 0.06, 0.06, 0xeee6d4, (q() - 0.5) * 0.6, 0, (q() - 0.5) * 0.4, 2).rotation.y = q() * 3; ball(P, 0.15, 0xeee6d4, 0.3, 0.12, 0.2, 2.5); }
      else if (d === 'umbrella') { const P = grp(R, -1.8, 0, -1.6); cyl(P, 0.03, 2.1, 0xe8e0cf, 0, 0, 0, 2, 6); const u = mesh(new THREE.ConeGeometry(1.1, 0.45, 10, 1, true), cm(0xd8584a), 0, 2.2, 0, P); u.material = cel(0xd8584a); u.material.side = THREE.DoubleSide; ink(u, 3); }
      else if (d === 'dock') { const P = grp(R, 1.5, 0, -3.2); box(P, 1.4, 0.12, 4, 0x8a6a4a, 0, 0.1, -1.5, 3); }
      else if (d === 'street') { const T = new THREE.Group(); R.add(T);
        const road = mesh(new THREE.PlaneGeometry(60, 7), cel(0xffffff, tex(512, 128, (g, w, h) => { g.fillStyle = '#4a4c52'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(${Math.random() > 0.5 ? '255,255,255' : '0,0,0'},0.05)`; g.fillRect(Math.random() * w, Math.random() * h, 3, 3); } g.fillStyle = '#e8d070'; for (let i = 0; i < 16; i++) g.fillRect(i * 32, h / 2 - 3, 18, 6); }, [4, 1]), [0.7, 0.62, 0.7], 0, 0), 0, 0.1, 4.0, T); road.rotation.x = -Math.PI / 2;
        const walk = mesh(new THREE.PlaneGeometry(60, 4.2), cel(0xffffff, floorTex({ k: 'tile', c: '#bdb6aa' }, q), [0.7, 0.62, 0.7], 0, 0), 0, 0.14, -1.0, T); walk.rotation.x = -Math.PI / 2; walk.material.map.repeat.set(30, 2);
        box(T, 60, 0.2, 0.25, 0x9a948a, 0, 0, 0.95, 2); const back = mesh(new THREE.PlaneGeometry(80, 40), cm(0x6a6e6a), 0, 0.09, 26, T); back.rotation.x = -Math.PI / 2;
        let x = -14; let i = 0; while (x < 14) { const w = 3.2 + q() * 2.2, h = 4.5 + q() * 5; const P = grp(T, x + w / 2, 0, -3.4); facade(P, w, h, pick(q, [0xc9a07a, 0xa8685a, 0xd8d0be, 0x8a9e7a, 0x8fa0b6, 0xa88a98, 0xc8b88a]), q, Math.abs(x + w / 2) < 3 ? (signs[0] || 'CORNER STORE') : i % 2 ? pick(q, ['BARBER', 'BOOKS', 'CAFE', 'HOTEL', 'BAKERY', 'TOYS']) : null, night); x += w + 0.05; i++; }
        for (const lx of [-5, 3.5, 11]) { const P = grp(T, lx, 0, 0.7); cyl(P, 0.06, 3.4, 0x2f3a3a, 0, 0, 0, 2.5, 8); box(P, 0.55, 0.08, 0.2, 0x2f3a3a, -0.25, 3.4, 0, 2); box(P, 0.25, 0.15, 0.25, night ? 0xfff0b0 : 0xe8e0cf, -0.45, 3.28, 0, 2); if (night) { const p = new THREE.PointLight(0xffc070, qn('nlamp', 16), 7, 1.8); p.position.set(lx - 0.45, 3.1, 0.7); T.add(p); const pool = decal(T, 3.6, 3.6, POOL(), lx - 0.45, 0.16, 0.6, -Math.PI / 2); pool.material = new THREE.MeshBasicMaterial({ map: POOL(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2 }); } }   /* polish: night = dark street + warm pools under lamps (Rick), not even fill */
        if (night) { const p = new THREE.PointLight(0xffb060, qn('nshop', 10), 6, 1.6); p.position.set(0, 1.4, -2.2); T.add(p); }
        { const P = grp(T, -2.6, 0, 0.6); cyl(P, 0.13, 0.5, 0xb0392b, 0, 0, 0, 2.5, 10); ball(P, 0.13, 0xb0392b, 0, 0.52, 0, 2); }
        { const P = grp(T, 2.4, 0, -1.2); box(P, 0.6, 0.9, 0.5, 0x2f5d7c, 0, 0, 0, 3); }
        const C = await cars(); const put = (n, cx, cz, ry) => { if (!C[n]) return; const o = C[n].clone(), bb = new THREE.Box3().setFromObject(o), sz = bb.getSize(V3()); const k = 4.2 / Math.max(sz.x, sz.z); o.scale.setScalar(k); const g = grp(T, cx, 0, cz, ry); o.position.set(-(bb.min.x + sz.x / 2) * k, -bb.min.y * k, -(bb.min.z + sz.z / 2) * k); g.add(o); };
        put(pick(q, ['car', 'pickup_truck']), -4.5, 2.2, Math.PI / 2); put('car', 6, 5.2, -Math.PI / 2); T.traverse((o) => { if (o.parent === T && o !== road && o !== walk && o !== back) o.position.y += 0.1; }); A.lead = [0, 0.14, -1.0]; A.friend = [-0.95, 0.14, 0.55];   /* polish: near-far depth like the rooms (side-by-side failed the two-shot gate) */ A.road = [0, 0.1, 4]; A.door = [0.8, 0.14, -3.0]; }
    }
    A.night = night; return A; }
  // ---------- public: build / swap the set ----------
  SG.build = async (spec) => { spec = Object.assign({ kind: 'interior', room: 'shop', time: 'day', signs: [], seed: 1 }, spec); const q = rng(1000 + (spec.seed | 0));
    if (SG.cur) { scene.remove(SG.cur.group); SG.cur.group.traverse((o) => { if (o.geometry) o.geometry.dispose(); }); }
    if (APP._room) APP._room.visible = false;
    let cfg = null; if (spec.kind === 'exterior') { const D = res(PLACES, spec.place) || res(PLACES, 'meadow'); cfg = Object.assign({ ground: 'grass', time: spec.time || 'day', trees: 1, rocks: 1, houses: 0, water: 'none', flowers: 1, mountains: true, path: false, fence: false }, D.cfg, { time: spec.time || 'day' }); await Promise.all([loadNat(), loadSky(cfg.time), cfg.houses ? loadVil() : null]); WCFG = null; APP.still(cfg, [0, 2, 5], [0, 1, 0], 40, false); }
    else { if (!WG) APP.still({ ground: 'grass', time: 'golden', trees: 0, rocks: 0, houses: 0, water: 'none', flowers: 0 }, [0, 2, 5], [0, 1, 0], 40, false); }
    const R = new THREE.Group(); R.position.set(LX, LY, LZ); R.rotation.y = POSE0.yaw; scene.add(R);
    const A = spec.kind === 'exterior' ? await exterior(spec, R, q) : await interior(spec, R, q);
    // anchors -> world space
    const toW = (p) => p ? R.localToWorld(V3(p[0], p[1], p[2])).toArray() : null; R.updateMatrixWorld(true); const anchors = {}; for (const k of ['lead', 'friend', 'door', 'window', 'seat', 'top', 'road']) anchors[k] = toW(A[k]);
    // environment light per set
    const HL = []; scene.traverse((o) => { if (o.isHemisphereLight) HL.push(o); });
    if (spec.kind === 'interior') { if (WG) WG.visible = false; scene.background = new THREE.Color(0x1a110b); scene.fog = new THREE.FogExp2(0x2a1a10, qn('rfog', 0.03));
      const cool = A.light === 'cool', dim = A.light === 'dim'; HL.forEach((o) => { o.color.set(cool ? 0xf6f8ff : 0xfff6ea); o.groundColor.set(cool ? 0x8a8e96 : 0x8a7a66); o.intensity = qn('hemi', 2.6) * (dim ? 0.95 : cool ? 0.6 : 1) * (A.night ? 0.75 : 1); });
      SUN.intensity = qn('suni', 2.0) * (A.night ? 0.25 : 1) * (dim ? 0.8 : cool ? 0.75 : 1); SUN.color.set(A.night ? 0x8a9ad8 : cool ? 0xfff4e8 : 0xffe6c4); }
    else { if (spec.time === 'night') { HL.forEach((o) => { o.intensity *= qn('nhemi', 0.45); }); SUN.intensity *= qn('nsun', 0.35); }   /* polish 2026-12-08: night street lit too evenly */
      if (WG) { WG.visible = true; const st = spec.place && (res(PLACES, spec.place) || {}).dress; const town = st && st.includes('street'); WG.traverse((o) => { if (o.isInstancedMesh) o.visible = !town; else if (o.isMesh && !o.userData.hull) { if (o.userData.vis0 === undefined) o.userData.vis0 = o.visible; let small = false; if (town) { const b = new THREE.Box3().setFromObject(o), z = b.getSize(V3()); small = Math.max(z.x, z.y, z.z) < 3; } o.visible = o.userData.vis0 && !small; } });   /* polish: no stray meadow rocks/pebbles (black dots at night) on the town street */ } }
    if (HSAT) HSAT.saturation = qn('rsat', -0.05);
    SG.cur = { spec, group: R, anchors, cfg, room: spec.kind === 'interior' ? { hx: 3.2, z0: -1.4, z1: 5.6 } : null };   /* gate 2026-12-08: room walls (local) so walks + camera stay inside */ return SG.cur; };
  // ---------- test still: set + two cards + Rick framing ----------
  SG.still = async (spec, sh = {}) => { const key = JSON.stringify(spec); if (!SG.cur || SG.cur.key !== key) { await SG.build(spec); SG.cur.key = key; }
    LEAD.root.visible = false; if (FRIEND) FRIEND.root.visible = false; if (APP._cap) APP._cap.visible = false; if (APP.prop) APP.prop.visible = false; if (STORM) STORM.visible = false;
    if (!APP._cards) APP._cards = { lead: makeCard(window.LEAD_O || { outfit: 'hoodie', top: '#f0662a', pants: '#2c3a5a', shoes: '#2a2230', hairStyle: 'curly', hair: '#5a3620', hat: 'cap', hatCol: '#7a2e26' }), cust: makeCard(window.CUST_O || { outfit: 'trench', top: '#2f8f9d', pants: '#4a4a52', shoes: '#2a2230', hairStyle: 'spiky', hair: '#1e1a18', glasses: true }) };
    const C = APP._cards, A = SG.cur.anchors; C.lead.position.set(...A.lead); C.cust.position.set(...A.friend); C.cust.visible = sh.friend !== false; C.lead.visible = sh.lead !== false;
    C.lead.userData.draw(Object.assign({ weight: qn('cw', 1.2), expr: 'neutral', look: 0.3, L: 'hang', R: 'hang', faceFn: (g, cx, cy) => ourFace(g, cx, cy, { lid: 0.42, lx: 0.5, mouth: 'line' }) }, sh.leadO || {}));
    C.cust.userData.draw(Object.assign({ weight: qn('cw', 1.2), expr: 'neutral', look: -0.4, faceFn: (g, cx, cy) => ourFace(g, cx, cy, { lid: 0.3, lx: -0.8, mouth: 'line', smile: 0.1 }) }, sh.custO || {}));
    const hc = 542 * CARD.MPU, hh = 200 * CARD.MPU, H = [A.lead[0], A.lead[1] + hc, A.lead[2]];
    const fr = STAGE.frame({ H, hh, bearing: POSE0.yaw + (sh.bear ?? 20) * Math.PI / 180, elev: sh.elev ?? 0.05, size: sh.size || 'MS', headH: sh.headH, x: sh.x ?? 0.6, y: sh.y ?? 0.45, fov: sh.fov || 45, aspect: renderer.domElement.width / renderer.domElement.height });
    for (const k in C) { const m = C[k]; m.rotation.set(0, Math.atan2(fr.pos[0] - m.position.x, fr.pos[2] - m.position.z), 0); }
    window.DOFK = qn('dofk', 0.35); APP.cam = { at: () => ({ pos: fr.pos, look: fr.look, fov: fr.fov }) }; APP.render(sh.t || 0.5); LEAD.root.visible = false; if (FRIEND) FRIEND.root.visible = false; if (APP.prop) APP.prop.visible = false; if (STORM) STORM.visible = false;
    (comp ? comp.render() : renderer.render(scene, camera)); if (sh.tune !== false) SG.tune(sh); return fr; };
  // ---------- AUTO BALANCE (no AI): measure the frame, scale lights + grade saturation into the Rick/Zack measured range, max 3 rounds ----------
  // targets = refpack/targets.json medians (MS: bright 0.48, colourful 62); ranges kept a bit inside p25..p75 so every set lands in the ref band.
  SG.TARGET = { bright: [0.44, 0.52], colorful: [52, 74] }; SG.TARGET_DARK = { bright: [0.32, 0.4], colorful: [48, 74] }; SG.TARGET_NIGHT_ST = { bright: [0.1, 0.2], colorful: [10, 99] };   /* gate 2026-12-08: measured AFTER the moonlight grade pass; 0.24-0.31 read as dusk */   /* polish: night street stays dark so the lamp pools read */   /* night/storm: Rick p25 band */
  SG.measure = () => { const s = SG._mc || (SG._mc = document.createElement('canvas')); s.width = 90; s.height = 160; const g = s.getContext('2d', { willReadFrequently: true }); g.drawImage(renderer.domElement, 0, 0, 90, 160); const d = g.getImageData(0, 0, 90, 160).data; let L = 0, rgM = 0, ybM = 0, rgS = 0, ybS = 0; const n = d.length / 4;
    for (let i = 0; i < d.length; i += 4) { const r = d[i], gg = d[i + 1], b = d[i + 2]; L += (r + gg + b) / 3; const rg = r - gg, yb = 0.5 * (r + gg) - b; rgM += rg; ybM += yb; rgS += rg * rg; ybS += yb * yb; }
    rgM /= n; ybM /= n; return { bright: L / n / 255, colorful: Math.hypot(Math.sqrt(rgS / n - rgM * rgM), Math.sqrt(ybS / n - ybM * ybM)) + 0.3 * Math.hypot(rgM, ybM) }; };
  SG.tune = (sh = {}) => { const C = SG.cur; if (!C) return; if (!C.base) { C.base = []; scene.traverse((o) => { if (o.isLight && !o.isAmbientLight && (o.isHemisphereLight || o === SUN || C.group.getObjectById(o.id))) C.base.push([o, o.intensity]); }); C.k = 1; C.sat = HSAT ? HSAT.saturation : 0;
      if (!SG.BC && comp) comp.passes.forEach((p) => (p.effects || []).forEach((e) => { if ('brightness' in e && 'contrast' in e) SG.BC = e; })); SG.bri0 = SG.bri0 ?? (SG.BC ? SG.BC.brightness : 0); C.bri = SG.bri0; if (SG.BC) SG.BC.brightness = C.bri; }
    const T = C.spec.time === 'night' && C.spec.kind === 'exterior' ? SG.TARGET_NIGHT_ST : C.spec.time === 'night' || C.spec.time === 'storm' ? SG.TARGET_DARK : SG.TARGET; let m = SG.measure(); C.log = [m];
    for (let r = 0; r < 3; r++) { const lo = m.bright < T.bright[0], hi = m.bright > T.bright[1], cl = m.colorful < T.colorful[0], ch = m.colorful > T.colorful[1]; if (!lo && !hi && !cl && !ch) break;
      if (lo || hi) { const tb = (T.bright[0] + T.bright[1]) / 2; C.k = Math.min(3, Math.max(C.spec.time === 'night' ? 0.12 : 0.35, C.k * Math.pow(tb / Math.max(0.05, m.bright), 1.6))); C.base.forEach(([o, i]) => { o.intensity = i * C.k; }); if (SG.BC) { C.bri = Math.min(0.18, Math.max(-0.22, C.bri + (tb - m.bright) * 0.85)); SG.BC.brightness = C.bri; } }
      if ((cl || ch) && HSAT) { const tc = (T.colorful[0] + T.colorful[1]) / 2; C.sat = Math.min(0.25, Math.max(-0.35, C.sat + (tc - m.colorful) / 120)); HSAT.saturation = C.sat; }
      (comp ? comp.render() : renderer.render(scene, camera)); m = SG.measure(); C.log.push(m); }
    return m; };
  return SG; })();
window.SETGEN = SETGEN; APP.SETGEN = SETGEN;
try { BOOT('p94_castgen'); } catch (e) {}
// ---- CAST + PROPS GENERATOR (2026-12-08, step 2 of the self-sufficient app). Offline, no AI needed; Gemini may fill the same JSON directly.
// CAST.fromText('a farmer and a police officer argue about a stolen cow') -> [{ role, word, o (rick.js outfit), held (2D prop key|null) }]  lead first
// PROPGEN.fromText(text) -> [{ word, kind: 'held'|'gltf'|'vehicle'|'animal'|'fx', ref, where }]
// CASTGEN.still(text, sh) -> builds SETGEN set + cast cards + props + fx and renders (sheet/test hook). CASTGEN.apply(cast) swaps the two cards.
// Rules: job item first (hat/outfit/held prop tells the job at a glance), >= 4 hue families per frame, our own palettes + ourFace (never Rick's cast),
// the approved lead (orange hoodie, curly brown hair) stays the default lead when the story gives no job.
const CASTGEN = (() => { const CG = {};
  const hash = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
  const rnd = (seed) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
  const pick = (r, a) => a[Math.floor(r() * a.length) % a.length];
  // hue families (muted-rich, Rick-band saturation). Tops pick distinct families across the cast; pants from the neutral/dark list.
  const FAM = { red: ['#c8463a', '#a83a34', '#d9604a'], orange: ['#f0662a', '#e07a34', '#d98a3a'], yellow: ['#e8b83a', '#d9a62e', '#f0c85a'], green: ['#4f8f4a', '#3f7a5a', '#6a9a3e'],
    teal: ['#2f8f9d', '#2a7a7a', '#3a9a8a'], blue: ['#3a64a8', '#2f5a8f', '#4a7ac0'], purple: ['#6a4a8f', '#7a4a7a', '#5a4a9a'], pink: ['#d96a8a', '#c85a7a', '#e08aa0'], brown: ['#8a5a3a', '#7a4a2e', '#9a6a44'] };
  const PANTS = ['#2c3a5a', '#3a3a44', '#4a4a52', '#5a4a3a', '#2f4a3a', '#6b6b3a', '#3a2e2a'], SHOES = ['#2a2230', '#3a2a22', '#22232b'], HAIRC = ['#1e1a18', '#3a2618', '#5a3620', '#7a4a2a', '#2a2a30', '#a87a4a'];
  const famOf = (hex) => { for (const k in FAM) if (FAM[k].includes(hex)) return k; const c = new THREE.Color(hex), hsl = {}; c.getHSL(hsl); if (hsl.s < 0.18 || hsl.l < 0.16 || hsl.l > 0.9) return 'neutral';
    const h = hsl.h * 360; return h < 15 || h >= 345 ? 'red' : h < 40 ? (hsl.l < 0.4 ? 'brown' : 'orange') : h < 65 ? 'yellow' : h < 160 ? 'green' : h < 200 ? 'teal' : h < 255 ? 'blue' : h < 300 ? 'purple' : 'pink'; };
  CG.famOf = famOf;
  // NOTE rick.js 'vest' = orange hi-vis safety vest (workers only); cardigan/office looks use 'suit' with a light top.
  // ROLES: regex -> job look. fam = preferred top families (job colour), fixed = colours the job dictates (lab white etc.). held = rick.js 2D prop.
  const R = (re, d) => Object.assign({ re: new RegExp('\\b(' + re + ')\\b') }, d);
  CG.ROLES = [
    R('doctors?|surgeons?|dentists?|physicians?|vets?', { role: 'doctor', outfit: 'lab', shirt: ['#8dbbe4', '#9ad0b8'], glasses: 0.5, held: 'clipboard', hair: ['hair', 'bald', 'bun'] }),
    R('nurses?|paramedics?', { role: 'nurse', outfit: 'tee', fam: ['teal', 'blue'], held: 'clipboard', hair: ['bun', 'long', 'hair'] }),
    R('scientists?|inventors?|chemists?|researchers?|professor', { role: 'scientist', outfit: 'lab', shirt: ['#e8b83a', '#d96a8a'], glasses: 0.8, held: 'flask', hair: ['spiky', 'bald', 'curly'] }),
    R('police|cops?|officers?|sheriffs?|constables?|guards?|security', { role: 'police', outfit: 'suit', fixedTop: '#2f3e5e', hat: 'cap', hatCol: '#2a3450', tie: '#1e2230', hair: ['hair', 'spiky'] }),
    R('detectives?|spy|spies|investigators?|inspector', { role: 'detective', outfit: 'trench', fam: ['brown', 'yellow'], hat: 'fedora', held: 'magnifier', hair: ['hair'] }),
    R('farmers?|ranchers?|shepherds?|gardeners?|villagers?|peasants?', { role: 'farmer', outfit: 'overalls', fam: ['red', 'yellow', 'green'], hat: 'straw', held: 'pitchfork', hair: ['hair', 'curly'], beard: 0.3 }),
    R('miners?|builders?|construction|workers?|engineers?|plumbers?|mechanics?|welders?|labou?rers?', { role: 'worker', outfit: ['overalls', 'overalls', 'vest'], fam: ['orange', 'blue', 'yellow'], hat: 'hardhat', hatCol: ['#f5c02e', '#f08a2a', '#e8e4da'], held: 'wrench', hair: ['hair'], moustache: 0.3 }),
    R('chefs?|cooks?|bakers?|butchers?|waiters?|waitress', { role: 'cook', outfit: 'lab', shirt: ['#c8463a', '#3a64a8'], hat: null, held: 'coffee', hair: ['bun', 'hair', 'bald'], moustache: 0.4 }),
    R('pilots?|captain|astronauts?|aviators?', { role: 'pilot', outfit: 'pilot', fam: ['brown', 'green'], hat: 'pilot', hair: ['hair'] }),
    R('businessm[ae]n|bosse?s?|ceos?|bankers?|lawyers?|managers?|salesm[ae]n|agents?|investors?|executives?|mayor', { role: 'boss', outfit: 'suit', fam: ['blue', 'purple', 'brown'], dark: true, tie: ['#c8463a', '#e8b83a', '#2f8f9d'], held: 'briefcase', hair: ['hair', 'bald', 'spiky'] }),
    R('millionaires?|billionaires?|rich|tycoons?|baron|lord', { role: 'rich', outfit: 'suit', fixedTop: '#24222a', hat: 'tophat', tie: '#c8463a', held: 'coin', moustache: 0.7, hair: ['hair'] }),
    R('teachers?|librarians?|tutors?|principal|writers?|authors?|poets?', { role: 'teacher', outfit: 'suit', fam: ['green', 'brown', 'purple'], glasses: 0.8, held: 'book', hair: ['bun', 'hair', 'bald'] }),
    R('students?|kids?|boys?|girls?|child|children|sons?|daughters?|teens?|teenagers?|pupils?', { role: 'kid', outfit: 'school', kid: true, backpack: ['#c8463a', '#3a64a8', '#e8b83a'], hair: ['curly', 'pigtails', 'spiky', 'hair'] }),
    R('kings?|queens?|emperors?|roman|senators?|caesar|pharaoh|prince|princess|judges?', { role: 'royal', outfit: 'toga', hat: 'laurel', held: 'scroll', beard: 0.4, hair: ['curly', 'hair'] }),
    R('sailors?|fishermen|fisherman|pirates?|skipper', { role: 'sailor', outfit: 'hoodie', fam: ['blue', 'teal'], hat: 'beanie', hatCol: ['#c8463a', '#2f3e5e'], beard: 0.7, hair: ['hair'] }),
    R('cowboys?|outlaws?|bandits?', { role: 'cowboy', outfit: 'tee', fam: ['brown', 'red'], hat: 'fedora', hatCol: '#8a6a44', moustache: 0.6, hair: ['hair'] }),
    R('thie(f|ves)|robbers?|burglars?|criminals?|hackers?|prisoners?|inmates?', { role: 'thief', outfit: 'hoodie', fixedTop: '#2e2e36', hat: 'beanie', hatCol: '#22222a', hair: ['hair'] }),
    R('runners?|athletes?|players?|boxers?|racers?|climbers?|hikers?|tourists?|travell?ers?|explorers?', { role: 'athlete', outfit: 'tee', fam: ['red', 'blue', 'green', 'yellow'], hat: 'cap', backpack: 0.4, hair: ['hair', 'spiky', 'long'] }),
    R('cashiers?|clerks?|shopkeepers?|bartenders?|barm[ae]n|baristas?|sellers?|vendors?|merchants?|owners?', { role: 'clerk', outfit: 'suit', fam: ['green', 'red', 'teal'], tie: 0.4, hair: ['hair', 'bald', 'bun'] }),
    R('soldiers?|army|troops?|generals?|marines?|warriors?|knights?', { role: 'soldier', outfit: 'pilot', fixedTop: '#5a6a3a', hat: 'hardhat', hatCol: '#5a6a3a', hair: ['hair'] }),
    R('grand(pa|father)|old m[ae]n|elderly|grandad|granddad', { role: 'oldman', outfit: 'suit', fam: ['brown', 'green'], glasses: 0.7, hair: ['bald'], hairCol: '#d8d4cc', moustache: 0.6, beard: 0.4 }),
    R('grand(ma|mother)|granny|old (lady|woman)', { role: 'oldlady', outfit: 'tee', fam: ['purple', 'pink'], glasses: 0.8, hair: ['bun'], hairCol: '#d8d4cc' }),
    R('wife|mom|mother|mum|woman|women|lady|ladies|sister|aunt|girlfriend|she|her', { role: 'woman', outfit: 'tee', fam: ['pink', 'teal', 'purple', 'yellow'], hair: ['long', 'bun', 'pigtails'] }),
    R('husband|dad|father|man|men|guy|brother|uncle|boyfriend|neighbou?r|friend|stranger|customer|he|him', { role: 'man', outfit: 'tee', fam: ['blue', 'green', 'red', 'teal'], hair: ['hair', 'spiky', 'curly'] }),
  ];
  CG.LEAD = { outfit: 'hoodie', top: '#f0662a', pants: '#2c3a5a', shoes: '#2a2230', hairStyle: 'curly', hair: '#5a3620', hat: 'cap', hatCol: '#7a2e26' };   // approved lead
  const val = (r, v, fb) => v == null ? fb : Array.isArray(v) ? pick(r, v) : typeof v === 'number' ? (r() < v) : v;
  // build one outfit from a role; used = hue families already in the frame (to keep >= 4 families and no twins)
  CG.dress = (D, seed, used = new Set(), lead = false) => { const r = rnd(seed); const oc = val(r, D.outfit, 'tee'); const o = { outfit: oc, pants: oc === 'overalls' ? pick(r, ['#5d86b8', '#4a72a8', '#6a8ab0', '#8a6a44']) : pick(r, PANTS), shoes: pick(r, SHOES) };
    let fams = (D.fam || Object.keys(FAM)).filter((f) => !used.has(f)); if (!fams.length) fams = Object.keys(FAM).filter((f) => !used.has(f)); if (!fams.length) fams = Object.keys(FAM);
    o.top = D.fixedTop || pick(r, FAM[pick(r, fams)]); if (D.dark && !D.fixedTop) o.top = '#' + new THREE.Color(o.top).multiplyScalar(0.62).getHexString();
    if (D.shirt) o.shirt = val(r, D.shirt); if (D.tie) { const t = val(r, D.tie, null); if (t) o.tie = t === true ? pick(r, FAM[pick(r, ['red', 'yellow', 'teal'])]) : t; }
    o.hairStyle = val(r, D.hair, 'hair'); o.hair = D.hairCol || pick(r, HAIRC); if (o.hairStyle === 'bald' && !D.hairCol) o.hair = '#3a2618';
    if (D.hat) { o.hat = D.hat; const hc = val(r, D.hatCol, null); if (hc) o.hatCol = hc; else if (D.hat === 'cap' || D.hat === 'beanie') o.hatCol = pick(r, FAM[pick(r, Object.keys(FAM).filter((f) => f !== famOf(o.top)))]); }
    if (D.kid) o.kid = true; for (const k of ['glasses', 'beard', 'moustache', 'goatee']) if (D[k] != null && val(r, D[k], false)) o[k] = true;
    if (D.backpack != null) { const b = val(r, D.backpack, null); if (b) o.backpack = b === true ? pick(r, FAM[pick(r, ['red', 'yellow', 'blue'])]) : b; }
    if (o.glasses === true) o.glasses = r() < 0.5 ? 'round' : 'square'; if (o.moustache === true) o.moustache = o.hairStyle === 'bald' && D.hairCol ? D.hairCol : (typeof o.hair === 'string' ? o.hair : '#4a2e1e');   /* polish 2026-12-08: drawn on ourFace */
    if (o.beard && o.moustache) delete o.moustache; if (o.beard) o.beard = o.hairStyle === 'bald' && D.hairCol ? D.hairCol : o.hair;   /* rick.js beard = colour */
    if (o.hat === 'laurel') { delete o.hat; o.laurel = true; }
    if (lead) { o.hair = CG.LEAD.hair; if (!D.hair || D.role === 'man' || D.role === 'athlete') o.hairStyle = CG.LEAD.hairStyle; }   // lead keeps his hair across jobs
    return o; };
  // cast from story text: roles in order of first mention (lead = first; "I/we" stories -> approved lead). max 4.
  CG.fromText = (text, extra = {}) => { const t = ' ' + String(text || '').toLowerCase().replace(/[’']s\b/g, '') + ' '; const seed = extra.seed ?? hash(t); const hits = [];
    for (const D of CG.ROLES) { const m = t.match(D.re); if (m && !hits.some((h) => h.D.role === D.role)) { // weak pronoun/generic roles only fill empty slots
        const weak = /^(he|him|she|her|man|men|guy|woman|women|lady|friend|stranger|customer)$/.test(m[1]); hits.push({ D, at: m.index + (weak ? 1e4 : 0), word: m[1] }); } }
    // a generic word that is part of a job phrase ("police man", "business woman") does not add a second person
    hits.sort((a, b) => a.at - b.at); const strong = hits.filter((h) => h.at < 1e4);
    let list = hits.filter((h) => h.at < 1e4 || !strong.some((o) => { const i = t.indexOf(' ' + h.word + ' ', o.at); return i >= 0 && i - o.at <= o.word.length + 2; }));   // "police man" = one person
    if (strong.length >= 2) list = list.filter((h) => h.at < 1e4 || !/^(he|him|she|her)$/.test(h.word));
    const plural = (w) => /[^s]s$|men$|children|people|troops|army/.test(w); const out = [], used = new Set();
    const firstPerson = /\b(i|we|me|my|our)\b/.test(t) && !(list[0] && list[0].at < 1e4 && list[0].at < t.search(/\b(i|we|me|my)\b/));
    if (firstPerson || !list.length) { out.push({ role: 'lead', word: 'lead', o: Object.assign({}, CG.LEAD), held: null }); used.add('orange'); }
    for (const h of list) { if (out.length >= (extra.max || 4)) break; const lead = !out.length && extra.keepLead !== false; const o = CG.dress(h.D, seed + out.length * 977, used, lead); used.add(famOf(o.top)); if (o.hatCol) used.add(famOf(o.hatCol));
      out.push({ role: h.D.role, word: h.word, o, held: h.D.held || null });
      if (plural(h.word) && out.length < (extra.max || 4)) { const o2 = CG.dress(h.D, seed + 31 + out.length * 977, used); used.add(famOf(o2.top)); out.push({ role: h.D.role, word: h.word, o: o2, held: null }); } }
    if (out.length < 2) { const D = CG.ROLES.find((x) => x.role === 'man'); const o = CG.dress(D, seed + 5, used); out.push({ role: 'friend', word: 'friend', o, held: null }); }
    // >= 3 hue families on the cast (the set brings the 4th+): give plain/dark members one job-safe accent from an unused family
    const FK = Object.keys(FAM); for (const c of out) { if (CG.fams(out).length >= 3) break; if (c.role === 'lead') continue; const have = new Set(CG.fams(out)); const f = FK.find((k) => !have.has(k) && k !== 'pink'); if (!f) break; const col = FAM[f][0];
      if (c.o.hat === 'cap' || c.o.hat === 'beanie') { if (c.role !== 'police') { c.o.hatCol = col; continue; } } if (c.o.outfit === 'suit' || c.o.outfit === 'lab') { c.o.tie = col; continue; } if (c.o.outfit === 'hoodie' || c.o.outfit === 'tee') { c.o.backpack = col; continue; } c.o.shirt = col; }
    out.fams = CG.fams(out); return out; };
  CG.fams = (cast) => { const s = new Set(); for (const c of cast) for (const k of ['top', 'pants', 'hatCol', 'tie', 'backpack', 'shirt']) if (c.o[k]) { const f = famOf(c.o[k]); if (f !== 'neutral') s.add(f); } return [...s]; };
  // swap the two cards (lead + friend) to new outfits
  CG.apply = (cast) => { if (APP._cards) for (const k in APP._cards) scene.remove(APP._cards[k]); APP._cards = { lead: makeCard(cast[0].o), cust: makeCard((cast[1] || cast[0]).o) }; APP._cast = cast; return APP._cards; };
  return CG; })();

const PROPGEN = (() => { const PG = {};
  const R = (re, kind, ref, where, h) => ({ re: new RegExp('\\b(' + re + ')\\b'), kind, ref, where, h });
  // where: hand (2D held prop on the card), top (on the counter/table anchor), floor (beside lead), back (behind, between lead and friend), road (vehicle lane), air (fx around the subject)
  PG.TABLE = [
    R('phones?|calls?|called|texts?|texted|cell', 'held', 'phone', 'hand'), R('tickets?|lottery|scratch ?cards?', 'held', 'ticket', 'hand'), R('letters?|contracts?|papers?|documents?|deeds?|maps?|notes?|will', 'held', 'scroll', 'hand'),
    R('books?|diary|diaries|journal', 'held', 'book', 'hand'), R('coffee|tea|drinks?', 'held', 'coffee', 'hand'), R('briefcase|suitcase', 'held', 'briefcase', 'hand'),
    R('clipboard|forms?|reports?|charts?', 'held', 'clipboard', 'hand'), R('magnifier|magnifying|clues?', 'held', 'magnifier', 'hand'), R('wrench|tools?|fix|fixed|repair', 'held', 'wrench', 'hand'),
    R('pitchfork|hay', 'held', 'pitchfork', 'hand'), R('potions?|chemicals?|poison|flask|experiments?', 'held', 'flask', 'hand'), R('pipe|smok(e|ed|ing) a', 'held', 'pipe', 'hand'),
    R('coins?|money|cash|gold|dollars?|bucks|treasure|fortune|riches|paid|pay|salary|bribe', 'gltf', 'Coin_Pile', 'top', 0.16), R('treasure|chest', 'gltf', 'Chest_Wood', 'floor', 0.5),
    R('keys?|locked|lock', 'gltf', 'Key_Gold', 'top', 0.12), R('swords?', 'gltf', 'Sword_Bronze', 'floor', 0.9), R('axe|axes', 'gltf', 'Axe_Bronze', 'floor', 0.7),
    R('pickaxe|digs?|digging|dug|mine|mining|gold rush', 'gltf', 'Pickaxe_Bronze', 'floor', 0.8), R('shields?', 'gltf', 'Shield_Wooden', 'floor', 0.6),
    R('lanterns?|lamp', 'gltf', 'Lantern_Wall', 'top', 0.3), R('torch(es)?', 'gltf', 'Torch_Metal', 'floor', 0.6), R('candles?', 'gltf', 'CandleStick_Triple', 'top', 0.3),
    R('bottles?|wine|whiskey|beer|rum', 'gltf', 'Bottle_1', 'top', 0.28), R('mugs?|cups?|pints?', 'gltf', 'Mug', 'top', 0.14), R('barrels?|oil|gunpowder', 'gltf', 'Barrel', 'floor', 0.9),
    R('crates?|boxes|box|packages?|parcels?|cargo|shipment', 'gltf', 'Crate_Wooden', 'floor', 0.6), R('buckets?|water', 'gltf', 'Bucket_Wooden_1', 'floor', 0.4),
    R('ropes?', 'gltf', 'Rope_1', 'floor', 0.3), R('bags?|sacks?|loot', 'gltf', 'Bag', 'floor', 0.5), R('apples?|fruit', 'gltf', 'FarmCrate_Apple', 'floor', 0.45), R('carrots?|vegetables?', 'gltf', 'FarmCrate_Carrot', 'floor', 0.45),
    R('cauldron|soup|stew', 'gltf', 'Cauldron', 'floor', 0.6), R('anvil|blacksmith|forge', 'gltf', 'Anvil', 'floor', 0.6), R('cage|caged|trapped', 'gltf', 'Cage_Small', 'floor', 0.6),
    R('vases?|pots?|pottery', 'gltf', 'Vase_2', 'floor', 0.5), R('chains?|chained', 'gltf', 'Chain_Coil', 'floor', 0.25), R('chairs?|sat|seat', 'gltf', 'Chair_1', 'floor', 0.9),
    R('beds?|slept|sleep|asleep', 'gltf', 'Bed_Twin1', 'back', 0.6), R('scrolls?', 'gltf', 'Scroll_1', 'top', 0.1), R('plates?|dinner|meal|food', 'gltf', 'Table_Plate', 'top', 0.05),
    R('knife|knives', 'gltf', 'Table_Knife', 'top', 0.03), R('cars?|drove|drive|driving|driver', 'vehicle', 'carkit/sedan', 'road', 1.3), R('taxi|cab', 'vehicle', 'carkit/taxi', 'road', 1.3),
    R('police cars?|squad car|cruiser', 'vehicle', 'carkit/police', 'road', 1.4), R('ambulance', 'vehicle', 'carkit/ambulance', 'road', 2.0), R('fire ?trucks?|fire engine', 'vehicle', 'carkit/firetruck', 'road', 2.2),
    R('garbage|trash truck', 'vehicle', 'carkit/garbage-truck', 'road', 2.4), R('trucks?|lorry|pickup', 'vehicle', 'pickup_truck', 'road', 1.8), R('vans?|delivery', 'vehicle', 'carkit/delivery', 'road', 2.0),
    R('race ?cars?|racing', 'vehicle', 'carkit/race', 'road', 1.0), R('suv|jeep', 'vehicle', 'carkit/suv', 'road', 1.7), R('helicopters?|choppers?', 'vehicle', 'airplane_2', 'road', 2.0), R('planes?|airplanes?|aircraft|flew|flight', 'vehicle', 'airplane_1', 'road', 2.6),   /* gate: no helicopter model yet -> small plane stand-in */
    R('boats?|ships?|sailed|canoe', 'vehicle', 'boat', 'road', 1.6), R('cones?|roadworks', 'vehicle', 'carkit/cone', 'floor', 0.5),
    R('dogs?|puppy|puppies', 'animal', 'shiba_inu', 'floor', 0.45), R('cats?|kittens?', 'animal', 'cat', 'floor', 0.3), R('camels?', 'animal', 'camel', 'back', 2.0),
    R('fire|flames?|burn(ed|ing|s)?|blaze', 'fx', 'fire', 'air'), R('sand ?storms?|dust ?storms?|dust', 'fx', 'dust', 'air'), R('smoke|smoking|explod(ed|es)|explosion|blast|crash(ed)?', 'fx', 'smoke', 'air'),
    R('magic|spell|sparkl(e|ing)|shin(y|e|ing)|won|wins?|lucky|jackpot', 'fx', 'sparkle', 'air'), R('sparks?|electric(ity)?|shock(ed)?|lightning', 'fx', 'spark', 'air'),
  ];
  // vehicle names that are not in carkit fall back to the folder root (pickup_truck, airplane_1, boat, police_car)
  PG.fromText = (text, max = 5) => { const t = ' ' + String(text || '').toLowerCase() + ' '; const out = []; let hand = 0;
    for (const P of PG.TABLE) { const m = t.match(P.re); if (!m) continue; if (out.some((o) => o.ref === P.ref)) continue; if (P.kind === 'held' && hand++) continue;
      if (P.kind === 'vehicle' && out.some((o) => o.kind === 'vehicle')) { if (/police|ambulance|fire|garbage|race|taxi/.test(m[1])) { const i = out.findIndex((o) => o.kind === 'vehicle'); out[i] = { word: m[1], kind: P.kind, ref: P.ref, where: P.where, h: P.h, at: m.index }; } continue; }
      out.push({ word: m[1], kind: P.kind, ref: P.ref, where: P.where, h: P.h, at: m.index }); }
    out.sort((a, b) => a.at - b.at); return out.slice(0, max); };
  // ---- loaders: real 3D with our toon + ink (p70 outline sees every mesh) ----
  const CACHE = {}; const toon = (m) => { const n = new THREE.MeshToonMaterial({ map: shareTex(m.map) || null, color: m.map ? qn('ptint', 0xcccccc) : (m.color || new THREE.Color(0xcccccc)), gradientMap: GR, vertexColors: !!m.vertexColors }); if (n.map) n.map.colorSpace = THREE.SRGBColorSpace; return n; };
  const unBlob = (m) => (!m.map && m.color && m.color.isColor && m.color.r + m.color.g + m.color.b < 0.22) ? new THREE.MeshToonMaterial({ color: 0x8a8f94, gradientMap: GR }) : m;   /* a fetched mesh with no texture and a near-black base colour would render as a solid black blob -> mid-grey lit material */
  const polyFile = (w) => String(w).toLowerCase().trim().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 48) || 'prop';   /* poly 2026-12-12: download name — render/fetch_props.js saves with the same rule */
  PG.load = async (P) => { const url = P.kind === 'gltf' ? 'vendor/props/fantasy/' + P.ref + '.gltf' : P.kind === 'poly' ? 'vendor/props/poly/' + polyFile(P.ref) + '.glb' : P.kind === 'animal' ? 'vendor/animals/' + P.ref + '.glb' : 'vendor/vehicles/' + P.ref + '.glb';
    if (P.kind === 'gltf' && ROOMP[P.ref]) return ROOMP[P.ref]; if (CACHE[url] !== undefined) return CACHE[url];
    try { const g = await new GLTFLoader().loadAsync(url); g.scene.traverse((o) => { if (o.isMesh) { o.material = Array.isArray(o.material) ? o.material.map((mm) => unBlob(toon(mm))) : unBlob(toon(o.material)); o.castShadow = o.receiveShadow = true; if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); if (o.isSkinnedMesh) g.scene.userData.skinned = true; } }); CACHE[url] = g.scene; }
    catch (e) { if (P.ref.startsWith('carkit/')) { CACHE[url] = await PG.load(Object.assign({}, P, { ref: P.ref === 'carkit/police' ? 'police_car' : 'car' })); } else CACHE[url] = null; console.log('prop miss ' + url); }
    return CACHE[url]; };
  // poly 2026-12-12: gap-filler from Poly Pizza (the cloud renderer downloads vendor/props/poly/<word>.glb, then re-realizes).
  // Registers one TABLE entry so fromText matches the word like any kit prop; PG.load gives it the toon material, PG.inst scales it to fit.
  PG.addPoly = (word) => { const w = String(word || '').toLowerCase().trim().replace(/\s+/g, ' '); if (!w || PG.TABLE.some((r) => r.kind === 'poly' && r.ref === w)) return false;
    const body = w.split(' ').map((x) => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('\\s+');
    PG.TABLE.unshift({ re: new RegExp('\\b(' + body + ')\\b'), kind: 'poly', ref: w, where: 'floor', h: 0.5 }); return true; };
  // sized clone with feet on y=0, centred
  PG.inst = (s0, h, byLen) => { const o = s0.userData.skinned ? s0 : s0.clone(); o.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(o, true), sz = bb.getSize(V3()); const k = byLen ? byLen / Math.max(sz.x, sz.z) : h / sz.y; if (!isFinite(k) || k <= 0 || k > 1e4) return new THREE.Group();   /* gate 2026-12-15: a degenerate fetched model (no size) becomes nothing, never a black blob */ o.scale.setScalar(k); o.position.set(-(bb.min.x + sz.x / 2) * k, -bb.min.y * k, -(bb.min.z + sz.z / 2) * k); const g = new THREE.Group(); g.add(o); return g; };
  // ---- FX billboards (Kenney particle PNGs, CC0): fire/smoke/sparkle/spark puffs that animate with FX.update(t)
  const TL = new THREE.TextureLoader(), FXT = {}; const tx = (n) => FXT[n] || (FXT[n] = TL.load('vendor/fx/particles/' + n + '.png'));
  const FXDEF = { fire: { tex: ['flame_01', 'flame_03', 'fire_01'], col: 0xffa040, add: true, n: 7, size: 0.5, rise: 0.5, life: 0.9 }, smoke: { tex: ['smoke_01', 'smoke_04', 'smoke_07'], col: 0xb8aa98, add: false, n: 9, size: 1.1, rise: 0.35, life: 2.4, op: 0.55 },
    dust: { tex: ['smoke_01', 'smoke_04', 'smoke_07'], rgb: [1.65, 1.38, 1.0], add: false, n: 12, size: 2.2, rise: 0.12, life: 3.2, op: 0.42 },   /* gate: sandstorm = bright tan dust, not dark smoke */
    sparkle: { tex: ['star_04', 'star_06', 'magic_02'], col: 0xfff0a0, add: true, n: 8, size: 0.22, rise: 0.15, life: 1.4 }, spark: { tex: ['spark_01', 'spark_04'], col: 0xfff2c0, add: true, n: 6, size: 0.3, rise: 0.05, life: 0.4 } };
  PG.fx = (kind, at, P) => { const D = FXDEF[kind]; if (!D) return null; const g = new THREE.Group(); g.position.set(...at); P.add(g); const parts = [];
    for (let i = 0; i < D.n; i++) { const m = new THREE.SpriteMaterial({ map: tx(D.tex[i % D.tex.length]), color: D.rgb ? new THREE.Color().setRGB(...D.rgb) : D.col, transparent: true, depthWrite: false, blending: D.add ? THREE.AdditiveBlending : THREE.NormalBlending, fog: false }); const s = new THREE.Sprite(m); g.add(s); parts.push({ s, ph: i / D.n, dx: (Math.sin(i * 7.3) * 0.5) * D.size, dz: Math.cos(i * 3.1) * 0.3 * D.size }); }
    g.userData.fx = { D, parts }; PG.update.call(null, 0.5, g); return g; };
  PG.update = (t, only) => { const list = only ? [only] : (PG.live || []); for (const g of list) { const F = g.userData.fx; if (!F) continue; const D = F.D;
      for (const p of F.parts) { const k = ((t / D.life) + p.ph) % 1; p.s.position.set(p.dx * (1 + k), D.rise * k * 2, p.dz); const sc = D.size * (0.5 + k * (D.add ? 0.6 : 1.2)); p.s.scale.set(sc, sc, sc); p.s.material.opacity = (D.op || 1) * Math.sin(Math.PI * Math.min(1, k * 1.15)); p.s.material.rotation = p.ph * 6 + k * 0.6; } } };
  // ---- place everything around the set anchors (world space). Returns { group, held } ; held -> card propR
  PG.place = async (props, cur) => { const A = cur.anchors, G = new THREE.Group(); cur.group.add(G); cur.group.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(cur.group.matrixWorld).invert(); const L = (p) => V3(...p).applyMatrix4(inv);
    const lead = A.lead, fr = A.friend || [lead[0] - 1, lead[1], lead[2] + 1.5]; const yaw = POSE0.yaw, fw = [Math.sin(yaw), Math.cos(yaw)], rt = [Math.cos(yaw), -Math.sin(yaw)];
    const off = (b, r, f, y = 0) => [b[0] + rt[0] * r + fw[0] * f, b[1] + y, b[2] + rt[1] * r + fw[1] * f]; let held = null, nf = 0, nt = 0; PG.live = [];
    for (const P of props) { if (P.kind === 'held') { held = held || P.ref; continue; }
      if (P.kind === 'fx') { const at = P.ref === 'fire' && A.top ? off(A.top, -0.4, 0, 0.1) : P.ref === 'smoke' || P.ref === 'dust' ? off(lead, -1.3, -0.6, 0.3) : off(lead, -0.5, 0.2, 1.4); const g = PG.fx(P.ref, L(at).toArray(), G); if (g) PG.live.push(g); continue; }
      const s0 = await PG.load(P); if (!s0) continue; let w, len = null, ry = 0;
      if (P.where === 'top' && A.top) w = off(A.top, (nt++ % 2 ? -0.35 : 0.3), 0);
      else if (P.where === 'road') { w = A.road || off(lead, -2.6, -3.2); len = P.h * 2.6; ry = yaw + Math.PI / 2; }
      else if (P.where === 'back') w = off(lead, -1.9, -1.4);   /* lead sits right of centre (x 0.6): open side = left */
      else { w = off(lead, nf % 2 ? 0.8 : -0.75, 0.2 + 0.35 * Math.floor(nf / 2)); nf++; }
      const g = PG.inst(s0, P.h, len); g.position.copy(L(w)); g.rotation.y = ry + (P.kind === 'animal' ? yaw - 0.6 : yaw * 0 + 0.3); g.userData.word = P.word; G.add(g); }
    cur.propGroup = G; return { group: G, held }; };
  return PG; })();

// ---- HERO PROP RULE (person 2026-12-08): every story shot has ONE big story object close to camera (Rick: lottery ticket in the bin, the toilet),
// lower third on the open side, 22-30 % of frame height, sharp enough to read; the lead stays at Rick's measured head size (MS 10.5 %, hero shots MCU 16 %).
// Pick order: first story prop that is a thing you can hold or put down (held 2D props map to a 3D twin), never fx; vehicles/animals stay in the world.
PROPGEN.HERO3D = { phone: null, scroll: 'Scroll_2', ticket: null, book: 'Book_5', coffee: 'Mug', briefcase: 'Bag', clipboard: 'Book_Simplified_Single', magnifier: null, wrench: null, pitchfork: 'Bucket_Wooden_1', flask: null, pipe: null, coin: 'Coin_Pile' };
// polish 2026-12-08: stories with NO object word still get one story object near camera (Rick always has one): picked by the set
PROPGEN.HERO_SET = { shop: 'Coin_Pile', store: 'Coin_Pile', office: 'Book_Stack_1', bank: 'Coin_Pile_2', police: 'Book_Simplified_Single', classroom: 'BookGroup_Medium_1', school: 'BookGroup_Medium_1', kitchen: 'Pot_1', diner: 'Mug', restaurant: 'Table_Plate', bedroom: 'Vase_2', living: 'Vase_2', home: 'Vase_2', bar: 'Mug', pub: 'Mug', lab: 'Potion_2', hospital: 'Bucket_Metal', clinic: 'Bucket_Metal', jail: 'Chain_Coil', prison: 'Chain_Coil', library: 'BookGroup_Medium_2', workshop: 'Anvil', garage: 'Bucket_Metal', cabin: 'Lantern_Wall', castle: 'Chest_Wood',
  meadow: 'Bag', field: 'FarmCrate_Empty', village: 'Barrel_Apples', farm: 'FarmCrate_Apple', forest: 'Rope_1', desert: 'Pouch_Large', beach: 'Bucket_Wooden_1', lake: 'Bucket_Wooden_1', snow: 'Crate_Wooden', street: 'Bag' };
PROPGEN.fallbackHero = (spec) => { const k = spec && (spec.room || spec.place); const ref = PROPGEN.HERO_SET[k] || 'Crate_Wooden'; return { word: ref.toLowerCase().replace(/_.*/, ''), kind: 'gltf', ref, where: 'floor', h: 0.5, fallback: true }; };
PROPGEN.hero = (props, cast) => { for (const P of props) { if (P.kind === 'gltf' || P.kind === 'poly') return P; if (P.kind === 'held' && PROPGEN.HERO3D[P.ref]) return { word: P.word, kind: 'gltf', ref: PROPGEN.HERO3D[P.ref] }; }
  const h = cast && cast[0] && cast[0].held; return h && PROPGEN.HERO3D[h] ? { word: h, kind: 'gltf', ref: PROPGEN.HERO3D[h] } : null; };
// place the hero on the camera ray through screen point (sx, sy) at distance d, scaled to frac of frame height; sits on the floor / counter top under that ray
PROPGEN.placeHero = async (H, cur, o = {}) => { const s0 = await PROPGEN.load(H); if (!s0) return null; const fov = camera.fov * Math.PI / 180, d = o.d || 1.5, frac = o.frac || 0.26;
  const ndc = V3((o.sx ?? 0.24) * 2 - 1, 1 - (o.sy ?? 0.8) * 2, 0.5).unproject(camera), dir = ndc.sub(camera.position).normalize(), p = camera.position.clone().addScaledVector(dir, d);
  const hgt = frac * 2 * d * Math.tan(fov / 2); let g = PROPGEN.inst(s0, hgt); { const sz = new THREE.Box3().setFromObject(g).getSize(V3()); const big = Math.max(sz.x, sz.z * 0.7); if (big > hgt * 1.3) g = PROPGEN.inst(s0, hgt * hgt * 1.3 / big); }
  g.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.emissive = new THREE.Color(0x3a342c); if (m.material.map) { m.material.emissiveMap = m.material.map; m.material.emissive.set(0x707070); } else { const hsl = {}; m.material.color.getHSL(hsl); if (hsl.l < 0.35) m.material.color.setHSL(hsl.s < 0.1 ? 0.38 : hsl.h, Math.max(hsl.s, 0.35), 0.4); } } });   /* hero reads like Rick's lit FG objects, never a black blob */ const base = cur.anchors.lead[1]; g.position.copy(p); g.position.y -= hgt * 0.5;   /* centre of the object on the ray */
  if (g.position.y < base) { const lift = base - g.position.y; g.position.y = base; void lift; }   /* never under the floor */
  g.rotation.y = Math.atan2(camera.position.x - p.x, camera.position.z - p.z) + 0.5; scene.add(g); PROPGEN._hero && scene.remove(PROPGEN._hero); PROPGEN._hero = g; return g; };
// ---- test/sheet hook: one line of story text -> set + cast + props + fx, framed like Rick (STAGE.frame), auto balanced
CASTGEN.still = async (text, sh = {}) => { const spec = sh.spec || SETGEN.fromText(text); const cast = sh.cast || CASTGEN.fromText(text, sh.castOpt || {}); const props = sh.props || PROPGEN.fromText(text);
  const key = JSON.stringify(spec) + '|' + JSON.stringify(props.map((p) => p.ref)); await SETGEN.build(spec); SETGEN.cur.key = JSON.stringify(spec);
  if (PROPGEN._hero) { scene.remove(PROPGEN._hero); PROPGEN._hero = null; }
  const pl = await PROPGEN.place(props, SETGEN.cur); CASTGEN.apply(cast); const held = cast[0].held || pl.held;
  const leadO = Object.assign({ R: held ? 'hold' : 'hang', propR: held, L: sh.L || 'hang' }, sh.leadO || {}); if (held === 'pitchfork' || held === 'pipe') leadO.R = held === 'pipe' ? 'mouth' : 'staff';
  const fr = await SETGEN.still(spec, Object.assign({}, sh, { leadO, custO: Object.assign({ R: cast[1] && cast[1].held && !held ? 'hold' : 'hang', propR: cast[1] && cast[1].held && !held ? cast[1].held : null }, sh.custO || {}) }));
  let hero = null;
  if (sh.hero !== false) { hero = PROPGEN.hero(props, cast); if (hero) { await PROPGEN.placeHero(hero, SETGEN.cur, sh.heroO || {}); } }
  if (hero || (PROPGEN.live && PROPGEN.live.length)) { PROPGEN.update(sh.t || 0.5); (comp ? comp.render() : renderer.render(scene, camera)); }
  return { fr, spec, cast: cast.map((c) => ({ role: c.role, word: c.word, o: c.o, held: c.held })), fams: cast.fams, props: props.map((p) => p.kind + ':' + p.ref), hero: hero && hero.ref, key }; };
// cast portrait (2D card only, for the cast sheet / app cast picker): returns a PNG data URL
CASTGEN.portrait = (c, opts = {}) => { for (const k of ['top', 'pants', 'shoes', 'hair', 'hatCol', 'tie', 'backpack', 'shirt']) if (c.o[k] != null && typeof c.o[k] !== 'string') console.log('error bad colour ' + k + ' ' + JSON.stringify(c.o)); const m = makeCard(c.o); scene.remove(m); m.userData.draw(Object.assign({ weight: qn('cw', 1.2), expr: 'neutral', look: 0.2, R: c.held ? (c.held === 'pitchfork' ? 'staff' : 'hold') : 'hang', propR: c.held, faceFn: (g, cx, cy) => ourFace(g, cx, cy, { lid: 0.4, lx: 0.3, mouth: 'line' }) }, opts)); const u = m.userData.c.toDataURL('image/png'); m.material.map.dispose(); return u; };
window.CASTGEN = CASTGEN; window.PROPGEN = PROPGEN; APP.CASTGEN = CASTGEN; APP.PROPGEN = PROPGEN;
try { BOOT('p95_acting'); } catch (e) {}
// ================================================================ ACTING TIMELINE (2026-12-08, step 3 of 4 of the self-sufficient app). Offline, no AI.
// ACT.fromText(story) -> beats {t0,t1,text,type,mood,focus,talk,speaker,arms}; ACT.build(beats, cast, props) -> timeline T (per-character keys + shots);
// ACT.frame(T, t) draws both cards + camera and renders; ACT.check(T) = automatic pre-render acting gate; ACT.load(story) = set + cast + props + timeline.
// WHY (Rick, measured + person's rules): face changes ~every 0.5 s with a reason (gaze to partner/prop, thought glance), brows lead the beat by 2 frames,
// blinks on thought changes, mouth flaps ONLY for the speaker, listeners stay still and react ONLY to an on-screen cause (0.2 s late), no constant twitch,
// arms say the verb (point/show/cheer/think/cover mouth/cross), held props big at chest height, ONE big story object near camera,
// the second person fully in frame in two-shots, camera NEVER parks (eased 0.5 s move into each beat, then a slow push in or pull out + small orbit).
const ACT = (() => { const A = {};
  const hash = (s) => { let h = 2166136261; for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
  const sm = (k) => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
  // ---- faces in ourFace units (p92). lid 0 open..1 shut, bY brow lift, bT brow tilt (+ angry, - worried), smile -1..1, eye 'ring' = shock whites
  A.FACE = {
    calm: { lid: 0.42, smile: 0.05, bY: 0.2 }, curious: { lid: 0.24, smile: 0.12, bY: 1.3, bT: -0.4 }, tension: { lid: 0.34, smile: -0.35, bY: 0.5, bT: -1.2 },
    shock: { eye: 'ring', mouth: 'O', bY: 2.6, sweat: 1 }, scared: { eye: 'ring', mouth: 'talk', open: 0.35, bY: 2.2, bT: -1.6, sweat: 0.8 },
    relief: { lid: 0.5, smile: 0.85, bY: 0.8, mw: 4, blush: 0.5 }, happy: { eye: 'arc', mouth: 'grin', bY: 1.6, mw: 4, blush: 0.8 }, sad: { lid: 0.56, ly: -0.6, smile: -0.5, bY: 0.5, bT: -1.5 },
    angry: { lid: 0.5, mouth: 'grit', bY: -0.3, bT: 1.9 }, smug: { lid: 0.56, mouth: 'smirk', bY: 0.3, bT: 0.7 },
    // polish 2026-12-08 (gap vs Rick: few expression shapes): 6 more moods
    excited: { eye: 'ring', mouth: 'grin', bY: 2.2, mw: 6, blush: 0.6 }, nervous: { lid: 0.3, mouth: 'wavy', bY: 1.4, bT: -1.4, sweat: 0.7 }, determined: { lid: 0.48, mouth: 'grit', mw: -6, bY: -0.2, bT: 1.2 },
    confused: { lid: 0.3, mouth: 'wavy', mw: -4, bY: 1.2, bT: -0.8, lx: 0.4, ly: 0.6 }, proud: { eye: 'arc', smile: 0.7, bY: 0.6, mw: 2 }, crying: { lid: 0.62, ly: -0.5, mouth: 'sadO', bY: 0.8, bT: -1.8, tear: 0.5 },
  };
  A.TILT = { curious: 5, sad: -5, smug: 4, angry: -3, relief: 3, happy: 3, tension: -2, confused: 7, proud: 4, crying: -6, nervous: -3, excited: 3, determined: -2 };
  // ---- words -> mood / arms (offline). First match wins; order = strongest first.
  const W = (re) => new RegExp('\\b(' + re + ')', 'i');
  A.MOODS = [['shock', W('suddenly|crash|explod|boom|collaps|arrest|caught|died|dead|realiz|disappear|stolen|exploded|struck|screamed|fake|instead')],
    ['excited', W('jackpot|can.t believe|amazing|incredible|screamed with joy')], ['happy', W('won|wins|million|rich|lucky|celebrat|cheer|laugh')], ['crying', W('cri(ed|es)|cry|tears|sobb')], ['relief', W('saved|finally|free|safe|smil|thank')],
    ['angry', W('angry|furious|yell|shout|refus|fired|hated|rage')], ['sad', W('sad|cri(ed|es)|cry|alone|broke|poor|nothing left|lost everything')],
    ['scared', W('scared|afraid|panic|terrified|trapped')], ['nervous', W('nervous|sweat|shak|worried|anxious|hesitat')], ['determined', W('determined|refused to give up|kept going|never gave up|had to|must')],
    ['confused', W('confus|no idea|didn.t understand|puzzl|huh')], ['proud', W('proud|built|made it|did it|succeed')], ['tension', W('but|until|however|danger|risk|secret|hid|lie|lied|tried|only|wait|warn')],
    ['curious', W('found|notic|wonder|why|what|strange|weird|asked|idea|plan|decided|thought')], ['smug', W('genius|smart|clever|trick|fooled|of course|well,')]];
  A.ARMS = [['cheer', W('won|wins|yes|celebrat|cheer|hooray|jackpot|million')], ['holdUp', W('show|held up|holding|ticket|look at this|this one')],
    ['point', W('look|there|pointed|see|that one|over there')], ['mouth', W('oops|gasp|shh|whisper|secret|realiz|oh no')], ['chin', W('think|wonder|idea|plan|hmm|why|figure')],
    ['cross', W('refus|no way|never|angry|furious|fired')], ['wave', W('hi|hello|bye|wave|greet')], ['thumb', W('ok|deal|great|good job|agreed')], ['hip', W('boss|proud|confident|smug|genius')]];
  const SAYS = /"[^"]+"|“[^”]+”|\b(said|says|asked|told|tells|replied|yelled|shouted|whispered|answered)\b/i;
  const syll = (w) => Math.max(1, (w.toLowerCase().replace(/e\b/, '').match(/[aeiouy]+/g) || []).length);
  // ---- story text -> beats. Narrator pace ~2.8 words/s (Rick ~2.7-3.0); each clause one beat (>= 1.0 s)
  A.fromText = (story, opts = {}) => { const wps = opts.wps || 3.7; A._lastProp = -9;   /* Rick narrator 3.71 w/s, speech from frame 0 (31 of 31 shorts) */ const parts = String(story).replace(/\s+/g, ' ').split(/(?<=[.!?]["”]?)\s+(?=[A-Z"“])|,\s+(?=but |so |then |until |and then )/i).map((s) => s.trim()).filter(Boolean);
    const cast = opts.cast || []; const rx = cast.slice(0, 2).map((c) => c && c.word ? new RegExp('\\b(' + c.word.replace(/s$/, '') + '|' + c.word.split(/\s+/).pop().replace(/s$/, '') + ')', 'i') : null), second = cast[1] && cast[1] !== cast[0] ? rx[1] : null; let t = 0, lastSpk = 1, lastSub = 0; const out = [];
    const who = (s) => { let best = -1, at = 1e9; rx.forEach((r, i) => { if (!r || (i && !second)) return; const m = r.exec(s); if (m && m.index < at) { at = m.index; best = i; } }); const pr = /\b(he|she|they|i|we)\b/i.exec(s); if (pr && pr.index < at) best = lastSub; return best < 0 ? lastSub : best; };
    parts.forEach((txt, i) => { const nw = txt.split(/\s+/).length, d = Math.max(1.0, nw / wps + 0.2); let mood = 'calm'; for (const [m, re] of A.MOODS) if (re.test(txt)) { mood = m; break; }
      if (i === parts.length - 1 && mood === 'calm') mood = 'smug'; let arms = null; for (const [a, re] of A.ARMS) if (re.test(txt)) { arms = a; break; }
      const talk = SAYS.test(txt), q = /"([^"]+)"|“([^”]+)”/.exec(txt); let speaker = 0; const sub = who(txt.split(SAYS)[0] || txt); lastSub = sub; if (talk) { speaker = sub; lastSpk = speaker; }
      const pw = (opts.props || []).filter((p) => p.word && new RegExp('\\b' + p.word, 'i').test(txt)).map((p) => p.word); A._seen = i === 0 ? new Set() : A._seen || new Set(); let hasProp = pw.some((w) => !A._seen.has(w)); pw.forEach((w) => A._seen.add(w));   /* gate: only the FIRST mention of an object gets an insert (Rick: one insert per object) */ if (!hasProp && A._lastProp === i - 1 && /\b(it|that)\b/i.test(txt) && /scratch|read|open|look|check|show|held|hold|unfold|stare/i.test(txt)) hasProp = true; if (hasProp) A._lastProp = i;   /* gate 2026-12-08: 'he scratched IT' = the object from the line before -> insert close-up */ const two = second && second.test(txt);
      const type = i === 0 ? 'place' : mood === 'shock' ? (/crash|explod|boom|struck|collaps/i.test(txt) ? 'impact' : 'reveal') : talk ? 'dialogue' : hasProp ? 'insert' : mood === 'tension' ? 'threat' : 'cause';
      if (i === 0) hasProp = false; const focus = talk ? (speaker ? 'friend' : 'lead') : hasProp ? 'prop' : sub === 1 ? 'friend' : two ? 'two' : 'lead';   /* gate: acting on the object = insert close-up, whoever does it */
      out.push({ t0: +t.toFixed(2), t1: +(t + d).toFixed(2), text: txt, spoken: q ? (q[1] || q[2]) : txt, type, mood, focus, talk, speaker, arms, propSub: focus === 'prop' ? sub : undefined }); t += d; });
    // Rick changes the framing every ~2.1 s (24 per minute): a beat longer than 2.6 s splits into framings of ~2 s (same idea, words shared out)
    const res = []; for (const b of out) { const d = b.t1 - b.t0, n = d > 2.6 ? Math.round(d / 2.1) : 1; if (n < 2) { res.push(b); continue; } const W = String(b.spoken || b.text).split(/\s+/);
      for (let k = 0; k < n; k++) { const w0 = Math.floor(W.length * k / n), w1 = Math.floor(W.length * (k + 1) / n); res.push(Object.assign({}, b, { t0: +(b.t0 + d * k / n).toFixed(2), t1: +(b.t0 + d * (k + 1) / n).toFixed(2), spoken: W.slice(w0, w1).join(' '), part: k, type: k ? (b.type === 'place' ? 'cause' : b.type) : b.type, arms: k ? null : b.arms })); } }
    return res; };
  // ---- FIX A (2026-12-15): a character appears ONLY from the line that first names them. The LEAD is in every beat; any other
  // character (cast[1]) is hidden until the first beat whose text names their word (singular/plural) or, for a female character,
  // uses her pronoun (she/her) — and stays visible only while the lines keep naming them. b.cast = which of T.cast is on screen.
  A.beatCasts = (T) => { const cs = T.cast || [], B = T.beats; const w = cs[1] && cs[1].word ? String(cs[1].word).trim() : '';
    const esc2 = (x) => String(x).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); const last = w.split(/\s+/).pop() || '';
    const rx = w ? new RegExp('\\b(' + esc2(w) + 's?|' + esc2(last.replace(/s$/, '')) + 's?)\\b', 'i') : null;
    const fem = w ? /^(girl|woman|wife|lady|mother|mom|mum|sister|daughter|grandma|granny|queen|princess|waitress|nurse|she|her)$/i.test(last) : false;
    let vis = false, any = false;
    B.forEach((b) => { if (rx && (rx.test(b.text) || (fem && /\b(she|her|hers)\b/i.test(b.text)))) { vis = true; any = true; } b.cast = vis && cs[1] ? [0, 1] : [0]; });
    if (rx && !any) B.forEach((b) => (b.cast = cs[1] ? [0, 1] : [0]));   /* friend never named by word: old two-card behaviour (one-place stories) */
    return T; };
  // ---- beats -> timeline keys per character (0 lead, 1 friend)
  A.inRoom = (p, m = 0.3) => { const C = SETGEN.cur; if (!C || !C.room) return p; const R = C.group, r = C.room; R.updateMatrixWorld(true); const l = R.worldToLocal(V3(...p)); l.x = Math.max(-r.hx + m, Math.min(r.hx - m, l.x)); l.z = Math.max(r.z0 + m, l.z); return R.localToWorld(l).toArray(); };
  A.build = (beats, cast = [], props = []) => { const R = rng(hash(beats.map((b) => b.text).join('|'))); const held = [cast[0] && cast[0].held, cast[1] && cast[1].held]; { const ins = beats.find((b) => b.focus === 'prop' && b.propSub != null); if (ins && !held[ins.propSub] && held[1 - ins.propSub]) { held[ins.propSub] = held[1 - ins.propSub]; held[1 - ins.propSub] = null; } }   /* gate: the one who acts on the object holds it */
    const chars = [0, 1].map((ci) => ({ keys: [], arms: [], blinks: [], talk: [], held: held[ci] || null }));
    let prevMood = ['calm', 'calm'];
    beats.forEach((b, bi) => { const subj = b.talk ? b.speaker : b.focus === 'friend' ? 1 : b.focus === 'prop' ? (held[1] && !held[0] ? 1 : 0) : 0;   /* gate: on an insert the HOLDER acts (raises the object) */ const cause = /impact|reveal/.test(b.type) || ['shock', 'happy', 'angry', 'scared', 'excited', 'crying'].includes(b.mood);
      for (const ci of [0, 1]) { const C = chars[ci], me = ci === subj, lead = ci === 0;
        // expression: subject takes the beat mood; listener keeps its last mood unless an on-screen cause lands (then reacts 0.2 s late)
        const mood = me ? b.mood : cause ? (b.mood === 'happy' && !lead ? 'curious' : b.mood) : prevMood[ci] === 'shock' || prevMood[ci] === 'scared' ? 'tension' : prevMood[ci];
        const t0 = me ? b.t0 - 0.07 : b.t0 + (cause ? 0.2 : 0.35); const changed = mood !== prevMood[ci]; prevMood[ci] = mood;
        // gaze reasons: partner (talking/listening), prop (named), down (thinking), camera-side (punch line). New gaze every ~0.5 s for the subject (Rick ~0.5 s face change)
        const tgts = me ? (b.focus === 'prop' ? ['prop', 'partner', 'prop'] : b.talk ? ['partner', 'partner', 'down', 'partner'] : b.mood === 'curious' || b.mood === 'tension' ? ['down', 'partner', 'away', 'partner'] : ['partner', 'away', 'partner', 'cam']) : ['partner'];
        const step = me ? 0.5 + R() * 0.12 : 9; let k = 0;
        for (let t = t0; t < b.t1 - 0.12; t += step, k++) { const g = tgts[k % tgts.length]; C.keys.push({ t: Math.max(0, t), mood, gaze: g, dl: me && k ? (R() - 0.5) * 0.08 : 0, change: k === 0 && changed, beat: bi, subj: me }); if (!me) break; }
        if (changed && mood !== 'shock' && mood !== 'scared') C.blinks.push(Math.max(0, t0 + 0.04));   // blink on a thought change
        // arms: the verb for the subject; listener crosses only on angry cause; held items stay up at chest height
        let arm = me ? (b.arms || (b.mood === 'shock' || b.mood === 'scared' ? 'out' : null)) : (cause && b.mood === 'angry' ? 'cross' : null);
        if (!arm) arm = C.held ? (me && b.focus === 'prop' ? 'holdUp' : 'hold') : (me && b.mood === 'smug' ? 'hip' : 'hang');
        if (C.held && (arm === 'hang' || arm === 'hip')) arm = 'hold'; if (!C.held && (arm === 'holdUp' || arm === 'hold')) arm = 'point';
        C.arms.push({ t: Math.max(0, me ? b.t0 + 0.05 : b.t0 + 0.3), R: arm === 'cross' || arm === 'chin' || arm === 'mouth' || C.held ? arm : arm, L: arm === 'cheer' || arm === 'out' ? arm : arm === 'cross' ? 'cross' : 'hang' });
        // talk: syllable flaps for the speaker only
        if (b.talk && me) { const words = String(b.spoken || b.text).split(/\s+/).filter(Boolean); const ns = words.reduce((s, w) => s + syll(w), 0) + words.length * 0.35; const s0 = b.t0 + 0.08, s1 = b.t1 - 0.12, per = (s1 - s0) / ns; let tt = s0;
          for (const w of words) { const v = (w.match(/[aeiouy]+/gi) || ['a']); for (let s = 0; s < syll(w); s++) { const vv = v[s % v.length].toLowerCase(); C.talk.push({ t: tt, d: per, amp: /a|o/.test(vv) ? 1 : /u/.test(vv) ? 0.55 : 0.7 }); tt += per; } tt += per * 0.35; } } } });
    // idle blinks every 2.6-4.4 s (seeded), never inside a shock ring
    for (const C of chars) { const end = beats[beats.length - 1].t1; for (let t = 1.2 + R() * 1.5; t < end; t += 2.6 + R() * 1.8) if (!C.blinks.some((x) => Math.abs(x - t) < 1.2)) C.blinks.push(t); C.blinks.sort((a, b) => a - b); }
    const T = { beats, chars, dur: beats[beats.length - 1].t1, cast, props }; A.beatCasts(T);
    const fi = T.beats.findIndex((b) => b.cast && b.cast.includes(1));
    if (fi > 0 && !T.beats[fi].talk) T.beats[fi].focus = 'friend';   /* FIX A reveal: the camera moves lead -> the one who just entered */
    if (fi > 0 && SETGEN.cur && SETGEN.cur.anchors) { const An = SETGEN.cur.anchors, yaw = POSE0.yaw, fw = [Math.sin(yaw), Math.cos(yaw)], rt = [Math.cos(yaw), -Math.sin(yaw)]; const Lp = An.lead, Fp = An.friend || Lp;
      T.spots = { 1: { from: fi, pos: A.inRoom([Lp[0] + rt[0] * 0.6 + fw[0] * 2.6, Fp[1], Lp[2] + rt[1] * 0.6 + fw[1] * 2.6], 0.7) } }; }   /* reveal: they stand ahead, at a distance, from that beat on */
    T._bh = A.beatHero(T); T.shots = A.shots(T); return T; };
  // ---- v8 WALK-INS (person 2026-12-08 "walks need work"; Rick: 0-1 slow walk per reel, ~2 steps/s, camera follows, travel otherwise done by camera)
  // One walk per 10 s at most. A beat whose words say someone walks/comes in/enters/arrives -> that person walks INTO their place during the beat;
  // else, if there is a second person, they walk in to their place during the opening (place) beat. Path crosses the frame (side-on to the camera),
  // speed 0.55 m/s at 2 steps/s (stride 0.28 m), eased start/stop, small step bob, card leans 3 deg into travel. The shot follows the walker (s.follow).
  A.WALKRX = /\b(walk(s|ed|ing)?|came in|comes in|stepp?ed in|enter(s|ed)?|arriv(e|es|ed)|went up to|came up to|approach(ed|es)?|strolled|wandered in)\b/i;
  A.STEPS = 2; A.WSPD = 0.55;
  A.planWalks = (T, opts = {}) => { const C = APP._cards, B = T.beats, W = []; for (const m of [C.lead, C.cust]) m.userData.home = m.position.toArray(); if (opts.walks === false) return W; const max = Math.max(1, Math.floor(T.dur / 10));
    const add = (ci, i) => { if (W.length >= max || W.some((w) => w.ci === ci)) return; const b = B[i], m = ci ? C.cust : C.lead; if (!m.visible) return; if (b.cast && !b.cast.includes(ci)) return; if (ci && T.spots && T.spots[1]) return;   /* FIX A: only a visible character walks; the revealed friend keeps her spot */ const to = [m.position.x, m.position.y, m.position.z], o = ci ? C.lead : C.cust;
      const d = Math.min(2.8, Math.max(1.3, b.t1 - b.t0 - 0.25)), len = d * A.WSPD * 0.8, yb = POSE0.yaw + (T.shots[i] ? T.shots[i].bear : 0) * Math.PI / 180, rt = [Math.cos(yb), -Math.sin(yb)];
      const sg = Math.sign((to[0] - o.position.x) * rt[0] + (to[2] - o.position.z) * rt[1]) || 1; let from = [to[0] + rt[0] * sg * len, to[1], to[2] + rt[1] * sg * len]; from = A.inRoom(from, 0.7);   /* gate 2026-12-08: walk-ins start INSIDE the room (old man walked in from outside the wall -> camera followed him into the black void) */
      W.push({ ci, beat: i, t0: b.t0, t1: b.t0 + d, to, from }); };
    B.forEach((b, i) => { if (A.WALKRX.test(b.text) && !b.talk) add(b.focus === 'friend' ? 1 : 0, i); });
    if (!W.length && C.cust.visible && B.length > 1 && (!B[0].cast || B[0].cast.includes(1)) && !(T.spots && T.spots[1])) add(1, 0);
    W.forEach((w) => { const s = T.shots[w.beat]; s.follow = w.ci; s.why += ' + walk-in, camera follows'; }); return W; };
  const wOf = (T, ci, t) => (T.walks || []).find((w) => w.ci === ci && t < w.t1 + 1e-6 && (t >= w.t0 - 1e-6 || w === T.walks.find((x) => x.ci === ci)));
  // eased walk progress: 0.35 s speed-up and slow-down, constant pace between
  const wk = (w, t) => { const D = w.t1 - w.t0, a = Math.min(0.35, D / 3), u = Math.max(0, Math.min(D, t - w.t0)), vm = 1 / (D - a); return u < a ? vm * u * u / (2 * a) : u > D - a ? 1 - vm * (D - u) * (D - u) / (2 * a) : vm * (u - a / 2); };
  A.beatIx = (T, t) => { const B = T.beats; let i = 0; while (i < B.length - 1 && t >= B[i + 1].t0) i++; return i; };
  A.posAt = (T, ci, t) => { const w = wOf(T, ci, t), m = ci ? APP._cards.cust : APP._cards.lead;
    if (!w) { const sp = T && T.spots && T.spots[ci]; if (sp && A.beatIx(T, t) >= sp.from) return sp.pos.slice();   /* FIX A: reveal spot (ahead, at a distance) from that beat on */
      return m.userData.home ? m.userData.home.slice() : [m.position.x, m.position.y, m.position.z]; }
    const k = Math.min(1, wk(w, t)); return w.from.map((v, j) => v + (w.to[j] - v) * k); };
  A.walkPh = (T, ci, t) => { const w = wOf(T, ci, t); if (!w || t >= w.t1) return null; const D = w.t1 - w.t0, dist = Math.hypot(w.to[0] - w.from[0], w.to[2] - w.from[2]); return wk(w, t) * dist / (A.WSPD / A.STEPS) / 2; };   /* cycles: 1 cycle = 2 steps */
  // ---- camera shots per beat (STAGE recipes) ; size by beat job, max one CU per 6 s, cut only when the subject swaps sides (max 3)
  A.shots = (T) => { let lastCU = -9, cuts = 0, prevSub = 0; return T.beats.map((b, i) => { const Hd = (T.chars || []).map((c) => !!c.held), sub = b.focus === 'friend' ? 1 : b.focus === 'prop' ? (Hd[1] && !Hd[0] ? 1 : Hd[0] ? 0 : b.propSub === 1 ? 1 : 0) : 0;   /* gate: an insert frames whoever holds the object */ let s;
      if (i === 0) s = { size: 'MS', headH: 0.075, x: 0.58, y: 0.5, bear: 8, elev: 0.45, why: 'say where first' };
      else if (b.focus === 'prop') s = { size: 'MCU', headH: 0.13, x: 0.6, y: 0.42, bear: 16, elev: 0.12, prop: true, why: 'story object big + face reading it' };
      else if ((b.type === 'impact' || b.type === 'reveal') && b.t0 - lastCU > 6) { s = { size: 'CU', headH: 0.27, x: 0.52, y: 0.44, bear: 10, elev: 0.03, why: 'punch: the face IS the story' }; lastCU = b.t0; }
      else if (b.type === 'impact' || b.type === 'reveal' || b.mood === 'shock') s = { size: 'MCU', headH: 0.17, x: 0.56, y: 0.43, bear: 14, elev: 0.05, why: 'reaction to the cause' };
      else if (b.talk || b.focus === 'two') s = { size: 'MCU', headH: 0.13, x: 0.64, y: 0.45, bear: 24, elev: 0.08, two: true, why: 'talker big, listener in depth (near-far, Rick two_MCU)' };
      else s = { size: i % 2 ? 'MCU' : 'MS', headH: i % 2 ? 0.15 : 0.105, x: 0.6, y: 0.44, bear: 18 + (i % 3) * 4, elev: 0.08, why: 'job / thinking' };
      if (sub) { s.bear = -s.bear - 8; s.x = 1 - s.x; } s.sub = sub; s.cut = i > 0 && sub !== prevSub && cuts < 3; if (s.cut) cuts++; prevSub = sub;
      s.dir = i % 2 ? -1 : 1; s.orb = (i % 2 ? -1 : 1) * 0.8; if (i === 0) { s.open = true; s.dir = 1; }   /* opening never parks: slow orbit + push from the first frame (Rick opens moving) */ const d = b.t1 - b.t0; s.punchT = d >= 1.4 ? Math.min(d - 0.5, 0.75 + (d - 1.4) * 0.35) : null; s.punch = ((b.focus === 'two' || b.type === 'place') && i) || i % 3 === 2 ? -0.16 : 0.2;   /* Rick: ~2 pushes per pull */ return s; }); };
  // ---- evaluate one character at time t -> card draw options
  const lastKey = (L, t) => { let k = null; for (const x of L) { if (x.t <= t) k = x; else break; } return k || L[0]; };
  A.pose = (T, ci, t) => { const C = T.chars[ci], key = lastKey(C.keys, t); const base = Object.assign({ lid: 0.42, mouth: 'line' }, A.FACE[key ? key.mood : 'calm'] || {}); const F = Object.assign({}, base);
    if (key) { const g = key.gaze, side = ci ? -1 : 1; F.lx = g === 'partner' ? -0.8 * side : g === 'prop' ? 0.3 * side : g === 'down' ? 0.25 * side : g === 'away' ? 0.75 * side : 0.15; F.ly = (F.ly || 0) + (g === 'down' || g === 'prop' ? -0.8 : 0); if (F.lid != null) F.lid = Math.max(0, F.lid + key.dl); }
    // shock ring fades back to tension after 0.9 s (Rick holds the take, then settles)
    if (key && (key.mood === 'shock') && t - key.t > 0.9) Object.assign(F, A.FACE.tension, { eye: undefined, mouth: 'line', sweat: 0.6 });
    if (F.sweat) F.sweat = Math.min(F.sweat, sm((t - (key ? key.t : 0)) / 0.25));
    for (const bt of C.blinks) if (t >= bt && t < bt + 0.12 && F.eye !== 'ring') { F.lid = 1; break; }
    const tq = Math.floor(t * 12) / 12, tk = C.talk.find((x) => tq >= x.t && tq < x.t + x.d); if (tk) { F.mouth = 'talk'; F.open = tk.amp * Math.max(0.15, Math.sin(Math.PI * (tq - tk.t + 1 / 24) / tk.d)); }   /* on twos */ else if (C.talk.some((x) => Math.abs(t - x.t) < 0.25)) { F.mouth = 'talk'; F.open = 0.05; }
    // arms: 0.25 s blend from the previous pose
    let ai = 0; while (ai < C.arms.length - 1 && C.arms[ai + 1].t <= t) ai++; const a = C.arms[ai], pa = C.arms[Math.max(0, ai - 1)], kk = sm((t - a.t) / 0.25);
    const bl = (p, q) => p === q || kk >= 1 ? q : kk <= 0 ? p : { a: p, b: q, t: kk }; const Rr = bl(pa.R, a.R), Ll = bl(pa.L, a.L);
    // head: mood tilt (eased), talk nods on syllables, a pop on the cause, breathing; nothing else (no dancing)
    const drift = 0.6 * (Math.sin(2 * Math.PI * t / 2.7 + ci * 1.9) + Math.sin(2 * Math.PI * t / 4.1 + ci * 0.7)), mt = drift + (A.TILT[key && key.mood] || 0) * sm((t - (key ? key.t : 0)) / 0.3), nod = tk ? Math.sin(Math.PI * (t - tk.t) / tk.d) * 1.6 * tk.amp : 0;
    const pk = key && (key.mood === 'shock' || key.mood === 'scared') && key.change ? t - key.t : -1, pop = pk < 0 ? 0 : pk < 0.17 ? 0.04 * sm(pk / 0.17) : pk < 0.46 ? 0.04 - 0.09 * sm((pk - 0.17) / 0.29) : pk < 0.75 ? -0.05 * (1 - sm((pk - 0.46) / 0.29)) : 0;   /* take: 4f squash, 7f stretch, 7f settle */
    const breath = Math.sin(t * 2.1 + ci * 1.7) * 0.006, useHeld = C.held && /hold|holdUp|staff|mouth/.test(typeof a.R === 'string' ? a.R : 'hold');
    const wph = A.walkPh(T, ci, t); return { walk: wph, weight: qn('cw', 1.2), expr: 'neutral', look: ci ? -0.4 : 0.3, L: Ll, R: Rr, propR: useHeld ? C.held : null, propS: qn('props', 1.6), headTilt: mt + nod, squash: pop + breath, faceFn: (g, cx, cy, e, l, O) => ourFace(g, cx, cy, F, O), _F: F };
  };
  // ---- ONE big story object near camera (Rick: bin + ticket, toilet): move the first real 3D prop forward toward the camera side and scale it up
  A.hero = (cur) => { const G = cur && cur.propGroup; if (!G || !G.children.length) return null; const o = G.children.find((c) => !c.userData.fx); if (!o) return null;
    const yaw = POSE0.yaw, fw = [Math.sin(yaw), Math.cos(yaw)], rt = [Math.cos(yaw), -Math.sin(yaw)], L = cur.anchors.lead; G.updateMatrixWorld(true); const w = o.getWorldPosition(V3()); const onTop = w.y > L[1] + 0.3;
    const base = onTop && cur.anchors.top ? cur.anchors.top : L, r = onTop ? -0.45 : -0.7, f = onTop ? 0.25 : 0.95; const tgt = V3(base[0] + rt[0] * r + fw[0] * f, onTop ? w.y : L[1], base[2] + rt[1] * r + fw[1] * f);
    o.position.copy(G.worldToLocal(tgt)); o.scale.multiplyScalar(qn('herok', 1.5)); o.userData.hero = true; return o; };
  // ---- FIX B/C (2026-12-15): each beat shows THE object its line names near the lead, with the matching action. Flying things
  // (plane/helicopter/bird/jet) go HIGH in the SKY and cross the frame (their set is forced open outdoor by studio.js); a blindfold
  // sits over the lead's eyes; bats flutter at his face; a footprint trail lies on the ground leading away. Kit/fetch misses are
  // skipped silently (never a crash, never a black blob: fetched models without textures/normals are dropped by the loader already).
  A.FLYRX = /\b(helicopters?|choppers?|planes?|airplanes?|aircraft|jets?|birds?)\b/i;
  A.HOLDRX = /\b(bottles?|flasks?|canteens?)\b/i; A.DRINKRX = /\b(drink|drinks|drinking|drank|sip|sips|sipped|sipping|pees?|peeing|peed)\b/i;   /* bottle lines hold the prop IN the hand, not beside him */
  A.TRAILRX = /\bfoot ?prints?\b|\btracks?\b/i; A.BATRX = /\bbats?\b/i; A.BLINDRX = /\bblindfold(ed)?\b/i;
  const escR = (x) => String(x).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  A.mkBats = (G) => { const mat = new THREE.MeshToonMaterial({ color: 0x2a241f, gradientMap: GR }); const g = new THREE.Group();
    for (let i = 0; i < 6; i++) { const b = new THREE.Group(); b.userData.ph = i * 1.37; b.add(new THREE.Mesh(new THREE.SphereGeometry(0.022, 6, 5), mat));
      for (const sgn of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.05), mat); w.position.x = sgn * 0.055; w.rotation.y = sgn * 0.7; w.rotation.z = sgn * 0.35; b.add(w); }
      g.add(b); } G.add(g); return g; };
  A.mkBlindfold = (G) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.075, 0.02), new THREE.MeshToonMaterial({ color: 0x4a3a32, gradientMap: GR })); G.add(m); return m; };
  A.mkTrail = (G, T) => { const An = (SETGEN.cur && SETGEN.cur.anchors) || {}, L = An.lead || [0, 0, 0], sp = T && T.spots && T.spots[1] ? T.spots[1].pos : null;
    const to = sp || [L[0] + Math.sin(POSE0.yaw) * 2.4, L[1], L[2] + Math.cos(POSE0.yaw) * 2.4]; const g = new THREE.Group(); const mat = new THREE.MeshBasicMaterial({ color: 0x6e5a40 });
    for (let i = 0; i < 9; i++) { const u = (i + 1) / 10; for (const sgn of [-1, 1]) { const m = new THREE.Mesh(new THREE.CircleGeometry(0.055, 10), mat);
      m.rotation.x = -Math.PI / 2; m.rotation.z = (i % 2 ? 0.4 : -0.4) + sgn * 0.2; m.scale.y = 1.5;
      m.position.set(L[0] + (to[0] - L[0]) * u + sgn * 0.09, L[1] + 0.02, L[2] + (to[2] - L[2]) * u + (i % 2 ? 0.05 : -0.05)); g.add(m); } }
    G.add(g); return g; };
  A.beatHero = (T) => { const G = SETGEN.cur && SETGEN.cur.propGroup, B = T.beats; if (!G || !B || !B.length) return [];
    const out = []; const find = (w) => G.children.filter((o) => o.userData.word && new RegExp('^' + escR(w) + 's?$', 'i').test(o.userData.word));
    B.forEach((b, i) => { const txt = (b.text || '') + ' ' + (b.heroW || ''); let mode = null, objs = [];
      if (A.FLYRX.test(txt)) mode = 'sky'; else if (A.BLINDRX.test(txt)) mode = 'blindfold'; else if (A.BATRX.test(txt)) mode = 'bats'; else if (A.TRAILRX.test(txt)) mode = 'trail'; else if (A.HOLDRX.test(b.heroW || '') || A.DRINKRX.test(txt)) mode = 'held'; else if (b.heroW) mode = 'near';
      if (!mode) return; if (b.heroW) objs = find(b.heroW);
      if (!objs.length && mode === 'held') { for (const w of ['bottle', 'flask', 'canteen']) { objs = find(w); if (objs.length) break; } }
      if (!objs.length && mode === 'bats') objs = [A.mkBats(G)]; else if (!objs.length && mode === 'blindfold') objs = [A.mkBlindfold(G)]; else if (!objs.length && mode === 'trail') objs = [A.mkTrail(G, T)];
      if (!objs.length) return;   /* kit/fetch miss: that object is skipped silently */
      const big = b.heroW && /soldier|person|people|villager|\bman\b|\bmen\b|woman|girl|boy/i.test(b.heroW);
      objs.forEach((o) => { o.visible = false; o.userData.beatHero = true; const bb = new THREE.Box3().setFromObject(o), sz = bb.getSize(V3());
        if (mode === 'sky') { if (sz.y > 0.01) o.scale.multiplyScalar(1.05 / sz.y); o.userData._bhH = 1.05; }
        else if (mode === 'held') { if (sz.y > 0.01) o.scale.multiplyScalar(0.3 / sz.y); o.userData._bhH = 0.3; }
        else if (mode === 'near') { o.userData._bhH = sz.y; if (sz.y > 0.01 && sz.y < (big ? 1.5 : 0.42)) { o.scale.multiplyScalar((big ? 1.55 : 0.42) / sz.y); o.userData._bhH = big ? 1.55 : 0.42; } } });
      if (mode === 'held' && T.chars && T.chars[0]) T.chars[0].arms.forEach((a) => { if (a.t >= b.t0 - 0.1 && a.t <= b.t1) a.R = 'holdUp'; });   /* the lead raises the bottle instead of letting it hang */
      out.push({ from: i, to: mode === 'blindfold' || mode === 'trail' ? B.length - 1 : i, mode, objs }); });
    for (let j = out.length - 2; j >= 0; j--) { const a = out[j], c = out[j + 1]; if (a.mode !== 'sky' || c.mode !== 'sky' || a.objs[0] !== c.objs[0] || a.to !== c.from - 1) continue; a.to = c.to; out.splice(j + 1, 1); }   /* one long crossing over consecutive sky beats */
    return out; };
  A.beatDraw = (T, t, bi, fr) => { const E = T._bh; if (!E || !E.length) return; const cam = fr ? fr.pos : camera.position.toArray(), Lp = A.posAt(T, 0, t);
    const yaw = POSE0.yaw, fw = [Math.sin(yaw), Math.cos(yaw)], rt = [Math.cos(yaw), -Math.sin(yaw)];
    E.forEach((e) => e.objs.forEach((o) => (o.visible = false)));
    for (const e of E) { if (bi < e.from || bi > e.to) continue;
      for (const o of e.objs) { o.visible = true;
        if (e.mode === 'sky') { const B = T.beats, u = Math.max(-0.1, Math.min(1.1, (t - B[e.from].t0) / Math.max(0.4, B[e.to].t1 - B[e.from].t0)));
          o.position.set(Lp[0] + (u - 0.5) * 8, Lp[1] + 6, Lp[2] + 4); o.rotation.set(0.1, Math.PI / 2, 0); }   /* fixed high world Y well above the lead, crossing left->right, nose along travel (never unprojected onto the ground) */
        else if (e.mode === 'blindfold') { const h = headAt(0, t), dx = cam[0] - h[0], dy = cam[1] - h[1], dz = cam[2] - h[2], dl = Math.hypot(dx, dy, dz) || 1;
          o.position.set(h[0] + dx / dl * 0.07, h[1] - 0.05, h[2] + dz / dl * 0.07); o.lookAt(V3(...cam)); }   /* cloth over the lead's eyes */
        else if (e.mode === 'bats') { const h = headAt(0, t); o.position.set(h[0], h[1] - 0.05, h[2]);
          o.children.forEach((c) => { const ph = c.userData.ph || 0; c.position.set(Math.cos(t * 2.2 + ph) * 0.4, Math.sin(t * 3.1 + ph * 2) * 0.1, Math.sin(t * 2.2 + ph) * 0.4); c.rotation.y = -t * 3 + ph; c.rotation.z = Math.sin(t * 13 + ph) * 0.5; }); }
        else if (e.mode === 'trail') { /* static: prints on the sand leading away, placed at build time */ }
        else if (e.mode === 'held') { const p = [Lp[0] + rt[0] * -0.25 + fw[0] * 0.35, Lp[1] + 1.0, Lp[2] + rt[1] * -0.25 + fw[1] * 0.35]; o.position.set(p[0], p[1], p[2]); o.rotation.y = yaw + 0.4; }   /* IN the lead's raised hand: just in front, hand height — never floating beside him */
        else { const hold = (o.userData._bhH || 0.5) < 0.7; const p = [Lp[0] + rt[0] * -0.72 + fw[0] * 0.95, Lp[1] + (hold ? 1.05 : 0), Lp[2] + rt[1] * -0.72 + fw[1] * 0.95];
          o.position.set(p[0], p[1], p[2]); o.rotation.y = Math.atan2(cam[0] - p[0], cam[2] - p[2]) + 0.5; } } } };
  // ---- camera at t: eased 0.5 s move into the beat's framing (or a cut), then never parks: push in / pull out + orbit drift; two-shots fit both heads
  const pc = new THREE.PerspectiveCamera(45, 9 / 16, 0.05, 500);
  const proj = (fr, p) => { pc.fov = fr.fov; pc.aspect = renderer.domElement.width / renderer.domElement.height; pc.position.set(...fr.pos); pc.lookAt(...fr.look); pc.updateMatrixWorld(true); pc.updateProjectionMatrix(); const v = V3(...p).project(pc); return [(v.x + 1) / 2, (1 - v.y) / 2, v.z]; };
  // v2 (person: "camera glitching"): ALL per-beat decisions (angle turn, fit-both scale, cuts) are made ONCE before frame 0 (A.prep), never mid-beat;
  // each move starts from where the last beat's drift ENDED (no start pop); subject point blends too; big changes become one of max 3 clean cuts, the rest ease over 0.9 s.
  const HC = () => 542 * CARD.MPU, HH = () => 200 * CARD.MPU, ASP = () => renderer.domElement.width / renderer.domElement.height;
  const headOf = (m) => [m.position.x, m.position.y + HC(), m.position.z];
  A.headAt = (ci, t) => headAt(ci, t); A.HH = () => HH();   /* gate 2026-12-08: for app/qgate.js glitch scan */
  const headAt = (ci, t) => { const C = APP._cards, m = ci ? C.cust : C.lead, P = A.cur && t != null ? A.posAt(A.cur, ci, t) : [m.position.x, m.position.y, m.position.z]; return [P[0], P[1] + HC(), P[2]]; };
  const propOf = (s, t) => { const C = APP._cards, m = s.sub ? C.cust : C.lead, ci = s.sub ? 1 : 0, T = A.cur;
    /* gate 2026-12-08: aim at the object the LINE names: a placed 3D prop with that word first; the held item only when the line names it (or says it/this); else no insert */
    const bi = T ? T.shots.indexOf(s) : -1, txt = bi >= 0 ? T.beats[bi].text : ''; const G0 = SETGEN.cur && SETGEN.cur.propGroup;
    if (txt && G0) { const o = G0.children.find((c) => c.userData.word && !c.userData.fx && new RegExp('\\b' + c.userData.word, 'i').test(txt)); if (o) { const bb = new THREE.Box3().setFromObject(o), c = bb.getCenter(V3()), sz = bb.getSize(V3()); return { H: [c.x, c.y, c.z], hh: Math.max(0.25, Math.min(1.2, sz.y)), sizeK: 2.6 }; } }
    const hw = T && (T.props || []).filter((p) => p.kind === 'held').map((p) => p.word); if (txt && !(hw || []).some((w) => new RegExp('\\b' + w, 'i').test(txt)) && !/\b(it|this|that one)\b/i.test(txt)) return null;
    if (T && T.chars[ci].held) { const p = t != null ? A.posAt(T, ci, t) : m.position.toArray(); return { H: [p[0], p[1] + 1.18, p[2]], hh: 0.62, sizeK: 2.3 }; }   /* gate: aim at where the holder IS at t (not where the card was left) */
    const G = SETGEN.cur && SETGEN.cur.propGroup, o = G && G.children.find((c) => !c.userData.fx); if (!o) return null; const bb = new THREE.Box3().setFromObject(o), c = bb.getCenter(V3()), sz = bb.getSize(V3()); return { H: [c.x, c.y, c.z], hh: Math.max(0.25, Math.min(1.2, sz.y)), sizeK: 2.6 }; };
  const subjH = (s, t) => { const C = APP._cards; let H = headAt(s.sub ? 1 : 0, t); if (s.follow != null && t != null) { const W = headAt(s.follow, t), L = headAt(s.follow ? 0 : 1, t); return [W[0] * 0.65 + L[0] * 0.35, W[1] * 0.65 + L[1] * 0.35, W[2] * 0.65 + L[2] * 0.35]; } if (s.prop) { const P = propOf(s, t); if (P) return P.H; } if (s.prop && APP._hero) { const p = APP._hero.getWorldPosition(V3()); H = [(H[0] * 2 + p.x) / 3, (H[1] * 2 + p.y + 0.2) / 3, (H[2] * 2 + p.z) / 3]; } return H; };
  const gro = (s) => (s.dir > 0 ? 0.06 : -0.03);   /* zoom <= 8 %/s (Rick 813-framing study) */
  // v7 (person 2026-12-08): the camera inside each line COPIES the moves Rick made on the same kind of line (vendor/rickmoves.json from
  // agents/tools/rick_moves.py: tracker runs per linelib line, by meaning). Only the move's kind, length, speed curve and strength are copied;
  // what it aims at is OUR subject (the thing the line names). Never Rick's whole path (Ex-Boss lesson).
  const cv = (c, u) => { u = Math.max(0, Math.min(1, u)) * 10; const k = Math.floor(u); return k >= 10 ? c[10] : c[k] + (c[k + 1] - c[k]) * (u - k); };
  A.RATE = { PUSH: 0.42, PULL: 0.28, CREEP: 0.05, TRUCK: 28, PAN: 0.05, TILT: 0.02 };
  const rkFx = (s, dt) => { const o = { lh: 0, bear: 0, x: 0, y: 0 }; if (!s.rk) return o; for (const r of s.rk) { if (r.entry) continue; const f = r.k === 'HOLD' ? 0 : cv(r.c, (dt - r.t) / r.d); if (f <= 0) continue; const R = A.RATE[r.k] || 0, st = Math.min(1.6, r.st);
      if (r.k === 'PUSH') o.lh += Math.log(1 + R * r.d * st) * f; else if (r.k === 'PULL') o.lh -= Math.log(1 + R * r.d * st) * f; else if (r.k === 'CREEP') o.lh += R * r.d * f;
      else if (r.k === 'TRUCK') o.bear += r.s * R * r.d * st * f; else if (r.k === 'PAN') o.x -= r.s * R * st * f; else if (r.k === 'TILT') o.y += r.s * R * f; }
    o.lh = Math.max(-0.35, Math.min(0.35, o.lh)); o.bear = Math.max(-25, Math.min(25, o.bear)); o.x = Math.max(-0.08, Math.min(0.08, o.x)); return o; };
  const prof = (s, dt) => Math.exp(rkFx(s, dt).lh);
  const st = (s, dt) => { const e = rkFx(s, dt), op = s.open ? 1 : 0; return { headH: s.headH * s.fitK * (s.prop && s.propK ? s.propK : 1) * Math.exp(e.lh + op * 0.07 * dt), x: s.x + e.x, y: s.y + e.y, bear: s.bear + s.adj + e.bear + op * 2.6 * dt, elev: s.elev }; };   /* opening: steady push 7 %/s + orbit 2.6 deg/s from frame 0 */
  const frameOf = (H, c) => STAGE.frame({ H, hh: HH(), bearing: POSE0.yaw + c.bear * Math.PI / 180, elev: c.elev, size: 'MS', headH: c.headH, x: c.x, y: c.y, fov: 45, aspect: ASP() });
  A.TYPEMAP = (b, i, n) => i === 0 ? 'place' : i === n - 1 ? 'end' : b.talk ? 'dialogue' : b.type === 'reveal' ? 'reveal' : b.type === 'impact' ? 'impact' : b.type === 'insert' || b.focus === 'prop' ? 'insert' : 'cause';
  A.pickRick = (T) => { const RM = A.RM; if (!RM) return; T.beats.forEach((b, i) => { const s = T.shots[i], ty = A.TYPEMAP(b, i, T.beats.length), L = (RM.byType[ty] || RM.byType.cause).slice(), d = b.t1 - b.t0;
      L.sort((p, q) => Math.abs(p.dur - d) - Math.abs(q.dur - d)); const pick = L[hash(b.text + i) % Math.min(5, L.length)], k = Math.max(0.6, Math.min(1.6, d / pick.dur));
      s.rk = pick.runs.map((r) => ({ k: r.k, t: r.t * k, d: Math.max(0.08, r.d * k), c: r.c, st: r.st, s: r.s })); const e = s.rk.find((r) => /PUSH|PULL|TRUCK|PAN/.test(r.k) && r.t < 0.6 * d);
      if (e) e.entry = true; s.entryD = e ? Math.max(0.3, e.d) : 0.45; s.entryC = e ? e.c : null; s.rickLine = pick.ref + ': ' + pick.line + ' [' + pick.runs.map((r) => r.k).join(' ') + ']'; s.orb = 0; s.punchT = null; }); };
  A.prep = (T) => { if (T._prep) return; T._prep = true; A.cur = T;   /* gate: propOf/headAt must read THIS timeline (insert aimed at a stale one) */ A.pickRick(T); const C = APP._cards, B = T.beats, twoAt = (i) => { const bc = B[i] && B[i].cast; return bc ? bc.includes(0) && bc.includes(1) : C.cust.visible; };   /* FIX A: fit both only when BOTH are in that beat's cast */ T.shots.forEach((s) => { if (s.prop) { const P = propOf(s); s.propK = P ? P.hh / HH() * (P.sizeK / 2.3) : 1; if (P) { s.x = 0.5; s.y = P.sizeK === 2.3 ? 0.27 : 0.5; s.headH = 0.42; } else s.prop = false;   /* gate: held object sits above the caption band */ } });
    T.shots.forEach((s, i) => { const b = B[i], dur = b.t1 - b.t0, tm = (b.t0 + b.t1) / 2, H = subjH(s, tm), other = headAt(s.sub ? 0 : 1, tm); s.adj = 0; s.fitK = 1;
      const at = (d, k, fk) => frameOf(H, { headH: s.headH * fk * (1 + gro(s) * k * dur), x: s.x, y: s.y, bear: s.bear + d + k * dur * s.orb, elev: s.elev });
      const bad = (q) => q[2] < 1 && ((q[0] > -0.2 && q[0] < 0.14) || (q[0] > 0.86 && q[0] < 1.2));
      if (twoAt(i) && !s.two) { let found = false; for (const d of [0, 5, -5, 10, -10, 15, -15, 20, -20, 26, -26, 32, -32].concat(i === 0 ? [40, -40, 50, -50, 60, -60] : [])) { let ok = true;
          for (const k of [0, 0.25, 0.5, 0.75, 1]) { const f = at(d, k, 1), qo = proj(f, other), qs = proj(f, H); if (bad(qo) || (qo[2] < qs[2] && Math.abs(qo[0] - qs[0]) < 0.24) || (i === 0 && qo[2] < qs[2] && Math.abs(qo[0] - 0.5) < 0.3)) { ok = false; break; } }   /* person 2026-12-08: opening must start on the one the line names, not on someone standing in front of them */
          if (ok) { s.adj = d; found = true; break; } } if (!found) { s.two = true; s.why += ' (fit both: no clean angle)'; } }
      // v8 (person 2026-12-08 "small characters"): two-shots never shrink both people side by side. Search the camera bearing (up to +-72 deg) for a
      // near-far depth angle (Rick two_MCU / two_MS): talker at its size, listener fully in frame, heads apart, listener head >= Rick two_MS p25 (0.083).
      if (twoAt(i) && s.two) { const hs = (f, P) => { const a = proj(f, [P[0], P[1] + HH() / 2, P[2]]), c = proj(f, [P[0], P[1] - HH() / 2, P[2]]); return Math.abs(c[1] - a[1]); };
        let best = null; for (const fk of [1, 0.92, 0.85]) { for (let d = 0; d <= 72; d += 6) for (const sg of d ? [1, -1] : [1]) { const dd = d * sg; let ok = true, minH = 9;
            for (const k of [0, 0.5, 1]) { const f = at(dd, k, fk), qo = proj(f, other), qs = proj(f, H); if (!(qo[2] < 1 && qo[0] > 0.12 && qo[0] < 0.88 && qo[1] > 0.14 && qo[1] < 0.6 && Math.abs(qo[0] - qs[0]) > 0.2)) { ok = false; break; } minH = Math.min(minH, hs(f, other)); }
            if (!ok) continue; const cost = d / 40 + (1 - fk) * 6 + (minH < 0.083 ? (0.083 - minH) * 40 : 0); if (!best || cost < best.cost) best = { cost, d: dd, fk, minH }; } if (best && best.minH >= 0.083) break; }
        if (best) { s.adj = best.d; s.fitK = best.fk; s.otherH = +best.minH.toFixed(3); } else { let fk = 1; for (let it = 0; it < 6; it++) { let ok = true; for (const k of [0, 0.5, 1]) { const q = proj(at(0, k, fk), other); if (!(q[0] > 0.12 && q[0] < 0.88 && q[1] > 0.12)) { ok = false; break; } } if (ok) break; fk *= 0.93; } s.fitK = Math.max(0.74, fk); s.why += ' (no depth angle: small shrink, floor 0.74)'; } } });
    // cuts: only the biggest jumps (size x2+, big turn, subject swap), max 3; everything else is a smooth 0.9 s move
    T.shots.forEach((s) => { s.cut = false; }); const ch = T.shots.map((s, i) => { if (!i) return null; const p = T.shots[i - 1], pe = st(p, B[i - 1].t1 - B[i - 1].t0);
      return { i, v: Math.abs(Math.log(s.headH * s.fitK / pe.headH)) * 1.5 + Math.abs(s.bear + s.adj - pe.bear) / 30 + (s.sub !== p.sub ? 1.5 : 0) }; }).filter(Boolean).sort((a, c) => c.v - a.v);
    ch.filter((c) => c.v > 1.1).slice(0, A.MAXCUTS).forEach((c) => { T.shots[c.i].cut = true; }); };
  A.MAXCUTS = 0;   /* person 2026-12-08: Rick never hard-cuts between people; every change is one continuous camera move */
  // v3 (rick-style-short rules, person GO 2026-12-08): the camera FOLLOWS each beat's target with a critically damped spring (half-life 0.4 s) baked at 120 Hz,
  // so velocity never steps (no stop-start hitch). Speed caps: turn <= 24 deg/s, zoom <= 25 %/s, framing slide <= 0.25 frame/s. Targets switch 0.25 s BEFORE the
  // line so the move lands on the word; cut beats snap exactly on the beat. Within a beat the target keeps a slow push/pull + orbit, so it never parks.
  A.HL = 0.12; A.LEAD = 0.3; A.CAP = { bear: 70, lh: Math.log(2.2), x: 1.2, y: 1.2, elev: 1.5, H: 5 };   /* v4: Rick-measured decisive moves (push/pull 0.3-0.6 s), then hold */
  const rawAt = (T, i, t) => { const s = T.shots[i], c = st(s, Math.max(0, t - T.beats[i].t0)), H = subjH(s, t); return [Math.log(c.headH), c.x, c.y, c.bear, c.elev, H[0], H[1], H[2]]; };
  // target itself eases from the old beat's target to the new one (smoothstep, 0.6 s or longer for big turns) -> bounded acceleration, no overshoot
  const tgtAt = (T, t) => { const B = T.beats; let i = 0; while (i < B.length - 1 && t >= B[i + 1].t0 - (T.shots[i + 1].cut ? 0 : A.LEAD)) i++; const cur = rawAt(T, i, t);
    if (!i || T.shots[i].cut) return { i, v: cur }; const sw = B[i].t0 - A.LEAD, prev = rawAt(T, i - 1, t), d0 = rawAt(T, i, sw), p0 = rawAt(T, i - 1, sw);
    const sh = T.shots[i], tb = Math.min(0.9 * (B[i].t1 - sw), Math.max(sh.entryD || 0.45, Math.abs(d0[3] - p0[3]) / 38, Math.abs(d0[0] - p0[0]) / 0.5, Math.hypot(d0[5] - p0[5], d0[7] - p0[7]) / 3.0) * (sh.slowK || 1)), k = sm((t - sw) / tb);   /* gate: slowK = glitch auto-fix for a too-fast entry */   /* entry length from Rick's move; eased start/end (his raw curves start too hard for subject swaps) */   /* Rick's entry curve, softened so it starts/ends at rest */
    return { i, v: cur.map((u, m) => prev[m] + (u - prev[m]) * k) }; };
  const bake = (T) => { const R = 120, n = Math.ceil(T.dur * R) + 2, keys = ['lh', 'x', 'y', 'bear', 'elev', 'H', 'H', 'H'], y = 2 * Math.LN2 / A.HL, dt = 1 / R; let x = null, v = null, pi = -1; const tab = [];
    for (let f = 0; f < n; f++) { const t = f / R, g = tgtAt(T, t); if (!x || (g.i !== pi && T.shots[g.i].cut)) { x = g.v.slice(); v = g.v.map(() => 0); }
      else for (let k = 0; k < x.length; k++) { const j0 = x[k] - g.v[k], j1 = v[k] + j0 * y, e = Math.exp(-y * dt); let nx = e * (j0 + j1 * dt) + g.v[k], nv = e * (v[k] - j1 * y * dt); const cap = A.CAP[keys[k]];
          if (Math.abs(nv) > cap) { nv = Math.sign(nv) * cap; nx = x[k] + nv * dt; } x[k] = nx; v[k] = nv; }
      pi = g.i; tab.push({ x: x.slice(), i: g.i }); } T._tab = tab; };
  A.cam = (T, t) => { A.prep(T); if (!T._tab) bake(T); const R = 120, f = Math.max(0, Math.min(T._tab.length - 2, t * R)), f0 = Math.floor(f), k = f - f0, a = T._tab[f0], b2 = T._tab[f0 + 1];
    const q = a.x.map((u, m) => u + (b2.x[m] - u) * k); const c = { headH: Math.exp(q[0]), x: q[1] + Math.sin(t * 0.7) * 0.006, y: q[2], bear: q[3], elev: q[4] };
    const B = T.beats; let i = 0; while (i < B.length - 1 && t >= B[i + 1].t0) i++; const fr = frameOf([q[5], q[6], q[7]], c); fr.headH = c.headH;
    if (T.spec && T.spec.kind === 'interior' && SETGEN.cur) { const cy = SETGEN.cur.anchors.lead[1] + 2.85, y0 = cy - 0.3; if (fr.pos[1] > y0) fr.pos[1] = y0 + 0.3 * Math.tanh((fr.pos[1] - y0) / 0.3); }   /* v8: never rise above the room's 3.2 m ceiling (black void seen in the opening wide) */ if (SETGEN.cur && SETGEN.cur.room) { const pos = A.inRoom(fr.pos, 0.15); fr.pos[0] = pos[0]; fr.pos[2] = pos[2]; }   /* gate: lens never leaves through a side/back wall */
    fr.beat = i; fr.subj = [q[5], q[6], q[7]]; return fr; };
  // ---- draw + render one frame
  A.frame = (T, t) => { if (!T._fg) { T._fg = true; A.fgCheck(T); A.occCheck(T); } const C = APP._cards; LEAD.root.visible = false; if (FRIEND) FRIEND.root.visible = false; if (APP._cap) APP._cap.visible = false; if (APP.prop) APP.prop.visible = false; if (typeof STORM !== 'undefined' && STORM) STORM.visible = false;
    const bi = A.beatIx(T, t); if (T.beats[bi] && T.beats[bi].cast && !T._solo) C.cust.visible = T.beats[bi].cast.includes(1) && !!T.cast[1];   /* FIX A: only the characters in THIS beat's cast are drawn */
    const wpos = [0, 1].map((ci) => A.posAt(T, ci, t)); const fr = A.cam(T, t); [0, 1].forEach((ci) => { const m = ci ? C.cust : C.lead, P = wpos[ci], ph = A.walkPh(T, ci, t), w = wOf(T, ci, t); m.position.set(P[0], P[1] + (ph == null ? 0 : Math.abs(Math.sin(2 * Math.PI * ph)) * 0.012), P[2]); let lean = 0;
      if (ph != null && w) { const a = A.proj(fr, w.from), b2 = A.proj(fr, w.to), sp = Math.min(1, (A.posAt(T, ci, t + 0.05).map((v, j) => v - P[j]).reduce((q, v) => q + v * v, 0) ** 0.5) / 0.05 / A.WSPD); lean = -Math.sign(b2[0] - a[0]) * 0.052 * sp; } m.rotation.set(0, Math.atan2(fr.pos[0] - m.position.x, fr.pos[2] - m.position.z), lean); });
    C.lead.userData.draw(A.pose(T, 0, t)); if (C.cust.visible) C.cust.userData.draw(A.pose(T, 1, t)); if (PROPGEN.live) PROPGEN.update(t);
    A.beatDraw(T, t, bi, fr);
    window.DOFK = qn('dofk', 0.35); APP.cam = { at: () => ({ pos: fr.pos, look: fr.look, fov: fr.fov }) }; if (NBF) { let m = 99; for (const c of [C.lead, C.cust]) if (c && c.visible) { const w = c.getWorldPosition(V3()); w.y += 1.35; m = Math.min(m, w.distanceTo(V3(...fr.pos))); } NBF.value = m; }   /* polish: soft foreground = only things nearer than the nearest person (people stay sharp) */ APP.render(t); LEAD.root.visible = false; if (FRIEND) FRIEND.root.visible = false; if (APP.prop) APP.prop.visible = false; for (const X of [LEAD, FRIEND]) if (X && X.hand) for (const k in X.hand) X.hand[k].visible = false;   /* gate 2026-12-08: the hidden 3D lead's hand balls sit in the scene root = the 'black dots near feet' */
    A.camfx(T, t, fr); (comp ? comp.render() : renderer.render(scene, camera)); return fr; };
  // gate thread 2026-12-08: camera extras per frame. Focus = distance to the subject the line names (the baked, spring-smoothed subject point, so focus PULLS smoothly
  // to the new subject with the camera move); background blur strength by shot size (CU strongest, WS none); light motion blur from last frame's camera (1/30 s earlier, any order safe).
  A.FX = { bg: { CU: 1.0, MCU: 0.85, MS: 0.55, WS: 0.15 }, mo: 0.5 };
  A.camfx = (T, t, fr) => { const F = window.CAMFX; if (!F) return; const s = T.shots[fr.beat] || {}, sub = fr.subj ? V3(...fr.subj) : V3(...fr.look);
    const fd = Math.max(0.6, camera.position.distanceTo(sub)); F.BG.get('fd').value = fd; F.BG.get('bk').value = qn('bgblur', 1) * (A.FX.bg[s.size] ?? 0.5) * (s.prop ? 1.15 : 1);
    if (PAINTU) PAINTU.fd.value = fd; const pf = A.cam(T, Math.max(0, t - 1 / 30)), pc = camera.clone(); pc.position.set(...pf.pos); pc.fov = pf.fov || camera.fov; pc.updateProjectionMatrix(); pc.lookAt(V3(...pf.look)); pc.updateMatrixWorld(true);
    F.MB.get('ipm').value.copy(camera.projectionMatrixInverse); F.MB.get('cw').value.copy(camera.matrixWorld); F.MB.get('pvp').value.multiplyMatrices(pc.projectionMatrix, pc.matrixWorld.clone().invert()); F.MB.get('mk').value = t > 0.02 ? qn('moblur', A.FX.mo) : 0;
    F.NG.get('nk').value = T.spec && T.spec.time === 'night' ? (T.spec.kind === 'exterior' ? qn('nightk', 0.78) : qn('nightk', 0.78) * 0.45) : 0; };
  // ---- story -> everything (set, cast, props, hero object, timeline). Same story = same result.
  A.load = async (story, opts = {}) => { if (!A.RM) { try { A.RM = await (await fetch('vendor/rickmoves.json')).json(); } catch (e) { console.log('error rickmoves ' + e); } } const spec = opts.spec || SETGEN.fromText(String(story).replace(/"[^"]*"|“[^”]*”/g, ' ')), cast = opts.cast || CASTGEN.fromText(story), props = opts.props || PROPGEN.fromText(story);
    if (opts.beatHero !== true && opts.hero !== false && !props.some((p) => p.kind === 'gltf' || p.kind === 'poly') && !(PROPGEN.hero(props, cast))) props.push(PROPGEN.fallbackHero(spec));   /* polish 2026-12-08: hero object even when the story names none */
    await SETGEN.build(spec); SETGEN.cur.key = JSON.stringify(spec); const pl = await PROPGEN.place(props, SETGEN.cur); CASTGEN.apply(cast); if (!cast[0].held && pl.held) cast[0].held = pl.held;
    const C = APP._cards, An = SETGEN.cur.anchors; C.lead.position.set(...An.lead); C.cust.position.set(...An.friend); C.cust.visible = !!cast[1] && cast[1] !== cast[0];
    const beats = opts.beats || A.fromText(story, { cast, props }); const T = A.build(beats, cast, props); T.spec = spec; A.cur = T; T.walks = A.planWalks(T, opts);
    APP._hero = opts.hero && !(T._bh && T._bh.length) ? A.hero(SETGEN.cur) : null;   /* per-beat story objects replace the one whole-video hero */
    if (opts.tune !== false) { A.frame(T, Math.min(1, T.dur / 2)); SETGEN.tune({}); } return T; };
  // ---- polish 2026-12-08: foreground pieces (SETGEN userData.fg) stay only where they NEVER cover a face/shoulders or fill > 40 % of the frame; decided once per video before rendering
  // gate 2026-12-08 (desert test: camera inside a rock = 5 s of black): walk the real camera path; any set piece that the lens is inside, or that blocks the line
  // from lens to the subject's head, is hidden for the whole video (decided once, before rendering: no pops). Ground/backdrop-size meshes are left alone.
  A.occCheck = (T) => { const G = SETGEN.cur && SETGEN.cur.group; if (!G) return 0; G.updateMatrixWorld(true); const rc = new THREE.Raycaster(), hid = new Set(), top = (o) => { while (o.parent && o.parent !== G) { const z = new THREE.Box3().setFromObject(o.parent).getSize(V3()); if (Math.max(z.x, z.y, z.z) > 4) break; o = o.parent; } return o; };   /* smallest piece group, never a whole street/room */
    const PGp = SETGEN.cur.propGroup, inPG = (o) => { for (let q = o; q; q = q.parent) if (q === PGp) return true; return false; }; const meshes = []; G.traverse((o) => { if (!o.isMesh || !o.visible || inPG(o)) return;   /* story objects are never hidden */ const b = new THREE.Box3().setFromObject(o), z = b.getSize(V3()); if (Math.max(z.x, z.z) > 9 || (z.y < 0.02)) return; meshes.push(o); });
    for (let t = 0; t < T.dur; t += 0.1) { const fr = A.cam(T, t), cam = V3(...fr.pos), H = V3(...(fr.subj || fr.look)), d = cam.distanceTo(H); if (d < 0.2) continue;
      for (const o of meshes) { if (!o.visible) continue; const b = new THREE.Box3().setFromObject(o).expandByScalar(0.12); if (b.containsPoint(cam)) { const p = top(o); p.visible = false; hid.add(p); } }
      rc.set(cam, H.clone().sub(cam).normalize()); rc.far = d - 0.35; rc.near = 0.05; for (const h of rc.intersectObjects(meshes.filter((m) => m.visible), false)) { const p = top(h.object); if (h.object.userData.fg) continue; p.visible = false; hid.add(p); } }
    T.occHidden = hid.size; return hid.size; };
  A.fgCheck = (T) => { const G = SETGEN.cur && SETGEN.cur.group; if (!G) return 0; const fgs = []; G.traverse((o) => { if (o.userData.fg) fgs.push(o); }); G.updateMatrixWorld(true);
    const two = APP._cards.cust.visible, S = []; for (let t = 0; t < T.dur; t += 0.12) { const fr = A.cam(T, t), hd = [0].concat(two ? [1] : []).map((ci) => { const P0 = headAt(ci, t), h = proj(fr, P0); return [h, Math.max(0.03, Math.abs(proj(fr, [P0[0], P0[1] - HH() / 2, P0[2]])[1] - proj(fr, [P0[0], P0[1] + HH() / 2, P0[2]])[1]))]; }); S.push({ t, fr, hd }); }
    // one test of a piece at its current spot over the whole video: never in front of a face/shoulders, never > 35 % of frame, never cut by the lens; seen = samples in frame
    const test = (o) => { o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o), P = []; for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) P.push([x, y, z]); let seen = 0;
      for (const { t, fr, hd } of S) { const q = P.map((p) => proj(fr, p)); if (q.some((v) => v[2] >= 1 || v[2] < 0)) { const inF = q.some((v) => v[2] < 1 && v[0] > -0.2 && v[0] < 1.2 && v[1] > -0.2 && v[1] < 1.2); if (inF) return { bad: 'lens@' + t.toFixed(1) }; continue; }
        const x0 = Math.min(...q.map((v) => v[0])), x1 = Math.max(...q.map((v) => v[0])), y0 = Math.min(...q.map((v) => v[1])), y1 = Math.max(...q.map((v) => v[1])); if (x1 < 0 || x0 > 1 || y1 < 0 || y0 > 1) continue; seen++;
        if ((Math.min(1, x1) - Math.max(0, x0)) * (Math.min(1, y1) - Math.max(0, y0)) > 0.35) return { bad: 'big@' + t.toFixed(1) }; const zf = Math.min(...q.map((v) => v[2]));
        for (const [h, hs] of hd) if (h[2] < 1 && zf < h[2] && x1 > h[0] - 1.1 * hs && x0 < h[0] + 1.1 * hs && y1 > h[1] - 0.8 * hs && y0 < h[1] + 1.2 * hs) return { bad: 'face@' + t.toFixed(1) }; }
      return { bad: false, seen }; };
    // candidate spots: rays through the lower corners of the camera at each beat start, 30-70 % of the way to the subject, on the floor; keep the spot seen longest
    const fy = SETGEN.cur.anchors.lead[1], cands = []; for (const b of T.beats) { const fr = A.cam(T, b.t0 + 0.3); pc.fov = fr.fov; pc.aspect = renderer.domElement.width / renderer.domElement.height; pc.position.set(...fr.pos); pc.lookAt(...fr.look); pc.updateMatrixWorld(true); pc.updateProjectionMatrix();
      const pos = V3(...fr.pos), D = pos.distanceTo(V3(...fr.look)); for (const [sx, sy] of [[0.04, 0.98], [0.96, 0.98], [0.02, 0.9], [0.98, 0.9]]) for (const k of [0.3, 0.45, 0.6]) { const dir = V3(sx * 2 - 1, 1 - sy * 2, 0.5).unproject(pc).sub(pos).normalize(), p = pos.clone().addScaledVector(dir, D * k); p.y = fy; cands.push(p); } }
    const used = [], why = []; let n = 0; for (const o of fgs) { o.visible = true; let best = null; for (const p of cands) { if (used.some((u) => u.distanceTo(p) < 1.2)) continue; o.position.copy(o.parent.worldToLocal(p.clone())); const r = test(o); if (!r.bad && r.seen > 4 && (!best || r.seen > best.seen)) best = { p, seen: r.seen }; }
      if (best) { o.position.copy(o.parent.worldToLocal(best.p.clone())); used.push(best.p); n++; why.push('ok seen ' + Math.round(100 * best.seen / S.length) + '%'); } else { o.visible = false; why.push('no safe spot'); } }
    // polish 2026-12-08 glitch guard: the lens never sits inside, or looks through, a set piece (grey/black frames on the street = camera inside a parked car). Such pieces are removed for this video.
    const hid = []; const pieces = []; G.traverse((o) => { if (o === G || o.userData.fg || !(o.isMesh || o.isGroup) || o.userData.hull) return; if (o.parent !== G && !(o.parent && o.parent.parent === G && o.parent.children.length > 6)) return; const b = new THREE.Box3().setFromObject(o); if (b.isEmpty()) return; const sz = b.getSize(V3()); if (Math.max(sz.x, sz.y, sz.z) > 9 || sz.x * sz.y * sz.z > 60) return; pieces.push({ o, b: b.expandByScalar(0.12) }); });
    for (const { fr, hd } of S) { const P0 = V3(...fr.pos), L0 = V3(...fr.look); for (const pc2 of pieces) { if (!pc2.o.visible) continue; let hit = pc2.b.containsPoint(P0); for (const k of [0.2, 0.4, 0.6]) if (!hit && pc2.b.containsPoint(P0.clone().lerp(L0, k))) hit = true; if (hit) { pc2.o.visible = false; hid.push(pc2.o.name || pc2.o.type); } } }
    T.clipHidden = hid.length;
    T.fgShown = n; T.fgWhy = why; return n; };
  // ---- automatic pre-render acting gate (person: lessons must be checks, not notes)
  A.check = (T, fps = 10) => { const rows = {}, B = T.beats; const subjKeys = T.chars[0].keys.filter((k) => k.subj).map((k) => k.t); const gaps = subjKeys.slice(1).map((t, i) => t - subjKeys[i]).filter((g) => g > 0.05).sort((a, b) => a - b);
    rows.face_change_median_s = gaps.length ? +gaps[gaps.length >> 1].toFixed(2) : 0; rows.face_change_ok = rows.face_change_median_s >= 0.35 && rows.face_change_median_s <= 0.75;
    rows.listener_changes_without_cause = 0; B.forEach((b, i) => { const cause = /impact|reveal/.test(b.type) || ['shock', 'happy', 'angry', 'scared', 'excited', 'crying'].includes(b.mood); const subj = b.talk ? b.speaker : b.focus === 'friend' ? 1 : 0;
      for (const ci of [0, 1]) if (ci !== subj && !cause && T.chars[ci].keys.some((k) => k.beat === i && k.change && k.mood !== 'tension' && k.mood !== 'calm')) rows.listener_changes_without_cause++; });
    rows.talk_outside_dialogue = T.chars.reduce((n, C) => n + C.talk.filter((x) => !B.some((b) => b.talk && x.t >= b.t0 && x.t < b.t1)).length, 0);
    let still = 0, n = 0, prev = null, out = 0, two = 0, lowHead = 0; for (let t = 0; t < T.dur; t += 1 / fps, n++) { const fr = A.cam(T, t); if (prev) { const d = Math.hypot(fr.pos[0] - prev.pos[0], fr.pos[1] - prev.pos[1], fr.pos[2] - prev.pos[2]) + Math.hypot(fr.look[0] - prev.look[0], fr.look[1] - prev.look[1], fr.look[2] - prev.look[2]); if (d < 0.0015) still++; } prev = fr;
      const s = T.shots[fr.beat]; if (s.two && APP._cards.cust.visible) { two++; const p = proj(fr, headAt(s.sub ? 0 : 1, t)); if (!(p[0] > 0.08 && p[0] < 0.92)) out++; }
      const hp = proj(fr, s.follow != null ? subjH(s, t) : headAt(s.sub ? 1 : 0, t)); if (hp[1] < 0.36 || hp[1] > 0.56) lowHead++; }
    rows.camera_parked_pct = Math.round(100 * still / Math.max(1, n - 1)); { let mx = 0, pv = null; for (let t = 0; t < T.dur; t += 1 / 24) { const fr = A.cam(T, t); if (pv && !(fr.beat !== pv.beat && T.shots[fr.beat].cut)) { const a1 = Math.atan2(fr.look[0] - fr.pos[0], fr.look[2] - fr.pos[2]), a0 = Math.atan2(pv.look[0] - pv.pos[0], pv.look[2] - pv.pos[2]); let da = Math.abs(a1 - a0); if (da > Math.PI) da = 2 * Math.PI - da; mx = Math.max(mx, da * 180 / Math.PI * 24); } pv = fr; } rows.max_turn_deg_s = Math.round(mx); }
    { const hf = 2 * Math.atan(Math.tan(22.5 * Math.PI / 180) * ASP()) * 180 / Math.PI; let pv = null, pw = null, maxDv = 0, maxZ = 0; for (let t = 0; t < T.dur; t += 1 / 24) { const fr = A.cam(T, t); if (pv && !(fr.beat !== pv.beat && T.shots[fr.beat].cut)) { const a1 = Math.atan2(fr.look[0] - fr.pos[0], fr.look[2] - fr.pos[2]), a0 = Math.atan2(pv.look[0] - pv.pos[0], pv.look[2] - pv.pos[2]); let da = Math.abs(a1 - a0); if (da > Math.PI) da = 2 * Math.PI - da; const w = da * 180 / Math.PI * 24 / hf; if (pw != null) maxDv = Math.max(maxDv, Math.abs(w - pw)); pw = w; maxZ = Math.max(maxZ, Math.abs(Math.log(fr.headH / pv.headH)) * 24); } else pw = null; pv = fr; } rows.max_turn_change_fw_s_per_frame = +maxDv.toFixed(3); rows.max_zoom_pct_s = Math.round(100 * (Math.exp(maxZ) - 1)); } let edge = 0, m2 = 0; for (let t = 0; t < T.dur; t += 1 / fps) { const fr = A.cam(T, t), s = T.shots[fr.beat]; if (T.beats[fr.beat] && T.beats[fr.beat].cast && !T.beats[fr.beat].cast.includes(1)) continue; if (!APP._cards.cust.visible) break; const q = proj(fr, headAt(s.sub ? 0 : 1, t)); m2++; if (q[2] < 1 && ((q[0] > -0.1 && q[0] < 0.08) || (q[0] > 0.92 && q[0] < 1.1))) edge++; } rows.half_person_at_edge_pct = m2 ? Math.round(100 * edge / m2) : 0; rows.second_person_cut_pct = two ? Math.round(100 * out / two) : 0; rows.head_off_band_pct = Math.round(100 * lowHead / n);
    { rows.walks = (T.walks || []).length; rows.walks_ok = rows.walks <= Math.max(1, Math.floor(T.dur / 10)); let inF = 0, nn = 0, sps = 0; for (const w of T.walks || []) { const D = w.t1 - w.t0; sps = Math.max(sps, A.walkPh(T, w.ci, w.t1 - 0.01) * 2 / D);
        for (let t = w.t0; t < w.t1; t += 0.1) { const fr = A.cam(T, t), q = proj(fr, headAt(w.ci, t)); nn++; if (q[2] < 1 && q[0] > 0.1 && q[0] < 0.9 && q[1] > 0.1 && q[1] < 0.8) inF++; } } rows.walk_steps_s = +sps.toFixed(2); rows.walker_in_frame_pct = nn ? Math.round(100 * inF / nn) : 100; }
    { const hs = (fr, P) => Math.abs(proj(fr, [P[0], P[1] - HH() / 2, P[2]])[1] - proj(fr, [P[0], P[1] + HH() / 2, P[2]])[1]); let mn = 9, L = []; for (let t = 0; t < T.dur; t += 0.1) { const fr = A.cam(T, t), s = T.shots[fr.beat]; if (!s.two || !fr.beat || !APP._cards.cust.visible) continue;   /* opening place shot is Rick's WS (head 0.054), not a two-shot */ const a = hs(fr, headAt(0, t)), b2 = hs(fr, headAt(1, t)); mn = Math.min(mn, a, b2); L.push(Math.max(a, b2)); }
      L.sort((a, b) => a - b); rows.two_shot_min_head = mn < 9 ? +mn.toFixed(3) : null; rows.two_shot_big_head_med = L.length ? +L[L.length >> 1].toFixed(3) : null; }
    rows.cuts = T.shots.filter((s) => s.cut).length; rows.closeups = T.shots.filter((s) => s.size === 'CU').length;
    if (!T._fg) { T._fg = true; A.fgCheck(T); } rows.fg_pieces_in_frame = T.fgShown || 0; rows.set_pieces_removed_lens_clip = T.clipHidden || 0;   /* info row: foreground pieces kept (never over a face, by construction) */
    const pass = rows.face_change_ok && rows.listener_changes_without_cause === 0 && rows.talk_outside_dialogue === 0 && rows.camera_parked_pct <= 45 && rows.second_person_cut_pct <= 5 && rows.half_person_at_edge_pct <= 10 && rows.max_turn_deg_s <= 75 && rows.max_turn_change_fw_s_per_frame <= 0.5 && rows.max_zoom_pct_s <= 120 && rows.head_off_band_pct <= 15 && rows.cuts <= A.MAXCUTS && rows.walks_ok && rows.walk_steps_s <= 2.2 && rows.walker_in_frame_pct >= 90 && (rows.two_shot_min_head == null || rows.two_shot_min_head >= 0.075);
    return { pass, rows }; };
  A.proj = (fr, p) => proj(fr, p); return A; })();
window.ACT = ACT; APP.ACT = ACT;
try { BOOT('p96_hooks'); } catch (e) {}
// ================================================================ studio hooks (2026-12-08, app wrap): module-scoped post effects for studio.js (classic script)
window.LOOKFX = { get hsat() { return HSAT; } };
window.LOOKFX.comp = () => comp; window.LOOKFX.paint = () => PAINTU;
// quality gate hooks (2026-12-08): module objects for app/qgate.js (glitch scan: clipping, feet, edges) + camera extras
window.SCN = { THREE, scene, camera, renderer, get comp() { return comp; } };
