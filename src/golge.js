// NS ŞEHİR — yakın gölge: oyuncunun çevresi yüksek çözünürlükte tepeden yatırılarak çizilir; parça parça tazelenir, kareyi yormaz
import { T, U } from './temel.js';
import { D, zemin } from './sehir.js';
import { palmGeo, palmMat } from './bitki.js';
const gun = { value: new T.Vector3(0, 1, 0) }, har = { value: new T.Vector3() }, YK = []; let sah, kam, BOY = 1024, EN = 96, mS, mY, PAR, PIM, EIMG = {}; export const GOLGE = { kirli: 0 };
const KB = `uniform vec3 uGunes,uHarita; out vec2 vUv; out float vY; void main(){ vUv=uv; vec4 p=vec4(position,1.);
#ifdef USE_INSTANCING
 p=instanceMatrix*p;
#endif
 vec3 w=(modelMatrix*p).xyz; vY=normal.y>.5?w.y:9.; vec2 g=w.xz-uGunes.xz/max(uGunes.y,.15)*max(w.y-.2,0.); vec2 m=(g-uHarita.xy)*uHarita.z; gl_Position=vec4(m*2.-1.,0.,1.); }`;
export function yakinKur(boy, en, esyaIm) {
  BOY = boy; EN = en; kam = new T.Camera(); sah = new T.Scene(); sah.matrixWorldAutoUpdate = false; const u = { uGunes: gun, uHarita: har, uYaprak: U.uYaprak }, o = { uniforms: u, glslVersion: T.GLSL3, side: T.DoubleSide, depthTest: false, depthWrite: false, vertexShader: KB };
  mS = new T.ShaderMaterial({ ...o, fragmentShader: 'precision mediump float; in float vY; out vec4 c; void main(){ if(vY<.25) discard; c=vec4(1.); }' }); mY = new T.ShaderMaterial({ ...o, fragmentShader: 'precision mediump float; uniform sampler2D uYaprak; in vec2 vUv; out vec4 c; void main(){ if(texture(uYaprak,vUv).a<.36) discard; c=vec4(.92); }' });
  const ekle = m => { m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; sah.add(m); return m; };
  PAR = D.parca.filter(m => !m.arazi && !m.detay).map(m => { if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); const k = ekle(new T.Mesh(m.geometry, m.yaprak ? mY : mS)); k.bb = m.geometry.boundingBox; return k; });
  PIM = palmGeo().map(g => { const k = ekle(new T.InstancedMesh(g, mY, 90)); k.count = 0; return k; });
  for (const t of ['lamba', 'lambaS', 'trafik', 'masa', 'semsiye', 'semsiyeT', 'semsiyeM', 'cmasa', 'korkuluk', 'sandalye', 'durak', 'bank', 'levha', 'saksi', 'menu']) if (esyaIm[t]) { const k = ekle(new T.InstancedMesh(esyaIm[t].geometry, mS, 70)); k.count = 0; EIMG[t] = k; }
  for (let i = 0; i < 2; i++) YK.push({ rt: [0, 1].map(() => new T.WebGLRenderTarget(BOY, BOY, { format: T.RedFormat, type: T.UnsignedByteType, depthBuffer: false, generateMipmaps: false, samples: BOY > 1024 ? 4 : 0 })), x: 1e6, z: 1e6, hx: 0, hz: 0, g: new T.Vector3(), s: null, v: new T.Vector3(1e6, 1e6, .01), hazir: 0 });
}
const mt = new T.Matrix4(), qu = new T.Quaternion(), eu = new T.Euler(0, 0, 0, 'YXZ'), vv = new T.Vector3(), bir = new T.Vector3(1, 1, 1);
// her karede: gerekiyorsa yeni bölgeye geç, sıradaki birkaç parçayı çiz
export function yakinAdim(ren, no, K, bakX, bakZ, kac) {
  const Y = YK[no]; if (!Y) return; const G = U.uGunes.value, gy = Math.max(0, zemin(K.x, K.z) - .2), kx = G.x / Math.max(G.y, .15), kz = G.z / Math.max(G.y, .15), hx = K.x + bakX * EN * .33 - kx * gy, hz = K.z + bakZ * EN * .33 - kz * gy;
  if (!Y.s) { const uz = Math.hypot(hx - Y.x, hz - Y.z); if (uz > EN * .13 || Y.g.distanceTo(G) > .012 || Y.kir !== GOLGE.kirli && uz >= 0) { // yeni tur
      Y.kir = GOLGE.kirli; Y.yg = Y.yg || new T.Vector3(); Y.yg.copy(G); const p = EN / BOY; Y.nx = Math.round((hx - EN / 2) / p) * p; Y.nz = Math.round((hz - EN / 2) / p) * p; Y.bx = hx; Y.bz = hz; const x0 = Y.nx, z0 = Y.nz, x1 = x0 + EN, z1 = z0 + EN; Y.s = [];
      const kes = (a, b, c, d, y1) => { const s = Math.min(260, Math.max(0, y1 - .2)); return Math.max(c, c - kx * s) > x0 && Math.min(a, a - kx * s) < x1 && Math.max(d, d - kz * s) > z0 && Math.min(b, b - kz * s) < z1; };
      for (const m of PAR) { const b = m.bb; if (kes(b.min.x, b.min.z, b.max.x, b.max.z, b.max.y)) Y.s.push(m); }
      Y.P = [[], [], [], []]; for (const p of D.palm) if (kes(p.x - 4, p.z - 4, p.x + 4, p.z + 4, p.y + 14 * p.b)) Y.P[p.t].push(p); PIM.forEach((m, i) => { if (Y.P[i].length) Y.s.push(m); }); Y.E = {}; for (const t in EIMG) { const l = (D.esya[t] || []).filter(e => !e.d && kes(e.x - 2, e.z - 2, e.x + 2, e.z + 2, e.y + 8)); if (l.length) { Y.E[t] = l; Y.s.push(EIMG[t]); } } Y.i = 0; } }
  if (Y.s) { gun.value.copy(Y.yg); har.value.set(Y.nx, Y.nz, 1 / EN); const son = Math.min(Y.s.length, Y.i + (Y.hazir ? kac : 1e6)), ac = []; ren.setRenderTarget(Y.rt[1]); if (Y.i === 0) { ren.setClearColor(0, 1); ren.clear(); }
    for (let i = Y.i; i < son; i++) { const m = Y.s[i], pi = PIM.indexOf(m); if (pi >= 0) { const l = Y.P[pi], n = Math.min(90, l.length); for (let j = 0; j < n; j++) palmMat(l[j], m.instanceMatrix.array, j); m.count = n; m.instanceMatrix.needsUpdate = true; } else for (const t in Y.E) if (EIMG[t] === m) { const l = Y.E[t], n = Math.min(70, l.length); for (let j = 0; j < n; j++) { const e = l[j]; eu.set(e.eg || 0, e.h, 0); qu.setFromEuler(eu); vv.set(e.x, e.y, e.z); mt.compose(vv, qu, bir).toArray(m.instanceMatrix.array, j * 16); } m.count = n; m.instanceMatrix.needsUpdate = true; } m.visible = true; ac.push(m); }
    ren.render(sah, kam); for (const m of ac) m.visible = false; ren.setRenderTarget(null); Y.i = son; if (son >= Y.s.length) { Y.s = null; Y.rt.reverse(); Y.hazir = 1; Y.g.copy(Y.yg); Y.x = Y.bx; Y.z = Y.bz; Y.v.set(Y.nx, Y.nz, 1 / EN); } }
}
export function yakinSec(no) { const Y = YK[no]; if (Y?.hazir) { U.uGolge2.value = Y.rt[0].texture; U.uYakin.value = Y.v; } else U.uYakin.value = UZAK; } const UZAK = new T.Vector3(1e6, 1e6, .01);
