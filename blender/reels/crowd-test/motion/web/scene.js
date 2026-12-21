import * as THREE from 'three';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

// "Don't follow the crowd" remake — standalone three.js reel (versus-reel kit base)
const W = +(new URLSearchParams(location.search).get('w') || 1080), H = Math.round(W * 16 / 9);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smt = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const seg = (t, a, b) => smt((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.35;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, W / H, 0.05, 400);
scene.fog = new THREE.FogExp2(0x0b0e1a, 0.008);

function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.userData = {c, g}; return t;
}
const glowTex = canvasTex(128, 128, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.3, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, w); }, false);
const M = {
  ink: new THREE.MeshBasicMaterial({color: 0x0b0709, side: THREE.BackSide, fog: false}),
  inkG: new THREE.MeshBasicMaterial({color: 0x0b0709, side: THREE.BackSide, fog: false}),
  hair: new THREE.MeshStandardMaterial({color: 0x3a2a26}), dress: new THREE.MeshStandardMaterial({color: 0xe7b9c8}),
  hero: new THREE.MeshLambertMaterial({color: 0xf4f4f8, emissive: 0x44444c}),
  pal: new THREE.MeshLambertMaterial({color: 0x8c92ac, emissive: 0x0e0f16}),
};
const UP = V(0, 1, 0), YAX = V(0, 1, 0);
const cylGeo = new THREE.CylinderGeometry(1, 1, 1, 14), sphGeo = new THREE.SphereGeometry(1, 28, 20);
class Stick {
  constructor(mat, {scale = 1, woman = false, ghost = false, monster = false} = {}) {
    this.s = scale; this.mat = mat; this.g = new THREE.Group(); scene.add(this.g); this.ghost = ghost || monster; this.woman = woman; this.mon = monster;
    const mk = (geo) => { const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = !this.ghost; this.g.add(m); if (monster) return m; const ol = new THREE.Mesh(geo, ghost ? M.inkG : M.ink); this.g.add(ol); m.userData.ol = ol; return m; };
    if (monster) { this.yoke = mk(cylGeo); const cone = new THREE.ConeGeometry(1, 1, 12); this.horns = [mk(cone), mk(cone)]; this.claws = Array.from({length: 6}, () => mk(cone)); }
    this.head = mk(sphGeo); this.torso = mk(monster ? new THREE.CylinderGeometry(1, 0.5, 1, 16) : cylGeo); this.neck = mk(cylGeo);
    this.limbs = Array.from({length: 8}, () => mk(cylGeo)); this.joints = Array.from({length: 12}, () => mk(sphGeo));
    if (woman) { this.bun = new THREE.Mesh(sphGeo, M.hair); this.bun.castShadow = true; this.g.add(this.bun); this.bunOl = new THREE.Mesh(sphGeo, M.ink); this.g.add(this.bunOl);
      this.hairCap = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 16, 0, Math.PI * 2, 0, Math.PI * 0.55), M.hair); this.g.add(this.hairCap);
      this.dress = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.2, 0.5, 20, 1, true), M.dress); this.dress.material.side = THREE.DoubleSide; this.dress.castShadow = true; this.g.add(this.dress); }
    if (this.ghost) { this.halo = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTex, color: 0x8a3cff, transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false, fog: false})); scene.add(this.halo); }
  }
  // p: {pos, yaw, lean, tilt, lift, hands:[[u,v,w],..], feet:[[u,v,w],..], elbowHint:[[..],[..]], hideLegs}
  pose(p) {
    const s = this.s, f = V(Math.cos(p.yaw), 0, Math.sin(p.yaw)), w = V(-Math.sin(p.yaw), 0, Math.cos(p.yaw));
    const L = (u, v, ww) => p.pos.clone().addScaledVector(f, u * s).addScaledVector(UP, v * s).addScaledVector(w, ww * s);
    const lean = p.lean || 0, tilt = p.tilt || 0;
    const tdir = [Math.sin(lean), Math.cos(lean)];
    const neckL = [tdir[0] * 0.55, tdir[1] * 0.55 + (p.lift || 0)];
    const ht = lean + tilt, headL = [neckL[0] + Math.sin(ht) * 0.22, neckL[1] + Math.cos(ht) * 0.22];
    const pelvis = L(0, 0, 0), neck = L(neckL[0], neckL[1], 0), headC = L(headL[0], headL[1], 0);
    const shY = [neckL[0] - tdir[0] * 0.05, neckL[1] - tdir[1] * 0.05 + (p.lift || 0) * 0.6];
    const SW = this.mon ? 0.21 : 0.15, AK = this.mon ? 1.42 : 1; const sh = [L(shY[0], shY[1], SW), L(shY[0], shY[1], -SW)];
    const hp = [L(0, 0, 0.085), L(0, 0, -0.085)];
    const ik = (A, T, l1, l2, hint) => { const d0 = T.clone().sub(A); let d = d0.length(); const dn = d0.clone().normalize(); d = Math.min(d, (l1 + l2) * 0.999);
      const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
      const bh = hint.clone().addScaledVector(dn, -hint.dot(dn)).normalize(); return [A.clone().addScaledVector(dn, a).addScaledVector(bh, h), A.clone().addScaledVector(dn, d)]; };
    const hintW = (hv) => f.clone().multiplyScalar(hv[0]).addScaledVector(UP, hv[1]).addScaledVector(w, hv[2]);
    const hands = p.hands || [[0.05, 0.02, 0.2], [0.05, 0.02, -0.2]], feet = p.feet || [[0.05, -0.9, 0.1], [-0.05, -0.9, -0.1]];
    const eh = p.elbowHint || [[-1, -0.4, 0.25], [-1, -0.4, -0.25]];
    const arms = [0, 1].map(i => ik(sh[i], L(...hands[i]), 0.3 * s * AK, 0.31 * s * AK, hintW(eh[i])));
    const legs = [0, 1].map(i => ik(hp[i], L(...feet[i]), 0.45 * s, 0.45 * s, hintW([1, 0.1, 0])));
    const R = 0.047 * s * (this.mon ? 1.55 : 1), RT = 0.06 * s * (this.mon ? 2.3 : 1);
    const setSeg = (m, a, b, r) => { const d = b.clone().sub(a), len = d.length(); m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(YAX, d.normalize()); m.scale.set(r, len, r); };
    const setJ = (m, c, r) => { m.position.copy(c); m.scale.setScalar(r); };
    setSeg(this.torso, pelvis, neck, RT); setSeg(this.neck, neck, headC, R * 0.9);
    const hr = 0.185 * s * (this.mon ? 0.82 : 1); setJ(this.head, headC, hr); if (this.yoke) setSeg(this.yoke, sh[0], sh[1], R * 1.25);
    let li = 0, ji = 0;
    for (let i = 0; i < 2; i++) { const av = !p.hideArms; this.limbs[li].visible = av; setSeg(this.limbs[li++], sh[i], arms[i][0], R); this.limbs[li].visible = av; setSeg(this.limbs[li++], arms[i][0], arms[i][1], R);
      this.joints[ji].visible = av; setJ(this.joints[ji++], sh[i], R); this.joints[ji].visible = av; setJ(this.joints[ji++], arms[i][0], R); this.joints[ji].visible = av; setJ(this.joints[ji++], arms[i][1], R * 1.25); }
    for (let i = 0; i < 2; i++) { const vis = !p.hideLegs; setSeg(this.limbs[li], hp[i], legs[i][0], R); this.limbs[li++].visible = vis; setSeg(this.limbs[li], legs[i][0], legs[i][1], R); this.limbs[li++].visible = vis;
      setJ(this.joints[ji], legs[i][0], R); this.joints[ji++].visible = vis;
      const ft = this.joints[ji]; setJ(ft, legs[i][1].clone().addScaledVector(f, 0.03 * s), R * 1.3); ft.scale.set(R * 1.3, R * 0.9, R * 1.3); ft.visible = vis; ji++;
      setJ(this.joints[ji], hp[i], R); this.joints[ji++].visible = vis; }
    this.joints[ji++] && setJ(this.joints[ji - 1], pelvis, RT);
    if (this.woman) { const back = f.clone().multiplyScalar(-Math.sin(ht) * 0 - 1).normalize();
      const hd = V(0, 0, 0).addScaledVector(f, Math.sin(ht)).addScaledVector(UP, Math.cos(ht));
      this.bun.position.copy(headC).addScaledVector(back, hr * 0.95).addScaledVector(hd, hr * 0.35); this.bun.scale.setScalar(hr * 0.5);
      this.hairCap.position.copy(headC); this.hairCap.quaternion.setFromUnitVectors(YAX, hd.clone().addScaledVector(back, 0.45).normalize()); this.hairCap.scale.setScalar(hr * 1.04);
      const tN = neck.clone().sub(pelvis).normalize(); const top = pelvis.clone().addScaledVector(tN, 0.28 * s), bot = pelvis.clone().addScaledVector(tN, -0.2 * s);
      this.dress.position.copy(top.clone().lerp(bot, 0.5)); this.dress.quaternion.setFromUnitVectors(YAX, top.clone().sub(bot).normalize()); this.dress.scale.set(s, s, s); this.dress.visible = !p.hideDress; }
    this.headPos = headC; this.handPos = [arms[0][1], arms[1][1]]; this.chest = neck.clone().lerp(pelvis, 0.3); this.f = f;
    this.pelvis = pelvis; this.neckP = neck; this.elbows = [arms[0][0], arms[1][0]]; this.hr = hr; this.w = w; this.faceDir = f.clone().multiplyScalar(Math.cos(ht)).addScaledVector(UP, -Math.sin(ht)); this.headUp = f.clone().multiplyScalar(Math.sin(ht)).addScaledVector(UP, Math.cos(ht));
    if (this.horns) { [1, -1].forEach((sd, i) => { const a0 = headC.clone().addScaledVector(this.headUp, hr * 0.6).addScaledVector(w, sd * hr * 0.5).addScaledVector(this.faceDir, hr * 0.1);
        const dir = this.headUp.clone().addScaledVector(w, sd * 0.55).addScaledVector(this.faceDir, -0.45).normalize(); setSeg(this.horns[i], a0, a0.clone().addScaledVector(dir, 0.2 * s), 0.04 * s); });
      [0, 1].forEach(i => { const hnd = arms[i][1], d = hnd.clone().sub(arms[i][0]).normalize(); const side = i ? w.clone().negate() : w.clone();
        for (let c = 0; c < 3; c++) { const tip = hnd.clone().addScaledVector(d, 0.13 * s).addScaledVector(side, (c - 1) * 0.045 * s).addScaledVector(UP, -0.02 * s); setSeg(this.claws[i * 3 + c], hnd.clone().addScaledVector(d, 0.02 * s), tip, 0.014 * s); } }); }
    if (this.halo && !this.mon) { this.halo.position.copy(this.chest); this.halo.scale.setScalar(2.6 * s); }
    const OW = 0.018 * Math.min(1.4, s);
    for (const m of this.g.children) { const ol = m.userData.ol; if (!ol) continue; ol.position.copy(m.position); ol.quaternion.copy(m.quaternion);
      const isSph = m.geometry === sphGeo; ol.scale.set(m.scale.x + OW, isSph ? m.scale.y + OW * (m.scale.y / m.scale.x) : m.scale.y, m.scale.z + OW); ol.visible = m.visible; }
    if (this.bunOl) { this.bunOl.position.copy(this.bun.position); this.bunOl.scale.setScalar(this.bun.scale.x + OW); }
  }
  set visible(v) { this.g.visible = v; if (this.halo) this.halo.visible = v; }
}
// ===== v3: shot-for-shot copy of the ref (cuts 5.57 / 10.43 / 12.87 / 15.33 / 18.67 / 22.63 / 42.13), clean grey world, crowd walks +x =====
const XL = 60, VW = 0.85, HZ = 600;           // slab x in [-XL, 0], edge at x=0, front face z=0; hall set far away at z=HZ
const LANE0 = -2.5, NLANE = 28, LSP = 0.92, RSP = 1.15;
scene.fog = new THREE.FogExp2(0x35383f, 0.0105);
renderer.toneMappingExposure = 1.25;
// ---------- textures ----------
const concrete = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#6f727c'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 16000; i++) { const v = 80 + rnd() * 90 | 0; g.fillStyle = `rgba(${v},${v},${v + 6},0.09)`; const s = 1 + rnd() * 3; g.fillRect(rnd() * w, rnd() * h, s, s); }
  for (let i = 0; i < 24; i++) { const x = rnd() * w, y = rnd() * h, r = 30 + rnd() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(25,25,35,0.16)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }
  g.strokeStyle = 'rgba(30,30,38,0.35)'; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(0, i * 128); g.lineTo(w, i * 128); g.stroke(); g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, h); g.stroke(); }
});
concrete.wrapS = concrete.wrapT = THREE.RepeatWrapping;
const wallTex = canvasTex(256, 512, (g, w, h) => {
  g.fillStyle = '#3a3d47'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 200; i++) { const x = rnd() * w, v = 40 + rnd() * 40 | 0; g.fillStyle = `rgba(${v},${v},${v + 8},0.25)`; g.fillRect(x, 0, 1 + rnd() * 3, h); }
  for (let y = 0; y < h; y += 64) { g.fillStyle = 'rgba(15,15,20,0.45)'; g.fillRect(0, y, w, 2); }
  for (let i = 0; i < 30; i++) { const x = rnd() * w, y = rnd() * h; const gr = g.createLinearGradient(x, y, x, y + 80); gr.addColorStop(0, 'rgba(10,10,14,0.35)'); gr.addColorStop(1, 'rgba(10,10,14,0)'); g.fillStyle = gr; g.fillRect(x, y, 2 + rnd() * 5, 80); }
});
wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping;
const bandTex = canvasTex(128, 32, (g, w, h) => { g.fillStyle = '#d0142a'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffe9ec'; g.fillRect(0, h * 0.42, w, h * 0.16); });
bandTex.wrapS = THREE.RepeatWrapping;
// ---------- outdoor world ----------
const OUT = new THREE.Group(); scene.add(OUT);
const cTop = concrete.clone(); cTop.needsUpdate = true; cTop.wrapS = cTop.wrapT = THREE.RepeatWrapping; cTop.repeat.set(XL / 4, 8);
const slabTop = new THREE.Mesh(new THREE.PlaneGeometry(XL + 12, 32), new THREE.MeshStandardMaterial({color: 0x8a8e99, map: cTop, roughness: 0.95}));
slabTop.rotation.x = -Math.PI / 2; slabTop.position.set(-(XL + 12) / 2, 0, -16); slabTop.receiveShadow = true; OUT.add(slabTop);
const faceTex = canvasTex(256, 512, (g, w, h) => { g.fillStyle = '#8a8d96'; g.fillRect(0, 0, w, h); for (let i = 0; i < 60; i++) { const x = rnd() * w, v = 90 + rnd() * 60 | 0; g.fillStyle = `rgba(${v},${v},${v + 8},0.22)`; g.fillRect(x, 0, 1 + rnd() * 3, h); } for (let y = 0; y < h; y += 64) { g.fillStyle = 'rgba(40,40,50,0.35)'; g.fillRect(0, y, w, 2); } for (let i = 0; i < 40; i++) { const x = rnd() * w, y = rnd() * h; const gr = g.createLinearGradient(x, y, x, y + 90); gr.addColorStop(0, 'rgba(30,30,40,0.3)'); gr.addColorStop(1, 'rgba(30,30,40,0)'); g.fillStyle = gr; g.fillRect(x, y, 2 + rnd() * 5, 90); } });
const wT = faceTex; wT.needsUpdate = true; wT.wrapS = wT.wrapT = THREE.RepeatWrapping; wT.repeat.set(XL / 6, 30);
const slabMat = new THREE.MeshStandardMaterial({color: 0x5c5f68, map: wT, roughness: 1});
const slab = new THREE.Mesh(new THREE.BoxGeometry(XL + 12, 240, 32), slabMat); slab.position.set(-(XL + 12) / 2, -120.01, -16); slab.receiveShadow = true; OUT.add(slab);
// lip trim along both edges (reads the edge crisply)
const trimMat = new THREE.MeshStandardMaterial({color: 0xb4b8c4, roughness: 0.7});
{ const a = new THREE.Mesh(new THREE.BoxGeometry(XL + 12, 0.06, 0.12), trimMat); a.position.set(-(XL + 12) / 2 - 0.0, 0.0, -0.06); OUT.add(a);
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.06, 31.88), trimMat); b.position.set(-0.06, 0.0, -16.06); OUT.add(b); }
// gate building at the back end (crowd pours out of red-lit doorways)
const gateMat = new THREE.MeshStandardMaterial({color: 0x3a3e4a, map: wallTex, roughness: 0.95});
const gate = new THREE.Mesh(new THREE.BoxGeometry(10, 9, 34), gateMat); gate.position.set(-XL - 5, 4.5, -16); gate.castShadow = gate.receiveShadow = true; OUT.add(gate);
const red = new THREE.MeshBasicMaterial({color: 0xff2238});
const DOORS = [];
for (let z = -1.0; z > -31; z -= 2.6) { // doorway frames on the gate face
  const g0 = new THREE.Group(); g0.position.set(-XL + 0.02, 0, z); OUT.add(g0);
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 3.0), new THREE.MeshBasicMaterial({color: 0x5a0a14, fog: true})); glow.rotation.y = Math.PI / 2; glow.position.set(0.0, 1.5, -1.2); g0.add(glow);
  for (const dz of [-0.05, -2.35]) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.06, 3.0, 0.06), red); s.position.set(0.04, 1.5, dz); g0.add(s); }
  const tp = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, 2.3), red); tp.position.set(0.04, 3.0, -1.2); g0.add(tp); DOORS.push(g0);
}
const gateGlow = new THREE.PointLight(0xff2a3c, 26, 9, 1.6); gateGlow.position.set(-XL + 1.2, 1.6, -1.8); OUT.add(gateGlow);
const gateGlow2 = new THREE.PointLight(0xff2a3c, 26, 9, 1.6); gateGlow2.position.set(-XL + 1.2, 1.6, -7); OUT.add(gateGlow2);
// sky: hazy grey gradient, darker overhead (clean, like the ref; soft moon glow upper left)
const sky = new THREE.Mesh(new THREE.SphereGeometry(330, 40, 20), new THREE.ShaderMaterial({side: THREE.BackSide, fog: false, depthWrite: false,
  vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `varying vec3 vP; float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float n2(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
  void main(){ vec3 d=normalize(vP); float h=d.y;
    vec3 c=mix(vec3(0.06,0.065,0.08), vec3(0.0015,0.0018,0.0025), smoothstep(0.0,0.12,h));
    c=mix(c, vec3(0.06,0.065,0.08), smoothstep(0.0,-0.25,h));
    float cl=n2(d.xz/(h+0.25)*3.0)*0.6+n2(d.xz/(h+0.25)*7.0)*0.4; c+=vec3(0.008,0.009,0.011)*smoothstep(0.45,0.8,cl)*smoothstep(0.0,0.15,h);
    vec3 md=normalize(vec3(-0.5,0.32,-0.8)); c+=vec3(0.16,0.17,0.2)*pow(max(dot(d,md),0.0),40.0)+vec3(0.06,0.065,0.08)*pow(max(dot(d,md),0.0),6.0);
    c*=0.45; gl_FragColor=vec4(c,1.0);} `}));
OUT.add(sky);
// distant city across the gap (behind the crowd, -z), grey silhouettes with sparse windows + red aviation lights
const winTex = canvasTex(256, 512, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
  for (let y = 6; y < h; y += 16) for (let x = 6; x < w; x += 14) { const r = rnd(); if (r < 0.07) { g.fillStyle = r < 0.012 ? 'rgba(255,80,80,0.9)' : 'rgba(190,200,230,0.55)'; g.fillRect(x, y, 7, 9); } } });
winTex.wrapS = winTex.wrapT = THREE.RepeatWrapping;
const bldMat = new THREE.MeshStandardMaterial({color: 0x60646f, roughness: 0.95, emissive: 0xffffff, emissiveMap: winTex, emissiveIntensity: 0.45});
const AVI = [];
function glowSprite(color, op, sc, x, y, z, fog = true, parent = scene) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTex, color, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, fog})); sp.position.set(x, y, z); sp.scale.setScalar(sc); parent.add(sp); return sp; }
for (let i = 0; i < 320; i++) {
  const far = rnd(), x = -XL - 140 + rnd() * (XL + 300), z = -150 - far * 230, w = 3 + rnd() * 7, d = 3 + rnd() * 7;
  const topY = -22 + Math.pow(rnd(), 1.8) * (22 + far * 34); const hgt = topY + 160;
  const geo = new THREE.BoxGeometry(w, hgt, d); const uv = geo.attributes.uv, nrm = geo.attributes.normal;
  for (let k = 0; k < uv.count; k++) { const side = Math.abs(nrm.getX(k)) > 0.5 ? d : w; const vert = Math.abs(nrm.getY(k)) > 0.5; uv.setXY(k, vert ? 0 : uv.getX(k) * side / 18, vert ? 0 : uv.getY(k) * hgt / 36); }
  const m = new THREE.Mesh(geo, bldMat); m.position.set(x, topY - hgt / 2, z); OUT.add(m);
  if (topY > 6 && AVI.length < 30) AVI.push({sp: glowSprite(0xff2a30, 0.9, 2.4, x, topY + 0.8, z, true, OUT), ph: rnd() * 6});
}
// far ground below the gap + haze sheets so the drop reads deep
const abyss = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), new THREE.MeshBasicMaterial({color: 0x202228})); abyss.rotation.x = -Math.PI / 2; abyss.position.set(0, -150, 0); OUT.add(abyss);
const hazeTex = canvasTex(512, 512, (g, w, h) => { for (let i = 0; i < 220; i++) { const x = rnd() * w, y = rnd() * h, r = 30 + rnd() * 80; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.10)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); } }, false);
hazeTex.wrapS = hazeTex.wrapT = THREE.RepeatWrapping; hazeTex.repeat.set(3, 3);
const HAZE = [-22, -45].map((y, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(700, 700), new THREE.MeshBasicMaterial({color: 0x8a90a0, map: hazeTex, transparent: true, opacity: 0.22 - i * 0.06, depthWrite: false})); m.rotation.x = -Math.PI / 2; m.position.set(0, y, 0); OUT.add(m); return m; });
// lights (outdoor): cool moon key from upper-left-front, rim from behind, soft hemi
const hemi = new THREE.HemisphereLight(0x8a94b4, 0x1a1b22, 0.75); scene.add(hemi);
const key = new THREE.DirectionalLight(0xc8d0ee, 1.55); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
Object.assign(key.shadow.camera, {left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 90}); key.shadow.bias = -0.0005; key.shadow.normalBias = 0.02; scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0x9fb0ff, 1.1); rim.position.set(6, 9, -30); scene.add(rim);
const fill = new THREE.DirectionalLight(0x5a6488, 0.45); fill.position.set(10, 3, 25); scene.add(fill);

// ---------- hall set (hook) ----------
const HALL = new THREE.Group(); scene.add(HALL);
const hallMat = new THREE.MeshStandardMaterial({color: 0x2b2e38, map: wallTex, roughness: 0.9});
const hallFloor = new THREE.Mesh(new THREE.PlaneGeometry(60, 20), new THREE.MeshStandardMaterial({color: 0x30333d, map: concrete, roughness: 0.85, metalness: 0.1})); hallFloor.rotation.x = -Math.PI / 2; hallFloor.position.set(0, 0, HZ); hallFloor.receiveShadow = true; HALL.add(hallFloor);
const backW = new THREE.Mesh(new THREE.BoxGeometry(60, 9, 0.4), hallMat); backW.position.set(0, 4.5, HZ - 1.6); backW.receiveShadow = true; HALL.add(backW);
const ceil = new THREE.Mesh(new THREE.BoxGeometry(60, 0.4, 20), hallMat); ceil.position.set(0, 7.2, HZ); HALL.add(ceil);
const sideW = new THREE.Mesh(new THREE.BoxGeometry(0.4, 9, 20), hallMat); sideW.position.set(-22, 4.5, HZ); HALL.add(sideW);
// back wall detail: panel rows + red indicator dots, a walkway rail in front of the queue
const panelMat = new THREE.MeshStandardMaterial({color: 0x23252d, roughness: 0.6, metalness: 0.3});
for (let x = -20; x < 20; x += 1.6) { const p = new THREE.Mesh(new THREE.BoxGeometry(1.4, 2.2, 0.08), panelMat); p.position.set(x, 1.9, HZ - 1.36); HALL.add(p); glowSprite(0xff2a38, 0.85, 0.22, x, 3.35, HZ - 1.3, true, HALL); }
const railMat = new THREE.MeshStandardMaterial({color: 0x585d6b, roughness: 0.5, metalness: 0.5});
for (let x = -20; x < 20; x += 1.1) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.95, 0.05), railMat); p.position.set(x, 0.47, HZ + 0.85); p.castShadow = true; HALL.add(p); }
{ const r = new THREE.Mesh(new THREE.BoxGeometry(40, 0.05, 0.06), railMat); r.position.set(0, 0.95, HZ + 0.85); HALL.add(r); const r2 = r.clone(); r2.position.y = 0.5; HALL.add(r2); }
const walk = new THREE.Mesh(new THREE.BoxGeometry(40, 0.08, 1.7), new THREE.MeshStandardMaterial({color: 0x454955, roughness: 0.7, metalness: 0.2})); walk.position.set(0, 0.04, HZ); walk.receiveShadow = true; HALL.add(walk);
// repeated top spotlights with soft visible beams
const beamMat = new THREE.MeshBasicMaterial({color: 0x8090b8, transparent: true, opacity: 0.028, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide});
for (let x = -18; x <= 18; x += 3.2) { const b = new THREE.Mesh(new THREE.ConeGeometry(1.3, 6.6, 24, 1, true), beamMat); b.position.set(x, 3.75, HZ); HALL.add(b); glowSprite(0xdde4ff, 1, 0.55, x, 7.0, HZ, false, HALL); }
const hallSpots = [-4.8, -1.6, 1.6, 4.8].map(x => { const s = new THREE.SpotLight(0xc6d0ff, 40, 12, 0.36, 0.55, 1.3); s.position.set(x, 6.9, HZ); s.target.position.set(x, 0, HZ); s.castShadow = x === 1.6 || x === -1.6; s.shadow.mapSize.set(1024, 1024); HALL.add(s, s.target); return s; });
const hallHemi = new THREE.HemisphereLight(0x7a84a8, 0x16171e, 1.1); HALL.add(hallHemi);
// the blindfold machine: ceiling housing + rail + telescopic arm + U clamp holding a red band
const machMat = new THREE.MeshStandardMaterial({color: 0x6a6f7d, roughness: 0.45, metalness: 0.6});
const machDark = new THREE.MeshStandardMaterial({color: 0x24262e, roughness: 0.6, metalness: 0.4});
const MACH = new THREE.Group(); MACH.position.set(0, 0, HZ); HALL.add(MACH);
{ const hs = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.1, 1.3), machMat); hs.position.set(0, 4.15, 0); hs.castShadow = true; MACH.add(hs);
  const hs2 = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.14, 1.45), machDark); hs2.position.set(0, 3.55, 0); MACH.add(hs2);
  const col = new THREE.Mesh(new THREE.BoxGeometry(0.3, 2.6, 0.3), machDark); col.position.set(0, 5.95, 0); MACH.add(col);
  const rail = new THREE.Mesh(new THREE.BoxGeometry(18, 0.2, 0.3), machDark); rail.position.set(0, 7.0, 0); MACH.add(rail);
  for (const dx of [-0.5, 0, 0.5]) { glowSprite(0xff2a38, 1, 0.75, dx, 4.35, 0.7, true, MACH); const lens = new THREE.Mesh(new THREE.CircleGeometry(0.15, 24), red); lens.position.set(dx, 4.35, 0.66); MACH.add(lens); const rim2 = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.025, 8, 24), machDark); rim2.position.set(dx, 4.35, 0.665); MACH.add(rim2); }
  
  const mspot = new THREE.SpotLight(0xffd0d4, 26, 7, 0.5, 0.5, 1.3); mspot.position.set(0, 3.5, 0.8); mspot.target.position.set(0, 1.2, 0); MACH.add(mspot, mspot.target); }
const ARM = new THREE.Group(); MACH.add(ARM);
const armRod = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 1, 12), machMat); ARM.add(armRod);
const clampBar = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.08, 0.12), machMat); ARM.add(clampBar);
const clampL = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.3, 0.1), machMat), clampR = clampL.clone(); ARM.add(clampL, clampR);
const machBand = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.065, 24, 1, true), new THREE.MeshStandardMaterial({map: bandTex, emissive: 0x700010, emissiveIntensity: 1, side: THREE.DoubleSide})); ARM.add(machBand);
// exit door at the right end of the line (bright doorway the banded people walk through)
const DOORX = 7.6;
{ const fr = new THREE.Mesh(new THREE.BoxGeometry(0.25, 3.2, 2.2), hallMat); fr.position.set(DOORX + 0.6, 1.6, HZ + 1.6); HALL.add(fr);
  const dw = new THREE.Mesh(new THREE.BoxGeometry(0.3, 9, 0.4), hallMat); dw.position.set(DOORX + 0.6, 4.5, HZ - 1.2); HALL.add(dw);
  const top = new THREE.Mesh(new THREE.BoxGeometry(0.3, 5.8, 3.2), hallMat); top.position.set(DOORX + 0.6, 6.1, HZ); HALL.add(top);
  const lightP = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 3.2), new THREE.MeshBasicMaterial({color: 0xcdd6f0})); lightP.rotation.y = -Math.PI / 2; lightP.position.set(DOORX + 1.6, 1.6, HZ); HALL.add(lightP);
  for (const dz of [-1.1, 1.1]) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.06, 3.2, 0.06), red); s.position.set(DOORX + 0.44, 1.6, HZ + dz); HALL.add(s); }
  const dl = new THREE.PointLight(0xb8c4ff, 14, 7, 1.5); dl.position.set(DOORX, 1.8, HZ); HALL.add(dl);
  const wall2 = new THREE.Mesh(new THREE.BoxGeometry(0.3, 9, 20), hallMat); wall2.position.set(DOORX + 0.75, 4.5, HZ + 11.2); HALL.add(wall2); }

// ---------- crowd (instanced) ----------
const cylG = new THREE.CylinderGeometry(1, 1, 1, 6, 1, true), jG = new THREE.SphereGeometry(1, 6, 4), hG = new THREE.SphereGeometry(1, 14, 10), bG = new THREE.CylinderGeometry(1, 1, 1, 18, 1, true);
const crowdMat = new THREE.MeshLambertMaterial({color: 0xffffff, emissive: 0x111219});
const bandMat = new THREE.MeshStandardMaterial({map: bandTex, emissive: 0x6a0010, emissiveIntensity: 0.4, side: THREE.DoubleSide, roughness: 0.5});
const LC = XL + 6 + 16;    // cycle: 6 m inside the gate (hidden), slab, 16 m of fall
const C = [];
for (let l = 0; l < NLANE; l++) for (let r = 0; r < Math.floor(LC / RSP); r++) {
  const z = LANE0 - l * LSP + (hash(l * 71 + r * 3) - 0.5) * 0.22;
  C.push({z, u0: r * RSP + (hash(l * 131 + r) - 0.5) * 0.45 + (l % 2) * 0.5, s: 0.95 + hash(l * 5 + r * 11) * 0.1, ph: hash(l * 17 + r * 29), p: hash(l * 913 + r * 37), tf: Infinity, xf: 0, kind: 'walk'});
}
const N = C.length;
const mkI = (geo, n, mat, shadow = true) => { const m = new THREE.InstancedMesh(geo, mat, n); m.frustumCulled = false; m.castShadow = shadow; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); OUT.add(m); return m; };
const IL = mkI(cylG, N * 10, crowdMat), IJ = mkI(jG, N * 8, crowdMat), IH = mkI(hG, N, crowdMat), IB = mkI(bG, N, bandMat, false);
const grey = new THREE.Color(0x868aa8), white = new THREE.Color(0xf2f3f8), tmpC = new THREE.Color();
const glowGeo = new THREE.BufferGeometry(); glowGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); glowGeo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
const glowPts = new THREE.Points(glowGeo, new THREE.PointsMaterial({size: 1.2, map: glowTex, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false})); glowPts.frustumCulled = false; OUT.add(glowPts);
// state along the cycle: x on the slab or falling
function crowdX(c, t) { const u = ((c.u0 + VW * t) % LC + LC) % LC; const x = -XL - 6 + u; return x <= 0 ? {x, fall: -1, dist: c.u0 + VW * t} : {x, fall: x / VW, dist: c.u0 + VW * t}; }
// ending: freed crowd members scattered across the slab (they stop, turn white, glow)
{ const cand = C.filter(c => c.z > -24 && c.p < 0.03); let k = 0;
  const BEATS = (window.ANALYSIS && window.ANALYSIS.beats && window.ANALYSIS.beats.filter(b => b >= 36.0 && b <= 41.7).length >= 3) ? window.ANALYSIS.beats.filter(b => b >= 36.0 && b <= 41.7) : [36.08, 37.29, 37.89, 38.52, 39.13, 39.73, 40.33, 40.96, 41.56]; // v5b: ref high wide = band removals ON each beat (SHOTMAP)
  for (const c of cand) { if (k >= BEATS.length * 5) break; const T = BEATS[k % BEATS.length]; const q = crowdX(c, T); if (q.fall < 0 && q.x < -4 && q.x > -XL + 4) { c.tf = T; c.xf = q.x; k++; } } }
const mtx = new THREE.Matrix4(), qt = new THREE.Quaternion(), scl = new THREE.Vector3(), YA = V3(0, 1, 0), tA = V3(0, 0, 0), tB = V3(0, 0, 0), tD = V3(0, 0, 0);
function V3(x, y, z) { return new THREE.Vector3(x, y, z); }
let li = 0, ji = 0;
function segI(A, B, r) { tD.subVectors(B, A); const len = Math.max(1e-4, tD.length()); tD.multiplyScalar(1 / len); qt.setFromUnitVectors(YA, tD); scl.set(r, len, r); tA.addVectors(A, B).multiplyScalar(0.5); mtx.compose(tA, qt, scl); IL.setMatrixAt(li++, mtx); }
function jI(P, r, sy = 1) { qt.identity(); scl.set(r, r * sy, r); mtx.compose(P, qt, scl); IJ.setMatrixAt(ji++, mtx); }
const P = Array.from({length: 12}, () => V3(0, 0, 0));
const SL = 0.27; // half stride
// 2D leg IK in the walk plane: hip (0,hy) to foot (fu, fy); knee bends forward
function legIK(hy, fu, fy, L1 = 0.45, L2 = 0.45) { const dx = fu, dy = fy - hy; const d0 = Math.hypot(dx, dy) || 1e-4; const nx = dx / d0, ny = dy / d0; const d = Math.min(d0, (L1 + L2) * 0.999); const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - a * a)); return [a * nx - h * ny, hy + a * ny + h * nx]; }
function footAt(dist, k) { const p = ((dist / (4 * SL) + k * 0.5) % 1 + 1) % 1; if (p < 0.5) return [SL - (p / 0.5) * 2 * SL, 0]; const q = (p - 0.5) / 0.5; return [-SL + smt(q) * 2 * SL, 0.11 * Math.sin(Math.PI * q)]; }
let camPosNow = V3(0, 0, 0), SHOT = 0;
function updateCrowd(t) {
  li = 0; ji = 0; const gp = glowGeo.attributes.position.array, gc = glowGeo.attributes.color.array;
  const hideAll = SHOT === 1;
  for (let i = 0; i < N; i++) {
    const c = C[i]; let q, freeK = 0, tau = 0, stop = 0;
    if (t >= c.tf) { tau = t - c.tf; q = {x: c.xf + VW * Math.min(tau, 0.5) * 0.5, fall: -1, dist: 0}; freeK = smt(tau / 0.12); stop = 1; }  // v5b: snap white on the beat
    else q = crowdX(c, t);
    const s = c.s, x0 = q.x, z = c.z; let y0 = 0, tumble = 0, xx = x0;
    if (q.fall >= 0) { const tf = q.fall; xx = 0.25 + VW * tf * 0.8; y0 = -4.9 * tf * tf; tumble = 1.6 * tf + 0.6 * tf * tf; }
    const hidden = hideAll || x0 < -XL + 0.2 || y0 < -80 || (camPosNow.distanceToSquared(tA.set(xx, y0 + 1, z)) < 0.5);
    if (hidden) { mtx.makeScale(0, 0, 0); for (let k = 0; k < 10; k++) IL.setMatrixAt(li++, mtx); for (let k = 0; k < 8; k++) IJ.setMatrixAt(ji++, mtx); IH.setMatrixAt(i, mtx); IB.setMatrixAt(i, mtx); gc[i * 3] = gc[i * 3 + 1] = gc[i * 3 + 2] = 0; continue; }
    const dist = stop ? c.xf + 100 : q.dist + c.ph * 0.3;
    const feet = [0, 1].map(k => stop ? [k ? -0.06 : 0.06, 0] : footAt(dist, k));
    const hy = 0.86 + 0.02 * Math.cos(dist / (4 * SL) * 4 * Math.PI);
    const lean = q.fall >= 0 ? 0 : 0.07 * (1 - freeK);
    const cl = Math.cos(-tumble), sl = Math.sin(-tumble);
    // local (u forward=+x, y up, w=z) -> world, with tumble about the hip for fallers
    const Wd = (lu, ly, lw, out) => { lu *= s; ly *= s; lw *= s; const yy = ly - hy * s; const ru = lu * cl - yy * sl, ry = lu * sl + yy * cl; return out.set(xx + ru, y0 + hy * s + ry, z + lw); };
    const pel = Wd(0, hy, 0, P[0]), nk = Wd(0.55 * Math.sin(lean), hy + 0.55 * Math.cos(lean), 0, P[1]), hd = Wd(0.55 * Math.sin(lean) + 0.03, hy + 0.55 * Math.cos(lean) + 0.22, 0, P[2]);
    segI(pel, nk, 0.058 * s); segI(nk, hd, 0.04 * s);
    for (let k = 0; k < 2; k++) { const sd = k ? -1 : 1, hw = 0.085 * sd; let [fu, fl] = feet[k]; let fy = fl;
      if (q.fall >= 0) { const tf = q.fall; fu = 0.25 * Math.sin(tf * 8 + k * 3); fy = hy - 0.8 + 0.15 * Math.cos(tf * 8 + k * 3); }
      const kn = legIK(hy, fu, fy); const hp = Wd(0, hy, hw, P[3]), kneeP = Wd(kn[0], kn[1], hw, P[4]), ft = Wd(fu, fy, hw, P[5]);
      segI(hp, kneeP, 0.046 * s); segI(kneeP, ft, 0.046 * s); jI(kneeP, 0.046 * s); jI(ft, 0.056 * s, 0.75);
      const sy = hy + 0.5 * Math.cos(lean), su = 0.5 * Math.sin(lean), sw = 0.15 * sd;
      const swg = Math.sin(dist / (4 * SL) * 2 * Math.PI + k * Math.PI); let a1 = 0.12 + 0.32 * swg, a2 = a1 + 0.12 + 0.1 * Math.max(0, swg);
      if (q.fall >= 0) { a1 = 2.5 + 0.7 * Math.sin(q.fall * 9 + k * 2); a2 = a1 + 0.5; }
      if (freeK > 0) { a1 = lerp(a1, 0.15, freeK); a2 = lerp(a2, 0.1, freeK); }
      const sh = Wd(su, sy, sw, P[6]); const el = Wd(su + 0.3 * Math.sin(a1), sy - 0.3 * Math.cos(a1), sw * 0.9, P[7]); const ha = Wd(su + 0.3 * Math.sin(a1) + 0.31 * Math.sin(a2), sy - 0.3 * Math.cos(a1) - 0.31 * Math.cos(a2), sw * 0.75, P[8]);
      segI(sh, el, 0.044 * s); segI(el, ha, 0.044 * s); jI(el, 0.044 * s); jI(ha, 0.052 * s); }
    qt.identity(); scl.setScalar(0.155 * s); mtx.compose(hd, qt, scl); IH.setMatrixAt(i, mtx);
    if (tau < 0.8) { tD.subVectors(hd, nk).normalize(); qt.setFromUnitVectors(YA, tD); const b = tB.copy(hd).addScaledVector(tD, 0.012 * s); let bs = 1; if (t >= c.tf) { b.y += 2.2 * tau - 4.9 * tau * tau; b.x += 0.5 * tau; bs = 1 - tau / 0.8; } scl.set(0.163 * s * (0.4 + 0.6 * bs), 0.045 * s, 0.163 * s * (0.4 + 0.6 * bs)); mtx.compose(b, qt, scl); }
    else mtx.makeScale(0, 0, 0);
    IB.setMatrixAt(i, mtx);
    tmpC.copy(grey).lerp(white, freeK); IH.setColorAt(i, tmpC); for (let k = 0; k < 10; k++) IL.setColorAt(li - 10 + k, tmpC); for (let k = 0; k < 8; k++) IJ.setColorAt(ji - 8 + k, tmpC);
    gp[i * 3] = pel.x; gp[i * 3 + 1] = pel.y + 0.5 * s; gp[i * 3 + 2] = pel.z; const gl = freeK * (0.55 + 0.5 * Math.exp(-tau * 2)); gc[i * 3] = gc[i * 3 + 1] = gc[i * 3 + 2] = gl;
  }
  for (const m of [IL, IJ, IH, IB]) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
  glowGeo.attributes.position.needsUpdate = true; glowGeo.attributes.color.needsUpdate = true;
}
// ================= actors =================
const PI = Math.PI;
const mkMat = (c) => new THREE.MeshLambertMaterial({color: c, emissive: 0x2a2c36});
const heroMat = new THREE.MeshLambertMaterial({color: 0xf6f6fa, emissive: 0x8a8a92});
const hero = new Stick(heroMat);
const ACT = {fr: new Stick(mkMat(0x9297b2)), x1: new Stick(mkMat(0x9297b2)), x2: new Stick(mkMat(0x9297b2)), x3: new Stick(mkMat(0x9297b2))};
// hall extras: people ahead (banded) and behind (no band) in the hook queue
const HALLP = Array.from({length: 22}, () => new Stick(mkMat(0x7a809c)));
const ALL = [hero, ...Object.values(ACT), ...HALLP];
ALL.forEach(s => s.g.children.forEach(m => { if (m.material !== M.ink) m.castShadow = true; }));
// bands
const bandMesh = () => { const m = new THREE.Mesh(bG, bandMat); scene.add(m); return m; };
const SPARKS = [];
const spark = (t0, getPos) => { const sp = glowSprite(0xffffff, 0, 0.9, 0, 0, 0, false); SPARKS.push({sp, t0, getPos}); };
const P0 = (x, y, z, yaw, o = {}) => Object.assign({pos: V3(x, y, z), yaw, lean: 0.03, tilt: 0, hands: [[0.03, 0.0, 0.2], [0.03, 0.0, -0.2]], feet: [[0.04, -y, 0.11], [-0.02, -y, -0.11]]}, o);
const lerpA = (a, b, k) => a.map((v, i) => Array.isArray(v) ? lerpA(v, b[i], k) : lerp(v, b[i], k));
function mixP(a, b, k) { if (k <= 0) return a; if (k >= 1) return b; let dy = b.yaw - a.yaw; while (dy > PI) dy -= 2 * PI; while (dy < -PI) dy += 2 * PI;
  return {pos: a.pos.clone().lerp(b.pos, k), yaw: a.yaw + dy * k, lean: lerp(a.lean || 0, b.lean || 0, k), tilt: lerp(a.tilt || 0, b.tilt || 0, k), lift: lerp(a.lift || 0, b.lift || 0, k), hands: lerpA(a.hands, b.hands, k), feet: lerpA(a.feet, b.feet, k), elbowHint: lerpA(a.elbowHint || [[-1, -0.4, 0.25], [-1, -0.4, -0.25]], b.elbowHint || [[-1, -0.4, 0.25], [-1, -0.4, -0.25]], k)}; }
const BLINDH = (d = 0) => [[0.55, 0.42 + 0.02 * Math.sin(d * 5.6), 0.12], [0.55, 0.42 + 0.02 * Math.sin(d * 5.6 + 2), -0.12]];
const ELB_F = [[0, -1, 0.35], [0, -1, -0.35]];
// walking pose: distance-driven feet (no sliding), blind reach or free swing
function walkP(x, z, yaw, dist, blind = true, o = {}) {
  const hy = 0.87 + 0.02 * Math.cos(dist / (4 * SL) * 4 * PI);
  const feet = [0, 1].map(k => { const [fu, fl] = footAt(dist, k); return [fu, fl - hy, k ? -0.1 : 0.1]; });
  const sw = Math.sin(dist / (4 * SL) * 2 * PI);
  const hands = blind && !o.armsDown ? BLINDH(dist) : [[0.02 - 0.16 * sw, 0.02, 0.2], [0.02 + 0.16 * sw, 0.02, -0.2]];
  const r = Object.assign({pos: V3(x, hy, z), yaw, lean: blind ? 0.08 : 0.04, tilt: blind ? -0.05 : 0, hands, feet, elbowHint: blind && !o.armsDown ? ELB_F : undefined}, o); delete r.armsDown; return r;
}
const standP = (x, z, yaw, blind = false, o = {}) => P0(x, 0.9, z, yaw, Object.assign(blind ? {hands: BLINDH(0), elbowHint: ELB_F, lean: 0.06} : {}, o));
const toL = (p, W) => { const f = V3(Math.cos(p.yaw), 0, Math.sin(p.yaw)), w = V3(-Math.sin(p.yaw), 0, Math.cos(p.yaw)); const d = W.clone().sub(p.pos); return [d.dot(f), d.y, d.dot(w)]; };
const headW = (p) => { const n = [Math.sin(p.lean || 0) * 0.55, Math.cos(p.lean || 0) * 0.55 + (p.lift || 0)]; const ht = (p.lean || 0) + (p.tilt || 0); const f = V3(Math.cos(p.yaw), 0, Math.sin(p.yaw)); return p.pos.clone().addScaledVector(f, n[0] + Math.sin(ht) * 0.22).add(V3(0, n[1] + Math.cos(ht) * 0.22, 0)); };
const chestW = (p) => { const f = V3(Math.cos(p.yaw), 0, Math.sin(p.yaw)); return p.pos.clone().addScaledVector(f, Math.sin(p.lean || 0) * 0.4).add(V3(0, Math.cos(p.lean || 0) * 0.4, 0)); };
// a held / ripped / thrown / lying band: path given as a function of t returning {pos, up, mode}
function ballistic(p0, v0, t, tr, floor = 0.012) { const u = t - tr; const y = p0.y + v0.y * u - 4.9 * u * u; if (floor !== null && y <= floor) { // time of landing
    const a = -4.9, b = v0.y, c = p0.y - floor; const tl = (-b - Math.sqrt(b * b - 4 * a * c)) / (2 * a); return {pos: V3(p0.x + v0.x * tl, floor, p0.z + v0.z * tl), mode: 'ground', spin: tl}; }
  return {pos: V3(p0.x + v0.x * u, y, p0.z + v0.z * u), mode: 'fly', spin: u}; }
function setBand(m, st, s = 1) {
  if (!st) { m.visible = false; return; } m.visible = true;
  if (st.mode === 'head') { const d = st.up.clone().normalize(); m.quaternion.setFromUnitVectors(YA, d); m.position.copy(st.pos).addScaledVector(d, 0.012); m.scale.set(0.19 * s, 0.055 * s, 0.19 * s); }
  else if (st.mode === 'ground') { m.quaternion.setFromEuler(new THREE.Euler(0.04, st.spin * 3, 0.03)); m.position.copy(st.pos); m.scale.set(0.2, 0.015, 0.09); }
  else { m.quaternion.setFromEuler(new THREE.Euler(st.spin * 7, st.spin * 4, 0.6 + st.spin * 5)); m.position.copy(st.pos); m.scale.set(0.15, 0.05, 0.09); }
}
// ---- per-actor timelines ----
const SH_DEF = [0, 5.57, 10.43, 12.87, 15.33, 18.67, 22.63, 42.13];  // ANALYSIS cuts replace these only when the shot count matches (template shots are coded per index)
const SH = (window.ANALYSIS && window.ANALYSIS.cuts && window.ANALYSIS.cuts.length === SH_DEF.length - 1) ? [0, ...window.ANALYSIS.cuts] : SH_DEF;
if (window.ANALYSIS && SH === SH_DEF) console.log('ANALYSIS: ref has ' + (window.ANALYSIS.cuts || []).length + ' cuts, template has ' + (SH_DEF.length - 1) + ' -> template shot times kept');
const shotOf = t => { let k = 0; while (k < SH.length - 1 && t >= SH[k + 1]) k++; return k + 1; };
// HERO ------------------------------------------------------------
function heroP(t) {
  const s = shotOf(t);
  if (s === 1) { const z = HZ;
    if (t < 1.6) return standP(-1.3, z, 0, false, {tilt: 0.1 + 0.02 * Math.sin(t * 2), pos: V3(-1.3, 0.9 + 0.004 * Math.sin(t * 2.3), z)});
    if (t < 2.4) { const k = seg(t, 1.6, 2.35), x = lerp(-1.3, 0, k); const w = walkP(x, z, 0, x + 1.3 + 0.27, false); const st = standP(x, z, 0); return mixP(w, st, 1 - Math.min(1, Math.sin(PI * clamp((t - 1.6) / 0.8)) * 1.6)); }
    const st = standP(0, z, 0, false, {tilt: 0.1});
    const up = standP(0, z, 0, false, {tilt: -0.28, hands: [[0.1, 0.74, 0.17], [0.1, 0.74, -0.17]], elbowHint: [[0, -0.3, 1], [0, -0.3, -1]], lean: -0.04});
    const bl = standP(0, z, 0, true, {tilt: -0.04});
    if (t < 3.2) return mixP(st, up, seg(t, 2.45, 2.85));
    if (t < 3.7) return mixP(up, bl, seg(t, 3.2, 3.6));
    const x = VW * (t - 3.7) * seg(t, 3.7, 4.1) + 0; return mixP(bl, walkP(x, z, 0, x + 0.1, true), seg(t, 3.7, 4.0));
  }
  if (s === 2) { const x = -XL + 0.2 + VW * (t - 5.57); return walkP(x, -0.9, 0, x); }
  if (s === 3) { const x = -11.6 + VW * (t - 10.43); return walkP(x, -0.9, 0, x); }
  if (s === 4) { const x = -5.2 + VW * (t - 12.87); return walkP(x, -0.9, 0, x); }
  if (s === 5) { const x = -5.0 + VW * (t - 15.33); return walkP(x, -0.9, 0, x); }
  if (s === 6) { const z = -0.9, x0 = -1.55 + VW * (20.07 - 18.67);
    if (t < 20.07) { const x = -1.55 + VW * (t - 18.67); return walkP(x, z, 0, x); }
    const w = walkP(x0, z, 0, x0);
    const slip = P0(x0 - 0.12, 0.64, z, 0, {lean: -0.3, tilt: 0.25, hands: [[0.05, 0.62, 0.38], [-0.05, 0.7, -0.36]], elbowHint: [[0, 1, 1], [0, 1, -1]], feet: [[0.45, -0.72, 0.1], [-0.22, -0.64, -0.12]]});
    const back = P0(-0.8, 0.9, z, 0, {lean: 0.02, tilt: 0.2, hands: [[0.18, 0.32, 0.14], [0.18, 0.32, -0.14]], elbowHint: [[-0.3, -1, 0.6], [-0.3, -1, -0.6]]});
    const tug = 0.015 * Math.sin(t * 40) * (t > 20.9 && t < 21.68 ? 1 : 0);
    const grab = P0(-0.8, 0.9, z, 0, {lean: 0.06, tilt: 0.12, hands: [[0.12, 0.79 + tug, 0.15], [0.12, 0.79 - tug, -0.15]], elbowHint: [[0, 0, 1], [0, 0, -1]]});
    if (t < 20.45) return mixP(w, slip, seg(t, 20.07, 20.22));
    if (t < 20.85) { const k = seg(t, 20.45, 20.8); const p = mixP(slip, back, k); const st = clamp((t - 20.45) / 0.35); p.feet[0][0] = lerp(0.45, 0.04, st); p.feet[0][1] += 0.1 * Math.sin(PI * st); return p; }
    if (t < 21.68) return mixP(back, grab, seg(t, 20.85, 21.1));
    // band in hand from here; the hand follows the band path
    const b = heroBand(t), p = mixP(grab, P0(-0.8, 0.9, z, 0, {lean: 0.0, tilt: 0.28}), seg(t, 21.68, 21.85));
    p.hands = [[0.05, 0.05, 0.2], toL(p, b.pos)]; p.elbowHint = [[-1, -0.4, 0.25], [0, -0.6, -1]];
    if (t > 22.36) { p.hands[1] = lerpA([0.55, 0.85, -0.22], [0.05, 0.03, -0.2], seg(t, 22.36, 22.6)); }
    if (t > 22.42) { const k = seg(t, 22.42, 22.63); p.yaw = lerp(0, PI, k); p.tilt = lerp(0.28, 0, k); const st = clamp((t - 22.42) / 0.21); p.feet[1][1] += 0.08 * Math.sin(PI * st); }
    return p;
  }
  // S7
  const z = -0.92;
  const g = gripW(t);
  if (t < 22.95) { const x = lerp(-1.25, -1.85, seg(t, 22.63, 22.95)); const p = walkP(x, z, PI, 3 - x, false); if (t > 22.75) p.hands = mixP(p, {...p, hands: [toL(p, g.clone().add(V3(0, 0.03, -0.05))), toL(p, g.clone().add(V3(0.04, -0.03, 0.05)))]}, seg(t, 22.75, 22.95)).hands; p.elbowHint = ELB_F; return p; }
  if (t < 25.0) { const pull = 0.08 * Math.sin((t - 22.95) * 5.2); const x = lerp(-1.85, -1.72, seg(t, 23.0, 24.8));
    const p = P0(x, 0.82, z, PI, {lean: -0.24 - pull, tilt: 0.1, feet: [[0.36, -0.82, 0.12], [-0.38, -0.82, -0.1]], elbowHint: [[0, -1, 0.4], [0, -1, -0.4]]});
    p.hands = [toL(p, g.clone().add(V3(0, 0.03, 0.0))), toL(p, g.clone().add(V3(0.05, -0.04, 0.04)))]; return p; }
  const sit = P0(-1.25, 0.2, z, PI, {lean: -0.32, tilt: 0.3, hands: [[-0.32, -0.15, 0.24], [-0.32, -0.15, -0.24]], elbowHint: [[-1, 0.2, 0.3], [-1, 0.2, -0.3]], feet: [[0.58, -0.16, 0.14], [0.5, -0.16, -0.12]]});
  if (t < 25.35) { const fly = P0(-1.4, 0.75, z, PI, {lean: -0.45, tilt: 0.3, hands: [[0.25, 0.62, 0.35], [0.25, 0.62, -0.35]], elbowHint: [[0, 1, 1], [0, 1, -1]], feet: [[0.45, -0.62, 0.12], [0.2, -0.7, -0.12]]});
    const p0 = mixP(P0(-1.72, 0.82, z, PI, {lean: -0.25, feet: [[0.36, -0.82, 0.12], [-0.38, -0.82, -0.1]]}), fly, seg(t, 25.0, 25.12)); return mixP(p0, sit, seg(t, 25.12, 25.33)); }
  const crouch = P0(-1.35, 0.6, z, PI, {lean: 0.45, tilt: -0.2, hands: [[0.2, 0.05, 0.25], [0.25, 0.1, -0.25]], feet: [[0.12, -0.6, 0.13], [-0.18, -0.6, -0.12]]});
  const stand = standP(-1.4, z, PI, false, {lean: 0.08});
  const lunge = P0(-1.55, 0.86, z, PI, {lean: 0.18, feet: [[0.3, -0.86, 0.12], [-0.3, -0.86, -0.1]], hands: [[0.42, 0.74, 0.24], [0.42, 0.74, -0.24]], elbowHint: [[0, -0.5, 1], [0, -0.5, -1]]});
  if (t < 25.95) { const p = mixP(sit, sit, 0); p.tilt = 0.3 + 0.05 * Math.sin(t * 9); return p; }
  if (t < 26.15) return mixP(sit, crouch, seg(t, 25.95, 26.15));
  if (t < 26.38) return mixP(crouch, stand, seg(t, 26.15, 26.38));
  if (t < 26.8) { const p = mixP(stand, lunge, seg(t, 26.38, 26.78)); const st = clamp((t - 26.4) / 0.38); p.feet[0][1] += 0.1 * Math.sin(PI * st); const hd = headW(frP(t)); p.hands = lerpA(p.hands, [toL(p, hd.clone().add(V3(0.02, 0.02, -0.27))), toL(p, hd.clone().add(V3(0.02, 0.02, 0.27)))], seg(t, 26.45, 26.8)); return p; }
  const frp = frP(t);
  if (t < 27.75) { const hd = headW(frp); const p = mixP(lunge, lunge, 0);
    const b = frBand(t); const tug = t < 27.45 ? 0.02 * Math.sin(t * 38) : 0;
    p.hands = [toL(p, t < 27.45 ? hd.clone().add(V3(0.02, 0.02 + tug, -0.27)) : b.pos), toL(p, hd.clone().add(V3(0.02, 0.02 - tug, 0.27)))];
    if (t > 27.45) p.hands[1] = lerpA(p.hands[1], [0.1, 0.1, -0.2], seg(t, 27.45, 27.7));
    p.elbowHint = [[0, -0.5, 1], [0, -0.5, -1]]; return p; }
  const holdP = standP(-1.6, z, PI, false, {lean: 0.05});
  if (t < 28.6) { const p = mixP(lunge, holdP, seg(t, 27.75, 28.0)); const sh = chestW(frp).add(V3(0, 0.12, 0.1)); p.hands = [lerpA([0.1, 0.1, 0.2], [0.03, 0.0, 0.2], seg(t, 27.75, 28.0)), lerpA([0.1, 0.1, -0.2], toL(p, sh), seg(t, 27.8, 28.05) * (1 - seg(t, 28.35, 28.6)))]; return p; }
  const point = standP(-1.6, z, PI, false, {tilt: -0.05, hands: [[0.03, 0.0, 0.2], [0.6, 0.45, -0.24]], elbowHint: [[-1, -0.4, 0.25], [0, -1, -0.3]]});
  if (t < 29.35) return mixP(holdP, point, seg(t, 28.6, 28.85) * (1 - seg(t, 29.1, 29.35)));
  if (t < 29.9) { const k = seg(t, 29.35, 29.9); const x = lerp(-1.6, -1.2, k); const p = walkP(x, z, PI, 5 - x * 1.0, false); return mixP(standP(x, z, PI), p, Math.sin(PI * k)); }
  if (t < 35.45) { const p = standP(-1.2, z, PI, false, {tilt: 0.04 * Math.sin(t * 1.3), pos: V3(-1.2, 0.9 + 0.004 * Math.sin(t * 2.1), z)}); return p; }
  const x = -1.2 - 0.75 * Math.max(0, t - 35.5) * seg(t, 35.45, 35.8); return mixP(standP(-1.2, z, PI), walkP(x, z, PI, 9 - x, false), seg(t, 35.45, 35.7));
}
// grip point between hero and friend during the pull
function gripW(t) { const f = frBase(t); return V3(lerp(f.x, -1.85, 0.52) + 0.0, 1.22 + 0.04 * Math.sin(t * 5.2), lerp(f.z, z9(), 0.45)); }
function z9() { return -0.92; }
// hero's own band (S1 applied, S6 ripped + thrown into the void)
function heroBand(t) {
  if (t < 3.05) return null;
  if (t < 21.68) return {mode: 'head'};
  const H0 = P0(-0.8, 0.9, -0.9, 0); const hd = V3(-0.8 + 0.06, 1.66, -0.9);
  if (t < 21.86) return {mode: 'fly', spin: 0, pos: hd.clone().lerp(V3(-0.62, 2.0, -1.15), smt((t - 21.68) / 0.18))};
  if (t < 22.1) return {mode: 'fly', spin: 0.1, pos: V3(-0.62, 2.0, -1.15).lerp(V3(-0.52, 1.1, -1.17), smt((t - 21.86) / 0.24))};
  if (t < 22.25) return {mode: 'fly', spin: 0.15, pos: V3(-0.52, 1.1, -1.17).lerp(V3(-1.0, 1.45, -1.18), smt((t - 22.1) / 0.15))};
  if (t < 22.36) return {mode: 'fly', spin: 0.2, pos: V3(-1.0, 1.45, -1.18).lerp(V3(-0.27, 1.78, -1.12), smt((t - 22.25) / 0.11))};
  const b = ballistic(V3(-0.27, 1.78, -1.12), V3(2.6, 2.1, -0.2), t, 22.36, null); return b.pos.y < -40 ? null : b;
}
// FRIEND -------------------------------------------------------------
function frBase(t) { // pelvis xz during the pull (for the grip point)
  if (t < 22.95) return {x: -3.75 + VW * (t - 22.63), z: -1.6};
  return {x: lerp(-3.478, -2.75, seg(t, 22.95, 24.9)), z: lerp(-1.6, -1.25, seg(t, 22.95, 23.6))};
}
function frP(t) {
  if (t < 22.63) return null;
  const zf = -1.25;
  if (t < 22.95) { const x = -3.75 + VW * (t - 22.63); return walkP(x, -1.6, 0, x); }
  if (t < 25.0) { const b = frBase(t); const wob = Math.sin((t - 22.95) * 5.2);
    const p = P0(b.x, 0.86, b.z, 0.08 * wob, {lean: 0.12 + 0.06 * wob, tilt: -0.1, feet: [[0.25, -0.86, 0.1], [-0.25, -0.86, -0.12]], elbowHint: ELB_F});
    p.hands = [toL(p, gripW(t).add(V3(-0.03, 0, 0.0))), [0.5, 0.42 + 0.12 * Math.sin((t - 22.95) * 7), -0.18]]; return p; }
  const hp = heroP(Math.min(t, 25.06)); const ch = chestW(hp);
  const shove = P0(-2.62, 0.86, zf, 0, {lean: 0.28, feet: [[0.35, -0.86, 0.1], [-0.3, -0.86, -0.12]], elbowHint: ELB_F});
  const pre = P0(-2.75, 0.86, zf, 0, {lean: 0.12, feet: [[0.25, -0.86, 0.1], [-0.25, -0.86, -0.12]], hands: [[0.3, 0.42, 0.18], [0.3, 0.42, -0.18]], elbowHint: [[-0.6, -0.6, 0.4], [-0.6, -0.6, -0.4]]});
  if (t < 25.4) { const k = seg(t, 25.0, 25.08); const p = mixP(pre, shove, k); if (t < 25.15) p.hands = [toL(p, ch.clone().add(V3(0, 0.02, 0.08))), toL(p, ch.clone().add(V3(0, -0.05, -0.08)))]; else p.hands = lerpA([[0.6, 0.4, 0.14], [0.6, 0.4, -0.14]], BLINDH(0), seg(t, 25.15, 25.4)); return mixP(p, standP(-2.62, zf, 0, true), seg(t, 25.15, 25.4)); }
  if (t < 26.8) { const x = -2.62 + 0.42 * (t - 25.4); return mixP(standP(-2.62, zf, 0, true), walkP(x, zf, 0, x), seg(t, 25.4, 25.6)); }
  const xs = -2.62 + 0.42 * 1.4;
  if (t < 27.45) { const wob = Math.sin(t * 17); return standP(xs, zf, 0, false, {lean: -0.04 + 0.05 * wob, tilt: -0.15, hands: [[0.16, 0.6 + 0.05 * wob, 0.3], [0.14, 0.62 - 0.05 * wob, -0.3]], elbowHint: [[0, -0.6, 1], [0, -0.6, -1]]}); }
  const st = standP(xs - 0.22, zf, 0, false, {lean: -0.08, tilt: 0.1});
  if (t < 28.6) { const p = mixP(standP(xs, zf, 0, false, {lean: -0.04, hands: [[0.16, 0.6, 0.3], [0.14, 0.62, -0.3]], elbowHint: [[0, -0.6, 1], [0, -0.6, -1]]}), st, seg(t, 27.45, 27.85)); p.tilt = 0.1 + 0.12 * Math.sin((t - 27.6) * 6) * (1 - seg(t, 28.0, 28.5)); return p; }
  const xA = xs - 0.22; // ~ -2.26
  const look = standP(xA, zf, PI, false, {tilt: 0.0});
  if (t < 29.4) return mixP(st, look, seg(t, 28.7, 29.1));
  const x1h = () => headW(x1P(t));
  if (t < 30.6) { const k = seg(t, 29.4, 29.8); const xx = lerp(xA, -2.5, k); const p = mixP(look, standP(xx, zf, PI, false, {lean: 0.12}), k);
    if (t > 29.75) { const b = x1Band(t), hd = x1h(); const reach = seg(t, 29.75, 30.0); const tgt0 = t < 30.2 ? hd.clone().add(V3(0, 0.02, -0.27)) : b.pos; const tgt1 = hd.clone().add(V3(0, 0.02, 0.27));
      p.hands = [lerpA([0.03, 0, 0.2], toL(p, tgt0), reach), lerpA([0.03, 0, -0.2], toL(p, tgt1), reach * (1 - seg(t, 30.2, 30.45)))]; p.elbowHint = [[0, -0.5, 1], [0, -0.5, -1]]; }
    if (t > 30.4) p.hands[0] = lerpA(p.hands[0], [0.03, 0, 0.2], seg(t, 30.4, 30.6));
    return p; }
  if (t < 31.4) { const k = seg(t, 30.8, 31.35); const x = lerp(-2.5, -1.85, k), z = lerp(zf, -1.0, k); const yaw = t < 30.95 ? lerp(PI, 0.2, seg(t, 30.6, 30.9)) : 0.2; return mixP(standP(x, z, yaw), walkP(x, z, yaw, x * 1.0 + 7, false), Math.sin(PI * k)); }
  if (t < 35.45) { const yaw = lerp(0.2, PI, seg(t, 31.4, 31.7)); return standP(-1.85, -1.0, yaw, false, {tilt: 0.03 * Math.sin(t * 1.7 + 1)}); }
  const x = -1.85 - 0.75 * Math.max(0, t - 35.5) * seg(t, 35.45, 35.8); return mixP(standP(-1.85, -1.0, PI), walkP(x, -1.0, PI, 9 - x, false), seg(t, 35.45, 35.7));
}
function frBand(t) {
  if (t < 27.45) return {mode: 'head'};
  const hd = headW(frP(27.44)).add(V3(0.02, 0.02, -0.27));
  const top = hd.clone().add(V3(0.15, 0.42, 0.05));
  if (t < 27.62) return {mode: 'fly', spin: 0, pos: hd.clone().lerp(top, smt((t - 27.45) / 0.17))};
  return ballistic(top, V3(1.1, 3.3, 0.5), t, 27.62);
}
// X1, X2, X3: blind marchers freed one by one by the person freed before them -----------------
function blindThenFree(t, xs, ts, tStop, tRip, ripDir) {
  if (t < ts) return null;
  const xe = xs + VW * (tStop - ts);
  if (t < tStop) { const x = xs + VW * (t - ts); return walkP(x, -1.6, 0, x); }
  if (t < tRip) { const wob = Math.sin(t * 15); return mixP(walkP(xe, -1.6, 0, xe), standP(xe, -1.6, 0, false, {lean: -0.04 + 0.04 * wob, tilt: -0.15, hands: [[0.16, 0.6 + 0.05 * wob, 0.3], [0.14, 0.62 - 0.05 * wob, -0.3]], elbowHint: [[0, -0.6, 1], [0, -0.6, -1]]}), seg(t, tStop, tStop + 0.2)); }
  const st = standP(xe - 0.2, -1.6, 0, false, {lean: -0.08, tilt: 0.1});
  const p = mixP(standP(xe, -1.6, 0, false, {lean: -0.04, hands: [[0.16, 0.6, 0.3], [0.14, 0.62, -0.3]], elbowHint: [[0, -0.6, 1], [0, -0.6, -1]]}), st, seg(t, tRip, tRip + 0.4));
  p.tilt = 0.1 + 0.12 * Math.sin((t - tRip) * 6) * (1 - seg(t, tRip + 0.5, tRip + 1.0)); return p;
}
const X1T = {xs: -4.6, ts: 28.4, stop: 30.1, rip: 30.2}, X2T = {xs: -5.5, ts: 31.0, stop: 33.25, rip: 33.45}, X3T = {xs: -6.0, ts: 32.4, stop: 34.2, rip: 34.62};
function x1P(t) { const T = X1T; const xe = T.xs + VW * (T.stop - T.ts) - 0.2;
  if (t < 30.8) return blindThenFree(t, T.xs, T.ts, T.stop, T.rip);
  if (t < 31.4) { const k = seg(t, 30.8, 31.35); const x = lerp(xe, -2.55, k), z = lerp(-1.6, -1.05, k); return mixP(standP(x, z, 0.25), walkP(x, z, 0.25, x + 9, false), Math.sin(PI * k)); }
  const yaw = lerp(0.25, PI, seg(t, 31.4, 31.7));
  if (t < 33.0 || t > 33.9) { if (t > 35.45) { const x = -2.55 - 0.75 * Math.max(0, t - 35.5) * seg(t, 35.45, 35.8); return mixP(standP(-2.55, -1.05, PI), walkP(x, -1.05, PI, 9 - x, false), seg(t, 35.45, 35.7)); } return standP(-2.55, -1.05, yaw, false, {tilt: 0.03 * Math.sin(t * 1.5 + 2)}); }
  // reaches over and rips X2's band
  const p = standP(-2.65, -1.05, PI, false, {lean: 0.1}); const hd = headW(x2P(t)), b = x2Band(t); const reach = seg(t, 33.0, 33.25) * (1 - seg(t, 33.65, 33.9));
  p.hands = [lerpA([0.03, 0, 0.2], toL(p, t < X2T.rip ? hd.clone().add(V3(0, 0.02, -0.27)) : b.pos), reach), lerpA([0.03, 0, -0.2], toL(p, hd.clone().add(V3(0, 0.02, 0.27))), reach * (1 - seg(t, 33.45, 33.65)))]; p.elbowHint = [[0, -0.5, 1], [0, -0.5, -1]]; return p;
}
function x2P(t) { const T = X2T; const xe = T.xs + VW * (T.stop - T.ts) - 0.2;
  if (t < 34.0) return blindThenFree(t, T.xs, T.ts, T.stop, T.rip);
  const yaw = lerp(0, PI, seg(t, 34.0, 34.25));
  if (t < 34.35 || t > 34.95) { if (t > 34.95) { const k = seg(t, 34.95, 35.4); const x = lerp(xe, -3.25, k), z = lerp(-1.6, -1.05, k); if (t < 35.45) return mixP(standP(x, z, PI), walkP(x, z, PI, 9 - x, false), Math.sin(PI * k)); const x2 = -3.25 - 0.75 * Math.max(0, t - 35.5) * seg(t, 35.45, 35.8); return mixP(standP(-3.25, -1.05, PI), walkP(x2, -1.05, PI, 9 - x2, false), seg(t, 35.45, 35.7)); } return standP(xe, -1.6, yaw); }
  const p = standP(xe - 0.05, -1.6, PI, false, {lean: 0.1}); const hd = headW(x3P(t)), b = x3Band(t); const reach = seg(t, 34.35, 34.55) * (1 - seg(t, 34.8, 34.95));
  p.hands = [lerpA([0.03, 0, 0.2], toL(p, t < X3T.rip ? hd.clone().add(V3(0, 0.02, -0.27)) : b.pos), reach), lerpA([0.03, 0, -0.2], toL(p, hd.clone().add(V3(0, 0.02, 0.27))), reach * (1 - seg(t, 34.62, 34.8)))]; p.elbowHint = [[0, -0.5, 1], [0, -0.5, -1]]; return p;
}
function x3P(t) { const T = X3T; const r = blindThenFree(t, T.xs, T.ts, T.stop, T.rip); if (!r || t < 35.45) return r; const xe = T.xs + VW * (T.stop - T.ts) - 0.2; const x = xe - 0.75 * Math.max(0, t - 35.5) * seg(t, 35.45, 35.8); const p = mixP(standP(xe, -1.6, 0), walkP(x, -1.6, PI, 9 - x, false), seg(t, 35.45, 35.75)); p.yaw = lerp(0, PI, seg(t, 35.3, 35.6)); return p; }
function ripBand(t, tRip, getP, vel, lift) { if (t < tRip) return {mode: 'head'}; const hd = headW(getP(tRip - 0.01)).add(V3(0, 0.02, -0.27)); const top = hd.clone().add(lift); if (t < tRip + 0.17) return {mode: 'fly', spin: 0, pos: hd.clone().lerp(top, smt((t - tRip) / 0.17))}; return ballistic(top, vel, t, tRip + 0.17); }
const x1Band = t => ripBand(t, X1T.rip, x1P, V3(-0.6, 2.6, 0.6), V3(-0.1, 0.4, 0.1));
const x2Band = t => ripBand(t, X2T.rip, x2P, V3(-0.5, 2.4, 0.7), V3(-0.1, 0.38, 0.1));
const x3Band = t => ripBand(t, X3T.rip, x3P, V3(-0.6, 2.5, 0.6), V3(-0.1, 0.4, 0.1));
const BAND = {hero: bandMesh(), fr: bandMesh(), x1: bandMesh(), x2: bandMesh(), x3: bandMesh()};
const HB = HALLP.map(() => bandMesh());
spark(21.7, () => V3(-0.72, 1.7, -0.8)); spark(25.06, () => chestW(heroP(25.06))); spark(27.46, () => headW(frP(27.44)));
spark(X1T.rip + 0.01, () => headW(x1P(X1T.rip - 0.01))); spark(X2T.rip + 0.01, () => headW(x2P(X2T.rip - 0.01))); spark(X3T.rip + 0.01, () => headW(x3P(X3T.rip - 0.01)));
// hall queue ---------------------------------------------------------
const TB = k => 0.6 - 1.18 * (k - 1);  // band-on time of person k ahead of the hero (k=1 at the machine at t=0)
function hallPerson(i, t) { // i<9: ahead (banded), else behind (no band yet)
  if (i < 9) { const k = i + 1, tb = TB(k); const x = VW * Math.max(0, t - tb - 0.25);
    if (x > DOORX + 0.9) return null;
    if (t < tb + 0.25) return {p: standP(0, HZ, 0, false, {tilt: 0.05, lean: t > tb ? 0.06 : 0}), band: t > tb - 0.05};
    return {p: mixP(standP(0, HZ, 0, false, {lean: 0.06, tilt: -0.05}), walkP(x, HZ, 0, x + 0.2 * k, true, {armsDown: true}), seg(t, tb + 0.25, tb + 0.55)), band: true}; }
  const j = i - 8; const k = seg(t, 1.65 + 0.06 * j, 2.45 + 0.06 * j); const x = -1.3 - 1.0 * j + 1.3 * k;
  const st = standP(x, HZ, 0, false, {tilt: 0.12 + 0.03 * Math.sin(t * 1.7 + j)}); const w = walkP(x, HZ, 0, x + 3, false); return {p: mixP(st, w, Math.min(1, Math.sin(PI * k) * 1.6)), band: false};
}
function armAt(t) { // machine arm: clamp y (head band height 1.69 when down)
  const cyc = [[-0.6, 0.6], [2.62, 3.05]]; let y = 3.2;
  for (const [a, b] of cyc) { if (t > a - 0.45 && t < b + 0.45) { y = lerp(3.2, 1.72, seg(t, a - 0.4, a + 0.0)) ; if (t > b) y = lerp(1.72, 3.2, seg(t, b + 0.05, b + 0.45)); } }
  return y;
}
function updateFactory(t) {
  const y = armAt(t); const carrying = (t > 1.2 && t < 3.05);
  armRod.scale.y = 3.5 - y; armRod.position.set(0, (3.5 + y) / 2, 0); clampBar.position.set(0, y + 0.16, 0); clampL.position.set(-0.27, y + 0.03, 0); clampR.position.set(0.27, y + 0.03, 0);
  machBand.visible = carrying; machBand.position.set(0, y - 0.02, 0);
}
function updateChars(t) {
  const s = shotOf(t), hall = s === 1, S7 = s === 7;
  const hp = heroP(t); hero.pose(hp); hero.visible = true;
  const hb = heroBand(t); setBand(BAND.hero, hb && (hb.mode === 'head' ? {mode: 'head', pos: hero.headPos, up: hero.headUp} : hb));
  const set = (st, fn, bfn, bm, tFree) => { const p = S7 ? fn(t) : null; st.visible = !!p; if (!p) { bm.visible = false; return; } st.pose(p); const fk = seg(t, tFree + 0.05, tFree + 0.5); st.mat.color.setHex(0x9297b2).lerp(white, fk); st.mat.emissive.setHex(0x2a2c36).lerp(new THREE.Color(0x8a8a92), fk); const b = bfn(t); setBand(bm, b && (b.mode === 'head' ? {mode: 'head', pos: st.headPos, up: st.headUp} : b)); };
  set(ACT.fr, frP, frBand, BAND.fr, 27.45); set(ACT.x1, x1P, x1Band, BAND.x1, X1T.rip); set(ACT.x2, x2P, x2Band, BAND.x2, X2T.rip); set(ACT.x3, x3P, x3Band, BAND.x3, X3T.rip);
  HALLP.forEach((st, i) => { const r = hall ? hallPerson(i, t) : null; st.visible = !!r; if (!r) { HB[i].visible = false; return; } st.pose(r.p); setBand(HB[i], r.band ? {mode: 'head', pos: st.headPos, up: st.headUp} : null); });
  SPARKS.forEach(S => { const u = t - S.t0; const on = u > 0 && u < 0.3 && !hall; S.sp.visible = on; if (on) { S.sp.position.copy(S.getPos()); S.sp.material.opacity = Math.exp(-u * 12); S.sp.scale.setScalar(0.35 + 1.4 * u); } });
}
// ================= camera (shot by shot, ref cut times) =================
function cam(pos, look, fov) { return {pos, look, fov}; }
function mixC(a, b, k) { return {pos: a.pos.clone().lerp(b.pos, k), look: a.look.clone().lerp(b.look, k), fov: lerp(a.fov, b.fov, k)}; }
function camAt(t) {
  const s = shotOf(t);
  if (s === 1) { return cam(V3(-1.0, 2.7, HZ + 8.4), V3(-1.0, 1.75, HZ), 55); }  // side view across the lanes like his (framing lock tracks the hero)
  if (s === 2) { const hx = -XL + 0.2 + VW * (t - 5.57);
    const a = cam(V3(hx + 1.7, 2.8, 19), V3(hx + 1.7, 1.6, -3), 38);
    const b = cam(V3(-XL + 5.5, 4.0, 18.0), V3(-XL + 8.5, 0.9, -3), 38);
    const c = cam(V3(-XL - 1.0, 22, 4.0), V3(-XL + 30, -1, -11), 42);
    const k1 = seg(t, 7.4, 8.4), k2 = seg(t, 8.3, 10.1);
    return mixC(mixC(a, b, k1), c, k2); }
  if (s === 3) { const d = t - 10.43; return cam(V3(3.0 + 0.25 * d, 4.5, 44), V3(-3.0 + 0.25 * d, -3.0, -4), 38); }
  if (s === 4) { const d = t - 12.87; return cam(V3(0.6 + 0.3 * d, 2.5, 15.0), V3(-3.6 + 0.3 * d, 1.2, -2), 35); }  // v6: higher, looking down on the crowd like his
  if (s === 5) { const d = t - 15.33; return cam(V3(1.8 + 0.15 * d, 2.6, 20.0), V3(-3.0 + 0.15 * d, 1.15, -2), 35); }
  if (s === 6) { const hx = Math.min(-0.36, -1.55 + VW * (t - 18.67));
    const a = cam(V3(hx + 1.6, 1.6, 6.4), V3(hx + 0.1, 0.95, -1), 35), b = cam(V3(1.3, 1.8, 10.5), V3(-1.3, 1.0, -1.5), 35);
    return mixC(a, b, seg(t, 20.2, 21.2)); }
  // S7: medium side view, slow drift with the action, then pull back + crane to the high wide (looking back along the slab)
  const xc = lerp(lerp(-1.7, -2.05, seg(t, 23, 27.5)), -2.5, seg(t, 29, 34.5));
  const a = cam(V3(xc + 2.8, 2.5, 10.6), V3(xc, 1.0, -1.2), 35);  // v6: fight seen from above the crowd like his
  const b = cam(V3(9.0, 50, 21), V3(-27, -4, -15), 44), b2 = cam(V3(8.0, 54, 20), V3(-28, -4, -15.5), 44);  // v6: higher + further, like his high wide (fewer, readable people per frame)
  return mixC(a, mixC(b, b2, seg(t, 37.6, 42.1)), seg(t, 35.6, 37.7));
}
const REFPLAN = (window.ANALYSIS && window.ANALYSIS.refplan) || [{"a": 0, "b": 5.57, "k": [[-0.07, 0.158, 0.573, 0.161], [0.43, 0.179, 0.573, 0.164], [0.93, 0.264, 0.575, 0.167], [1.43, 0.364, 0.575, 0.169], [1.93, 0.384, 0.565, 0.203], [2.43, 0.479, 0.574, 0.223], [2.93, 0.558, 0.587, 0.216], [3.43, 0.621, 0.596, 0.192], [3.93, 0.676, 0.579, 0.164], [4.43, 0.708, 0.579, 0.152], [4.93, 0.802, 0.581, 0.132]]}, {"a": 5.57, "b": 10.43, "k": [[5.5, 0.203, 0.525, 0.1], [6.0, 0.217, 0.542, 0.138], [6.5, 0.28, 0.545, 0.137], [7.0, 0.319, 0.545, 0.133], [7.5, 0.356, 0.544, 0.13], [8.0, 0.296, 0.545, 0.109], [8.5, 0.229, 0.552, 0.07], [9.0, 0.081, 0.627, 0.053], [10.0, 0.026, 0.381, 0.062]]}, {"a": 10.43, "b": 12.87, "k": [[10.36, 0.039, 0.382, 0.062], [10.86, 0.052, 0.381, 0.065], [11.36, 0.065, 0.38, 0.067], [11.86, 0.082, 0.38, 0.071], [12.36, 0.107, 0.38, 0.072]]}, {"a": 12.87, "b": 15.33, "k": [[12.8, 0.443, 0.552, 0.172], [13.3, 0.418, 0.552, 0.172], [13.8, 0.401, 0.548, 0.164], [14.3, 0.383, 0.548, 0.167], [14.8, 0.368, 0.545, 0.166]]}, {"a": 15.33, "b": 18.67, "k": [[15.26, 0.358, 0.525, 0.143], [15.76, 0.411, 0.527, 0.147], [16.26, 0.451, 0.526, 0.15], [16.76, 0.508, 0.525, 0.155], [17.26, 0.538, 0.526, 0.158], [17.76, 0.582, 0.528, 0.156], [18.26, 0.591, 0.526, 0.159]]}, {"a": 18.67, "b": 22.63, "k": [[18.6, 0.428, 0.489, 0.297], [19.1, 0.452, 0.456, 0.357], [19.6, 0.472, 0.469, 0.328], [20.1, 0.659, 0.477, 0.332], [20.6, 0.517, 0.53, 0.272], [21.1, 0.496, 0.54, 0.263], [21.6, 0.515, 0.545, 0.252], [22.1, 0.523, 0.538, 0.211]]}, {"a": 22.63, "b": 42.13, "k": [[23.06, 0.607, 0.528, 0.191], [24.56, 0.611, 0.526, 0.203], [25.06, 0.632, 0.512, 0.207], [26.06, 0.569, 0.527, 0.17], [26.56, 0.61, 0.537, 0.192], [27.06, 0.659, 0.536, 0.213], [27.56, 0.656, 0.538, 0.211], [28.06, 0.515, 0.61, 0.055], [28.56, 0.461, 0.508, 0.175], [31.06, 0.589, 0.541, 0.227], [31.56, 0.717, 0.555, 0.233], [32.06, 0.722, 0.552, 0.24], [32.56, 0.689, 0.542, 0.22], [33.06, 0.538, 0.531, 0.206], [33.56, 0.528, 0.531, 0.203], [34.06, 0.328, 0.521, 0.192], [34.56, 0.547, 0.528, 0.191], [35.06, 0.567, 0.524, 0.155], [35.56, 0.238, 0.502, 0.135], [36.06, 0.343, 0.504, 0.117], [36.56, 0.451, 0.607, 0.122], [37.06, 0.272, 0.652, 0.064], [37.56, 0.324, 0.715, 0.056], [38.06, 0.331, 0.715, 0.055], [38.56, 0.331, 0.716, 0.052]]}, {"a": 42.13, "b": 42.7, "k": []}];

// ===== framing lock to the ref (measured: stick_track + ref_camplan): hero size + screen position per 0.5 s, 3-key median smoothed =====
for (const sh of REFPLAN) { const k = sh.k; sh.k = k.map((r, i) => { const w = k.slice(Math.max(0, i - 1), i + 2); const med = j => w.map(q => q[j]).sort((a, b) => a - b)[w.length >> 1]; return [r[0], med(1), med(2), med(3)]; }); }
// v5c smooth framing: cleaned keys (median-3 + 1-2-1 blur), Catmull-Rom between keys, gaps bridged, lock weight fades at the ends
for (const sh of REFPLAN) { const k = sh.k; if (k.length < 3) continue;
  for (const j of [1, 2, 3]) { const v = k.map(r => r[j]); const m = v.map((x, i) => i === 0 || i === v.length - 1 ? x : [v[i - 1], x, v[i + 1]].sort((a, b) => a - b)[1]);
    k.forEach((r, i) => { r[j] = i === 0 || i === m.length - 1 ? m[i] : 0.25 * m[i - 1] + 0.5 * m[i] + 0.25 * m[i + 1]; }); } }
function crom(p0, p1, p2, p3, u) { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3); }
function refFrame(t) { const sh = REFPLAN.find(s => t >= s.a && t < s.b); if (!sh || !sh.k.length) return null; const k = sh.k, n = k.length;
  const fade = (d) => Math.max(0, 1 - smt(Math.min(1, d / 0.6)));
  if (t <= k[0][0]) { const w = fade(k[0][0] - t); return w > 0 ? [...k[0], w] : null; }
  if (t >= k[n - 1][0]) { const w = fade(t - k[n - 1][0]); return w > 0 ? [...k[n - 1], w] : null; }
  for (let i = 0; i < n - 1; i++) if (t >= k[i][0] && t <= k[i + 1][0]) { const u = (t - k[i][0]) / (k[i + 1][0] - k[i][0]);
    const a = k[Math.max(0, i - 1)], b = k[i], c = k[i + 1], d = k[Math.min(n - 1, i + 2)]; return [t, 1, 2, 3].map((_, j) => j === 0 ? t : crom(a[j], b[j], c[j], d[j], u)).concat([1]); }
  return null; }
const FRAME_LOCK = 1.0, H_MAX = 0.42;
function lockFraming(c, t) {
  const r = refFrame(t); if (!r || !hero.g.visible) return c; r[4] *= smt((r[3] - 0.07) / 0.05);  // tiny far hero (crane/high wide): no lock, it only amplifies noise
  const top = V3(hero.pelvis.x, 1.85, hero.pelvis.z), feet = V3(hero.pelvis.x, 0, hero.pelvis.z);  // v5c: fixed body height on the ground = no walk-bob / sit shake in the camera
  for (let it = 0; it < 3; it++) {
    camera.position.copy(c.pos); camera.lookAt(c.look); camera.fov = c.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
    const a = top.clone().project(camera), b = feet.clone().project(camera);
    const hNow = Math.abs(a.y - b.y) / 2, xNow = ((a.x + b.x) / 2 + 1) / 2, yNow = (1 - (a.y + b.y) / 2) / 2;
    const fwd = c.look.clone().sub(c.pos).normalize(); const right = fwd.clone().cross(V3(0, 1, 0)).normalize(); const up = right.clone().cross(fwd);
    const mid = top.clone().lerp(feet, 0.5); const d = mid.clone().sub(c.pos).dot(fwd);
    const FL = FRAME_LOCK * r[4]; const hT = Math.min(r[3], H_MAX); const d2 = d * lerp(1, hNow / hT, FL);
    const fh = 2 * d2 * Math.tan(c.fov * Math.PI / 360), fw = fh * camera.aspect;
    const sh = right.clone().multiplyScalar((xNow - r[1]) * fw * FL).add(up.clone().multiplyScalar(-(yNow - r[2]) * fh * FL));
    const mv = fwd.clone().multiplyScalar(d - d2).add(sh);
    c = {pos: c.pos.clone().add(mv), look: c.look.clone().add(mv), fov: c.fov};
  }
  return c;
}
// v5c: operator-smooth lock = gaussian average of the lock offset over +-0.33 s inside the same shot (engine is pure in t, so this is chunk-safe)
function smoothLock(c, t) { const sh = shotOf(t); let W = 0; const acc = V3(0, 0, 0);
  for (let k = -9; k <= 9; k++) { const tk = t + k / 30; if (shotOf(tk) !== sh) continue; const w = Math.exp(-(k * k) / 32);  // 1-frame steps: averages out the hero's on-twos stepping
    const c0 = camAt(tk); updateChars(tk); const c1 = lockFraming(c0, tk); acc.add(c1.pos.clone().sub(c0.pos).multiplyScalar(w)); W += w; }
  updateChars(t); if (!W) return c; acc.multiplyScalar(1 / W); return {pos: c.pos.clone().add(acc), look: c.look.clone().add(acc), fov: c.fov}; }
// ================= post + render =================
const PostShader = {
  uniforms: {tDiffuse: {value: null}, uTime: {value: 0}, uBlack: {value: 0}},
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime; uniform float uBlack; varying vec2 vUv;
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
  void main(){ vec2 uv=vUv; vec2 d=uv-0.5; vec3 c=texture2D(tDiffuse,uv).rgb;
    float v=smoothstep(1.0,0.3,length(d*vec2(1.15,0.85))); c*=mix(0.55,1.0,v);
    float lu=dot(c,vec3(0.3,0.59,0.11)); c=mix(c, vec3(lu)*vec3(0.97,0.99,1.04), 0.35);
    c+=(h(uv*vec2(1080.0,1920.0)+fract(uTime*7.0))-0.5)*0.014;
    c*=1.0-uBlack; gl_FragColor=vec4(c,1.0);} `,
};
const composer = new EffectComposer(renderer); composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.45, 0.5, 0.86); composer.addPass(bloom);
const post = new ShaderPass(PostShader); composer.addPass(post); composer.addPass(new OutputPass());
function renderAt(t) {
  SHOT = shotOf(t);
  let c = camAt(t); camera.position.copy(c.pos); camera.lookAt(c.look); camera.fov = c.fov; camera.updateProjectionMatrix(); camPosNow.copy(c.pos);
  const hall = SHOT === 1; OUT.visible = !hall; HALL.visible = hall;
  scene.fog.density = hall ? 0.035 : 0.0105; scene.fog.color.set(hall ? 0x0a0b10 : 0x2b303c); scene.background = hall ? new THREE.Color(0x07080b) : null;
  hemi.intensity = hall ? 0.25 : 0.75; key.intensity = hall ? 0.35 : 1.55; rim.intensity = hall ? 0.5 : 1.1;
  updateFactory(t); updateChars(t);
  c = smoothLock(c, t); camera.position.copy(c.pos); camera.lookAt(c.look); camera.fov = c.fov; camera.updateProjectionMatrix(); camPosNow.copy(c.pos);
  updateCrowd(t);
  const tgt = hero.pelvis; key.position.set(tgt.x - 8, tgt.y + 14, tgt.z + 16); key.target.position.copy(tgt);
  if (SHOT === 3 || SHOT === 2 && t > 8.3 || t > 35.6) { key.shadow.camera.left = key.shadow.camera.bottom = -30; key.shadow.camera.right = key.shadow.camera.top = 30; } else { key.shadow.camera.left = key.shadow.camera.bottom = -9; key.shadow.camera.right = key.shadow.camera.top = 9; }
  key.shadow.camera.updateProjectionMatrix();
  AVI.forEach(a => { a.sp.material.opacity = 0.2 + 0.8 * (Math.sin(t * 2.6 + a.ph) > 0.55 ? 1 : 0); });
  HAZE.forEach((m, i) => m.material.map.offset.set(t * 0.003 * (i + 1), t * 0.0015));
  glowPts.material.size = 0.9 + 0.08 * Math.max(0, c.pos.y - 3);
  post.uniforms.uTime.value = t; post.uniforms.uBlack.value = t >= 42.13 ? 1 : 0;
  composer.render();
}
renderAt(0);
const OFF = +(new URLSearchParams(location.search).get('off') || 0);
window.renderAt = (t) => { renderAt(t - OFF); return renderer.domElement.toDataURL('image/jpeg', 0.92); };
// overlap gate: actor limbs passing through other actors' bodies (hands at contact points allowed)
window.overlapAt = (t) => { renderAt(t); const acts = [hero, ...Object.values(ACT)].filter(a => a.g.visible); const out = [];
  const NM = ['torso', 'neck', 'uarm0', 'farm0', 'uarm1', 'farm1', 'thigh0', 'shin0', 'thigh1', 'shin1']; const segs = a => { const L = []; let k = 0; for (const m of a.g.children) { if (m.userData.ol === undefined || !m.visible || m.geometry !== cylGeo) continue; const h = m.scale.y / 2, d = V3(0, 1, 0).applyQuaternion(m.quaternion); L.push([m.position.clone().addScaledVector(d, -h * 0.85), m.position.clone().addScaledVector(d, h * 0.7), m.scale.x, NM[k++]]); } const hr = a.hr; L.push([a.headPos, a.headPos, hr, 'head']); return L; };
  const dSS = (p1, q1, p2, q2) => { const d1 = q1.clone().sub(p1), d2 = q2.clone().sub(p2), r = p1.clone().sub(p2); const a = d1.dot(d1), e = d2.dot(d2), f = d2.dot(r); let s = 0, u = 0; const c = d1.dot(r), b = d1.dot(d2), den = a * e - b * b;
    if (a < 1e-9 && e < 1e-9) return r.length(); if (a < 1e-9) { u = clamp(f / e); } else if (e < 1e-9) { s = clamp(-c / a); } else { s = den > 1e-9 ? clamp((b * f - c * e) / den) : 0; u = (b * s + f) / e; if (u < 0) { u = 0; s = clamp(-c / a); } else if (u > 1) { u = 1; s = clamp((b - c) / a); } }
    return p1.clone().addScaledVector(d1, s).sub(p2.clone().addScaledVector(d2, u)).length(); };
  for (let i = 0; i < acts.length; i++) for (let j = i + 1; j < acts.length; j++) { const A = segs(acts[i]), B = segs(acts[j]); let worst = 9, wn = '';
    for (const [a0, a1, ra, na] of A) for (const [b0, b1, rb, nb] of B) { const d = dSS(a0, a1, b0, b1) - ra - rb; if (d < worst) { worst = d; wn = na + '/' + nb; } }
    if (worst < -0.01) out.push([i, j, +worst.toFixed(3), wn]); }
  return out; };
window.ready = true;
window.proj = (t, pts) => { renderAt(t); return pts.map(([x, y, z]) => { const v = V3(x, y, z).project(camera); return [+((v.x + 1) / 2).toFixed(3), +((1 - v.y) / 2).toFixed(3)]; }); };
window.camPath = (t) => { t -= OFF; SHOT = shotOf(t); let c = camAt(t); updateFactory(t); updateChars(t); c = smoothLock(c, t); return [SHOT, c.pos.x, c.pos.y, c.pos.z, c.look.x, c.look.y, c.look.z, c.fov]; };
window.heroAt = (t) => { renderAt(t); return [hero.headPos.toArray().map(v => +v.toFixed(2)), hero.pelvis.toArray().map(v => +v.toFixed(2))]; };
window.dbgSky = (t, mode) => { sky.visible = mode !== 'nosky'; HAZE.forEach(h => h.visible = mode !== 'nohaze'); const u = window.renderAt(t); sky.visible = true; HAZE.forEach(h => h.visible = true); return u; };
window.findAt = (t, x, y, z, r) => { renderAt(t); const out = []; const p = V3(0, 0, 0); scene.traverseVisible(o => { if (o === scene) return; o.getWorldPosition(p); if (p.distanceTo(V3(x, y, z)) < r) out.push(o.type + ':' + (o.geometry ? o.geometry.type : '') + ':' + (o.material && o.material.color ? o.material.color.getHexString() : '') + ':' + (o.parent && o.parent.type)); }); return out; };
window.tog = (t, name) => { const m = {pts: glowPts, il: IL, ij: IJ, ih: IH, ib: IB, slab, slabTop}[name]; m.visible = false; const u = window.renderAt(t); m.visible = true; return u; };
// ===== motion export for the Blender renderer (generic: every cylinder/sphere/band primitive, instanced or not) =====
// kind: 0 cylinder (unit r=1,h=1 along Y), 1 sphere (unit), 2 band (open cylinder r=1,h=1). cat: 0 crowd, 1 actor, 2 hero, 3 band
window.exportAt = (t) => {
  window.renderAt(t); scene.updateMatrixWorld(true);
  const rows = []; const m4 = new THREE.Matrix4(), mw = new THREE.Matrix4(), col = new THREE.Color();
  const kindOf = g => (g === cylG || g === cylGeo) ? 0 : (g === jG || g === hG || g === sphGeo) ? 1 : (g === bG || (g.parameters && g.parameters.openEnded && g.parameters.height < 0.2)) ? 2 : -1;
  const gid = new Map(); const idOf = o => { if (!gid.has(o)) gid.set(o, gid.size + 100000); return gid.get(o); };
  const push = (k, cat, M, c, id) => { const e = M.elements; if (Math.abs(e[0]) + Math.abs(e[5]) + Math.abs(e[10]) + Math.abs(e[1]) + Math.abs(e[4]) < 1e-6) return; rows.push(k, cat, ...e, c.r, c.g, c.b, id); };
  scene.traverse(o => {
    if (!o.isMesh) return; let vis = true; for (let p = o; p; p = p.parent) if (!p.visible) { vis = false; break; } if (!vis) return;
    if (o.material === M.ink || o.material === M.inkG) return;
    const k = kindOf(o.geometry); if (k < 0) return;
    const cat = o.material === bandMat || (o.material.map === bandTex) ? 3 : o.isInstancedMesh ? 0 : o.material === heroMat ? 2 : 1;
    if (o.isInstancedMesh) { const n = o === IL ? li : o === IJ ? ji : o.count;
      for (let i = 0; i < n; i++) { o.getMatrixAt(i, m4); mw.multiplyMatrices(o.matrixWorld, m4); if (o.instanceColor) o.getColorAt(i, col); else col.copy(o.material.color); push(k, cat, mw, col, o === IL ? (i / 10 | 0) : o === IJ ? (i / 8 | 0) : i); } }
    else { col.copy(o.material.color || col.setRGB(1, 1, 1)); push(k, cat, o.matrixWorld, col, idOf(o.parent && o.parent.isGroup ? o.parent : o)); }
  });
  const f = new Float32Array(rows); let s = ''; const u8 = new Uint8Array(f.buffer); for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode.apply(null, u8.subarray(i, i + 32768));
  camera.updateMatrixWorld(true);
  return {t, cam: {m: camera.matrixWorld.elements.slice(), fov: camera.fov}, shot: SHOT, n: rows.length / 22, data: btoa(s)};
};
